"""
İstanbul Medeniyet Üniversitesi - Bilgisayar Mühendisliği Bölümü
BIL485 Derin Öğrenme Dersi Dönem Projesi — 10 Slaytlık Sunum (.pptx)

Tasarım: Minimalist beyaz zeminli akademik sunum (MAT353 stili).
İçerik:  Sunum sırasında ezber gerektirmeden rahatça okunabilecek,
         lisans 3. sınıf bilgisayar mühendisliği düzeyinde yazı ağırlıklı
         ve görsellerle desteklenmiş anlatım.

Yönergedeki 5 zorunlu bölüme birebir uyumlu:
  Slayt 1-2 : 1. Problem Tanımı (Slayt 1'de ad-soyad, no ve görev dağılımı)
  Slayt 3-4 : 2. Yapılan Çalışmalar (Literatür + Model Seçim Gerekçemiz)
  Slayt 5-6 : 3. Kendi Çözümümüz (Akış, Mimariler, Eğitim & Hiperparametreler)
  Slayt 7-8 : 4. Elde Edilen Sonuçlar (Metrikler, Eğriler, Hata Analizi, Testler)
  Slayt 9-10: 5. Demo / Uygulama (Canlı Streamlit Demo, Özet, Kaynakça)
"""

from __future__ import annotations

import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls
from pptx.util import Inches, Pt

from config import FIGURES_DIR, MODELS_DIR, OUTPUTS_DIR


PPTX_PATH = OUTPUTS_DIR / "BIL485_Derin_Ogrenme_Sunumu.pptx"

# MAT353 Minimalist Akademik Renk Paleti (Beyaz Zemin + Akademik Mavi)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLUE = RGBColor(0x1D, 0x5A, 0x9F)        # Ana başlıklar, tablo başlığı, vurgu
BLUE_LINE = RGBColor(0x4A, 0x86, 0xC8)   # Alt ayırıcı ince mavi çizgi
ROW_ALT = RGBColor(0xF4, 0xF7, 0xFA)     # Tablo çift satır çok hafif gri-mavi
ROW_HL = RGBColor(0xE7, 0xF1, 0xFA)      # Tablo öne çıkan (CRNN) satır
DARK = RGBColor(0x1F, 0x23, 0x28)        # Gövde metni
MUTED = RGBColor(0x66, 0x6D, 0x75)       # Altyazı, kurum alt başlığı, sayfa no
DIVIDER = RGBColor(0xD0, 0xD7, 0xDE)     # İnce dikey / yatay ayırıcı çizgi
GREEN = RGBColor(0x1E, 0x84, 0x49)       # GEÇTİ etiketi

FONT = "Arial"


def set_white_bg(slide):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = WHITE


def add_notes(slide, text: str):
    slide.notes_slide.notes_text_frame.text = text


def add_line(slide, x, y, w, h, color=DIVIDER):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    return shp


def add_textbox(
    slide,
    left,
    top,
    width,
    height,
    text="",
    size=13.5,
    bold=False,
    color=DARK,
    align=PP_ALIGN.LEFT,
    italic=False,
    line_spacing=1.18,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.03)
    tf.margin_right = Inches(0.03)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb


def add_slide_title(slide, title: str, slide_num: int):
    set_white_bg(slide)
    add_textbox(slide, 0.55, 0.34, 12.2, 0.58, title, size=24, bold=True, color=BLUE)
    add_textbox(slide, 11.8, 7.06, 1.0, 0.30, f"{slide_num} / 10", size=10.5, color=MUTED, align=PP_ALIGN.RIGHT)


def add_subheading(slide, left, top, width, text: str, size=15.5):
    return add_textbox(slide, left, top, width, 0.36, text, size=size, bold=True, color=BLUE)


def add_bullets(
    slide,
    left,
    top,
    width,
    height,
    items: list[tuple[str, str]],
    size=13.0,
    space_after=8,
    line_spacing=1.20,
    lead_color=DARK,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.03)
    tf.margin_right = Inches(0.03)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, (bold_part, norm_part) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing

        r_dot = p.add_run()
        r_dot.text = "• "
        r_dot.font.name = FONT
        r_dot.font.size = Pt(size)
        r_dot.font.bold = True
        r_dot.font.color.rgb = lead_color

        if bold_part:
            rb = p.add_run()
            rb.text = bold_part
            rb.font.name = FONT
            rb.font.size = Pt(size)
            rb.font.bold = True
            rb.font.color.rgb = lead_color

        rn = p.add_run()
        rn.text = norm_part
        rn.font.name = FONT
        rn.font.size = Pt(size)
        rn.font.color.rgb = DARK
    return tb


def set_cell_borders(cell, color_hex="FFFFFF", width_emu="12700"):
    tcPr = cell._tc.get_or_add_tcPr()
    for edge in ("lnL", "lnR", "lnT", "lnB"):
        for existing in tcPr.findall(f"{{http://schemas.openxmlformats.org/drawingml/2006/main}}{edge}"):
            tcPr.remove(existing)
        ln = parse_xml(
            f'<a:{edge} {nsdecls("a")} w="{width_emu}" cap="flat" cmpd="sng" algn="ctr">'
            f'<a:solidFill><a:srgbClr val="{color_hex}"/></a:solidFill>'
            f'</a:{edge}>'
        )
        tcPr.append(ln)


def add_mat_table(
    slide,
    left,
    top,
    width,
    height,
    headers,
    rows,
    col_widths,
    font_size=11.5,
    highlight_last=False,
    left_cols=(0,),
    green_col=None,
):
    shape = slide.shapes.add_table(1 + len(rows), len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = shape.table
    for j, w in enumerate(col_widths):
        tbl.columns[j].width = Inches(w)

    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = BLUE
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.08)
        cell.margin_right = Inches(0.08)
        cell.margin_top = Inches(0.04)
        cell.margin_bottom = Inches(0.04)
        set_cell_borders(cell, "FFFFFF", "12700")
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if j in left_cols else PP_ALIGN.CENTER
        r = p.add_run()
        r.text = h
        r.font.name = FONT
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = WHITE

    for i, vals in enumerate(rows):
        is_hl = highlight_last and (i == len(rows) - 1)
        bg = ROW_HL if is_hl else (WHITE if i % 2 == 0 else ROW_ALT)
        for j, v in enumerate(vals):
            cell = tbl.cell(i + 1, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            set_cell_borders(cell, "FFFFFF", "12700")
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j in left_cols else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = str(v)
            r.font.name = FONT
            r.font.size = Pt(font_size)
            if green_col is not None and j == green_col:
                r.font.bold = True
                r.font.color.rgb = GREEN
            else:
                r.font.bold = is_hl or (j == 0)
                r.font.color.rgb = BLUE if is_hl else DARK
    return shape


def fit_picture(slide, img_path: Path, box_left: float, box_top: float, box_w: float, box_h: float, border=False):
    from PIL import Image
    with Image.open(img_path) as im:
        iw, ih = im.size
    aspect = iw / ih
    box_aspect = box_w / box_h
    if aspect > box_aspect:
        w = box_w
        h = box_w / aspect
    else:
        h = box_h
        w = box_h * aspect
    x = box_left + (box_w - w) / 2.0
    y = box_top + (box_h - h) / 2.0
    pic = slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))
    if border:
        pic.line.color.rgb = DIVIDER
        pic.line.width = Pt(0.75)
    return pic


def main():
    res_cnn = json.loads((MODELS_DIR / "results_cnn2d.json").read_text(encoding="utf-8"))
    res_crnn = json.loads((MODELS_DIR / "results_crnn_attention.json").read_text(encoding="utf-8"))

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLAYT 1 — KAPAK VE GÖREV DAĞILIMI (YÖNERGE GEREĞİ İLK SLAYTTA ZORUNLU)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_white_bg(s1)

    fit_picture(s1, FIGURES_DIR / "imu_logo.png", 4.90, 0.34, 3.53, 1.38)
    add_textbox(
        s1, 0.8, 1.80, 11.73, 0.30,
        "MÜHENDİSLİK VE DOĞA BİLİMLERİ FAKÜLTESİ · BİLGİSAYAR MÜHENDİSLİĞİ BÖLÜMÜ",
        size=11, color=MUTED, align=PP_ALIGN.CENTER,
    )
    add_textbox(
        s1, 0.8, 2.12, 11.73, 0.34,
        "BIL485 DERİN ÖĞRENME DERSİ DÖNEM PROJESİ",
        size=13, bold=True, color=BLUE, align=PP_ALIGN.CENTER,
    )
    add_textbox(
        s1, 0.8, 2.60, 11.73, 1.05,
        "Motor ve Mekanik Seslerden\nDerin Öğrenme ile Arıza Tespiti",
        size=29, bold=True, color=BLUE, align=PP_ALIGN.CENTER, line_spacing=1.12,
    )
    add_textbox(
        s1, 0.8, 3.74, 11.73, 0.40,
        "2D-CNN ve CRNN + Attention Mimarilerinin Karşılaştırılması",
        size=16.5, color=DARK, align=PP_ALIGN.CENTER,
    )

    # Görev Dağılımı Tablosu (Yönerge gereği 1. slaytta açıkça belirtildi)
    team_headers = ["Öğrenci No", "Ad Soyad", "Proje İçi Görev Dağılımı"]
    team_rows = [
        ["24120205023", "Ahmet Furkan TAŞDEMİR", "Veri ön işleme ve temizleme, derin öğrenme model eğitimi, teknik rapor yazımı"],
        ["24120205037", "Canan VERGİLİ", "Literatür taraması, canlı demo arayüzü (Streamlit), sunum hazırlama"],
    ]
    add_mat_table(
        s1, 1.45, 4.38, 10.43, 1.48,
        team_headers, team_rows, [1.95, 2.85, 5.63],
        font_size=12, left_cols=(1, 2),
    )

    add_textbox(
        s1, 0.8, 6.12, 11.73, 0.34,
        "Ders Sorumlusu: Dr. Öğr. Üyesi İshak DÖLEK",
        size=13, bold=True, color=BLUE, align=PP_ALIGN.CENTER,
    )
    add_textbox(
        s1, 0.8, 6.48, 11.73, 0.30,
        "Aralık 2026 · İstanbul Medeniyet Üniversitesi",
        size=11.5, color=MUTED, align=PP_ALIGN.CENTER,
    )
    add_textbox(s1, 11.8, 7.06, 1.0, 0.30, "1 / 10", size=10.5, color=MUTED, align=PP_ALIGN.RIGHT)
    add_notes(s1, "Merhaba hocam, arkadaşlar. Bugün motor ve mekanik seslerden derin öğrenme ile arıza tespiti projemizi sunacağız. Görev dağılımımız ve ders bilgilerimiz ilk slaytta yer alıyor.")

    # =========================================================================
    # SLAYT 2 — 1. PROBLEM TANIMI, VERİ SETİ VE ÖN İŞLEME
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_slide_title(s2, "1. Problem Tanımı, Veri Seti ve Ön İşleme", 2)

    add_subheading(s2, 0.55, 1.12, 6.15, "Problem Çerçevesi, Veri Özellikleri ve Hedef")
    add_bullets(
        s2, 0.55, 1.54, 6.15, 5.35,
        [
            ("Problem ve Önemi: ", "Endüstriyel motor ve dönen makinelerdeki rulman, balans veya eksen kaçıklığı arızaları erken fark edilmezse ağır hasara ve üretim duruşuna yol açar."),
            ("Neden Tek Mikrofon Sesi? ", "Gövdeye monte edilen titreşim sensörleri pahalı ve kurulumu zordur. Tek bir mikrofonla temassız ve düşük maliyetli arıza teşhisi hedefliyoruz."),
            ("Veri Seti (MAFAULDA): ", "725–3.736 RPM arası hızlarda kaydedilmiş 1.951 adet 5 saniyelik makine sesi (toplam 162,6 dk). 13,16 GB ham veriden sadece mikrofon kanalı alınıp 465 MB 25 kHz WAV'a dönüştürüldü."),
            ("Veri Temizleme (MAD): ", "169 dosyada tespit edilen bozuk elektrik sıçramaları (ADC spike) medyan tabanlı eşikleme ile temizlendi."),
            ("Adil Ayrım ve Öznitelik: ", "Veri sızıntısını önlemek için pencerelemeden önce dosya bazlı %70 Eğitim (1.365) / %15 Doğrulama (293) / %15 Test (293) ayrımı yapıldı. Her 1 sn kayıt 64×94 Log-Mel spektrogramına çevrildi."),
            ("Hedef Çıktı: ", "6 farklı çalışma durumunu yüksek doğrulukla ayıran derin öğrenme modelleri ve sınıfta çalışan canlı Streamlit demo arayüzü."),
        ],
        size=12.2, space_after=7, line_spacing=1.18,
    )

    fit_picture(s2, FIGURES_DIR / "01_class_distribution.png", 6.85, 1.38, 5.95, 4.35)
    add_textbox(
        s2, 6.85, 5.82, 5.95, 0.90,
        "MAFAULDA 6-sınıf dağılımı ve devir hızı (RPM) aralıkları.\nNormal Çalışma sınıfı yalnızca 49 dosya (%2,51) içerdiği için eğitimde örtüşmeli pencereleme ve sınıf ağırlığı kullanılmıştır.",
        size=10.5, color=MUTED, align=PP_ALIGN.CENTER, line_spacing=1.22,
    )
    add_notes(s2, "Bu slaytta problemin neden önemli olduğunu, neden titreşim yerine tek mikrofon sesi kullandığımızı, MAFAULDA veri setinin boyutunu, 169 bozuk kaydı MAD ile nasıl temizlediğimizi ve dosya bazlı bölmeyi anlatıyoruz.")

    # =========================================================================
    # SLAYT 3 — 2. YAPILAN ÇALIŞMALAR: LİTERATÜR TARAMASI
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_slide_title(s3, "2. Yapılan Çalışmalar: Literatür Taraması", 3)

    add_subheading(s3, 0.55, 1.10, 12.2, "İlgili Alanda Daha Önce Yapılmış Temel Çalışmalar")
    lit_headers = ["Çalışma", "Yayın", "Veri / Sinyal", "Kullanılan Yöntem ve Temel Bulgu"]
    lit_rows = [
        ["Marins vd. (2018) [1]", "Elsevier", "MAFAULDA (Çok sensör)", "Titreşim ve ses sinyallerinde benzerlik tabanlı modelleme ile balans, kaçıklık ve rulman sınıflandırması yapılmıştır."],
        ["de Lima vd. (2013) [2]", "IEEE", "Dönen makine sinyali", "Fourier frekans öznitelikleri elle çıkarılarak MLP ile sınıflandırılmıştır; yöntem öznitelik seçimine bağımlıdır."],
        ["Zhao vd. (2019) [3]", "Elsevier", "Makine sağlık izleme", "Kapsamlı incelemede CNN, RNN/LSTM ve Autoencoder modellerinin klasik yöntemlere üstünlüğü gösterilmiştir."],
        ["Purohit vd. (2019) [4]", "DCASE", "MIMII (Mikrofon sesi)", "Endüstriyel fan, pompa ve valflerde yalnızca mikrofon sesi kullanarak anomali tespiti yapılabileceği kanıtlanmıştır."],
        ["Çakır vd. (2017) [5]", "IEEE/ACM", "Ses olayları (Log-Mel)", "2D-CNN ve GRU birleşiminin (CRNN) ses tanımada tek başına CNN'den daha yüksek doğruluk verdiği gösterilmiştir."],
        ["Wang vd. (2023) [6]", "MDPI", "Rulman arıza verileri", "Sınıf dengesizliği bulunan rulman verilerinde derin özellik çıkarımının genelleme başarısını artırdığı raporlanmıştır."],
    ]
    add_mat_table(
        s3, 0.55, 1.50, 12.23, 3.70,
        lit_headers, lit_rows, [2.25, 1.20, 2.35, 6.43],
        font_size=11.5, left_cols=(0, 3),
    )

    add_subheading(s3, 0.55, 5.38, 12.2, "Literatürden Çıkardığımız Temel Sonuçlar")
    add_bullets(
        s3, 0.55, 5.76, 12.23, 1.20,
        [
            ("Sensör Boşluğu: ", "MAFAULDA üzerindeki çalışmaların büyük çoğunluğu çoklu titreşim sensörü kullanmaktadır; sadece tek mikrofon sesiyle çok sınıflı arıza tespiti daha zor ve değerlidir."),
            ("Mimari Yönelimi: ", "Ses tabanlı makine analizinde Log-Mel spektrogramı görüntü gibi işleyen CNN ve zaman bilgisini ekleyen CRNN mimarileri literatürde en güçlü yaklaşım olarak öne çıkmaktadır."),
        ],
        size=12.2, space_after=6,
    )
    add_notes(s3, "Literatürde daha önce MAFAULDA'da çoğunlukla titreşim sensörleri ve klasik yöntemler kullanılmış. Ses çalışmalarında ise Log-Mel spektrogram ile CRNN modellerinin öne çıktığını gördük.")

    # =========================================================================
    # SLAYT 4 — 2. YAPILAN ÇALIŞMALAR: KARŞILAŞTIRMA VE MODEL SEÇİM GEREKÇEMİZ
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_slide_title(s4, "2. Yapılan Çalışmalar: Yöntem Analizi ve Seçim Gerekçemiz", 4)

    # Sol sütun: Mevcut yöntemlerin güçlü/zayıf yönleri
    add_subheading(s4, 0.55, 1.12, 5.85, "Mevcut Yaklaşımların Güçlü ve Zayıf Yönleri")
    add_bullets(
        s4, 0.55, 1.56, 5.85, 5.15,
        [
            ("Klasik Makine Öğrenmesi (FFT/MFCC + SVM, RF): ", "Hızlı eğitilir ve az veriyle çalışabilir. Ancak öznitelikleri elle seçmek gerekir; değişken motor devirlerinde karmaşık zaman-frekans ilişkilerini yakalamakta zorlanır."),
            ("Autoencoder (Denetimsiz Anomali Tespiti): ", "Sadece normal makine sesiyle eğitilerek hiç görülmemiş arızaları fark edebilir. Zayıf yönü ise yalnızca 'normal / anormal' uyarısı vermesi; arızanın balans mı, kaçıklık mı yoksa rulman mı olduğunu doğrudan söyleyememesidir."),
            ("Tek Başına 2D-CNN (Spektrogram Tabanlı): ", "Log-Mel görüntüsünden lokal frekans örüntülerini otomatik öğrenir ve hızlı çalışır. Fakat GlobalAveragePooling tüm zaman eksenini tek ortalamaya indirdiği için periyodik motor ritmini ve anlık darbe seslerini kaybedebilir."),
        ],
        size=12.5, space_after=12, line_spacing=1.22,
    )

    # Dikey ayırıcı çizgi (MAT353 Slayt 3 & 9 stili)
    add_line(s4, 6.62, 1.12, 0.02, 5.55, color=DIVIDER)

    # Sağ sütun: Bu iki modeli neden seçtik? (Bilimsel Gerekçe)
    add_subheading(s4, 6.88, 1.12, 5.90, "Bu İki Modeli Neden Seçtik? (Bilimsel Gerekçe)")
    add_bullets(
        s4, 6.88, 1.56, 5.90, 5.15,
        [
            ("1) Neden 2D-CNN (Temel Kıyaslama Modeli)? ", "Ses sinyallerini 2B Log-Mel görüntüsüne çevirdiğimizde harmonik ve frekans desenleri doğrudan konvolüsyon filtreleriyle öğrenilebilir. Hızlı, az parametreli ve sağlam bir temel referans (baseline) sunar."),
            ("2) Neden CRNN için BiGRU Ekledik? ", "Dönen bir makinenin sesi ardışık ve periyodik bir zaman serisidir. CNN katmanlarından sonra zaman boyutunu koruyup çift yönlü GRU (BiGRU) eklemek, sesin başından sonuna motor ritmini takip etmemizi sağlar."),
            ("3) Neden Temporal Attention Ekledik? ", "1 saniyelik ses kaydındaki her an arıza hakkında eşit bilgi taşımaz. Attention katmanı rulman vuruntusu veya sürtünmenin en belirgin olduğu kritik zaman adımlarına daha yüksek ağırlık verir."),
            ("Karşılaştırma Amacı: ", "İki modeli aynı veri ve aynı koşullarda eğiterek, zamansal modelleme (BiGRU + Attention) eklemenin başarımı ne kadar artırdığını ölçmek istedik."),
        ],
        size=12.5, space_after=10, line_spacing=1.20,
    )
    add_notes(s4, "Bu slayt özellikle 'neden bu iki modeli seçtiniz' sorusunun cevabıdır. Sol tarafta klasik yöntemler, Autoencoder ve tek başına 2D-CNN'in eksiklerini; sağ tarafta ise 2D-CNN'i temel alıp üzerine neden BiGRU ve Attention eklediğimizi anlatıyoruz.")

    # =========================================================================
    # SLAYT 5 — 3. KENDİ ÇÖZÜMÜMÜZ: SİSTEM AKIŞI VE MODEL MİMARİLERİ
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_slide_title(s5, "3. Kendi Çözümümüz: Sistem Akışı ve Model Mimarileri", 5)

    # Sol: Akış Diyagramı (MAT353 Slayt 4 stili)
    add_subheading(s5, 0.55, 1.10, 6.45, "Uçtan Uca İşleme ve Modelleme Akışı")
    fit_picture(s5, FIGURES_DIR / "00_flowchart_matstyle.png", 0.50, 1.48, 6.55, 5.05)
    add_textbox(
        s5, 0.55, 6.56, 6.45, 0.34,
        "* Test aşamasında 5 saniyelik kaydın 5 penceresinin olasılık ortalaması alınarak nihai dosya kararı verilir.",
        size=10, italic=True, color=MUTED, align=PP_ALIGN.CENTER,
    )

    # Sağ: İki modelin katman yapıları (yazı ağırlıklı, okunaklı)
    add_subheading(s5, 7.25, 1.10, 5.55, "Model 1: 2D-CNN (249.958 Parametre)")
    add_bullets(
        s5, 7.25, 1.48, 5.55, 2.15,
        [
            ("Girdi ve Gürültü: ", "64×94×1 Log-Mel spektrogramı alınır; eğitimde ezberi azaltmak için hafif GaussianNoise(0,03) eklenir."),
            ("4 Evrişim Bloğu: ", "32, 64, 128 ve 128 filtreli Conv2D + BatchNorm + ReLU + MaxPool(2×2) + Dropout katmanlarıyla frekans özellikleri çıkarılır."),
            ("Sınıflandırma: ", "GlobalAveragePooling2D → Dense(64) → Softmax(6) ile 6 mekanik sınıfın olasılıkları hesaplanır."),
        ],
        size=12.0, space_after=6, line_spacing=1.18,
    )

    add_line(s5, 7.25, 3.74, 5.55, 0.02, color=DIVIDER)

    add_subheading(s5, 7.25, 3.90, 5.55, "Model 2: CRNN + Attention (332.262 Parametre)")
    add_bullets(
        s5, 7.25, 4.28, 5.55, 2.55,
        [
            ("3 Evrişim Bloğu: ", "32, 64, 128 filtreli Conv2D blokları kullanılır. 3. blokta MaxPool(4×1) uygulanarak frekans ekseni daraltılırken 23 zaman adımı korunur."),
            ("BiGRU(64) Katmanı: ", "Frekans haritaları zaman dizisine dönüştürülerek çift yönlü GRU'ya verilir; motorun periyodik ritmi ileri ve geri yönde öğrenilir."),
            ("Temporal Attention: ", "23 zaman adımının her birine öğrenilebilir ağırlık atanır; arızanın en belirgin duyulduğu anlar öne çıkarılarak Dense(64) → Softmax(6) ile sınıflandırılır."),
        ],
        size=12.0, space_after=6, line_spacing=1.18,
    )
    add_notes(s5, "Solda ham kayıttan son tahmine kadar tüm akışı görüyoruz. Sağda ise iki modelimizin katman yapıları var. Özellikle CRNN'deki MaxPool(4x1) sayesinde 23 zaman adımının korunduğunu vurguluyoruz.")

    # =========================================================================
    # SLAYT 6 — 3. KENDİ ÇÖZÜMÜMÜZ: EĞİTİM SÜRECİ VE HİPERPARAMETRELER
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_slide_title(s6, "3. Kendi Çözümümüz: Eğitim Süreci ve Hiperparametreler", 6)

    add_subheading(s6, 0.55, 1.10, 6.00, "Eğitim Ayarları ve Tasarım Kararları")
    hp_headers = ["Parametre / Ayar", "Uygulanan Değer"]
    hp_rows = [
        ["Model Girdisi", "64 × 94 × 1 Log-Mel Spektrogram (1 sn)"],
        ["Kayıp Fonksiyonu", "Sınıf Ağırlıklı Sparse Categorical Cross-Entropy"],
        ["Optimizasyon", "Adam (lr = 0,001) + ReduceLROnPlateau (×0,5, sabır=3)"],
        ["Düzenlileştirme", "GaussianNoise(0,03), BatchNorm, Dropout (0,15–0,30)"],
        ["Batch / Epoch", "Batch = 64  |  28 Epoch (EarlyStopping sabır = 8)"],
        ["Sınıf Dengesizliği", "class_weight = 'balanced' + eğitimde örtüşmeli pencere"],
        ["Tekrarlanabilirlik", "TensorFlow / Keras (CPU), sabit RANDOM_SEED = 42"],
    ]
    add_mat_table(
        s6, 0.55, 1.48, 6.05, 3.30,
        hp_headers, hp_rows, [2.05, 4.00],
        font_size=11.0, left_cols=(0, 1),
    )

    add_bullets(
        s6, 0.55, 4.94, 6.05, 1.95,
        [
            ("Neden Sınıf Ağırlığı + Örtüşmeli Pencere? ", "Normal sınıfı verinin yalnızca %2,51'idir. Sadece eğitim setinde Normal kayıtlar 17, Yatay Kaçıklık 9 pencereye bölünerek veri dengelendi; doğrulama ve test setlerine hiç dokunulmadı."),
            ("Eğitim Stratejisi: ", "Her iki model de birebir aynı eğitim seti (7.785 pencere) ve doğrulama seti (1.465 pencere) ile eğitilip en düşük doğrulama kaybındaki ağırlıkları kaydedildi."),
        ],
        size=11.8, space_after=6, line_spacing=1.18,
    )

    add_subheading(s6, 6.80, 1.10, 6.00, "6 Sınıfın Dalga Formu ve Log-Mel Girdileri")
    fit_picture(s6, FIGURES_DIR / "02_waveforms_and_mel_spectrograms.png", 6.80, 1.48, 6.00, 4.92)
    add_textbox(
        s6, 6.80, 6.46, 6.00, 0.48,
        "Aynı devir hızında (~1800 RPM) 6 sınıfın 1 sn'lik ses dalgaları ve Log-Mel spektrogramları.\nFarklı arıza türlerinin frekans bantlarında belirgin görsel izler oluşturduğu görülmektedir.",
        size=10, color=MUTED, align=PP_ALIGN.CENTER, line_spacing=1.18,
    )
    add_notes(s6, "Her iki modeli adil kıyaslamak için aynı hiperparametrelerle eğittik. Sağda 6 mekanik durumun Log-Mel spektrogramları var; arızaların frekans izleri gözle bile ayırt edilebiliyor.")

    # =========================================================================
    # SLAYT 7 — 4. ELDE EDİLEN SONUÇLAR: METRİKLER VE EĞİTİM EĞRİLERİ
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_slide_title(s7, "4. Elde Edilen Sonuçlar: Nicel Metrikler ve Eğitim Eğrileri", 7)

    add_textbox(
        s7, 0.55, 0.98, 12.2, 0.30,
        "Değerlendirme Ortamı: Eğitimde hiç görülmemiş 293 test dosyası (1.465 adet 1 sn pencere), 6 mekanik sınıf, SEED = 42",
        size=11, color=MUTED,
    )

    m_headers = ["Model", "Parametre", "Pencere Doğr.", "Dosya Doğr.", "Dosya Macro-F1", "ROC-AUC", "5 sn Tahmin"]
    m_rows = [
        [
            "2D-CNN (Temel Model)",
            "249.958",
            f"%{res_cnn['window_test']['accuracy']*100:.2f}".replace(".", ","),
            f"%{res_cnn['file_test']['accuracy']*100:.2f} (276/293)".replace(".", ","),
            f"%{res_cnn['file_test']['macro_f1']*100:.2f}".replace(".", ","),
            f"{res_cnn['file_test']['roc_auc']:.4f}".replace(".", ","),
            "193,6 ms",
        ],
        [
            "CRNN + Attention (Önerilen)",
            "332.262",
            f"%{res_crnn['window_test']['accuracy']*100:.2f}".replace(".", ","),
            f"%{res_crnn['file_test']['accuracy']*100:.2f} (282/293)".replace(".", ","),
            f"%{res_crnn['file_test']['macro_f1']*100:.2f}".replace(".", ","),
            f"{res_crnn['file_test']['roc_auc']:.4f}".replace(".", ","),
            "370,3 ms",
        ],
    ]
    add_mat_table(
        s7, 0.55, 1.32, 12.23, 1.48,
        m_headers, m_rows, [2.75, 1.25, 1.45, 2.05, 1.65, 1.48, 1.60],
        font_size=11.5, highlight_last=True, left_cols=(0,),
    )

    # Ortada yan yana iki grafik (MAT353 Slayt 5 stili)
    fit_picture(s7, FIGURES_DIR / "03_model_comparison.png", 0.55, 2.94, 5.90, 3.05)
    fit_picture(s7, FIGURES_DIR / "curves_crnn_attention.png", 6.65, 2.94, 6.13, 3.05)
    add_textbox(
        s7, 0.55, 6.00, 12.23, 0.26,
        "Sol: İki modelin test seti metrik karşılaştırması   |   Sağ: CRNN + Attention modelinin 28 epoch kayıp ve doğruluk eğrileri (en iyi epoch: 22, val_loss = 0,1413)",
        size=10, color=MUTED, align=PP_ALIGN.CENTER,
    )

    # Alt Bulgu satırı (MAT353 Slayt 5-7 stili)
    add_textbox(
        s7, 0.55, 6.32, 12.23, 0.65,
        "• Bulgu: BiGRU + Attention eklenmesi dosya doğruluğunu %94,20'den %96,25'e (+2,05 puan), dengesiz sınıfları ölçen Macro-F1 skorunu ise %89,65'ten %93,08'e (+3,43 puan) yükseltmiştir. Eğitim/doğrulama eğrileri aşırı ezberleme olmadığını, CPU'da 0,37 sn süre ise canlı kullanım için yeterli hızı göstermektedir.",
        size=11.5, bold=True, color=BLUE, line_spacing=1.18,
    )
    add_notes(s7, "Test sonuçlarımızı üstteki tabloda görüyoruz. CRNN + Attention tüm metriklerde 2D-CNN'i geçti. Özellikle Macro-F1'de +3,43 puanlık artış, az örnekli sınıflarda zaman ve dikkat mekanizmasının faydasını kanıtlıyor.")

    # =========================================================================
    # SLAYT 8 — 4. ELDE EDİLEN SONUÇLAR: KARMAŞIKLIK MATRİSİ & HATA ANALİZİ
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_slide_title(s8, "4. Elde Edilen Sonuçlar: Hata Analizi ve Doğrulama Testleri", 8)

    fit_picture(s8, FIGURES_DIR / "07_cm_pair.png", 0.55, 1.00, 12.23, 3.45)

    # Sol alt: Hata Analizi
    add_subheading(s8, 0.55, 4.54, 6.35, "Hata Analizi (CRNN + Attention: 282/293 Doğru, 11 Hata)", size=14)
    add_bullets(
        s8, 0.55, 4.92, 6.35, 2.05,
        [
            ("Çok Yüksek Sınıf Başarısı: ", "Normal Çalışma (%100 yakalama, 7/7), Dikey Kaçıklık (%100 F1, 45/45), İç Rulman (%98,8) ve Dış Rulman (%98,7) neredeyse hatasız ayırt edilmiştir."),
            ("11 Hatanın 6'sı (Yatay Kaçıklık – Balans): ", "0,5–1,5 mm gibi hafif yatay eksen kaçıklığı kayıtları düşük frekansta balanssızlık sesine çok benzediği için model bu iki sınıfı karıştırmıştır."),
            ("11 Hatanın 3'ü (Düşük Yük ve Devir): ", "6–10 g gibi hafif yükteki ve düşük devirli (~14–16 Hz) kayıtlar normal motor sesine çok yakın olduğu için normal olarak tahmin edilmiştir."),
        ],
        size=11.5, space_after=5, line_spacing=1.16,
    )

    add_line(s8, 7.05, 4.56, 0.02, 2.35, color=DIVIDER)

    # Sağ alt: 5 Otomatik Doğrulama Testi Tablosu (MAT353 Slayt 8 stili)
    add_subheading(s8, 7.22, 4.54, 5.56, "5 Otomatik Doğrulama Testi (test_pipeline.py)", size=14)
    t_headers = ["Test", "Kontrol Edilen Kriter", "Durum"]
    t_rows = [
        ["1. Veri Sızıntısı", "Train / Val / Test ortak dosya = 0", "GEÇTİ"],
        ["2. MAD Temizliği", "Tüm WAV max genlik ≤ 0,95; NaN = 0", "GEÇTİ"],
        ["3. Spektrogram", "Boyut (64, 94) ve sonlu değer kontrolü", "GEÇTİ"],
        ["4. Model & Softmax", "Olasılık toplamı = 1,0 (sapma 1,19e-07)", "GEÇTİ"],
        ["5. Tekrarlanabilirlik", "Aynı girdiyle iki çalışmada fark = 0", "GEÇTİ"],
    ]
    add_mat_table(
        s8, 7.22, 4.92, 5.56, 1.98,
        t_headers, t_rows, [1.55, 3.16, 0.85],
        font_size=10.3, left_cols=(0, 1), green_col=2,
    )
    add_notes(s8, "Üstte iki modelin karmaşıklık matrisleri yan yana görünüyor. CRNN modelinin yaptığı 11 hatayı tek tek inceledik; 6'sı hafif yatay kaçıklık ile balanssızlık arasında. Sağ altta ise veri sızıntısı dahil 5 otomatik testin tamamının geçtiğini gösteriyoruz.")

    # =========================================================================
    # SLAYT 9 — 5. DEMO / UYGULAMA: CANLI STREAMLIT ARAYÜZÜ VE KOD ORTAMI
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_slide_title(s9, "5. Demo / Uygulama: Canlı Arayüz ve Kod Ortamı", 9)

    fit_picture(s9, FIGURES_DIR / "04_ui_normal.png", 0.55, 1.06, 5.95, 3.65, border=True)
    fit_picture(s9, FIGURES_DIR / "05_ui_fault.png", 6.83, 1.06, 5.95, 3.65, border=True)
    add_textbox(
        s9, 0.55, 4.76, 12.23, 0.28,
        "Sol: Normal Çalışma testi (rec_0564, 2777 RPM → %58,9 Doğru)   |   Sağ: İç Rulman Arızası testi (rec_1558, 3404 RPM, 20g → %100,0 Doğru)",
        size=10.5, color=MUTED, align=PP_ALIGN.CENTER,
    )

    add_subheading(s9, 0.55, 5.14, 5.95, "Kod Ortamı ve Sınıfta Canlı Demo Akışı", size=14)
    add_bullets(
        s9, 0.55, 5.50, 5.95, 1.50,
        [
            ("Geliştirme Ortamı: ", "Python 3.14, TensorFlow/Keras, SciPy, Matplotlib ve Streamlit kullanılarak VS Code üzerinde geliştirildi."),
            ("Sınıfta Canlı Çalıştırma: ", "VS Code terminalinde 'streamlit run app.py' komutuyla başlatıp normal ve arızalı kayıtları canlı dinleterek iki modelin tahminlerini göstereceğiz."),
        ],
        size=11.8, space_after=5, line_spacing=1.18,
    )

    add_line(s9, 6.66, 5.16, 0.02, 1.78, color=DIVIDER)

    add_subheading(s9, 6.83, 5.14, 5.95, "Streamlit Arayüzünün Sunduğu Özellikler", size=14)
    add_bullets(
        s9, 6.83, 5.50, 5.95, 1.50,
        [
            ("Esnek Test İmkanı: ", "Kullanıcı 2D-CNN veya CRNN+Attention seçebilir; test setinden kayıt açabilir ya da bilgisayardan kendi .WAV dosyasını yükleyebilir."),
            ("Anlık Görsel Teşhis: ", "Ses oynatıcı, 6 sınıf olasılık grafiği, 1 sn dalga formu + Log-Mel spektrogramı ve arıza türüne göre bakım önerisi tek ekranda sunulur."),
        ],
        size=11.8, space_after=5, line_spacing=1.18,
    )
    add_notes(s9, "Burada geliştirdiğimiz Streamlit arayüzünün gerçek test ekranlarını görüyorsunuz. Sunum sonunda VS Code üzerinden streamlit run app.py komutuyla demoyu sınıfta canlı çalıştırıp test kayıtlarını birlikte dinleyeceğiz.")

    # =========================================================================
    # SLAYT 10 — 5. DEMO / UYGULAMA: SONUÇ, GELECEK ÇALIŞMALAR VE KAYNAKÇA
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_slide_title(s10, "5. Demo / Uygulama: Sonuç, Gelecek Çalışmalar ve Kaynakça", 10)

    # Sol üst: Genel Sonuç
    add_subheading(s10, 0.55, 1.10, 5.95, "Genel Sonuç ve Kazanımlar", size=15)
    add_bullets(
        s10, 0.55, 1.50, 5.95, 3.05,
        [
            ("Yüksek Başarı: ", "Yalnızca tek mikrofon sesi kullanarak 6 mekanik çalışma durumunda CRNN + Attention ile %96,25 dosya doğruluğu, %93,08 Macro-F1 ve 0,9992 ROC-AUC elde edilmiştir."),
            ("Veri Kalitesi Etkisi: ", "169 dosyadaki sensör sıçramalarının MAD ile temizlenmesi ve dosya bazlı bölme sayesinde sızıntısız, güvenilir sonuçlar alınmıştır."),
            ("Canlı Kullanım: ", "Eğitilen modeller 3–4 MB boyutundadır ve 5 sn kaydı CPU'da 0,37 sn'de analiz ederek canlı demo uygulamasına hazır hale getirilmiştir."),
        ],
        size=12.0, space_after=8, line_spacing=1.18,
    )

    add_line(s10, 6.66, 1.12, 0.02, 3.35, color=DIVIDER)

    # Sağ üst: Kısıtlar, Gelecek Çalışmalar ve Proje Deposu
    add_subheading(s10, 6.88, 1.10, 5.90, "Kısıtlar, Gelecek Çalışmalar ve Proje Deposu", size=15)
    add_bullets(
        s10, 6.88, 1.50, 5.90, 2.35,
        [
            ("10 Sınıflı Rulman Ayrımı: ", "İç ve dış rulman sınıflarını bilya, kafes ve dış bilezik alt arızalarına bölerek daha detaylı teşhis yapmak."),
            ("Fabrika Gürültüsü Testi: ", "Laboratuvar kayıtlarına gerçek ortam gürültüsü ekleyerek modelin saha dayanıklılığını ölçmek."),
            ("Gömülü Sistem: ", "Hafif modelimizi Raspberry Pi üzerinde canlı mikrofon akışıyla kesintisiz çalıştırmak."),
        ],
        size=12.0, space_after=7, line_spacing=1.18,
    )
    tb_link = s10.shapes.add_textbox(Inches(6.88), Inches(3.92), Inches(5.90), Inches(0.56))
    tf_link = tb_link.text_frame
    tf_link.word_wrap = True
    tf_link.margin_left = Inches(0.03)
    tf_link.margin_right = Inches(0.03)
    tf_link.margin_top = Inches(0.02)
    tf_link.margin_bottom = Inches(0.02)
    p1 = tf_link.paragraphs[0]
    p1.line_spacing = 1.22
    r_lbl = p1.add_run()
    r_lbl.text = "GitHub: "
    r_lbl.font.name = FONT
    r_lbl.font.size = Pt(10.0)
    r_lbl.font.bold = True
    r_lbl.font.color.rgb = DARK
    r_url = p1.add_run()
    r_url.text = "https://github.com/AhmetFurkanTAsDEMIR/mafaulda-audio-fault-detection"
    r_url.font.name = FONT
    r_url.font.size = Pt(9.8)
    r_url.font.bold = True
    r_url.font.color.rgb = BLUE
    r_url.hyperlink.address = "https://github.com/AhmetFurkanTAsDEMIR/mafaulda-audio-fault-detection"

    p2 = tf_link.add_paragraph()
    p2.line_spacing = 1.22
    r_cmd = p2.add_run()
    r_cmd.text = "Canlı Demo Komutu: streamlit run app.py"
    r_cmd.font.name = FONT
    r_cmd.font.size = Pt(10.5)
    r_cmd.font.bold = True
    r_cmd.font.color.rgb = BLUE

    # İnce mavi yatay çizgi + Kaynakça (MAT353 Slayt 10 stili)
    add_line(s10, 0.55, 4.62, 12.23, 0.025, color=BLUE_LINE)
    add_subheading(s10, 0.55, 4.74, 12.2, "Kaynakça (IEEE)", size=13.5)

    refs = (
        "[1] M. A. Marins, F. M. L. Ribeiro, S. L. Netto, and E. A. B. da Silva, \"Improved similarity-based modeling for the classification of rotating-machine failures,\" J. Franklin Inst., vol. 355, no. 4, pp. 1913–1930, 2018.\n"
        "[2] M. V. S. de Lima et al., \"Fault diagnosis in rotating machinery using Fourier features and neural networks,\" in Proc. IEEE LASCAS, Cusco, Peru, 2013.\n"
        "[3] R. Zhao, R. Yan, Z. Chen, K. Mao, P. Wang, and R. X. Gao, \"Deep learning and its applications to machine health monitoring,\" Mech. Syst. Signal Process., vol. 115, pp. 213–237, 2019.\n"
        "[4] H. Purohit et al., \"MIMII Dataset: Sound dataset for malfunctioning industrial machine investigation and inspection,\" in Proc. DCASE Workshop, New York, NY, USA, 2019.\n"
        "[5] E. Çakır, G. Parascandolo, T. Heittola, H. Huttunen, and T. Virtanen, \"Convolutional recurrent neural networks for polyphonic sound event detection,\" IEEE/ACM TASLP, vol. 25, no. 6, pp. 1291–1303, 2017.\n"
        "[6] Y. Wang et al., \"Deep learning-based bearing fault diagnosis under class imbalance,\" Sensors, vol. 23, no. 9, Art. no. 4485, 2023."
    )
    add_textbox(s10, 0.55, 5.10, 12.23, 1.88, refs, size=9.2, color=DARK, line_spacing=1.18)
    add_notes(s10, "Sonuç olarak tek mikrofon sesiyle %96,25 doğruluk elde ettik ve tüm doğrulama testlerini geçtik. Şimdi VS Code terminalinden streamlit run app.py komutunu çalıştırarak sınıfta canlı demomuza geçebiliriz. Dinlediğiniz için teşekkür ederiz.")

    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    prs.save(PPTX_PATH)
    print(f"10 slaytlık MAT353-stili sunum oluşturuldu: {PPTX_PATH} ({PPTX_PATH.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
