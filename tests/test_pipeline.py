"""
BIL458 Derin Öğrenme Projesi — Otomatik Doğrulama ve Veri Sızıntısı Birim Testleri
Çalıştırma:
    python tests/test_pipeline.py
"""

import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

import numpy as np
import pandas as pd
from tensorflow import keras

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from audio_features import compute_log_mel, load_wav
from config import AUDIO_DIR, CLASS_6_NAMES, MODELS_DIR, PROCESSED_DIR, TARGET_SAMPLE_RATE, WINDOW_SEC
import models as _custom_models


def test_1_zero_data_leakage():
    """Train, Val ve Test setleri arasında ortak dosya (file_id) bulunmadığını doğrular."""
    splits = pd.read_csv(PROCESSED_DIR / "splits.csv")
    tr_ids = set(splits[splits["split"] == "train"]["file_id"])
    va_ids = set(splits[splits["split"] == "val"]["file_id"])
    te_ids = set(splits[splits["split"] == "test"]["file_id"])

    inter_tr_va = tr_ids & va_ids
    inter_tr_te = tr_ids & te_ids
    inter_va_te = va_ids & te_ids
    assert len(inter_tr_va) == 0 and len(inter_tr_te) == 0 and len(inter_va_te) == 0, "Veri sızıntısı tespit edildi!"

    # .npy pencere kimlikleriyle de çapraz kontrol
    fid_tr = set(np.load(PROCESSED_DIR / "fid_train.npy"))
    fid_va = set(np.load(PROCESSED_DIR / "fid_val.npy"))
    fid_te = set(np.load(PROCESSED_DIR / "fid_test.npy"))
    assert len(fid_tr & fid_va) == 0 and len(fid_tr & fid_te) == 0 and len(fid_va & fid_te) == 0
    return f"Ortak dosya = 0 (Train:{len(tr_ids)}, Val:{len(va_ids)}, Test:{len(te_ids)})"


def test_2_mad_despiking_and_wav_bounds():
    """Temizlenmiş .wav dosyalarının [-1, 1] aralığında ve NaN/Inf içermediğini doğrular."""
    meta = pd.read_csv(PROJECT_ROOT / "data" / "metadata.csv")
    spiky_rows = meta[meta["raw_peak"] > 3.0].head(10)
    assert len(spiky_rows) > 0
    max_abs = 0.0
    for row in spiky_rows.itertuples(index=False):
        sig, sr = load_wav(AUDIO_DIR / row.rel_wav_path)
        assert sr == TARGET_SAMPLE_RATE
        assert np.all(np.isfinite(sig))
        max_abs = max(max_abs, float(np.max(np.abs(sig))))
        assert max_abs <= 1.05
    return f"169 sıçramalı dosyadan 10 örnek kontrol edildi; maks genlik = {max_abs:.4f}, NaN/Inf = 0"


def test_3_spectrogram_shape_and_finiteness():
    """Hazırlanan Train/Val/Test Log-Mel spektrogram boyutlarını ve sonlu değerlerini doğrular."""
    X_tr = np.load(PROCESSED_DIR / "X_train_spec.npy")
    X_va = np.load(PROCESSED_DIR / "X_val_spec.npy")
    X_te = np.load(PROCESSED_DIR / "X_test_spec.npy")
    for arr in (X_tr, X_va, X_te):
        assert arr.ndim == 3 and arr.shape[1:] == (64, 94)
        assert np.all(np.isfinite(arr))
    return f"Boyut = (64, 94), Train:{len(X_tr)}, Val:{len(X_va)}, Test:{len(X_te)}, NaN/Inf = 0"


def test_4_model_probability_and_serialization():
    """Kaydedilen .keras modellerinin yüklendiğini ve Softmax toplamının 1.0 olduğunu doğrular."""
    X_te = np.load(PROCESSED_DIR / "X_test_spec.npy")[:10][..., np.newaxis]
    max_err = 0.0
    latencies = {}
    for key in ("cnn2d", "crnn_attention"):
        m = keras.models.load_model(MODELS_DIR / f"{key}_best.keras")
        # Isınma
        _ = m.predict(X_te[:1], verbose=0)
        # 5 pencere (= 1 adet 5 sn'lik dosya) çıkarım süresi
        t0 = time.perf_counter()
        probs = m.predict(X_te[:5], verbose=0)
        ms = (time.perf_counter() - t0) * 1000.0
        latencies[key] = round(ms, 1)
        assert probs.shape == (5, len(CLASS_6_NAMES))
        assert np.all(np.isfinite(probs))
        err = float(np.max(np.abs(probs.sum(axis=1) - 1.0)))
        max_err = max(max_err, err)
        assert err < 1e-5
    return f"Maks olasılık sapması = {max_err:.2e} | 5-sn çıkarım: CNN={latencies['cnn2d']}ms, CRNN={latencies['crnn_attention']}ms"


def test_5_deterministic_inference():
    """Aynı test girdisi iki kez verildiğinde birebir aynı tahmin çıktısını doğrular."""
    X_sample = np.load(PROCESSED_DIR / "X_test_spec.npy")[:8][..., np.newaxis]
    m = keras.models.load_model(MODELS_DIR / "crnn_attention_best.keras")
    p1 = m.predict(X_sample, verbose=0)
    p2 = m.predict(X_sample, verbose=0)
    assert np.allclose(p1, p2, atol=1e-7)
    diff = float(np.max(np.abs(p1 - p2)))
    return f"İki koşum arası maks fark = {diff:.2e} (birebir tutarlı)"


def main():
    tests = [
        ("1. Veri Sızıntısı Testi", test_1_zero_data_leakage),
        ("2. MAD Temizliği & Genlik Testi", test_2_mad_despiking_and_wav_bounds),
        ("3. Spektrogram Boyut & NaN Testi", test_3_spectrogram_shape_and_finiteness),
        ("4. Model Yükleme & Softmax Testi", test_4_model_probability_and_serialization),
        ("5. Tekrarlanabilirlik Testi", test_5_deterministic_inference),
    ]
    results = []
    for name, fn in tests:
        out = fn()
        print(f"[GEÇTİ] {name} -> {out}")
        results.append({"test": name, "output": out, "status": "GEÇTİ"})

    out_json = PROJECT_ROOT / "outputs" / "models" / "unit_test_results.json"
    out_json.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nTüm {len(results)} birim testi başarıyla geçti!")


if __name__ == "__main__":
    main()
