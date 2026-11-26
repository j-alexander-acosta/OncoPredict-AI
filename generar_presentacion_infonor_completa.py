"""
Genera la presentación completa en formato INFONOR (18 diapositivas, 16:9)
con tipografía ampliada para proyección en auditorio (tablas 12.5-13.5 pt,
tarjetas y callouts 13.5-15 pt, títulos 26-28 pt) e integrando todos los
resultados corregidos (protocolo controlado de 5 CNNs, auditoría de
confounders, XAI real Grad-CAM/Score-CAM + Deletion AUC y baseline trivial).

Salida: Presentacion_INFONOR_Actualizada_Completa.pptx
"""

import os
import json
import pandas as pd
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Paleta institucional INFONOR
NAVY = RGBColor(0x14, 0x28, 0x4B)
BLUE = RGBColor(0x00, 0x77, 0xB6)
ORANGE = RGBColor(0xE0, 0x5A, 0x1E)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
DARK = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x47, 0x55, 0x69)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)
LIGHT_BG = RGBColor(0xF8, 0xFA, 0xFC)
ROW_ALT = RGBColor(0xF1, 0xF5, 0xF9)
ORANGE_SOFT = RGBColor(0xFF, 0xF3, 0xEB)
BLUE_SOFT = RGBColor(0xEC, 0xF6, 0xFC)
GREEN_SOFT = RGBColor(0xEC, 0xFD, 0xF5)
RED_SOFT = RGBColor(0xFE, 0xF2, 0xF2)
RED_DARK = RGBColor(0x99, 0x1B, 0x1B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def set_slide_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_infonor_chrome(slide, slide_num: int, section_header: str, badge: str, kicker: str, main_title: str):
    set_slide_bg(slide, WHITE)

    top_bar = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(-0.4), Inches(-0.45), Inches(12.7), Inches(1.12))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = NAVY
    top_bar.line.fill.background()

    tb_num = slide.shapes.add_textbox(Inches(0.32), Inches(0.12), Inches(0.6), Inches(0.42))
    p_num = tb_num.text_frame.paragraphs[0]
    r_num = p_num.add_run()
    r_num.text = str(slide_num)
    r_num.font.name = "Calibri"
    r_num.font.size = Pt(15)
    r_num.font.bold = True
    r_num.font.color.rgb = ORANGE

    tb_sec = slide.shapes.add_textbox(Inches(0.88), Inches(0.12), Inches(10.8), Inches(0.42))
    p_sec = tb_sec.text_frame.paragraphs[0]
    r_sec = p_sec.add_run()
    r_sec.text = section_header
    r_sec.font.name = "Calibri"
    r_sec.font.size = Pt(15)
    r_sec.font.bold = True
    r_sec.font.color.rgb = WHITE

    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.45), Inches(0.76), Inches(2.15), Inches(0.34))
    pill.fill.solid()
    pill.fill.fore_color.rgb = ORANGE_SOFT
    pill.line.color.rgb = ORANGE
    p_pill = pill.text_frame.paragraphs[0]
    p_pill.alignment = PP_ALIGN.CENTER
    r_pill = p_pill.add_run()
    r_pill.text = badge.upper()
    r_pill.font.name = "Calibri"
    r_pill.font.size = Pt(10.5)
    r_pill.font.bold = True
    r_pill.font.color.rgb = ORANGE

    tb_k = slide.shapes.add_textbox(Inches(2.72), Inches(0.78), Inches(10.1), Inches(0.34))
    p_k = tb_k.text_frame.paragraphs[0]
    r_k = p_k.add_run()
    r_k.text = kicker.upper()
    r_k.font.name = "Calibri"
    r_k.font.size = Pt(11.5)
    r_k.font.bold = True
    r_k.font.color.rgb = MUTED

    tb_t = slide.shapes.add_textbox(Inches(0.45), Inches(1.14), Inches(12.45), Inches(0.6))
    p_t = tb_t.text_frame.paragraphs[0]
    r_t = p_t.add_run()
    r_t.text = main_title
    r_t.font.name = "Calibri"
    r_t.font.size = Pt(26)
    r_t.font.bold = True
    r_t.font.color.rgb = NAVY

    tb_wm = slide.shapes.add_textbox(Inches(10.4), Inches(7.06), Inches(2.6), Inches(0.35))
    p_wm = tb_wm.text_frame.paragraphs[0]
    p_wm.alignment = PP_ALIGN.RIGHT
    r_wm = p_wm.add_run()
    r_wm.text = "INFONOR 2025 • UCN"
    r_wm.font.name = "Calibri"
    r_wm.font.size = Pt(11)
    r_wm.font.bold = True
    r_wm.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)


def add_table(slide, left, top, width, height, headers, rows, font_size=13, highlight_row=None, col_widths=None):
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), left, top, width, height)
    table = shape.table
    if col_widths:
        for i, w in enumerate(col_widths):
            table.columns[i].width = w

    for c, h in enumerate(headers):
        cell = table.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
        r = p.add_run()
        r.text = str(h)
        r.font.name = "Calibri"
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = WHITE

    for r_idx, row in enumerate(rows):
        if highlight_row is not None and r_idx == highlight_row:
            bg = GREEN_SOFT
        else:
            bg = ROW_ALT if r_idx % 2 == 1 else WHITE
        for c, val in enumerate(row):
            cell = table.cell(r_idx + 1, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = str(val)
            r.font.name = "Calibri"
            r.font.size = Pt(font_size)
            r.font.bold = (c == 0) or (highlight_row is not None and r_idx == highlight_row and c in (2, 3))
            r.font.color.rgb = DARK
    return table


def add_card(slide, left, top, width, height, title, items, bg=LIGHT_BG, accent=NAVY, title_size=17, body_size=14):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    box.fill.solid()
    box.fill.fore_color.rgb = bg
    box.line.color.rgb = BORDER

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, Inches(0.12), height)
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent
    bar.line.fill.background()

    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.28)
    tf.margin_right = Inches(0.2)
    tf.margin_top = Inches(0.16)

    p0 = tf.paragraphs[0]
    p0.space_after = Pt(8)
    r0 = p0.add_run()
    r0.text = title
    r0.font.name = "Calibri"
    r0.font.size = Pt(title_size)
    r0.font.bold = True
    r0.font.color.rgb = accent

    for lead, text in items:
        p = tf.add_paragraph()
        p.space_after = Pt(6)
        if lead:
            r1 = p.add_run()
            r1.text = f"• {lead}: "
            r1.font.name = "Calibri"
            r1.font.size = Pt(body_size)
            r1.font.bold = True
            r1.font.color.rgb = DARK
            r2 = p.add_run()
            r2.text = text
            r2.font.name = "Calibri"
            r2.font.size = Pt(body_size)
            r2.font.color.rgb = DARK
        else:
            r2 = p.add_run()
            r2.text = text
            r2.font.name = "Calibri"
            r2.font.size = Pt(body_size)
            r2.font.color.rgb = DARK


def add_callout(slide, left, top, width, height, lead, body, bg=ORANGE_SOFT, accent=ORANGE, font_size=13.5):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    box.fill.solid()
    box.fill.fore_color.rgb = bg
    box.line.color.rgb = accent
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.22)
    tf.margin_right = Inches(0.22)
    tf.margin_top = Inches(0.12)
    p = tf.paragraphs[0]
    r1 = p.add_run()
    r1.text = f"{lead}: "
    r1.font.name = "Calibri"
    r1.font.size = Pt(font_size)
    r1.font.bold = True
    r1.font.color.rgb = accent
    r2 = p.add_run()
    r2.text = body
    r2.font.name = "Calibri"
    r2.font.size = Pt(font_size)
    r2.font.color.rgb = DARK


def build_presentation():
    with open(os.path.join(BASE_DIR, "fair_cnn_sipakmed_results.json"), "r", encoding="utf-8") as f:
        fair_data = json.load(f)
    with open(os.path.join(BASE_DIR, "fair_xai_sipakmed_metrics.json"), "r", encoding="utf-8") as f:
        xai_data = json.load(f)
    df_shap = pd.read_csv(os.path.join(BASE_DIR, "atribucion_shap_xgboost.csv"), sep=";").dropna(how="all")

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: PORTADA
    # =========================================================================
    s = prs.slides.add_slide(blank)
    set_slide_bg(s, NAVY)

    stripe = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.32), Inches(7.5))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = ORANGE
    stripe.line.fill.background()

    tb_conf = s.shapes.add_textbox(Inches(0.9), Inches(0.75), Inches(11.6), Inches(0.5))
    p = tb_conf.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = "XVII CONFERENCIA INTERNACIONAL DE COMPUTACIÓN E INFORMÁTICA DEL NORTE DE CHILE • INFONOR"
    r.font.name = "Calibri"
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = ORANGE

    tb_title = s.shapes.add_textbox(Inches(0.9), Inches(1.45), Inches(11.6), Inches(2.4))
    tf = tb_title.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = "Análisis Comparativo de Métodos de Machine Learning para la Detección Temprana de Cáncer Cervicouterino"
    r.font.name = "Calibri"
    r.font.size = Pt(38)
    r.font.bold = True
    r.font.color.rgb = WHITE

    tb_sub = s.shapes.add_textbox(Inches(0.9), Inches(3.95), Inches(11.4), Inches(1.0))
    tf = tb_sub.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = "Protocolo Controlado de 5 Arquitecturas CNN, Explicabilidad Visual Cuantitativa (Grad-CAM / Score-CAM + Deletion AUC) y Extensión Tabular Clínica (SHAP)"
    r.font.name = "Calibri"
    r.font.size = Pt(18)
    r.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    tb_auth = s.shapes.add_textbox(Inches(0.9), Inches(5.35), Inches(11.4), Inches(1.5))
    tf = tb_auth.text_frame
    tf.word_wrap = True
    for line, bold, color, sz in [
        ("Autores:", True, ORANGE, 15),
        ("Autor principal: Alexander Acosta   |   Autor correspondiente: Claudio Meneses", False, WHITE, 17),
        ("Universidad Católica del Norte — Antofagasta, Chile", False, RGBColor(0x94, 0xA3, 0xB8), 15),
    ]:
        p = tf.add_paragraph() if tf.paragraphs[0].text else tf.paragraphs[0]
        p.space_after = Pt(5)
        r = p.add_run()
        r.text = line
        r.font.name = "Calibri"
        r.font.size = Pt(sz)
        r.font.bold = bold
        r.font.color.rgb = color

    # =========================================================================
    # SLIDE 2: TABLA DE CONTENIDOS
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_infonor_chrome(s, 2, "Agenda de la Exposición", "ESTRUCTURA", "HOJA DE RUTA TÉCNICA", "Tabla de Contenidos")

    toc = [
        ("01", "Motivación y Contexto", "Carga epidemiológica del CaCu y cuello de botella del tamizaje."),
        ("02", "Fundamentos y XAI", "Transparencia, interpretabilidad y auditabilidad cuantitativa."),
        ("03", "Diseño Experimental y Auditoría", "Datasets públicos y eliminación de confounders previos."),
        ("04", "Resultados Tabulares (UCI)", "Paradoja del accuracy frente a Dummy y atribución SHAP."),
        ("05", "Visión por Computadora (SIPaKMeD)", "Benchmark justo de 5 CNN, matriz de confusión y Deletion AUC."),
        ("06", "Conclusiones y Futuro", "Selección multi-objetivo rendimiento–XAI y despliegue federado."),
    ]
    for i, (num, title, desc) in enumerate(toc):
        col = i % 2
        row = i // 2
        x = Inches(0.45 + col * 6.35)
        y = Inches(1.9 + row * 1.65)
        box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(6.05), Inches(1.42))
        box.fill.solid()
        box.fill.fore_color.rgb = LIGHT_BG
        box.line.color.rgb = BORDER

        badge_n = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x + Inches(0.18), y + Inches(0.28), Inches(0.8), Inches(0.82))
        badge_n.fill.solid()
        badge_n.fill.fore_color.rgb = NAVY if col == 0 else ORANGE
        badge_n.line.fill.background()
        pn = badge_n.text_frame.paragraphs[0]
        pn.alignment = PP_ALIGN.CENTER
        rn = pn.add_run()
        rn.text = num
        rn.font.size = Pt(22)
        rn.font.bold = True
        rn.font.color.rgb = WHITE

        tb = s.shapes.add_textbox(x + Inches(1.12), y + Inches(0.14), Inches(4.8), Inches(1.15))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        r1 = p1.add_run()
        r1.text = title
        r1.font.size = Pt(17)
        r1.font.bold = True
        r1.font.color.rgb = NAVY
        p2 = tf.add_paragraph()
        p2.space_before = Pt(4)
        r2 = p2.add_run()
        r2.text = desc
        r2.font.size = Pt(13.5)
        r2.font.color.rgb = MUTED

    # =========================================================================
    # SLIDE 3: SEPARADOR 01
    # =========================================================================
    s = prs.slides.add_slide(blank)
    set_slide_bg(s, NAVY)
    tb = s.shapes.add_textbox(Inches(1.0), Inches(2.1), Inches(11.3), Inches(2.8))
    tf = tb.text_frame
    p1 = tf.paragraphs[0]
    r1 = p1.add_run()
    r1.text = "01"
    r1.font.size = Pt(68)
    r1.font.bold = True
    r1.font.color.rgb = ORANGE
    p2 = tf.add_paragraph()
    r2 = p2.add_run()
    r2.text = "Motivación y Contexto Clínico"
    r2.font.size = Pt(42)
    r2.font.bold = True
    r2.font.color.rgb = WHITE

    # =========================================================================
    # SLIDE 4: MOTIVACIÓN Y CONTEXTO CLÍNICO
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_infonor_chrome(s, 4, "1. Motivación y Contexto Clínico", "EPIDEMIOLOGÍA", "PROBLEMA SANITARIO GLOBAL Y LOCAL", "El Desafío Clínico del Tamizaje Citológico")

    kpis = [
        ("340.000", "Muertes Globales / Año", "90% concentradas en países de ingresos medios y bajos (GLOBOCAN).", NAVY),
        ("550", "Muertes Anuales en Chile", "Incidencia de 9.1 por 100.000 mujeres según estadísticas DEIS-MINSAL.", ORANGE),
        ("51% - 95%", "Sensibilidad del Pap", "Amplia variabilidad por subjetividad humana y fatiga visual.", BLUE),
    ]
    for i, (num, title, desc, color) in enumerate(kpis):
        x = Inches(0.45 + i * 4.22)
        box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(2.05), Inches(3.98), Inches(4.2))
        box.fill.solid()
        box.fill.fore_color.rgb = LIGHT_BG
        box.line.color.rgb = BORDER

        bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, Inches(2.05), Inches(3.98), Inches(0.16))
        bar.fill.solid()
        bar.fill.fore_color.rgb = color
        bar.line.fill.background()

        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.25)
        tf.margin_right = Inches(0.25)
        tf.margin_top = Inches(0.45)

        p1 = tf.paragraphs[0]
        p1.alignment = PP_ALIGN.CENTER
        r1 = p1.add_run()
        r1.text = num
        r1.font.size = Pt(46)
        r1.font.bold = True
        r1.font.color.rgb = color

        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        p2.space_before = Pt(14)
        r2 = p2.add_run()
        r2.text = title
        r2.font.size = Pt(18)
        r2.font.bold = True
        r2.font.color.rgb = DARK

        p3 = tf.add_paragraph()
        p3.alignment = PP_ALIGN.CENTER
        p3.space_before = Pt(14)
        r3 = p3.add_run()
        r3.text = desc
        r3.font.size = Pt(14.5)
        r3.font.color.rgb = MUTED

    # =========================================================================
    # SLIDE 5: BRECHAS EN EL ESTADO DEL ARTE
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_infonor_chrome(s, 5, "2. Brechas en el Estado del Arte", "LITERATURA", "BARRERAS PARA LA ADOPCIÓN EN SALUD", "Desafíos Críticos Identificados")

    gaps = [
        ("Opacidad Algorítmica", "Menos del 5% de los modelos publicados integran explicabilidad post-hoc verificada cuantitativamente y auditable en clínica.", ORANGE, ORANGE_SOFT),
        ("Sesgo Experimental y Dominio", "Comparaciones desiguales entre frameworks y degradación severa al trasladar modelos de laboratorio a flujos clínicos reales.", BLUE, BLUE_SOFT),
        ("Paradoja de Evaluación", "Estudios reportan accuracy >95% en datos tabulares enmascarando sensibilidad cercana a cero en la clase minoritaria.", TEAL, GREEN_SOFT),
    ]
    for i, (t, d, acc, bg) in enumerate(gaps):
        add_card(s, Inches(0.45 + i * 4.22), Inches(2.05), Inches(3.98), Inches(4.2), t, [(None, d)], bg=bg, accent=acc, title_size=18, body_size=15.5)

    # =========================================================================
    # SLIDE 6: XAI — TRES DIMENSIONES
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_infonor_chrome(s, 6, "3. Inteligencia Artificial Explicable (XAI)", "MARCO CLÍNICO", "CRITERIOS DE EVALUACIÓN MÉDICA Y COMPUTACIONAL", "Las Tres Dimensiones de la Confianza Clínica")

    dims = [
        ("1. Transparencia", "Inspección estructural directa de pesos y reglas de decisión.", "Regresión Logística y Árboles de Decisión.", NAVY),
        ("2. Interpretabilidad", "Atribución global de factores de riesgo y explicación local por caso.", "TreeSHAP (log-odds) e Importancia de Gini.", ORANGE),
        ("3. Auditabilidad Cuantitativa", "Mapas de activación reales verificados con fidelidad espacial.", "Grad-CAM, Score-CAM y Deletion AUC.", TEAL),
    ]
    for i, (t, d, tech, acc) in enumerate(dims):
        add_card(
            s, Inches(0.45 + i * 4.22), Inches(2.05), Inches(3.98), Inches(4.35), t,
            [("Definición", d), ("Técnicas", tech)],
            bg=LIGHT_BG, accent=acc, title_size=18, body_size=15,
        )

    # =========================================================================
    # SLIDE 7: METODOLOGÍA — DATASETS
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_infonor_chrome(s, 7, "4. Metodología Experimental", "DATASETS", "DOMINIO PRINCIPAL Y EXTENSIÓN COMPLEMENTARIA", "Bases de Datos Públicas Empleadas")

    add_table(
        s, Inches(0.45), Inches(1.88), Inches(12.45), Inches(3.7),
        ["Dataset", "Rol / Tipo", "Dimensión", "Control Experimental"],
        [
            ["SIPaKMeD (CROPPED)", "Principal • Imágenes", "4.049 células (5 clases)", "Solo células individuales; split fijo 70/15/15 (seed=42)."],
            ["UCI CaCu Risk Factors", "Extensión • Tabular", "858 reg., 32 vars", "Sin Hinselmann/Schiller/Citology (anti-leakage); SMOTE solo en train."],
            ["Herlev", "Referencia • Imágenes", "917 células (7 clases)", "Frotis Pap digitalizado en etapas preneoplásicas."],
            ["RIVA (2025)", "Referencia • Imágenes", "16.841 img (8 clases)", "Frotis convencional anotado bajo Sistema Bethesda."],
        ],
        font_size=13, highlight_row=0,
        col_widths=[Inches(2.7), Inches(2.3), Inches(2.4), Inches(5.05)],
    )
    add_callout(
        s, Inches(0.45), Inches(5.82), Inches(12.45), Inches(0.95),
        "Alcance definido",
        "SIPaKMeD (CROPPED) es el dominio principal (5 CNNs en PyTorch + XAI real); UCI es la extensión tabular comparativa con SHAP.",
        bg=BLUE_SOFT, accent=BLUE, font_size=14,
    )

    # =========================================================================
    # SLIDE 8: RESULTADOS TABULARES (CON BASELINE DUMMY)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_infonor_chrome(s, 8, "5. Resultados Empíricos: Datos Tabulares (Extensión)", "DATASET UCI", "PRUEBA ESTRATIFICADA 15% (n=129: 121 SANAS, 8 CÁNCER)", "La \"Paradoja del Accuracy\" Frente al Baseline Trivial")

    add_table(
        s, Inches(0.45), Inches(1.82), Inches(12.45), Inches(3.7),
        ["Algoritmo", "Accuracy", "Sensib.", "Especif.", "F1", "AUC-ROC", "TP/FP/TN/FN"],
        [
            ["Baseline (Dummy)", "93.80%", "0.00%", "100.00%", "0.00%", "50.00%", "0 / 0 / 121 / 8"],
            ["Regresión Logística", "79.84%", "12.50%", "84.30%", "7.14%", "50.93%", "1 / 19 / 102 / 7"],
            ["SVM (RBF)", "89.15%", "0.00%", "95.04%", "0.00%", "65.60%", "0 / 6 / 115 / 8"],
            ["Decision Tree", "87.60%", "25.00%", "91.74%", "20.00%", "58.06%", "2 / 10 / 111 / 6"],
            ["Random Forest", "92.25%", "12.50%", "97.52%", "16.67%", "76.45%", "1 / 3 / 118 / 7"],
            ["XGBoost", "93.80%", "12.50%", "99.17%", "20.00%", "75.41%", "1 / 1 / 120 / 7"],
        ],
        font_size=13, highlight_row=0,
        col_widths=[Inches(2.65), Inches(1.45), Inches(1.35), Inches(1.45), Inches(1.25), Inches(1.5), Inches(2.8)],
    )
    add_callout(
        s, Inches(0.45), Inches(5.72), Inches(12.45), Inches(1.08),
        "Hallazgo crítico",
        "Con umbral p=0.50, XGBoost empata al Dummy (93.80% Acc) pero pierde 7 de 8 casos positivos. Random Forest (AUC 76.45%) y XGBoost (75.41%) sí ordenan el riesgo, habilitando ajuste de umbral.",
        bg=RED_SOFT, accent=RED_DARK, font_size=13.5,
    )

    # =========================================================================
    # SLIDE 9: AUDITORÍA EXPERIMENTAL — QUÉ CAMBIÓ
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_infonor_chrome(s, 9, "6. Auditoría Experimental (Visión por Computadora)", "CONTROL EXPERIMENTAL", "ELIMINACIÓN DE CONFOUNDERS ENTRE PIPELINES", "Qué Cambió Respecto al Entrenamiento Anterior")

    add_card(
        s, Inches(0.45), Inches(1.8), Inches(6.05), Inches(4.25),
        "Entrenamiento Previo (Desigual)",
        [
            ("Normalización incompatible", "PyTorch usó estadísticos ImageNet; Keras usó rescale=1/255 en vez de preprocess_input, descalibrando BatchNorm."),
            ("Transfer Learning asimétrico", "PyTorch entrenó end-to-end; Keras congeló el backbone (trainable=False)."),
            ("Splits y optimizadores dispares", "SGD (batch=4) vs. Adam (batch=32); mezcla de frotis y recortes sin partición compartida."),
        ],
        bg=RED_SOFT, accent=RED_DARK, title_size=16.5, body_size=13.5,
    )
    add_card(
        s, Inches(6.85), Inches(1.8), Inches(6.05), Inches(4.25),
        "Protocolo Unificado Actual (PyTorch)",
        [
            ("Framework y entrada homogéneos", "5 CNN (IMAGENET1K_V1), normalización ImageNet y augmentation idéntico (Flip H/V, ±15°)."),
            ("Partición fija sin fuga (seed=42)", "Solo SIPaKMeD CROPPED (4.049): 70% Train / 15% Val / 15% Test aislado (n=608)."),
            ("Fine-tuning completo común", "AdamW (lr=1e-4, wd=1e-4), batch=32, ReduceLROnPlateau, EarlyStopping. InceptionV3 a 299×299 nativo."),
        ],
        bg=GREEN_SOFT, accent=TEAL, title_size=16.5, body_size=13.5,
    )
    add_callout(
        s, Inches(0.45), Inches(6.22), Inches(12.45), Inches(0.7),
        "Conclusión de auditoría",
        "El colapso previo de ResNet50 (33.17%) e InceptionV3 (41.86%) no era arquitectónico, sino un artefacto del pipeline desigual.",
        bg=BLUE_SOFT, accent=NAVY, font_size=13.5,
    )

    # =========================================================================
    # SLIDE 10: BENCHMARK CONTROLADO DE 5 CNNs (ANTES VS. DESPUÉS)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_infonor_chrome(s, 10, "7. Visión por Computadora: Resultados Controlados", "CNN BENCHMARK", "TRANSFER LEARNING UNIFICADO EN SIPaKMeD (TEST n=608)", "Benchmark de 5 CNNs: Antes vs. Protocolo Unificado")

    prev_map = {
        "ResNet50": "33.17%*",
        "InceptionV3": "41.86%*",
        "EfficientNet_B0": "94.42%",
        "AlexNet": "93.63%",
        "MobileNetV2": "49.35%*",
    }
    sorted_res = sorted(fair_data["results"], key=lambda r: r["accuracy"], reverse=True)
    cnn_rows = []
    for r in sorted_res:
        delta = r["accuracy"] - float(prev_map[r["model"]].replace("*", "").replace("%", ""))
        cnn_rows.append([
            r["model"] + (" (299px)" if r["model"] == "InceptionV3" else ""),
            prev_map[r["model"]],
            f"{r['accuracy']:.2f}% (+{delta:.1f})",
            f"{r['f1']:.2f}%",
            f"{r['auc_roc']:.2f}%",
            f"{r['total_params']/1e6:.2f} M",
        ])

    add_table(
        s, Inches(0.45), Inches(1.85), Inches(12.45), Inches(3.35),
        ["Arquitectura", "Acc. Previa", "Acc. Unificada (Δ pp)", "F1-Macro", "AUC-ROC", "Parámetros"],
        cnn_rows, font_size=13.5, highlight_row=0,
        col_widths=[Inches(2.85), Inches(1.65), Inches(2.65), Inches(1.75), Inches(1.75), Inches(1.8)],
    )
    add_callout(
        s, Inches(0.45), Inches(5.45), Inches(12.45), Inches(1.32),
        "Reversión del ranking (*Keras congelado previo)",
        "ResNet50 pasa a liderar (97.53%, +64.4 pp) seguida por InceptionV3 (97.37%, +55.5 pp) y EfficientNet-B0 (97.20%). MobileNetV2 (2.23M) y EfficientNet-B0 (4.01M) ofrecen alta eficiencia con 6×–10× menos parámetros.",
        bg=LIGHT_BG, accent=NAVY, font_size=13.5,
    )

    # =========================================================================
    # SLIDE 11: FIGURA 4 — BARRAS Y CONVERGENCIA
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_infonor_chrome(s, 11, "7. Visión por Computadora: Convergencia", "EVIDENCIA VISUAL", "EVALUACIÓN EN PRUEBA Y ESTABILIDAD DE ENTRENAMIENTO", "Comparación Gráfica y Curvas de Validación (5 CNNs)")
    fig4 = os.path.join(BASE_DIR, "figura4_comparacion_justa_cnn_sipakmed.png")
    if os.path.exists(fig4):
        s.shapes.add_picture(fig4, Inches(0.45), Inches(1.82), width=Inches(12.45))

    # =========================================================================
    # SLIDE 12: FIGURA 5 — MATRIZ DE CONFUSIÓN RESNET50
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_infonor_chrome(s, 12, "7. Visión por Computadora: Análisis de Errores", "MATRIZ DE CONFUSIÓN", "DESGLOSE POR CLASE EN PRUEBA (n=608)", "Matriz de Confusión de ResNet50 (97.53%)")
    fig5 = os.path.join(BASE_DIR, "figura5_matriz_confusion_mejor_cnn.png")
    if os.path.exists(fig5):
        s.shapes.add_picture(fig5, Inches(0.45), Inches(1.82), height=Inches(5.15))

    add_card(
        s, Inches(7.25), Inches(1.92), Inches(5.65), Inches(4.85),
        "593 Aciertos y 15 Errores",
        [
            ("Parabasal (118/118)", "100% de exactitud sin confusiones."),
            ("Metaplastic y Superf.-Int.", "Solo 1 error por clase (>99%)."),
            ("Dyskeratotic (118/122)", "3 confusiones con Koilocytotic."),
            ("Koilocytotic (115/124)", "Concentra 9 de los 15 errores (60%) por solapamiento morfológico."),
        ],
        bg=LIGHT_BG, accent=BLUE, title_size=17, body_size=14.5,
    )

    # =========================================================================
    # SLIDE 13: EXPLICABILIDAD POST-HOC (MARCO INTEGRADO)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_infonor_chrome(s, 13, "8. Evaluación de Explicabilidad (XAI)", "AUDITABILIDAD", "EXPLICABILIDAD TABULAR Y VISUAL CUANTITATIVA", "SHAP, Grad-CAM y Score-CAM con Verificación de Fidelidad")

    add_card(
        s, Inches(0.45), Inches(1.95), Inches(6.05), Inches(4.65),
        "TreeSHAP en Datos Tabulares (UCI)",
        [
            ("Cómputo exacto en log-odds", "Evaluado en prueba (n=129) frente a importancia Gini (Random Forest)."),
            ("Top-5 = 75.62% de |SHAP|", "Embarazos, parejas sexuales, inicio sexual, anticonceptivos y edad."),
            ("Lectura clínica", "Consistente con exposición a VPH, aunque con menor discriminación que citología."),
        ],
        bg=ORANGE_SOFT, accent=ORANGE, title_size=17, body_size=14.5,
    )
    add_card(
        s, Inches(6.85), Inches(1.95), Inches(6.05), Inches(4.65),
        "Grad-CAM y Score-CAM Reales (5 CNNs)",
        [
            ("Mapas reales desde los pesos", "Activaciones de la última capa (features[-1], layer4[-1], Mixed_7c); sin simulación sintética."),
            ("Fidelidad con Deletion AUC", "Oclusión progresiva en 50 pasos: menor AUC implica mayor fidelidad espacial."),
            ("Compromiso observado", "Mayor exactitud (ResNet50) no implica automáticamente mapas más localizados."),
        ],
        bg=BLUE_SOFT, accent=BLUE, title_size=17, body_size=14.5,
    )

    # =========================================================================
    # SLIDE 14: TABLA SHAP TOP-8 (AMPLIADA PARA AUDITORIO)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_infonor_chrome(s, 14, "8. Explicabilidad Tabular (SHAP)", "AUDITABILIDAD TABULAR", "TOP-8 FACTORES DE RIESGO (85.5% DE ATRIBUCIÓN TOTAL)", "Atribución TreeSHAP en XGBoost vs. Gini en Random Forest")

    shap_rows = []
    for _, row in df_shap.head(8).iterrows():
        shap_rows.append([
            str(int(float(row["Ranking"]))),
            str(row["Factor de Riesgo Clínico (UCI)"]),
            f"{float(row['mean(|SHAP|) Test (log-odds)']):.4f}",
            str(row["Aporte SHAP Test (%)"]),
            f"{float(row['Importancia Gini (RF)']):.4f}",
        ])
    add_table(
        s, Inches(0.45), Inches(1.85), Inches(12.45), Inches(4.85),
        ["#", "Factor de Riesgo Clínico (UCI)", "mean(|SHAP|) Test", "Aporte (%)", "Gini (RF)"],
        shap_rows, font_size=13.5,
        col_widths=[Inches(0.8), Inches(5.35), Inches(2.2), Inches(2.05), Inches(2.05)],
    )

    # =========================================================================
    # SLIDE 15: FIGURA 2 REAL — GRAD-CAM Y SCORE-CAM
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_infonor_chrome(s, 15, "8. Explicabilidad Visual Real en Citología", "XAI VISUAL", "MAPAS EXTRAÍDOS DE LOS PESOS ENTRENADOS", "Grad-CAM y Score-CAM Reales en SIPaKMeD (ResNet50)")
    fig2 = os.path.join(BASE_DIR, "figura2_explicabilidad_visual_xai.png")
    if os.path.exists(fig2):
        s.shapes.add_picture(fig2, Inches(0.45), Inches(1.82), width=Inches(12.45))

    # =========================================================================
    # SLIDE 16: EVALUACIÓN CUANTITATIVA XAI — DELETION AUC
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_infonor_chrome(s, 16, "8. Fidelidad Cuantitativa de XAI", "TRADE-OFF XAI", "COMPROMISO RENDIMIENTO VS. LOCALIZACIÓN ESPACIAL", "Deletion AUC (Grad-CAM y Score-CAM) en las 5 CNNs")

    acc_map = {r["model"]: r["accuracy"] for r in fair_data["results"]}
    notes_map = {
        "InceptionV3": "Mejor equilibrio (2.º Acc, 1.º Score-CAM).",
        "AlexNet": "Alta localización (-0.82 pp vs ResNet50).",
        "MobileNetV2": "Más liviana (2.23M) con buena localización.",
        "EfficientNet_B0": "Eficiente (4.01M), localización intermedia.",
        "ResNet50": "Máximo Acc (97.53%), mapa 7×7 más difuso.",
    }
    xai_sorted = sorted(xai_data["xai_metrics"], key=lambda x: x["scorecam_deletion_auc_mean"])
    xai_rows = []
    for x in xai_sorted:
        m = x["model"]
        xai_rows.append([
            m,
            f"{acc_map[m]:.2f}%",
            f"{x['gradcam_deletion_auc_mean']:.4f}",
            f"{x['scorecam_deletion_auc_mean']:.4f}",
            notes_map.get(m, ""),
        ])

    add_table(
        s, Inches(0.45), Inches(1.85), Inches(12.45), Inches(3.35),
        ["Arquitectura", "Accuracy", "Grad-CAM (↓)", "Score-CAM (↓)", "Lectura técnica"],
        xai_rows, font_size=13.5, highlight_row=0,
        col_widths=[Inches(2.35), Inches(1.55), Inches(1.8), Inches(1.95), Inches(4.8)],
    )
    add_callout(
        s, Inches(0.45), Inches(5.45), Inches(12.45), Inches(1.32),
        "Implicancia técnica (↓ menor Deletion AUC = mayor fidelidad)",
        "ResNet50 lidera en Accuracy (97.53%) pero presenta mapas más amplios (0.6886) por su grilla 7×7 en layer4. InceptionV3 (97.37% Acc, Score-CAM = 0.3926) logra el mejor equilibrio global.",
        bg=GREEN_SOFT, accent=TEAL, font_size=13.5,
    )

    # =========================================================================
    # SLIDE 17: CONCLUSIONES Y RECOMENDACIONES
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_infonor_chrome(s, 17, "9. Conclusiones y Recomendaciones", "LINEAMIENTOS", "SÍNTESIS PARA SISTEMAS DE APOYO CLÍNICO (CDSS)", "Conclusiones y Trabajo Futuro")

    concs = [
        ("1. Igualdad Experimental", "Unificar PyTorch, normalización ImageNet y fine-tuning elevó ResNet50 (33.2% → 97.5%) e InceptionV3 (41.9% → 97.4%).", NAVY, LIGHT_BG),
        ("2. Selección Multi-Objetivo", "ResNet50 lidera en exactitud (97.53%), MobileNetV2 en eficiencia (2.23M) e InceptionV3 en equilibrio Acc–XAI (Del-AUC 0.3926).", TEAL, GREEN_SOFT),
        ("3. Umbrales en Datos Tabulares", "Ante desbalance 15.1:1, priorizar sensibilidad mediante ajuste de umbrales sobre RF (AUC 76.5%) y XGBoost (75.4%).", ORANGE, ORANGE_SOFT),
        ("4. Trabajo Futuro", "Capas intermedias (layer3 14×14) + Insertion AUC, split agrupado por frotis origen y despliegue Human-in-the-Loop / Federado.", BLUE, BLUE_SOFT),
    ]
    for i, (t, d, acc, bg) in enumerate(concs):
        col = i % 2
        row = i // 2
        add_card(
            s, Inches(0.45 + col * 6.35), Inches(1.88 + row * 2.55), Inches(6.05), Inches(2.32),
            t, [(None, d)], bg=bg, accent=acc, title_size=16.5, body_size=14,
        )

    # =========================================================================
    # SLIDE 18: CIERRE / PREGUNTAS
    # =========================================================================
    s = prs.slides.add_slide(blank)
    set_slide_bg(s, NAVY)
    stripe = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.32), Inches(7.5))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = ORANGE
    stripe.line.fill.background()

    tb = s.shapes.add_textbox(Inches(1.05), Inches(1.65), Inches(11.3), Inches(2.6))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    r1 = p1.add_run()
    r1.text = "Preguntas"
    r1.font.size = Pt(54)
    r1.font.bold = True
    r1.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.space_before = Pt(16)
    r2 = p2.add_run()
    r2.text = "Gracias por su atención en la XVII Conferencia Internacional de Computación e Informática del Norte de Chile."
    r2.font.size = Pt(21)
    r2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    tb_ack = s.shapes.add_textbox(Inches(1.05), Inches(5.3), Inches(11.3), Inches(1.4))
    tf = tb_ack.text_frame
    tf.word_wrap = True
    p3 = tf.paragraphs[0]
    r3 = p3.add_run()
    r3.text = "Agradecimientos: "
    r3.font.size = Pt(14)
    r3.font.bold = True
    r3.font.color.rgb = ORANGE
    r4 = p3.add_run()
    r4.text = 'Proyecto "Formación de Capital Humano Avanzado en Inteligencia Artificial para la Revolución Digital de la Región de Antofagasta", financiado mediante el Fondo Regional para la Productividad y el Desarrollo, BIP 40074839-0.'
    r4.font.size = Pt(14)
    r4.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)

    out_path = os.path.join(BASE_DIR, "Presentacion_INFONOR_Actualizada_Completa.pptx")
    prs.save(out_path)
    print(f"[+] Presentación regenerada con tipografía ampliada: {out_path} ({len(prs.slides)} diapositivas)")


if __name__ == "__main__":
    build_presentation()
