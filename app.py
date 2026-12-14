"""
Motor ve Mekanik Seslerden Arıza Tespiti — Sade Streamlit Canlı Demo

Çalıştırma:
    streamlit run app.py
"""

import io
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from scipy.io import wavfile
from scipy.signal import resample_poly
from tensorflow import keras

# src klasörünü Python yoluna ekle
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from audio_features import compute_log_mel, load_wav
from config import (
    AUDIO_DIR,
    CLASS_6_NAMES,
    CLASS_6_TR,
    MODELS_DIR,
    PROCESSED_DIR,
    TARGET_SAMPLE_RATE,
    WINDOW_SEC,
)
import models as _custom_models  # TemporalAttention katmanını yükleme için kaydet


MAINTENANCE_NOTES = {
    "normal": "Makine normal akustik çalışma aralığında.",
    "imbalance": "Rotor balanssızlığı tespit edildi. Rotor dengeleme kontrolü önerilir.",
    "horizontal-misalignment": "Yatay eksen kaçıklığı tespit edildi. Şaft hizalama kontrolü önerilir.",
    "vertical-misalignment": "Dikey eksen kaçıklığı tespit edildi. Dikey eksen/taban ayarı kontrol edilmeli.",
    "underhang": "İç rulman arızası tespit edildi. Rulman kontrolü ve bakımı önerilir.",
    "overhang": "Dış rulman arızası tespit edildi. Rulman aşınması incelenmelidir.",
}


@st.cache_resource
def load_model(path: str):
    return keras.models.load_model(path)


@st.cache_data
def load_norm_stats():
    return json.loads((PROCESSED_DIR / "norm_stats.json").read_text(encoding="utf-8"))


@st.cache_data
def load_test_files():
    df = pd.read_csv(PROCESSED_DIR / "splits.csv")
    return df[df["split"] == "test"].reset_index(drop=True)


def read_uploaded_wav(raw_bytes: bytes):
    sr, data = wavfile.read(io.BytesIO(raw_bytes))
    if data.ndim > 1:
        data = data.mean(axis=1)
    sig = data.astype(np.float32) / float(np.iinfo(data.dtype).max) if np.issubdtype(data.dtype, np.integer) else data.astype(np.float32)
    if sr != TARGET_SAMPLE_RATE:
        g = np.gcd(sr, TARGET_SAMPLE_RATE)
        sig = resample_poly(sig, up=TARGET_SAMPLE_RATE // g, down=sr // g).astype(np.float32)
        sr = TARGET_SAMPLE_RATE
    return sig - np.mean(sig), sr


def predict_signal(model, sig: np.ndarray, sr: int, mean: float, std: float):
    win = int(WINDOW_SEC * sr)
    if len(sig) < win:
        sig = np.pad(sig, (0, win - len(sig)))

    windows = [sig[i : i + win] for i in range(0, len(sig) - win + 1, win)]
    specs = np.stack([compute_log_mel(w, sr=sr) for w in windows], axis=0)
    X = ((specs - mean) / std)[..., np.newaxis]
    probs = model.predict(X, verbose=0).mean(axis=0)
    return probs, specs[0]


def main():
    st.set_page_config(page_title="Motor Sesinden Arıza Tespiti", layout="wide")
    st.title("Motor ve Mekanik Seslerden Arıza Tespiti")
    st.caption("MAFAULDA Mikrofon Veri Seti • 2D-CNN & CRNN + Attention Canlı Demo")

    stats = load_norm_stats()
    test_df = load_test_files()

    model_options = {
        "CRNN + Attention (Önerilen)": MODELS_DIR / "crnn_attention_best.keras",
        "2D-CNN": MODELS_DIR / "cnn2d_best.keras",
    }
    available = {k: v for k, v in model_options.items() if v.exists()}
    if not available:
        st.error("Eğitilmiş model bulunamadı. Önce `python src/train.py` çalıştırın.")
        return

    with st.sidebar:
        st.header("Ayarlar")
        chosen_label = st.selectbox("Model Seçimi", list(available.keys()))
        source = st.radio("Ses Kaynağı", ["Test Setinden Seç", "Bilgisayardan .WAV Yükle"])

        sig, wav_bytes, true_label, info = None, None, None, ""
        if source == "Test Setinden Seç":
            cls_filter = st.selectbox(
                "Sınıf Filtresi",
                ["Tümü"] + CLASS_6_NAMES,
                format_func=lambda c: "Tümü" if c == "Tümü" else CLASS_6_TR[c],
            )
            sub = test_df if cls_filter == "Tümü" else test_df[test_df["class_6"] == cls_filter]
            idx = st.selectbox(
                "Kayıt",
                sub.index.tolist(),
                format_func=lambda i: f"{test_df.loc[i, 'file_id']} | {CLASS_6_TR[test_df.loc[i, 'class_6']]} ({test_df.loc[i, 'rpm_hz']*60:.0f} RPM)",
            )
            row = test_df.loc[idx]
            wav_path = AUDIO_DIR / row["rel_wav_path"]
            wav_bytes = wav_path.read_bytes()
            sig, sr = load_wav(wav_path)
            true_label = row["class_6"]
            info = f"{row['file_id']} • {row['rpm_hz']*60:.0f} RPM • Koşul: {row['subcondition']}"
        else:
            up = st.file_uploader(".wav ses dosyası yükleyin", type=["wav"])
            if up is not None:
                wav_bytes = up.read()
                sig, sr = read_uploaded_wav(wav_bytes)
                info = f"Dosya: {up.name}"

    if sig is None:
        st.info("Sol menüden bir test kaydı seçin veya `.wav` dosyası yükleyin.")
        return

    model = load_model(str(available[chosen_label]))
    probs, first_spec = predict_signal(model, sig, sr, stats["spec_mean"], stats["spec_std"])
    pred_cls = CLASS_6_NAMES[int(np.argmax(probs))]
    conf = float(np.max(probs)) * 100.0

    col1, col2 = st.columns([1, 1.3])
    with col1:
        st.subheader("Ses Kaydı")
        st.write(info)
        st.audio(wav_bytes, format="audio/wav")
        if true_label is not None:
            durum = "Doğru" if pred_cls == true_label else "Hatalı"
            st.metric("Gerçek Sınıf (Test Seti)", CLASS_6_TR[true_label], delta=durum)

    with col2:
        st.subheader("Tahmin Sonucu")
        if pred_cls == "normal":
            st.success(f"### {CLASS_6_TR[pred_cls]} (%{conf:.1f})")
        else:
            st.error(f"### {CLASS_6_TR[pred_cls]} (%{conf:.1f})")
        st.info(MAINTENANCE_NOTES[pred_cls])

    st.divider()

    c1, c2 = st.columns([1, 1.2])
    with c1:
        st.subheader("Sınıf Olasılıkları")
        prob_df = pd.DataFrame(
            {"Sınıf": [CLASS_6_TR[c] for c in CLASS_6_NAMES], "Olasılık": probs * 100.0}
        ).sort_values("Olasılık")

        fig, ax = plt.subplots(figsize=(5.8, 3.8), dpi=130)
        colors = ["#2ecc71" if s == CLASS_6_TR["normal"] else "#e74c3c" for s in prob_df["Sınıf"]]
        bars = ax.barh(prob_df["Sınıf"], prob_df["Olasılık"], color=colors)
        ax.set_xlim(0, 114)
        ax.set_xlabel("Olasılık (%)")
        for b in bars:
            w = b.get_width()
            ax.text(w + 1.5, b.get_y() + b.get_height() / 2, f"%{w:.1f}", va="center", fontweight="bold")
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    with c2:
        st.subheader("Dalga Formu ve Log-Mel Spektrogram (İlk 1 sn)")
        fig2, (ax_w, ax_m) = plt.subplots(2, 1, figsize=(6.5, 4.0), dpi=130)
        seg = sig[:sr]
        t = np.linspace(0, 1.0, len(seg))
        ax_w.plot(t, seg, linewidth=0.5, color="#2e86c1")
        ax_w.set_ylabel("Genlik")
        ax_w.set_xlim(0, 1.0)

        im = ax_m.imshow(first_spec, aspect="auto", origin="lower", cmap="magma", extent=[0, 1.0, 0, first_spec.shape[0]])
        ax_m.set_xlabel("Zaman (sn)")
        ax_m.set_ylabel("Mel Bandı")
        fig2.colorbar(im, ax=ax_m, format="%.0f dB", fraction=0.03, pad=0.02)
        plt.tight_layout()
        st.pyplot(fig2)
        plt.close(fig2)


if __name__ == "__main__":
    main()
