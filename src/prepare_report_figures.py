"""
MAT353 örnek rapor stiline uygun:
  1) 00_flowchart_matstyle.png : Mavi kutulu dikey akış diyagramı
  2) 06_curves_combined.png    : 2D-CNN ve CRNN + Attention kayıp/doğruluk eğrileri (birleşik)
  3) 07_cm_pair.png            : 2D-CNN ve CRNN + Attention karmaşıklık matrisleri (yan yana)
"""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.image as mpimg
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

from config import FIGURES_DIR


def build_matstyle_flowchart() -> Path:
    out_path = FIGURES_DIR / "00_flowchart_matstyle.png"
    fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis("off")

    box_fc = "#d6eaf8"
    box_ec = "#5dade2"
    txt_c = "#1b2631"

    def draw_box(cx, cy, w, h, text, bold_first=False):
        rect = mpatches.FancyBboxPatch(
            (cx - w / 2, cy - h / 2), w, h,
            boxstyle="round,pad=0.04,rounding_size=0.08",
            facecolor=box_fc, edgecolor=box_ec, linewidth=1.2,
        )
        ax.add_patch(rect)
        ax.text(cx, cy, text, ha="center", va="center", fontsize=8.8, color=txt_c, linespacing=1.28)

    def arrow(x1, y1, x2, y2):
        ax.annotate(
            "", xy=(x2, y2), xytext=(x1, y1),
            arrowprops=dict(arrowstyle="-|>", color="#2c3e50", lw=1.25, mutation_scale=12),
        )

    # 1. Başla
    draw_box(5.0, 5.15, 6.8, 0.52, "Başla: MAFAULDA Mikrofon Kayıtları (1.951 dosya, 8. kanal, 50 kHz, 5 sn)")
    arrow(5.0, 4.85, 5.0, 4.48)

    # 2. Ön İşleme & Split
    draw_box(5.0, 4.10, 6.8, 0.66, "Ön İşleme: MAD Sıçrama Temizliği (169 dosya) → 25 kHz .WAV\nDosya Bazlı Stratified Ayrım (%70 Eğitim / %15 Doğrulama / %15 Test)")
    arrow(5.0, 3.73, 5.0, 3.36)

    # 3. Log-Mel
    draw_box(5.0, 2.98, 6.8, 0.66, "1 sn Pencereleme (Eğitimde Azınlık Sınıflara Örtüşme)\nSTFT + 64 Bantlı Mel Filtre → Log-Mel Spektrogram (64 × 94 × 1)")

    # İki modele dallanma
    arrow(3.5, 2.61, 2.75, 2.22)
    arrow(6.5, 2.61, 7.25, 2.22)

    # 4a. 2D-CNN
    draw_box(2.75, 1.72, 4.1, 0.90, "Model 1: 2D-CNN (249.958 param)\n4× [Conv2D + BN + ReLU + MaxPool]\nGlobalAveragePooling2D → Dense(64) → Softmax")
    # 4b. CRNN + Attention
    draw_box(7.25, 1.72, 4.1, 0.90, "Model 2: CRNN + Attention (332.262 param)\n3× [Conv2D + BN + ReLU + MaxPool(4×1)]\nBiGRU(64) + Temporal Attention → Dense(64) → Softmax")

    # Birleşme
    arrow(2.75, 1.23, 3.8, 0.88)
    arrow(7.25, 1.23, 6.2, 0.88)

    # 5. Bitiş
    draw_box(5.0, 0.50, 6.8, 0.64, "Dosya Bazlı Olasılık Ortalaması (5 pencere) ve Değerlendirme\nÇıktı: 6 Mekanik Sınıf Teşhisi (Acc, Macro-F1, ROC-AUC) + Streamlit Canlı Demo")

    plt.tight_layout(pad=0.2)
    plt.savefig(out_path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out_path


def stack_two_images(img1_path: Path, img2_path: Path, out_path: Path, horizontal: bool = True):
    im1 = mpimg.imread(img1_path)
    im2 = mpimg.imread(img2_path)
    if horizontal:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.0, 5.2), dpi=200)
    else:
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10.0, 7.2), dpi=200)

    ax1.imshow(im1)
    ax1.axis("off")
    ax2.imshow(im2)
    ax2.axis("off")

    plt.tight_layout(pad=0.3)
    plt.savefig(out_path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out_path


def main():
    p1 = build_matstyle_flowchart()
    p2 = stack_two_images(
        FIGURES_DIR / "curves_cnn2d.png",
        FIGURES_DIR / "curves_crnn_attention.png",
        FIGURES_DIR / "06_curves_combined.png",
        horizontal=False,
    )
    p3 = stack_two_images(
        FIGURES_DIR / "cm_cnn2d.png",
        FIGURES_DIR / "cm_crnn_attention.png",
        FIGURES_DIR / "07_cm_pair.png",
        horizontal=True,
    )
    print("Üretildi:", p1.name, p2.name, p3.name)


if __name__ == "__main__":
    main()
