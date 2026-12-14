"""
İstanbul Medeniyet Üniversitesi - Bilgisayar Mühendisliği Bölümü
BIL458 Derin Öğrenme Dersi Dönem Projesi Raporu (.docx)
Sade, anlaşılır 3. sınıf Bilgisayar Mühendisliği öğrencisi üslubu + MAT353 tasarımı.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt

from config import CLASS_6_NAMES, FIGURES_DIR, METADATA_PATH, MODELS_DIR, OUTPUTS_DIR, PROCESSED_DIR


REPORT_PATH = OUTPUTS_DIR / "BIL458_Derin_Ogrenme_Proje_Raporu.docx"
FONT_NAME = "Times New Roman"


def fmt_tr_pct(val: float) -> str:
    return f"%{val:.2f}".replace(".", ",")


def fmt_tr_int(val: int) -> str:
    return f"{val:,}".replace(",", ".")


def fmt_tr_dec(val: float, digits: int = 4) -> str:
    return f"{val:.{digits}f}".replace(".", ",")


def configure_margins(section):
    section.top_margin = Cm(2.1)
    section.bottom_margin = Cm(2.1)
    section.left_margin = Cm(2.3)
    section.right_margin = Cm(2.3)


def set_cell_margins(cell, top=55, bottom=55, left=90, right=90):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color="000000", sz="4"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def prevent_row_split(row):
    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))


def repeat_header_row(row):
    row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))


def add_h1(doc: Document, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(11)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = FONT_NAME
    r.font.size = Pt(12)
    return p


def add_h2(doc: Document, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = FONT_NAME
    r.font.size = Pt(10.5)
    return p


def add_body(doc: Document, text: str, bold_prefix: str | None = None, space_after: float = 4.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.18
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = FONT_NAME
        rb.font.size = Pt(10.5)
    r = p.add_run(text)
    r.font.name = FONT_NAME
    r.font.size = Pt(10.5)
    return p


def add_bullet(doc: Document, bold_prefix: str, text: str):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.16
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = FONT_NAME
        rb.font.size = Pt(10.5)
    r = p.add_run(text)
    r.font.name = FONT_NAME
    r.font.size = Pt(10.5)
    return p


def add_equation(doc: Document, tokens: list[tuple[str, str]], eq_num: int):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(5)

    pPr = p._p.get_or_add_pPr()
    tabs = OxmlElement("w:tabs")
    t_center = OxmlElement("w:tab")
    t_center.set(qn("w:val"), "center")
    t_center.set(qn("w:pos"), str(int(8.2 * 567)))
    t_right = OxmlElement("w:tab")
    t_right.set(qn("w:val"), "right")
    t_right.set(qn("w:pos"), str(int(16.4 * 567)))
    tabs.append(t_center)
    tabs.append(t_right)
    pPr.append(tabs)

    p.add_run("\t")
    for txt, mode in tokens:
        r = p.add_run(txt)
        r.font.name = FONT_NAME
        r.font.size = Pt(10.5)
        if mode != "plain":
            r.italic = True
        if mode == "sub":
            r.font.subscript = True
        elif mode == "sup":
            r.font.superscript = True

    p.add_run("\t")
    rn = p.add_run(f"({eq_num})")
    rn.font.name = FONT_NAME
    rn.font.size = Pt(10.5)
    return p


def add_minimal_table(
    doc: Document,
    label: str,
    title: str,
    headers: list[str],
    rows: list[list[str]],
    col_widths_cm: list[float] | None = None,
    left_cols: set[int] | None = None,
):
    if left_cols is None:
        left_cols = {0}

    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
    cap.paragraph_format.space_before = Pt(5)
    cap.paragraph_format.space_after = Pt(3)
    cap.paragraph_format.keep_with_next = True
    r1 = cap.add_run(label + " ")
    r1.bold = True
    r1.font.name = FONT_NAME
    r1.font.size = Pt(9.5)
    r2 = cap.add_run(title)
    r2.font.name = FONT_NAME
    r2.font.size = Pt(9.5)

    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="000000", sz="4")

    hdr = tbl.rows[0]
    repeat_header_row(hdr)
    prevent_row_split(hdr)
    for j, h in enumerate(headers):
        cell = hdr.cells[j]
        set_cell_margins(cell, top=55, bottom=55, left=80, right=80)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j in left_cols else WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.name = FONT_NAME
        r.font.size = Pt(9.5)

    for i, vals in enumerate(rows):
        row = tbl.rows[i + 1]
        prevent_row_split(row)
        for j, val in enumerate(vals):
            cell = row.cells[j]
            set_cell_margins(cell, top=48, bottom=48, left=80, right=80)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j in left_cols else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            r.font.name = FONT_NAME
            r.font.size = Pt(9.5)

    if col_widths_cm:
        for row in tbl.rows:
            for j, w in enumerate(col_widths_cm):
                row.cells[j].width = Cm(w)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(3)
    return tbl


def add_code_block(doc: Document, title: str, code_text: str):
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
    cap.paragraph_format.space_before = Pt(6)
    cap.paragraph_format.space_after = Pt(3)
    cap.paragraph_format.keep_with_next = True
    rc = cap.add_run(title)
    rc.bold = True
    rc.font.name = FONT_NAME
    rc.font.size = Pt(9.5)

    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="000000", sz="4")
    prevent_row_split(tbl.rows[0])

    cell = tbl.rows[0].cells[0]
    cell.width = Cm(16.4)
    set_cell_margins(cell, top=75, bottom=75, left=110, right=110)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.05
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(code_text.strip("\n"))
    r.font.name = "Consolas"
    r.font.size = Pt(8.3)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(3)


def add_figure(doc: Document, img_path: Path, label: str, caption: str, width_inches: float = 6.0):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Inches(width_inches))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(6)
    r1 = p_cap.add_run(label + " ")
    r1.bold = True
    r1.font.name = FONT_NAME
    r1.font.size = Pt(9.5)
    r2 = p_cap.add_run(caption)
    r2.font.name = FONT_NAME
    r2.font.size = Pt(9.5)


def main() -> None:
    res_cnn = json.loads((MODELS_DIR / "results_cnn2d.json").read_text(encoding="utf-8"))
    res_crnn = json.loads((MODELS_DIR / "results_crnn_attention.json").read_text(encoding="utf-8"))
    df_meta = pd.read_csv(METADATA_PATH)
    df_splits = pd.read_csv(PROCESSED_DIR / "splits.csv")
    norm_stats = json.loads((PROCESSED_DIR / "norm_stats.json").read_text(encoding="utf-8"))

    ct = pd.crosstab(df_splits["class_6"], df_splits["split"]).reindex(CLASS_6_NAMES)
    n_spiky = int((df_meta["raw_peak"] > 3.0).sum())

    cnn_w_acc = res_cnn["window_test"]["accuracy"] * 100
    cnn_w_f1 = res_cnn["window_test"]["macro_f1"] * 100
    cnn_f_acc = res_cnn["file_test"]["accuracy"] * 100
    cnn_f_f1 = res_cnn["file_test"]["macro_f1"] * 100
    cnn_f_auc = res_cnn["file_test"]["roc_auc"]

    crnn_w_acc = res_crnn["window_test"]["accuracy"] * 100
    crnn_w_f1 = res_crnn["window_test"]["macro_f1"] * 100
    crnn_f_acc = res_crnn["file_test"]["accuracy"] * 100
    crnn_f_f1 = res_crnn["file_test"]["macro_f1"] * 100
    crnn_f_auc = res_crnn["file_test"]["roc_auc"]

    doc = Document()
    doc.styles["Normal"].font.name = FONT_NAME
    doc.styles["Normal"].font.size = Pt(10.5)

    # =========================================================
    # SAYFA 1: KAPAK (MAT353 stili + resmi İMÜ logosu)
    # =========================================================
    sec_cover = doc.sections[0]
    configure_margins(sec_cover)

    logo_path = FIGURES_DIR / "imu_logo.png"
    if logo_path.exists():
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_before = Pt(34)
        p_logo.paragraph_format.space_after = Pt(22)
        p_logo.add_run().add_picture(str(logo_path), width=Inches(2.35))

    def cover_p(text: str, size: float, bold: bool = False, sb: float = 0, sa: float = 6):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(sb)
        p.paragraph_format.space_after = Pt(sa)
        r = p.add_run(text)
        r.bold = bold
        r.font.name = FONT_NAME
        r.font.size = Pt(size)
        return p

    cover_p("MÜHENDİSLİK VE DOĞA BİLİMLERİ FAKÜLTESİ", 12, bold=True, sb=4, sa=6)
    cover_p("BİLGİSAYAR MÜHENDİSLİĞİ BÖLÜMÜ", 12, bold=True, sb=0, sa=34)
    cover_p("BIL458 DERİN ÖĞRENME DERSİ DÖNEM PROJESİ", 12, bold=True, sb=4, sa=28)
    cover_p("Motor ve Mekanik Seslerden Derin Öğrenme ile Arıza Tespiti:", 13.5, bold=True, sb=0, sa=4)
    cover_p("2D-CNN ve CRNN + Attention Mimarilerinin Karşılaştırılması", 13.5, bold=True, sb=0, sa=46)
    cover_p("24120205023, Ahmet Furkan TAŞDEMİR", 11, bold=False, sb=0, sa=6)
    cover_p("24120205037, Canan VERGİLİ", 11, bold=False, sb=0, sa=44)
    cover_p("Ders Sorumlusu", 11, bold=True, sb=0, sa=5)
    cover_p("Dr. Öğr. Üyesi İshak DÖLEK", 11, bold=False, sb=0, sa=68)
    cover_p("Aralık, 2026", 11, bold=False, sb=0, sa=5)
    cover_p("İstanbul Medeniyet Üniversitesi, İstanbul", 11, bold=False, sb=0, sa=0)

    # =========================================================
    # ANA METİN
    # =========================================================
    sec_body = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_margins(sec_body)

    # --- ÖZET ---
    add_h1(doc, "ÖZET")
    add_body(
        doc,
        f"Fabrikalarda ve araçlarda kullanılan elektrik motorları ile dönen makinelerde arızaların erken fark edilmesi, büyük hasarları ve gereksiz bakım masraflarını önlemek için çok önemlidir. Genellikle bu makineleri izlemek için gövdeye takılan titreşim sensörleri kullanılır; ancak bu sensörlerin montajı hem maliyetli hem de her makinede kolay değildir. Bu projede, makineye temas etmeden yalnızca tek bir mikrofonla kaydedilen sesler kullanılarak 6 farklı durumun (normal çalışma, balanssızlık, yatay eksen kaçıklığı, dikey eksen kaçıklığı, iç rulman arızası ve dış rulman arızası) derin öğrenme ile tespit edilmesi amaçlanmıştır. Çalışmada açık kaynaklı MAFAULDA veri setinin mikrofon kanalındaki 1.951 adet 5 saniyelik kayıt (toplam 162,6 dakika) kullanılmıştır. Veri incelenirken {n_spiky} kayıtta (%8,7) sensörden kaynaklı ani sıçramalar tespit edilmiş ve sesler 25 kHz'e indirilmeden önce medyan tabanlı bir eşikle temizlenmiştir. Veri sızıntısını önlemek için kayıtlar pencerelemeden önce dosya bazında %70 eğitim, %15 doğrulama ve %15 test olarak ayrılmış; 1 saniyelik parçalardan 64×94 boyutunda Log-Mel spektrogramlar üretilmiştir. Aynı veri üzerinde 2D-CNN ve CRNN + Attention (2D-CNN + BiGRU + Attention) modelleri Python ve TensorFlow/Keras ile eğitilip karşılaştırılmıştır. Daha önce hiç görülmemiş 293 test dosyasında 2D-CNN {fmt_tr_pct(cnn_f_acc)} doğruluk ve {fmt_tr_pct(cnn_f_f1)} Macro-F1 elde ederken; CRNN + Attention {fmt_tr_pct(crnn_f_acc)} doğruluk (282/293 doğru), {fmt_tr_pct(crnn_f_f1)} Macro-F1 ve {fmt_tr_dec(crnn_f_auc)} ROC-AUC ile daha başarılı olmuştur. Son olarak modellerin canlı test edilebilmesi için Streamlit ile bir web arayüzü geliştirilmiştir.",
    )
    add_body(
        doc,
        "Arıza tespiti, ses işleme, Log-Mel spektrogram, 2D-CNN, CRNN, Attention, MAFAULDA.",
        bold_prefix="Anahtar Kelimeler: ",
        space_after=6,
    )

    # --- 1. GİRİŞ ---
    add_h1(doc, "1. GİRİŞ")
    add_h2(doc, "1.1. Problemin Tanımı ve Kullanım Alanları")
    add_body(
        doc,
        "Elektrik motorları, pompalar, fanlar ve dönen mekanik düzenekler üretim hatlarından ulaşım araçlarına kadar pek çok alanda sürekli çalışmaktadır. Bu sistemlerde zamanla rulman aşınması, şaft kaçıklığı veya rotor balanssızlığı gibi arızalar meydana gelir. Arızalar erken aşamada fark edilmediğinde hem makine tamamen bozulabilir hem de üretim uzun süre durabilir. Bu nedenle makinelerin durumunu sürekli izleyen kestirimci bakım sistemleri büyük önem taşır [3].",
    )
    add_body(
        doc,
        "Pratikte makinelerin üzerine titreşim sensörü (ivmeölçer) bağlamak yaygın bir yöntemdir [1]. Ancak her makineye fiziksel sensör yerleştirmek maliyetli ve zordur. Mikrofon ile alınan ses kayıtları ise makineye hiç dokunmadan arıza takibi yapma imkânı verir. Fakat makine farklı hızlarda (RPM) döndüğünde sesin frekansı sürekli değiştiği için basit kurallarla arıza bulmak zordur; bu yüzden sesin zaman-frekans görüntüsü üzerinden öğrenme yapan derin sinir ağları kullanılmıştır [4].",
    )

    add_h2(doc, "1.2. Literatür Özeti")
    add_body(
        doc,
        "Dönen makine arızaları üzerine yapılan çalışmalarda Marins ve arkadaşları [1], bu projede de kullandığımız MAFAULDA veri setini oluşturmuş ve benzerlik tabanlı bir modelle farklı arıza sınıflarını ayırmıştır. de Lima ve arkadaşları [2] ise Fourier dönüşümü ile çıkardıkları frekans özelliklerini klasik bir yapay sinir ağına (MLP) vererek arıza sınıflandırması yapmış, ancak bu yaklaşımın el ile özellik seçmeye bağımlı olduğunu göstermiştir.",
    )
    add_body(
        doc,
        "Zhao ve arkadaşları [3] makine izleme alanındaki derin öğrenme çalışmalarını inceleyerek CNN ve RNN gibi modellerin ham veriden otomatik özellik öğrenebildiğini vurgulamıştır. Purohit ve arkadaşları [4] MIMII veri seti ile endüstriyel makinelerde sadece mikrofon sesiyle arıza yakalanabileceğini göstermiştir. Ses sınıflandırma alanında Çakır ve arkadaşları [5], Log-Mel spektrogramları işleyen 2D-CNN katmanlarının arkasına zaman sırasını öğrenen tekrarlı (GRU/LSTM) katmanlar eklendiğinde (CRNN) başarının belirgin şekilde arttığını ortaya koymuştur. Wang ve arkadaşları [6] ise dengesiz rulman arıza verilerinde derin öğrenme yöntemlerini incelemiştir.",
    )

    add_h2(doc, "1.3. Amaç ve Yöntem Seçimi")
    add_body(
        doc,
        "Bu projenin amacı, MAFAULDA veri setinin sadece mikrofon kanalını kullanarak 6 mekanik durumu sınıflandıran bir derin öğrenme sistemi kurmak ve iki farklı modeli (2D-CNN ile CRNN + Attention) aynı veride karşılaştırmaktır. Temel sorumuz şudur: Sadece 2D-CNN kullanmak mı yeterlidir, yoksa CNN'in arkasına zamansal ritmi öğrenen BiGRU ve önemli anları seçen Attention katmanı eklemek arıza tespitini gerçekten iyileştirir mi?",
    )

    # --- 2. YÖNTEM ---
    add_h1(doc, "2. YÖNTEM")
    add_h2(doc, "2.1. Ses Ön İşleme ve Matematiksel Temel")
    add_body(
        doc,
        "Ham mikrofon kayıtları 50 kHz hızında ve 5 saniye uzunluğundadır. Veri incelenirken 169 dosyada sensörden kaynaklı çok yüksek ani sıçramalar (+204'e kadar çıkan tekil değerler) olduğu görülmüştür. Bu uç değerler normal ses dalgasını bastırdığı için önce medyan tabanlı bir eşikle (medyan mutlak sapma, MAD) kırpılmış, ardından sesler 25 kHz'e indirilerek 1 saniyelik pencerelere (25.000 örnek) bölünmüştür.",
    )
    add_body(
        doc,
        "Derin öğrenme modelleri 1 boyutlu ham ses yerine 2 boyutlu zaman-frekans görüntüsüyle daha iyi öğrendiği için her 1 saniyelik pencereye Kısa Zamanlı Fourier Dönüşümü (STFT; pencere = 1024, kayma = 256) uygulanmış ve frekans ekseni 64 bantlı Mel ölçeğine çevrilmiştir. Frekansın Mel değerine dönüşümü Denklem (1)'de verilmiştir:",
    )
    add_equation(doc, [("m(f) = 2595 · log", "norm"), ("10", "sub"), ("(1 + f / 700)", "norm")], 1)
    add_body(
        doc,
        "Mel bantlarındaki enerjilerin logaritması (dB) alınarak her 1 saniyelik ses 64×94 boyutunda bir Log-Mel spektrogram matrisine dönüştürülür. Veri setindeki sınıflar dengesiz olduğu için eğitimde azınlık sınıflara daha yüksek ağırlık (w) veren Ağırlıklı Çapraz Entropi kayıp fonksiyonu kullanılmıştır:",
    )
    add_equation(
        doc,
        [("L = −(1 / B) Σ", "norm"), ("i=1..B", "sub"), (" w", "norm"), ("yᵢ", "sub"), (" · log( p̂", "norm"), ("i", "sub"), ("(y", "norm"), ("i", "sub"), (") )", "norm")],
        2,
    )
    add_body(
        doc,
        "İkinci modeldeki BiGRU katmanı her zaman adımı için bir özellik vektörü (h) üretir. Temporal Attention katmanı, bu zaman adımlarından arızayı en net gösteren anlara daha büyük ağırlık (α) vererek tek bir özet vektör (c) hesaplar:",
    )
    add_equation(
        doc,
        [
            ("e", "norm"), ("t", "sub"), (" = v", "norm"), ("T", "sup"), (" · tanh(W h", "norm"), ("t", "sub"),
            (" + b),    α", "norm"), ("t", "sub"), (" = softmax(e", "norm"), ("t", "sub"), ("),    c = Σ", "norm"),
            ("t", "sub"), (" α", "norm"), ("t", "sub"), (" · h", "norm"), ("t", "sub"),
        ],
        3,
    )
    add_body(
        doc,
        "Test sırasında 5 saniyelik bir kayıt 5 ayrı 1 saniyelik pencereye bölünür; modelin her pencere için ürettiği olasılıkların ortalaması alınarak dosya için son tahmin belirlenir:",
    )
    add_equation(
        doc,
        [("ŷ", "norm"), ("dosya", "sub"), (" = argmax", "norm"), ("c", "sub"), (" ( (1 / 5) Σ", "norm"), ("k=1..5", "sub"), (" P", "norm"), ("k", "sub"), ("(c) )", "norm")],
        4,
    )

    add_h2(doc, "2.2. Kullanılan Derin Öğrenme Mimarileri")
    add_body(
        doc,
        "1) 2D-CNN: Log-Mel spektrogramı (64×94×1) normal bir resim gibi işler. Aşırı öğrenmeyi azaltmak için başta hafif GaussianNoise(0,03) katmanı vardır. Ardından 4 adet Conv2D (32, 64, 128, 128 filtre; 3×3) + BatchNormalization + ReLU + MaxPooling2D(2×2) + Dropout(0,15) bloğu gelir. Çıktı GlobalAveragePooling2D ile düzleştirilip Dense(64, ReLU) + Dropout(0,30) + Dense(6, Softmax) ile 6 sınıfa ayrılır.",
    )
    add_body(
        doc,
        "2) CRNN + Attention (Önerilen Mimari): İlk 3 Conv2D bloğu (32, 64, 128 filtre) spektrogramdaki frekans özelliklerini çıkarır; 3. blokta yalnızca frekans ekseninde havuzlama (MaxPooling2D(4×1)) yapılarak 23 zaman adımı korunur. Bu zaman dizisi çift yönlü Bidirectional GRU (64 birim) katmanına verilerek motor sesinin zaman içindeki tekrarlı ritmi öğrenilir [5]. Ardından Temporal Attention katmanı ile önemli anlar öne çıkarılıp Dense(64) + Dense(6, Softmax) ile tahmin yapılır. İki modelin ortak iş akışı Şekil 1'de gösterilmiştir.",
    )
    add_figure(doc, FIGURES_DIR / "00_flowchart_matstyle.png", "Şekil 1.", "2D-CNN ve CRNN + Attention sisteminin ortak ön işleme ve sınıflandırma akış diyagramı.", width_inches=5.9)

    add_h2(doc, "2.3. Model Boyutu ve Çalışma Hızı Karşılaştırması")
    add_body(
        doc,
        "İki modelin parametre sayısı, yerel CPU üzerindeki 28 epoch'luk eğitim süresi, 5 saniyelik bir kayıt için tahmin süresi ve disk boyutu Tablo 1'de verilmiştir.",
    )
    t1_headers = ["Model", "Parametre Sayısı", "Eğitim Süresi (28 Epoch)", "5 sn Tahmin Süresi", "Dosya Boyutu"]
    cnn_mb = (MODELS_DIR / "cnn2d_best.keras").stat().st_size / (1024 * 1024)
    crnn_mb = (MODELS_DIR / "crnn_attention_best.keras").stat().st_size / (1024 * 1024)
    t1_rows = [
        ["2D-CNN", fmt_tr_int(res_cnn["params"]), f"{fmt_tr_dec(res_cnn['train_sec'], 1)} sn", "193,6 ms", f"{fmt_tr_dec(cnn_mb, 2)} MB"],
        ["CRNN + Attention", fmt_tr_int(res_crnn["params"]), f"{fmt_tr_dec(res_crnn['train_sec'], 1)} sn", "370,3 ms", f"{fmt_tr_dec(crnn_mb, 2)} MB"],
    ]
    add_minimal_table(doc, "Tablo 1.", "Modellerin parametre sayısı, eğitim süresi ve tahmin hızı karşılaştırması.", t1_headers, t1_rows, col_widths_cm=[3.5, 3.1, 3.8, 3.2, 2.8])
    add_body(
        doc,
        "CRNN + Attention modeli, BiGRU ve Attention katmanlarından dolayı yaklaşık %33 daha fazla parametre içerir; ancak 5 saniyelik bir ses kaydını CPU üzerinde 0,37 saniyede tahmin edebildiği için canlı kullanımda hiçbir gecikme oluşturmaz.",
    )

    add_h2(doc, "2.4. Kullanılan Teknolojiler")
    add_bullet(doc, "Python 3.14 ve TensorFlow / Keras: ", "2D-CNN, BiGRU ve TemporalAttention modellerini kurmak, eğitmek ve kaydetmek için kullanılmıştır.")
    add_bullet(doc, "NumPy ve SciPy: ", "Zip içinden doğrudan mikrofon sütununu okuma, sıçrama temizliği, 25 kHz'e yeniden örnekleme, STFT ve Mel spektrogram hesabı için kullanılmıştır.")
    add_bullet(doc, "Scikit-learn, Matplotlib ve Seaborn: ", "Veri bölme, sınıf ağırlıkları, doğruluk/Macro-F1/ROC-AUC hesapları ve grafiklerin çizimi için kullanılmıştır.")
    add_bullet(doc, "Streamlit: ", "Eğitilen modelleri tarayıcı üzerinden ses dinleterek canlı test etmek için kullanılmıştır.")

    # --- 3. UYGULAMA ---
    add_h1(doc, "3. UYGULAMA")
    add_h2(doc, "3.1. Veri Seti ve Ön İşleme")
    add_body(
        doc,
        f"Projede açık kaynaklı MAFAULDA veri seti kullanılmıştır [1], [7]. 13,16 GB'lık sıkıştırılmış arşivde 1.951 adet 5 saniyelik CSV dosyası (toplam 162,6 dakika) yer alır. Arşivi tamamen açmak yerine Python ile sadece 8. sütundaki mikrofon sinyali okunmuş, {n_spiky} dosyadaki ani sensör sıçramaları temizlenmiş ve tüm kayıtlar 465,2 MB boyutunda 25 kHz .wav dosyalarına dönüştürülmüştür. Aynı kaydın parçalarının hem eğitimde hem testte yer almaması için bölme işlemi (%70 eğitim, %15 doğrulama, %15 test) dosya bazında yapılmıştır (Tablo 2).",
    )

    clean_map = {
        "normal": "Normal Çalışma (normal)",
        "imbalance": "Balanssızlık (imbalance)",
        "horizontal-misalignment": "Yatay Eksen Kaçıklığı",
        "vertical-misalignment": "Dikey Eksen Kaçıklığı",
        "underhang": "İç Rulman (underhang)",
        "overhang": "Dış Rulman (overhang)",
    }
    t2_headers = ["Sınıf", "Eğitim", "Doğrulama", "Test", "Toplam", "Oran"]
    t2_rows = []
    for cls in CLASS_6_NAMES:
        tr_c, va_c, te_c = int(ct.loc[cls, "train"]), int(ct.loc[cls, "val"]), int(ct.loc[cls, "test"])
        tot_c = tr_c + va_c + te_c
        t2_rows.append([clean_map[cls], str(tr_c), str(va_c), str(te_c), str(tot_c), fmt_tr_pct(100.0 * tot_c / len(df_meta))])
    t2_rows.append(["Toplam (5 sn .wav)", "1.365", "293", "293", "1.951", "%100,00"])
    add_minimal_table(doc, "Tablo 2.", "MAFAULDA mikrofon veri setinin dosya bazlı dağılımı.", t2_headers, t2_rows, col_widths_cm=[5.6, 2.0, 2.3, 2.0, 2.2, 2.3])

    add_figure(doc, FIGURES_DIR / "01_class_distribution.png", "Şekil 2.", "(Sol) MAFAULDA 6-sınıf dağılımı; (Sağ) Sınıflara göre çalışma devir hızı (RPM) dağılımı.", width_inches=6.1)
    add_figure(doc, FIGURES_DIR / "02_waveforms_and_mel_spectrograms.png", "Şekil 3.", "Benzer devir hızında (~1800 RPM) 6 sınıfın 1 saniyelik dalga formu ve Log-Mel spektrogramı.", width_inches=5.3)

    add_h2(doc, "3.2. Pencereleme ve Hiperparametre Ayarları")
    add_bullet(doc, "Pencereleme: ", f"Doğrulama ve test setlerinde her 5 sn kayıttan örtüşmesiz 5 pencere (1.465 pencere) alınmıştır. Eğitimde az sayıda olan Normal (%2,51) sınıfında 0,25 sn kaymalı (17 pencere/dosya), Yatay Kaçıklık sınıfında 0,50 sn kaymalı (9 pencere/dosya) pencereleme yapılarak {fmt_tr_int(norm_stats['train_windows'])} eğitim penceresi oluşturulmuştur.")
    add_bullet(doc, "Normalizasyon: ", f"Log-Mel spektrogramlar, yalnızca eğitim setinden hesaplanan ortalama ({fmt_tr_dec(norm_stats['spec_mean'], 2)}) ve standart sapma ({fmt_tr_dec(norm_stats['spec_std'], 2)}) değerleriyle ölçeklenmiştir.")
    add_bullet(doc, "Eğitim Ayarları: ", "İki modelde de Adam (lr = 0,001), ReduceLROnPlateau (faktör = 0,5, sabır = 3), EarlyStopping (sabır = 8), batch = 64, 28 epoch, class_weight = 'balanced' ve sabit tohum (seed = 42) kullanılmıştır.")

    add_h2(doc, "3.3. Temel Python Kodları")
    add_body(
        doc,
        "Aşağıda projede yazılan Log-Mel spektrogram çıkarım fonksiyonu ile önerilen CRNN + Attention modelinin ana Keras kodları yer almaktadır. Projenin tüm kaynak kodları, eğitilmiş modelleri ve testleri GitHub deposunda (https://github.com/AhmetFurkanTAsDEMIR/mafaulda-audio-fault-detection) paylaşılmıştır.",
    )
    code_1 = """
# 1) Sensör sıçrama temizliği (src/extract_audio.py)
med = float(np.median(sig))
sig = sig - np.float32(med)
robust_sigma = 1.4826 * float(np.median(np.abs(sig)))
if robust_sigma > 1e-6:
    sig = np.clip(sig, -6.0 * robust_sigma, 6.0 * robust_sigma)

# 2) Log-Mel Spektrogram hesaplama (src/audio_features.py)
def compute_log_mel(signal, sr=25000, n_fft=1024, hop_length=256, n_mels=64):
    _, _, zxx = stft(signal, fs=sr, window="hann", nperseg=n_fft,
                     noverlap=n_fft - hop_length, boundary=None, padded=False)
    power_spec = (np.abs(zxx) ** 2).astype(np.float32)
    mel_spec = np.dot(get_mel_filterbank(sr, n_fft, n_mels), power_spec)
    return (10.0 * np.log10(np.maximum(mel_spec, 1e-10))).astype(np.float32)
"""
    add_code_block(doc, "Kod Bloğu 1. Sıçrama Temizliği ve Log-Mel Spektrogram Fonksiyonu", code_1)

    code_2 = """
# Attention katmanı ve CRNN + Attention modeli (src/models.py)
@keras.utils.register_keras_serializable(package="mafaulda")
class TemporalAttention(layers.Layer):
    def __init__(self, units=64, **kwargs):
        super().__init__(**kwargs)
        self.units = units
    def build(self, input_shape):
        d = int(input_shape[-1])
        self.W = self.add_weight(name="att_W", shape=(d, self.units), initializer="glorot_uniform")
        self.b = self.add_weight(name="att_b", shape=(self.units,), initializer="zeros")
        self.v = self.add_weight(name="att_v", shape=(self.units, 1), initializer="glorot_uniform")
        super().build(input_shape)
    def call(self, x):
        score = tf.matmul(tf.tanh(tf.matmul(x, self.W) + self.b), self.v)
        weights = tf.nn.softmax(score, axis=1)
        return tf.reduce_sum(x * weights, axis=1)

def build_crnn_attention(input_shape=(64, 94, 1), num_classes=6):
    inp = keras.Input(shape=input_shape)
    x = layers.GaussianNoise(0.03)(inp)
    for f, pool in [(32, (2, 2)), (64, (2, 2)), (128, (4, 1))]:
        x = layers.Conv2D(f, (3, 3), padding="same", use_bias=False)(x)
        x = layers.ReLU()(layers.BatchNormalization()(x))
        x = layers.MaxPooling2D(pool)(x)
    x = layers.Permute((2, 1, 3))(x)
    x = layers.Reshape((x.shape[1], x.shape[2] * x.shape[3]))(x)
    x = layers.Bidirectional(layers.GRU(64, return_sequences=True, dropout=0.20))(x)
    x = TemporalAttention(units=64)(x)
    x = layers.Dropout(0.30)(layers.Dense(64, activation="relu")(x))
    return keras.Model(inp, layers.Dense(num_classes, activation="softmax")(x))
"""
    add_code_block(doc, "Kod Bloğu 2. TemporalAttention Katmanı ve CRNN + Attention Modeli", code_2)

    # --- 4. DENEYSEL SONUÇLAR ---
    doc.add_page_break()
    add_h1(doc, "4. DENEYSEL SONUÇLAR")
    add_h2(doc, "4.1. Ana Karşılaştırma (293 Test Dosyası / 1.465 Pencere)")
    add_body(
        doc,
        "Eğitim boyunca doğrulama kaybı (val_loss) en düşük olan model ağırlıkları kaydedilmiş ve hiç görülmemiş 293 test kaydı üzerinde değerlendirilmiştir. Karşılaştırma sonuçları Tablo 3 ve Şekil 4'te yer almaktadır.",
    )
    t3_headers = ["Model", "Pencere Acc", "Pencere Macro-F1", "Dosya Acc", "Dosya Macro-F1", "Dosya ROC-AUC"]
    t3_rows = [
        ["2D-CNN", fmt_tr_pct(cnn_w_acc), fmt_tr_pct(cnn_w_f1), fmt_tr_pct(cnn_f_acc), fmt_tr_pct(cnn_f_f1), fmt_tr_dec(cnn_f_auc)],
        ["CRNN + Attention", fmt_tr_pct(crnn_w_acc), fmt_tr_pct(crnn_w_f1), fmt_tr_pct(crnn_f_acc), fmt_tr_pct(crnn_f_f1), fmt_tr_dec(crnn_f_auc)],
    ]
    add_minimal_table(doc, "Tablo 3.", "Test setinde 2D-CNN ve CRNN + Attention performans karşılaştırması.", t3_headers, t3_rows, col_widths_cm=[3.4, 2.4, 2.9, 2.3, 2.8, 2.6])
    add_figure(doc, FIGURES_DIR / "03_model_comparison.png", "Şekil 4.", "2D-CNN ve CRNN + Attention modellerinin pencere ve dosya bazlı test skorları.", width_inches=5.3)
    add_body(
        doc,
        f"Tablo 3 incelendiğinde, CRNN + Attention modelinin her metrikte 2D-CNN'i geçtiği görülmektedir. Dosya doğruluğu {fmt_tr_pct(cnn_f_acc)}'den {fmt_tr_pct(crnn_f_acc)}'e (+{fmt_tr_dec(crnn_f_acc - cnn_f_acc, 2)} puan), sınıf dengesizliğinde çok önemli olan Macro-F1 ise {fmt_tr_pct(cnn_f_f1)}'ten {fmt_tr_pct(crnn_f_f1)}'e (+{fmt_tr_dec(crnn_f_f1 - cnn_f_f1, 2)} puan) çıkmıştır. Ayrıca 5 pencerenin olasılık ortalamasını almak dosya bazlı doğruluğu tekil pencereye göre belirgin biçimde artırmıştır.",
    )

    add_h2(doc, "4.2. Sınıf Bazlı Sonuçlar ve Eğitim Eğrileri")
    add_body(
        doc,
        "CRNN + Attention modelinin 6 sınıf için ayrıntılı kesinlik (precision), duyarlılık (recall) ve F1 skorları Tablo 4'te; iki modelin 28 epoch'luk kayıp ve doğruluk grafikleri ise Şekil 5'te gösterilmiştir.",
    )
    t4_headers = ["Sınıf", "Kesinlik (Precision)", "Duyarlılık (Recall)", "F1-Skoru", "Test Dosyası"]
    t4_rows = [
        ["Normal Çalışma (normal)", "%70,00", "%100,00", "%82,35", "7"],
        ["Balanssızlık (imbalance)", "%88,89", "%96,00", "%92,31", "50"],
        ["Yatay Eksen Kaçıklığı", "%100,00", "%75,86", "%86,27", "29"],
        ["Dikey Eksen Kaçıklığı", "%100,00", "%100,00", "%100,00", "45"],
        ["İç Rulman (underhang)", "%98,81", "%98,81", "%98,81", "84"],
        ["Dış Rulman (overhang)", "%98,72", "%98,72", "%98,72", "78"],
        ["Macro Ortalama / Toplam", "%92,74", "%94,90", "%93,08", "293"],
    ]
    add_minimal_table(doc, "Tablo 4.", "CRNN + Attention modelinin dosya bazlı sınıf performans raporu.", t4_headers, t4_rows, col_widths_cm=[5.6, 2.9, 2.9, 2.5, 2.5])
    add_figure(doc, FIGURES_DIR / "06_curves_combined.png", "Şekil 5.", "(Üst) 2D-CNN ve (Alt) CRNN + Attention modellerinin kayıp ve doğruluk eğrileri.", width_inches=5.7)
    add_body(
        doc,
        "Şekil 5'te ilk 5 epoch'ta doğrulama kaybında dalgalanmalar olsa da öğrenme oranı ReduceLROnPlateau ile düşürüldükten sonra iki model de düzenli şekilde öğrenmiştir. CRNN + Attention 22. epoch'ta en düşük doğrulama kaybına (0,1413) ulaşmış ve aşırı ezberleme (overfitting) yapmadan eğitimi tamamlamıştır.",
    )

    add_h2(doc, "4.3. Canlı Demo Arayüzü")
    add_body(
        doc,
        "Modelleri gerçek zamanlı denemek için Streamlit ile bir web arayüzü (app.py) yapılmıştır. Sol menüden model seçilip test setinden kayıt alınabilmekte veya bilgisayardan .wav dosyası yüklenebilmektedir. Ekranda ses oynatıcısı, tahmin edilen arıza, bakım önerisi, olasılık çubukları ile dalga formu ve Log-Mel spektrogram gösterilir. Şekil 6'da Normal Çalışma kaydı (rec_0564, 2777 RPM) %58,9 güvenle doğru tahmin edilirken; Şekil 7'de İç Rulman arızası kaydı (rec_1558, 3404 RPM, 20g) %100,0 güvenle doğru tespit edilmiştir.",
    )
    add_figure(doc, FIGURES_DIR / "04_ui_normal.png", "Şekil 6.", "Canlı demo arayüzü: Normal Çalışma test kaydı (rec_0564, 2777 RPM, %58,9 Doğru Tahmin).", width_inches=5.2)
    add_figure(doc, FIGURES_DIR / "05_ui_fault.png", "Şekil 7.", "Canlı demo arayüzü: İç Rulman arızası test kaydı (rec_1558, 3404 RPM, 20g, %100,0 Doğru Tahmin).", width_inches=5.2)

    # --- 5. TARTIŞMA ---
    add_h1(doc, "5. TARTIŞMA")
    add_body(
        doc,
        "Aynı Log-Mel spektrogram girdileriyle eğitilen iki modelin sonuçları karşılaştırıldığında şu noktalar öne çıkmaktadır:",
    )
    add_bullet(
        doc,
        "2D-CNN: ",
        "Daha az parametreyle (249.958) daha hızlı çalışır (193,6 ms) ve dikey kaçıklık ile rulman arızalarında %97–100 başarım yakalar. Ancak GlobalAveragePooling2D zaman sırasını tek bir ortalamaya indirdiği için yatay eksen kaçıklığı (%69,0 duyarlılık) ile balanssızlığı ayırmada daha fazla zorlanmıştır.",
    )
    add_bullet(
        doc,
        "CRNN + Attention: ",
        "CNN çıktısındaki 23 zaman adımını koruyup BiGRU ve Attention ile işlemesi sayesinde zorlu sınıflarda büyük iyileşme sağlamıştır. 2D-CNN'e göre Normal Çalışma F1 skoru %73,68'den %82,35'e, Balanssızlık F1 skoru %86,27'den %92,31'e, Yatay Eksen Kaçıklığı F1 skoru ise %81,63'ten %86,27'ye yükselmiştir.",
    )
    add_h2(doc, "Alternatif Yaklaşımların Değerlendirilmesi")
    add_body(
        doc,
        "1) Klasik Makine Öğrenmesi (MFCC + SVM / Random Forest): Hızlı eğitilir ancak el ile öznitelik çıkarımına bağımlıdır ve karmaşık zaman-frekans örüntülerini uçtan uca öğrenemez.",
    )
    add_body(
        doc,
        "2) Autoencoder (Denetimsiz Anomali Tespiti): Sadece normal sesle eğitilip arızayı yüksek yeniden oluşturma hatasından yakalayabilir [4]; fakat arızanın tam olarak hangi parça (rulman, balans vb.) olduğunu doğrudan söyleyemez. Veri setimizde 6 etiketli sınıf bulunduğu için denetimli CRNN + Attention yaklaşımı daha uygundur.",
    )

    # --- 6. DOĞRULAMA, HATA ANALİZİ VE TEST SÜREÇLERİ ---
    add_h1(doc, "6. DOĞRULAMA, HATA ANALİZİ VE TEST SÜREÇLERİ")
    add_h2(doc, "6.1. Veri Sızıntısı ve Sistem Doğrulama Testleri")
    add_body(
        doc,
        "Eğitim ve test verilerinin kesinlikle karışmadığını ve modellerin hatasız çalıştığını kontrol etmek için 5 otomatik test (tests/test_pipeline.py) yazılmış ve hepsi başarıyla geçmiştir (Tablo 5).",
    )
    t5_headers = ["Test Adı", "Ne Kontrol Edildi?", "Geçme Kriteri", "Gerçek Çıktı", "Durum"]
    t5_rows = [
        ["1. Veri Sızıntısı", "Train, Val, Test dosya kesişimi", "Ortak dosya = 0", "Ortak = 0 (1365/293/293)", "GEÇTİ"],
        ["2. Sıçrama & Genlik", "Temizlenen 169 .wav'dan örnekler", "|x| ≤ 1,05, NaN = 0", "Maks = 0,9500, NaN = 0", "GEÇTİ"],
        ["3. Spektrogram", "Tüm .npy tensör boyut & değer", "Boyut (64,94), sonlu", "7785/1465/1465, NaN = 0", "GEÇTİ"],
        ["4. Model & Olasılık", ".keras yükleme ve olasılık toplamı", "|Σp − 1| < 10⁻⁵", "Maks fark = 1,19e-07", "GEÇTİ"],
        ["5. Tekrarlanabilirlik", "Aynı girdide iki kez tahmin", "Fark < 10⁻⁷", "Maks fark = 0,00e+00", "GEÇTİ"],
    ]
    add_minimal_table(doc, "Tablo 5.", "Uygulanan doğrulama testleri ve sonuçları.", t5_headers, t5_rows, col_widths_cm=[3.2, 3.8, 3.0, 4.4, 2.0])

    add_h2(doc, "6.2. Karmaşıklık Matrisleri ve Hata Analizi")
    add_body(
        doc,
        "İki modelin 293 test dosyasındaki doğru ve yanlış tahmin dağılımı Şekil 8'de gösterilmiştir. 2D-CNN 17 dosyada hata yaparken, CRNN + Attention bunu 11 dosyaya (282/293 doğru) düşürmüştür.",
    )
    add_figure(doc, FIGURES_DIR / "07_cm_pair.png", "Şekil 8.", "293 test dosyasında (Sol) 2D-CNN ve (Sağ) CRNN + Attention karmaşıklık matrisleri.", width_inches=6.2)
    add_body(
        doc,
        "CRNN + Attention modelinin yanıldığı 11 kayıt incelendiğinde hataların anlaşılır nedenlere dayandığı görülmüştür: 6 hata, hafif yatay eksen kaçıklığı (0,5–1,5 mm; ör. rec_0049, rec_0050) seslerinin balanssızlık sesine çok benzemesinden kaynaklanmıştır. 3 hata ise çok hafif ağırlıklı ve düşük devirli kayıtlarda (rec_0481: 6 g ve 13,9 Hz; rec_0200: 10 g ve 16,6 Hz; rec_1281: 0 g ve 16,6 Hz) sesin neredeyse normal motor gibi çıkması nedeniyle oluşmuştur. Öte yandan tüm Normal kayıtlar (%100), Dikey Kaçıklık (%100), İç Rulman (%98,8) ve Dış Rulman (%98,7) sınıfları çok yüksek başarıyla tanınmıştır.",
    )

    add_h2(doc, "Karşılaşılan Sorunlar ve Çözümleri")
    add_bullet(
        doc,
        "Sensör Sıçramaları (169 Kayıt): ",
        "İlk denemede bazı balanssızlık grafiklerinin aşırı sönük çıktığı görüldü; 169 dosyada +204'e fırlayan ani değerler tespit edilerek medyan tabanlı eşikle temizlendi.",
    )
    add_bullet(
        doc,
        "Normal Sınıfının Az Olması (%2,51): ",
        "Normal sınıfında sadece 49 dosya olduğu için eğitim setinde örtüşmeli pencereleme ve class_weight='balanced' birlikte kullanıldı; böylece testteki 7 normal dosyanın 7'si de doğru bulundu.",
    )
    add_bullet(
        doc,
        "Özel Attention Katmanının Yüklenmesi: ",
        "Model .keras olarak kaydedilip tekrar açıldığında Keras'ın özel katmanı tanıması için @keras.utils.register_keras_serializable ve build() metodu eklendi.",
    )

    # --- 7. SONUÇ VE ÖNERİLER ---
    add_h1(doc, "7. SONUÇ VE ÖNERİLER")
    add_body(
        doc,
        f"Bu projede sadece mikrofon sesi kullanarak dönen makinelerdeki 6 farklı durumun derin öğrenme ile yüksek doğrulukla sınıflandırılabileceği gösterilmiştir. Temiz veri ön işleme ve veri sızıntısız dosya bölmesi ile eğitilen CRNN + Attention modeli, {fmt_tr_pct(crnn_f_acc)} doğruluk, {fmt_tr_pct(crnn_f_f1)} Macro-F1 ve {fmt_tr_dec(crnn_f_auc)} ROC-AUC ile 2D-CNN'i ({fmt_tr_pct(cnn_f_acc)} doğruluk, {fmt_tr_pct(cnn_f_f1)} Macro-F1) tüm ölçütlerde geçmiştir.",
    )
    add_body(doc, "İleride yapılabilecek geliştirmeler:", space_after=3)
    add_bullet(doc, "10 Sınıflı Rulman Ayrımı: ", "İç ve dış rulman arızalarının bilya, kafes ve dış bilezik olarak daha detaylı sınıflandırılması.")
    add_bullet(doc, "Gürültülü Ortam Testleri: ", "Seslere gerçek fabrika gürültüsü eklenerek modelin gürültüye dayanıklılığının artırılması.")
    add_bullet(doc, "Gerçek Zamanlı Mikrofon Akışı: ", "Hafif olan modelin (~332 bin parametre) Raspberry Pi gibi küçük bir kartta canlı mikrofonla çalıştırılması.")
    add_body(
        doc,
        "Proje Deposu (GitHub): Tüm kaynak kodlar, eğitilmiş .keras modelleri, otomatik testler ve Streamlit demo uygulaması https://github.com/AhmetFurkanTAsDEMIR/mafaulda-audio-fault-detection adresinde yer almaktadır.",
        space_after=4,
    )

    # --- 8. KAYNAKÇA ---
    add_h1(doc, "8. KAYNAKÇA")
    refs = [
        ("[1] ", "M. A. Marins, F. M. L. Ribeiro, S. L. Netto, and E. A. B. da Silva, \"Improved similarity-based modeling for the classification of rotating-machine failures,\" Journal of the Franklin Institute, vol. 355, no. 4, pp. 1913–1930, 2018. doi: 10.1016/j.jfranklin.2018.01.003."),
        ("[2] ", "A. A. de Lima et al., \"On fault classification in rotating machines using Fourier domain features and neural networks,\" in Proc. IEEE 4th Latin American Symposium on Circuits and Systems (LASCAS), Cusco, Peru, 2013, pp. 1–4. doi: 10.1109/LASCAS.2013.6518451."),
        ("[3] ", "R. Zhao, R. Yan, Z. Chen, K. Mao, P. Wang, and R. X. Gao, \"Deep learning and its applications to machine health monitoring,\" Mechanical Systems and Signal Processing, vol. 115, pp. 213–237, 2019. doi: 10.1016/j.ymssp.2018.05.050."),
        ("[4] ", "H. Purohit, R. Tanabe, T. Ichige, T. Endo, Y. Nikaido, K. Suefusa, and Y. Kawaguchi, \"MIMII Dataset: Sound Dataset for Malfunctioning Industrial Machine Investigation and Inspection,\" in Proc. DCASE 2019 Workshop, New York, USA, 2019, pp. 209–213. doi: 10.33682/m76f-d618."),
        ("[5] ", "E. Çakır, G. Parascandolo, T. Heittola, H. Huttunen, and T. Virtanen, \"Convolutional Recurrent Neural Networks for Polyphonic Sound Event Detection,\" IEEE/ACM Trans. Audio, Speech, and Language Processing, vol. 25, no. 6, pp. 1291–1303, 2017. doi: 10.1109/TASLP.2017.2690575."),
        ("[6] ", "Z. Wang, H. Shen, W. Xiong, X. Zhang, and J. Hou, \"Method for Diagnosing Bearing Faults in Electromechanical Equipment Based on Improved Prototypical Networks,\" Sensors, vol. 23, no. 9, art. 4485, 2023. doi: 10.3390/s23094485."),
        ("[7] ", "SMT/COPPE/UFRJ, \"MAFAULDA — Machinery Fault Database,\" Federal University of Rio de Janeiro. [Online]. Available: http://www02.smt.ufrj.br/~offshore/mfs/page_01.html"),
    ]
    for num, ref_txt in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(0.7)
        p.paragraph_format.first_line_indent = Cm(-0.7)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(4)
        rn = p.add_run(num)
        rn.bold = True
        rn.font.name = FONT_NAME
        rn.font.size = Pt(9.5)
        rt = p.add_run(ref_txt)
        rt.font.name = FONT_NAME
        rt.font.size = Pt(9.5)

    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    doc.save(REPORT_PATH)
    print(f"Sadeleştirilmiş rapor oluşturuldu: {REPORT_PATH} ({REPORT_PATH.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
