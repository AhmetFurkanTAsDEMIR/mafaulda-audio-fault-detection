"""
2D-CNN ve CRNN + Attention modellerinin test sonuçlarını karşılaştırır,
tablo ve sunuma hazır grafik (03_model_comparison.png) üretir.
"""

import json

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from config import FIGURES_DIR, MODELS_DIR

LABELS = {
    "cnn2d": "2D-CNN",
    "crnn_attention": "CRNN + Attention\n(CNN + BiGRU + Attention)",
}


def main():
    rows = []
    for key in ("cnn2d", "crnn_attention"):
        path = MODELS_DIR / f"results_{key}.json"
        if not path.exists():
            continue
        v = json.loads(path.read_text(encoding="utf-8"))
        rows.append(
            {
                "Model": LABELS[key],
                "Parametre": f"{v['params']:,}",
                "Eğitim (sn)": v["train_sec"],
                "Pencere Acc (%)": v["window_test"]["accuracy"] * 100,
                "Pencere Macro-F1 (%)": v["window_test"]["macro_f1"] * 100,
                "Dosya Acc (%)": v["file_test"]["accuracy"] * 100,
                "Dosya Macro-F1 (%)": v["file_test"]["macro_f1"] * 100,
                "Dosya ROC-AUC": v["file_test"]["roc_auc"],
            }
        )

    if not rows:
        print("Sonuç dosyası bulunamadı. Önce `python src/train.py` çalıştırın.")
        return

    df = pd.DataFrame(rows)
    df.to_csv(MODELS_DIR / "model_comparison.csv", index=False, encoding="utf-8")

    print("\n=== 2D-CNN vs CRNN + Attention KARŞILAŞTIRMASI ===")
    print(df.to_string(index=False, float_format=lambda x: f"{x:.2f}"))

    fig, ax = plt.subplots(figsize=(8.6, 5.0), dpi=180)
    x = np.arange(len(df))
    w = 0.22

    b1 = ax.bar(x - w, df["Pencere Acc (%)"], width=w, label="Pencere Doğruluğu (%)", color="#5dade2")
    b2 = ax.bar(x, df["Dosya Acc (%)"], width=w, label="Dosya Doğruluğu (%)", color="#28b463")
    b3 = ax.bar(x + w, df["Dosya Macro-F1 (%)"], width=w, label="Dosya Macro-F1 (%)", color="#2e86c1")

    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                h + 0.8,
                f"%{h:.2f}",
                ha="center",
                va="bottom",
                fontsize=9.5,
                fontweight="bold",
            )

    ax.set_xticks(x)
    ax.set_xticklabels(df["Model"], fontsize=10.5, fontweight="bold")
    ax.set_ylabel("Skor (%)")
    ax.set_ylim(0, 112)
    ax.set_title("2D-CNN ve CRNN + Attention Performans Karşılaştırması", fontweight="bold", pad=26)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.09), ncol=3, frameon=False)
    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    out_path = FIGURES_DIR / "03_model_comparison.png"
    plt.savefig(out_path, bbox_inches="tight")
    plt.close(fig)
    print(f"\nGrafik kaydedildi: {out_path}")


if __name__ == "__main__":
    main()
