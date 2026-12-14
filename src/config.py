from pathlib import Path

# Proje ana dizini
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Veri yolları
DEFAULT_ZIP_PATH = Path(r"C:\Users\ahmet\Downloads\derin_ogrenme_veri_seti.zip")
DATA_DIR = PROJECT_ROOT / "data"
AUDIO_DIR = DATA_DIR / "audio"
PROCESSED_DIR = DATA_DIR / "processed"
METADATA_PATH = DATA_DIR / "metadata.csv"

# Çıktı yolları
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
FIGURES_DIR = OUTPUTS_DIR / "figures"
MODELS_DIR = OUTPUTS_DIR / "models"

# Ses ve sinyal parametreleri
ORIG_SAMPLE_RATE = 50000      # MAFAULDA orijinal örnekleme hızı (50 kHz)
TARGET_SAMPLE_RATE = 25000    # 2x anti-aliasing decimation (Nyquist = 12.5 kHz, rulman harmoniklerini korur)
MIC_COLUMN_INDEX = 7          # 8. sütun (0-tabanlı indeks 7): Shure SM81 mikrofon sinyali

# Pencereleme ve Log-Mel Spektrogram parametreleri
WINDOW_SEC = 1.0              # 1 saniyelik pencere (25.000 örnek)
N_FFT = 1024                  # ~41 ms pencere uzunluğu
HOP_LENGTH = 256              # ~10.2 ms kayma -> 1 sn için ~94 zaman adımı
N_MELS = 64                   # 64 Mel frekans bandı (CPU eğitiminde hızlı ve yüksek doğruluk)
FMIN = 20.0
FMAX = 12000.0

# 6 ana sınıf (sıralı ve sabit)
CLASS_6_NAMES = [
    "normal",
    "imbalance",
    "horizontal-misalignment",
    "vertical-misalignment",
    "underhang",
    "overhang",
]

CLASS_6_TR = {
    "normal": "Normal Çalışma",
    "imbalance": "Balanssızlık",
    "horizontal-misalignment": "Yatay Eksen Kaçıklığı",
    "vertical-misalignment": "Dikey Eksen Kaçıklığı",
    "underhang": "İç Rulman (Underhang)",
    "overhang": "Dış Rulman (Overhang)",
}

# Tekrar üretilebilirlik
RANDOM_SEED = 42
