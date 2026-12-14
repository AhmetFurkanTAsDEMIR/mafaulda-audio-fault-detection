"""
MAFAULDA Mikrofon Ses Veri Seti için Keşifsel Veri Analizi (EDA) ve
Sunum Slayt 2'ye hazır yüksek çözünürlüklü grafik üretimi.
"""

from __future__ import annotations

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from audio_features import compute_log_mel, load_wav
from config import (
    AUDIO_DIR,
    CLASS_6_NAMES,
    CLASS_6_TR,
    FIGURES_DIR,
    HOP_LENGTH,
    METADATA_PATH,
    TARGET_SAMPLE_RATE,
)


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(METADATA_PATH)

    print("=" * 60)
    print("MAFAULDA MİKROFON SES VERİ SETİ - EDA ÖZETİ")
    print("=" * 60)
    print(f"Toplam kayıt sayısı : {len(df)}")
    print(f"Toplam ses süresi   : {df['duration_sec'].sum() / 60:.1f} dakika")
    print(f"Ortalama kayıt süresi: {df['duration_sec'].mean():.2f} sn (min={df['duration_sec'].min():.2f}, max={df['duration_sec'].max():.2f})")
    print(f"Devir frekansı (Hz) : min={df['rpm_hz'].min():.2f} Hz (~{df['rpm_hz'].min()*60:.0f} RPM), max={df['rpm_hz'].max():.2f} Hz (~{df['rpm_hz'].max()*60:.0f} RPM)")
    print(f"Eksik / bozuk değer : {df.isna().sum().to_dict()}")
    print("\n6-Sınıf Dağılımı:")
    counts = df["class_6"].value_counts().reindex(CLASS_6_NAMES)
    for cls, cnt in counts.items():
        pct = 100.0 * cnt / len(df)
        print(f"  {cls:25s} ({CLASS_6_TR[cls]:24s}): {cnt:4d} ({pct:5.2f}%)")

    print("\n10-Sınıf Detay Dağılımı:")
    print(df["class_10"].value_counts().sort_index())

    # ---------------------------------------------------------
    # Grafik 1: Sınıf Dağılımı + Devir Hızı (RPM) Dağılımı
    # ---------------------------------------------------------
    sns.set_theme(style="whitegrid", font_scale=1.05)
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.2), dpi=180)

    labels_tr = [CLASS_6_TR[c] for c in CLASS_6_NAMES]
    values = [int(counts[c]) for c in CLASS_6_NAMES]
    palette = ["#2ecc71", "#e67e22", "#3498db", "#9b59b6", "#e74c3c", "#c0392b"]

    bars = axes[0].barh(labels_tr, values, color=palette, edgecolor="black", linewidth=0.6)
    axes[0].invert_yaxis()
    axes[0].set_xlabel("Kayıt Sayısı (5 sn'lik .wav)")
    axes[0].set_title("MAFAULDA 6-Sınıf Dağılımı (Sınıf Dengesizliği)", fontweight="bold")
    axes[0].set_xlim(0, max(values) * 1.22)
    for bar, val in zip(bars, values):
        pct = 100.0 * val / len(df)
        axes[0].text(
            val + 10,
            bar.get_y() + bar.get_height() / 2,
            f"{val} (%{pct:.1f})",
            va="center",
            fontsize=9.5,
            fontweight="bold",
        )

    df_plot = df.copy()
    df_plot["label_tr"] = df_plot["class_6"].map(CLASS_6_TR)
    df_plot["rpm"] = df_plot["rpm_hz"] * 60.0
    sns.boxplot(
        data=df_plot,
        y="label_tr",
        x="rpm",
        order=labels_tr,
        hue="label_tr",
        palette=palette,
        legend=False,
        ax=axes[1],
    )
    axes[1].set_xlabel("Dönüş Hızı (RPM)")
    axes[1].set_ylabel("")
    axes[1].set_title("Sınıflara Göre Çalışma Devir Hızı Dağılımı", fontweight="bold")

    plt.tight_layout()
    fig1_path = FIGURES_DIR / "01_class_distribution.png"
    plt.savefig(fig1_path, bbox_inches="tight")
    plt.close(fig)
    print(f"\nGrafik kaydedildi: {fig1_path}")

    # ---------------------------------------------------------
    # Grafik 2: 6 Sınıfın Dalga Formu ve Log-Mel Spektrogramı
    # (Benzer devir hızında ~30 Hz / 1800 RPM seçilerek adil görsel kıyas)
    # ---------------------------------------------------------
    fig, axes = plt.subplots(len(CLASS_6_NAMES), 2, figsize=(13, 13.5), dpi=180)
    target_hz = 30.0

    for idx, cls in enumerate(CLASS_6_NAMES):
        sub = df[df["class_6"] == cls].copy()
        sub["dist"] = (sub["rpm_hz"] - target_hz).abs()
        row = sub.sort_values("dist").iloc[0]

        sig, sr = load_wav(AUDIO_DIR / row["rel_wav_path"])
        # İlk 1 saniyeyi al
        seg = sig[:sr]
        t = np.linspace(0, len(seg) / sr, len(seg))
        log_mel = compute_log_mel(seg, sr=sr)

        # Sol: Dalga formu
        ax_w = axes[idx, 0]
        ax_w.plot(t, seg, color=palette[idx], linewidth=0.5)
        ax_w.set_ylim(-1.05, 1.05)
        ax_w.set_ylabel("Genlik")
        ax_w.set_title(
            f"{CLASS_6_TR[cls]} — Dalga Formu ({row['rpm_hz']*60:.0f} RPM)",
            fontsize=10,
            fontweight="bold",
        )
        if idx == len(CLASS_6_NAMES) - 1:
            ax_w.set_xlabel("Zaman (sn)")

        # Sağ: Log-Mel Spektrogram
        ax_s = axes[idx, 1]
        im = ax_s.imshow(
            log_mel,
            aspect="auto",
            origin="lower",
            cmap="magma",
            extent=[0, len(seg) / sr, 0, log_mel.shape[0]],
        )
        ax_s.set_ylabel("Mel Bandı")
        ax_s.set_title(
            f"{CLASS_6_TR[cls]} — Log-Mel Spektrogram (dB)",
            fontsize=10,
            fontweight="bold",
        )
        if idx == len(CLASS_6_NAMES) - 1:
            ax_s.set_xlabel("Zaman (sn)")
        fig.colorbar(im, ax=ax_s, format="%.0f dB", fraction=0.03, pad=0.02)

    plt.tight_layout()
    fig2_path = FIGURES_DIR / "02_waveforms_and_mel_spectrograms.png"
    plt.savefig(fig2_path, bbox_inches="tight")
    plt.close(fig)
    print(f"Grafik kaydedildi: {fig2_path}")


if __name__ == "__main__":
    main()
