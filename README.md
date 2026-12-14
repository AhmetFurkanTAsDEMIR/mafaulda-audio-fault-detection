# Motor ve Mekanik Seslerden Derin Öğrenme ile Arıza Tespiti

**İstanbul Medeniyet Üniversitesi — Bilgisayar Mühendisliği Bölümü**  
**BIL458 Derin Öğrenme Dersi Dönem Projesi** · Aralık 2026  
**Ders Sorumlusu:** Dr. Öğr. Üyesi İshak DÖLEK

Dönen makinelerden **yalnızca tek bir mikrofonun ses kaydı** kullanılarak 6 farklı mekanik çalışma ve arıza durumunu sınıflandıran uçtan uca derin öğrenme projesi (**2D-CNN** ve **CRNN + Attention** mimarilerinin karşılaştırılması) ve canlı **Streamlit** demo uygulaması.

---

## Ekip ve Görev Dağılımı

| Öğrenci No | Ad Soyad | GitHub | Proje İçi Görevler |
| :---: | :--- | :--- | :--- |
| `24120205023` | **Ahmet Furkan TAŞDEMİR** | [@AhmetFurkanTAsDEMIR](https://github.com/AhmetFurkanTAsDEMIR) | Veri ön işleme ve temizleme, derin öğrenme model eğitimi, doğrulama testleri, teknik rapor |
| `24120205037` | **Canan VERGİLİ** | [@cananvergili](https://github.com/cananvergili) | Literatür taraması, canlı demo arayüzü (Streamlit), sunum hazırlama |

---

## Problem ve Amaç

Endüstriyel motor ve dönen makinelerde (şaft, rulman vb.) oluşan mekanik arızalar erken fark edilmezse ağır hasara ve üretim duruşuna yol açar. Gövdeye monte edilen titreşim (ivmeölçer) sensörleri maliyetli ve kurulumu zordur. Bu projede makineye temas etmeden, **MAFAULDA** veri setinin yalnızca **8. kanalı (mikrofon sesi)** kullanılarak şu 6 durum sınıflandırılmaktadır:

1. Normal Çalışma (`normal`)
2. Balanssızlık (`imbalance`)
3. Yatay Eksen Kaçıklığı (`horizontal-misalignment`)
4. Dikey Eksen Kaçıklığı (`vertical-misalignment`)
5. İç Rulman Arızası (`underhang`)
6. Dış Rulman Arızası (`overhang`)

---

## Veri Seti ve Ön İşleme

- **Kaynak:** [MAFAULDA – COPPE/UFRJ](http://www02.smt.ufrj.br/~offshore/mfs/page_01.html) (Kaggle: `vuxuancu/mafaulda-full`)
- **Boyut:** 725–3.736 RPM arasında kaydedilmiş **1.951** adet 5 saniyelik makine sesi (162,6 dakika, 50 kHz → 25 kHz mono `.wav`).
- **Sıçrama Temizliği (MAD):** 169 kayıtta (~%8,7) tespit edilen bozuk elektriksel ADC sıçramaları yeniden örnekleme öncesinde medyan tabanlı eşikleme (**MAD**) ile temizlenmiştir.
- **Sıfır Veri Sızıntısı:** Pencerelemeden önce **dosya bazlı Stratified** ayrım yapılmıştır: `%70 Eğitim (1.365)` / `%15 Doğrulama (293)` / `%15 Test (293)`.
- **Öznitelik:** Her 1 saniyelik ses penceresi `64 × 94` boyutlu **Log-Mel Spektrogram** görüntüsüne dönüştürülür ve yalnızca eğitim seti istatistikleriyle (`norm_stats.json`) standardize edilir.
- **Sınıf Dengesizliği:** Normal çalışma sınıfı yalnızca 49 dosya (%2,51) içerdiği için eğitim setinde örtüşmeli pencereleme ve `class_weight='balanced'` uygulanmıştır.

> **Not:** Ham ses dosyaları (`data/audio/`, ~465 MB) ve `.npy` spektrogram dizileri GitHub boyut sınırı nedeniyle repoda tutulmamaktadır. Repodaki eğitilmiş `.keras` modelleri ve `norm_stats.json` ile canlı demo arayüzü kendi `.wav` dosyalarınızla doğrudan çalıştırılabilir; tüm eğitimi baştan tekrarlamak için MAFAULDA zip arşivini indirip aşağıdaki adımları çalıştırabilirsiniz.

---

## Modeller ve Test Sonuçları

Aynı veri ve hiperparametrelerle (`Adam lr=0,001`, 28 epoch, `batch=64`, `RANDOM_SEED=42`) eğitilen iki modelin **hiç görülmemiş 293 test dosyası (1.465 pencere)** üzerindeki performansı:

| Model | Parametre | Pencere Doğr. (%) | Pencere Macro-F1 (%) | Dosya Doğr. (%) | Dosya Macro-F1 (%) | Dosya ROC-AUC | 5 sn Tahmin (CPU) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2D-CNN** *(Temel)* | 249.958 | 94,20 | 89,48 | 94,20 *(276/293)* | 89,65 | 0,9972 | 193,6 ms |
| **CRNN + Attention** *(Önerilen)* | 332.262 | **95,49** | **92,29** | **96,25** *(282/293)* | **93,08** | **0,9992** | 370,3 ms |

- **Otomatik Doğrulama (`tests/test_pipeline.py`):** Veri sızıntısı (`0` ortak dosya), MAD genlik sınırı, spektrogram boyutu, model Softmax tutarlılığı ve tekrarlanabilirlik dahil **5/5 test geçti**.

![Model Karşılaştırması](outputs/figures/03_model_comparison.png)

---

## Proje Klasör Yapısı

```text
mafaulda-audio-fault-detection/
├── app.py                             # Streamlit canlı arıza teşhis arayüzü
├── requirements.txt                   # Python kütüphane bağımlılıkları
├── README.md                          # Proje dokümantasyonu
├── data/
│   ├── metadata.csv                   # 1.951 kaydın etiket ve devir (RPM) bilgileri
│   └── processed/
│       ├── splits.csv                 # Dosya bazlı Eğitim / Doğrulama / Test listesi
│       └── norm_stats.json            # Eğitim seti ortalama ve standart sapması
├── src/
│   ├── config.py                      # Merkezi parametreler ve dosya yolları
│   ├── extract_audio.py               # Zip'ten mikrofon kanalını çıkarma + MAD temizliği
│   ├── audio_features.py              # WAV okuma ve Log-Mel spektrogram üretimi
│   ├── eda.py                         # Keşifsel veri analizi ve grafikler
│   ├── prepare_dataset.py             # Dosya bazlı split ve pencereleme
│   ├── models.py                      # 2D-CNN ve CRNN + Attention mimarileri
│   ├── train.py                       # Model eğitimi, eğriler ve karmaşıklık matrisi
│   ├── compare_models.py              # İki modelin karşılaştırma tablosu ve grafiği
│   ├── prepare_report_figures.py      # Rapor ve sunum için birleşik görseller
│   ├── build_report.py                # Teknik rapor (.docx) üretim betiği
│   └── build_slides.py                # 10 slaytlık sunum (.pptx) üretim betiği
├── tests/
│   └── test_pipeline.py               # Veri sızıntısı ve doğrulama birim testleri (5/5)
└── outputs/
    ├── BIL458_Derin_Ogrenme_Proje_Raporu.pdf
    ├── BIL458_Derin_Ogrenme_Sunumu.pdf
    ├── figures/                       # Rapor, sunum ve arayüz görselleri
    └── models/                        # Eğitilmiş .keras modelleri ve JSON metrikleri
```

---

## Kurulum ve Çalıştırma

```bash
# 1. Repoyu klonlayın ve kütüphaneleri kurun
git clone https://github.com/AhmetFurkanTAsDEMIR/mafaulda-audio-fault-detection.git
cd mafaulda-audio-fault-detection
pip install -r requirements.txt
```

### Canlı Demo Arayüzünü Çalıştırma (VS Code Terminali)
```bash
streamlit run app.py
```

### Veri Hazırlama ve Eğitimi Baştan Tekrarlama *(İsteğe Bağlı)*
```bash
python src/extract_audio.py --zip-path "C:\path\to\derin_ogrenme_veri_seti.zip"
python src/eda.py
python src/prepare_dataset.py
python src/train.py --model all
python src/compare_models.py
python tests/test_pipeline.py
```

---

## Rapor ve Sunum Dosyaları

- **Teknik Rapor:** [BIL458_Derin_Ogrenme_Proje_Raporu.pdf](outputs/BIL458_Derin_Ogrenme_Proje_Raporu.pdf) ([.docx](outputs/BIL458_Derin_Ogrenme_Proje_Raporu.docx))
- **10 Slaytlık Sunum:** [BIL458_Derin_Ogrenme_Sunumu.pdf](outputs/BIL458_Derin_Ogrenme_Sunumu.pdf) ([.pptx](outputs/BIL458_Derin_Ogrenme_Sunumu.pptx))
