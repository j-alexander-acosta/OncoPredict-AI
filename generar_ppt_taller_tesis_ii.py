"""
Generates the dedicated Taller de Tesis II oral defense presentations
(14 slides each, 16:9, large conference-grade fonts) in both English and Spanish:
  - Presentacion_Taller_Tesis_II_EN.pptx
  - Presentacion_Taller_Tesis_II_ES.pptx

Covers all committee requirements: Problem Statement, Systematic Literature
Review & Updated State of the Art, Research Questions & Hypotheses, General &
Specific Objectives, Unified Methodology, Preliminary Controlled Results
(5 CNNs + Real XAI Deletion AUC + Tabular Calibration), and Work Plan / Gantt.
"""

import os
import json
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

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


def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_chrome(slide, num, sec, badge, kicker, title, wm_text):
    set_bg(slide, WHITE)
    bar = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(-0.4), Inches(-0.45), Inches(12.7), Inches(1.1))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    tb_n = slide.shapes.add_textbox(Inches(0.32), Inches(0.12), Inches(0.6), Inches(0.4))
    rn = tb_n.text_frame.paragraphs[0].add_run()
    rn.text = str(num)
    rn.font.name = "Calibri"
    rn.font.size = Pt(15)
    rn.font.bold = True
    rn.font.color.rgb = ORANGE

    tb_s = slide.shapes.add_textbox(Inches(0.88), Inches(0.12), Inches(10.8), Inches(0.4))
    rs = tb_s.text_frame.paragraphs[0].add_run()
    rs.text = sec
    rs.font.name = "Calibri"
    rs.font.size = Pt(15)
    rs.font.bold = True
    rs.font.color.rgb = WHITE

    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.45), Inches(0.75), Inches(2.25), Inches(0.34))
    pill.fill.solid()
    pill.fill.fore_color.rgb = ORANGE_SOFT
    pill.line.color.rgb = ORANGE
    pp = pill.text_frame.paragraphs[0]
    pp.alignment = PP_ALIGN.CENTER
    rp = pp.add_run()
    rp.text = badge.upper()
    rp.font.name = "Calibri"
    rp.font.size = Pt(10.5)
    rp.font.bold = True
    rp.font.color.rgb = ORANGE

    tb_k = slide.shapes.add_textbox(Inches(2.82), Inches(0.77), Inches(10.0), Inches(0.34))
    rk = tb_k.text_frame.paragraphs[0].add_run()
    rk.text = kicker.upper()
    rk.font.name = "Calibri"
    rk.font.size = Pt(11.5)
    rk.font.bold = True
    rk.font.color.rgb = MUTED

    tb_t = slide.shapes.add_textbox(Inches(0.45), Inches(1.13), Inches(12.45), Inches(0.58))
    rt = tb_t.text_frame.paragraphs[0].add_run()
    rt.text = title
    rt.font.name = "Calibri"
    rt.font.size = Pt(25)
    rt.font.bold = True
    rt.font.color.rgb = NAVY

    tb_wm = slide.shapes.add_textbox(Inches(9.6), Inches(7.06), Inches(3.4), Inches(0.35))
    pwm = tb_wm.text_frame.paragraphs[0]
    pwm.alignment = PP_ALIGN.RIGHT
    rwm = pwm.add_run()
    rwm.text = wm_text
    rwm.font.name = "Calibri"
    rwm.font.size = Pt(11)
    rwm.font.bold = True
    rwm.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)


def add_table(slide, left, top, width, height, headers, rows, font_size=12.5, highlight_row=None, col_widths=None):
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
        bg = GREEN_SOFT if (highlight_row is not None and r_idx == highlight_row) else (ROW_ALT if r_idx % 2 == 1 else WHITE)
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
            r.font.bold = (c == 0)
            r.font.color.rgb = DARK


def add_card(slide, left, top, width, height, title, items, bg=LIGHT_BG, accent=NAVY, title_size=16.5, body_size=13.5):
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
    tf.margin_top = Inches(0.15)

    p0 = tf.paragraphs[0]
    p0.space_after = Pt(7)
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


def add_callout(slide, left, top, width, height, lead, body, bg=BLUE_SOFT, accent=BLUE, font_size=13.5):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    box.fill.solid()
    box.fill.fore_color.rgb = bg
    box.line.color.rgb = accent
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.22)
    tf.margin_right = Inches(0.22)
    tf.margin_top = Inches(0.11)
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


def build_deck(lang: str):
    with open(os.path.join(BASE_DIR, "fair_cnn_sipakmed_results.json"), "r", encoding="utf-8") as f:
        fair_data = json.load(f)
    with open(os.path.join(BASE_DIR, "fair_xai_sipakmed_metrics.json"), "r", encoding="utf-8") as f:
        xai_data = json.load(f)

    en = (lang == "EN")
    wm = "Taller de Tesis II • UCN (Jan 2027)" if en else "Taller de Tesis II • UCN (Ene 2027)"
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # -------------------------------------------------------------------------
    # SLIDE 1: COVER
    # -------------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    set_bg(s, NAVY)
    stripe = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.32), Inches(7.5))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = ORANGE
    stripe.line.fill.background()

    tb = s.shapes.add_textbox(Inches(0.9), Inches(0.75), Inches(11.6), Inches(0.5))
    r = tb.text_frame.paragraphs[0].add_run()
    r.text = (
        "UNIVERSIDAD CATÓLICA DEL NORTE • TALLER DE TESIS II — ORAL PROGRESS DEFENSE"
        if en else
        "UNIVERSIDAD CATÓLICA DEL NORTE • TALLER DE TESIS II — DEFENSA DE AVANCE"
    )
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = ORANGE

    tb_t = s.shapes.add_textbox(Inches(0.9), Inches(1.45), Inches(11.6), Inches(2.5))
    tf = tb_t.text_frame
    tf.word_wrap = True
    r = tf.paragraphs[0].add_run()
    r.text = (
        "Evaluating the Predictive Performance–Explainability Trade-off in Cervical Cancer Screening Using Controlled CNNs and Post-Hoc Attribution"
        if en else
        "Evaluación del Compromiso entre Rendimiento Predictivo y Explicabilidad en el Tamizaje de Cáncer Cervicouterino con CNNs Controladas y XAI"
    )
    r.font.size = Pt(34)
    r.font.bold = True
    r.font.color.rgb = WHITE

    tb_s = s.shapes.add_textbox(Inches(0.9), Inches(4.15), Inches(11.4), Inches(0.85))
    tf = tb_s.text_frame
    tf.word_wrap = True
    r = tf.paragraphs[0].add_run()
    r.text = (
        "Problem Formulation, State of the Art, Hypotheses, Objectives & Preliminary Controlled Validation"
        if en else
        "Formulación del Problema, Estado del Arte, Hipótesis, Objetivos y Validación Preliminar Controlada"
    )
    r.font.size = Pt(17.5)
    r.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    tb_a = s.shapes.add_textbox(Inches(0.9), Inches(5.35), Inches(11.4), Inches(1.5))
    tf = tb_a.text_frame
    tf.word_wrap = True
    lines = [
        ("Candidate: Jacinto Alexander Acosta Zambrano" if en else "Estudiante: Jacinto Alexander Acosta Zambrano", True, WHITE, 16.5),
        ("Thesis Supervisor: Dr. Claudio Meneses Villegas (DISC–UCN)" if en else "Profesor Supervisor: Dr. Claudio Meneses Villegas (DISC–UCN)", False, RGBColor(0xCB, 0xD5, 0xE1), 15.5),
        ("January 2027 • Antofagasta, Chile" if en else "Enero 2027 • Antofagasta, Chile", False, ORANGE, 14.5),
    ]
    for idx, (txt, b, col, sz) in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(4)
        rr = p.add_run()
        rr.text = txt
        rr.font.size = Pt(sz)
        rr.font.bold = b
        rr.font.color.rgb = col

    # -------------------------------------------------------------------------
    # SLIDE 2: AGENDA
    # -------------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    add_chrome(
        s, 2,
        "Defense Overview" if en else "Estructura de la Defensa",
        "AGENDA",
        "TALLER DE TESIS II — COMMITTEE EVALUATION" if en else "TALLER DE TESIS II — EVALUACIÓN DE COMISIÓN",
        "Presentation Outline" if en else "Contenidos de la Exposición",
        wm,
    )
    toc = [
        ("01", "Problem & Motivation" if en else "Problema y Motivación", "Clinical screening gap, pipeline confounders & XAI opacity." if en else "Brecha clínica del Pap, confusores experimentales y opacidad XAI."),
        ("02", "SLR & State of the Art" if en else "RSL y Estado del Arte", "2017–2025 synthesis across cytology CNNs, UCI tabular & XAI." if en else "Síntesis 2017–2025 en CNN citológicas, tabular UCI y XAI."),
        ("03", "Research Questions & Hypotheses" if en else "Preguntas e Hipótesis", "RQ1–RQ3 and falsifiable hypotheses H1–H3." if en else "PI1–PI3 e hipótesis falsables H1–H3."),
        ("04", "Objectives & Methodology" if en else "Objetivos y Metodología", "General/specific objectives (SO1–SO5) & unified PyTorch design." if en else "Objetivo general, OE1–OE5 y protocolo unificado en PyTorch."),
        ("05", "Preliminary Controlled Results" if en else "Avances Experimentales", "5-CNN SIPaKMeD benchmark, real Deletion AUC & UCI calibration." if en else "Benchmark 5 CNN en SIPaKMeD, Deletion AUC real y calibración UCI."),
        ("06", "Work Plan & Next Milestones" if en else "Plan de Trabajo y Hitos", "Gantt schedule (Jan–Jun 2027) toward final thesis defense." if en else "Carta Gantt (Ene–Jun 2027) hacia el cierre de tesis."),
    ]
    for i, (num, title, desc) in enumerate(toc):
        col, row = i % 2, i // 2
        x = Inches(0.45 + col * 6.35)
        y = Inches(1.9 + row * 1.65)
        box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(6.05), Inches(1.42))
        box.fill.solid()
        box.fill.fore_color.rgb = LIGHT_BG
        box.line.color.rgb = BORDER

        bn = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x + Inches(0.18), y + Inches(0.28), Inches(0.8), Inches(0.82))
        bn.fill.solid()
        bn.fill.fore_color.rgb = NAVY if col == 0 else ORANGE
        bn.line.fill.background()
        pn = bn.text_frame.paragraphs[0]
        pn.alignment = PP_ALIGN.CENTER
        rn = pn.add_run()
        rn.text = num
        rn.font.size = Pt(22)
        rn.font.bold = True
        rn.font.color.rgb = WHITE

        tb = s.shapes.add_textbox(x + Inches(1.12), y + Inches(0.14), Inches(4.8), Inches(1.15))
        tf = tb.text_frame
        tf.word_wrap = True
        r1 = tf.paragraphs[0].add_run()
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

    # -------------------------------------------------------------------------
    # SLIDE 3: PROBLEM STATEMENT & SCOPE
    # -------------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    add_chrome(
        s, 3,
        "1. Problem Formulation" if en else "1. Formulación del Problema",
        "PROBLEM" if en else "PROBLEMA",
        "CLINICAL CONTEXT & THREE TECHNICAL BARRIERS" if en else "CONTEXTO CLÍNICO Y TRES BARRERAS TÉCNICAS",
        "Why High Accuracy Alone Fails Clinical Adoption" if en else "Por Qué la Alta Exactitud Aislada No Basta en Clínica",
        wm,
    )
    add_card(
        s, Inches(0.45), Inches(1.85), Inches(6.05), Inches(4.05),
        "Three Core Research Problems" if en else "Tres Problemas Centrales de Investigación",
        [
            ("Experimental Confounders" if en else "Variables Confusoras",
             "Mixing frameworks, normalization (1/255 vs. ImageNet), and frozen backbones distorts CNN comparisons by >55 pp." if en else
             "Mezclar frameworks, normalización (1/255 vs. ImageNet) y capas congeladas distorsiona comparaciones en >55 pp."),
            ("Unverified Visual XAI" if en else "XAI Visual No Auditado",
             "Most pathology studies show anecdotal heatmaps without quantitative faithfulness metrics (Deletion/Insertion AUC)." if en else
             "La mayoría muestra mapas anecdóticos sin métricas cuantitativas de fidelidad (Deletion/Insertion AUC)."),
            ("Tabular Accuracy Paradox" if en else "Paradoja del Accuracy Tabular",
             "Under 15.1:1 imbalance (UCI), fixed p=0.50 yields >93% accuracy while missing 87.5% of positive cases." if en else
             "Bajo desbalance 15.1:1 (UCI), p=0.50 logra >93% de accuracy pero falla en 87.5% de los casos positivos."),
        ],
        bg=RED_SOFT, accent=RED_DARK, title_size=16.5, body_size=13.5,
    )
    add_card(
        s, Inches(6.85), Inches(1.85), Inches(6.05), Inches(4.05),
        "Scope Delimitation (Depth vs. Breadth)" if en else "Delimitación del Alcance",
        [
            ("Primary Domain — Cytology (SIPaKMeD)" if en else "Dominio Principal — Citología (SIPaKMeD)",
             "4,049 cropped single cells across 5 classes; 5 pretrained CNNs in unified PyTorch + real Grad-CAM/Score-CAM." if en else
             "4.049 células recortadas en 5 clases; 5 CNNs en PyTorch unificado + Grad-CAM y Score-CAM reales."),
            ("Extension — Tabular Risk (UCI)" if en else "Extensión — Riesgo Tabular (UCI)",
             "858 patients, 32 leakage-free predictors; 5 classifiers vs. Dummy baseline, CV threshold calibration & TreeSHAP." if en else
             "858 pacientes, 32 predictores sin fuga; 5 clasificadores vs. Dummy, calibración en CV y TreeSHAP."),
            ("Clinical Relevance" if en else "Relevancia Clínica",
             "340,000 global deaths/yr (~550/yr in Chile); manual Pap sensitivity varies from 51% to 95%." if en else
             "340.000 muertes globales/año (~550/año en Chile); sensibilidad del Pap manual oscila entre 51% y 95%."),
        ],
        bg=BLUE_SOFT, accent=BLUE, title_size=16.5, body_size=13.5,
    )
    add_callout(
        s, Inches(0.45), Inches(6.12), Inches(12.45), Inches(0.75),
        "Core Thesis Focus" if en else "Foco Central de la Tesis",
        "Quantifying the multi-objective trade-off between predictive accuracy and spatial explanation faithfulness under confounder-free protocols."
        if en else
        "Cuantificar el compromiso multi-objetivo entre exactitud predictiva y fidelidad explicativa bajo protocolos sin confusores.",
        bg=GREEN_SOFT, accent=TEAL, font_size=13.5,
    )

    # -------------------------------------------------------------------------
    # SLIDE 4: RESEARCH QUESTIONS
    # -------------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    add_chrome(
        s, 4,
        "1. Formulación del Problema" if not en else "1. Problem Formulation",
        "QUESTIONS" if en else "PREGUNTAS",
        "GUIDING SCIENTIFIC INQUIRY" if en else "PREGUNTAS QUE GUÍAN LA INVESTIGACIÓN",
        "Research Questions (RQ1 – RQ3)" if en else "Preguntas de Investigación (PI1 – PI3)",
        wm,
    )
    rqs = [
        ("RQ1 — Controlled Predictive Performance" if en else "PI1 — Rendimiento Predictivo Controlado",
         "Under a strictly unified PyTorch training protocol, how do five pretrained CNNs (ResNet50, InceptionV3, EfficientNet-B0, AlexNet, MobileNetV2) compare in macro F1, AUC-ROC, and parameter efficiency on SIPaKMeD single-cell cytology?"
         if en else
         "Bajo un protocolo unificado en PyTorch, ¿cómo se comparan cinco CNNs preentrenadas (ResNet50, InceptionV3, EfficientNet-B0, AlexNet, MobileNetV2) en F1-Macro, AUC-ROC y eficiencia paramétrica sobre SIPaKMeD?",
         NAVY, LIGHT_BG),
        ("RQ2 — Accuracy vs. Explainability Trade-off" if en else "PI2 — Compromiso Exactitud vs. Explicabilidad",
         "Does higher classification accuracy among CNN architectures correspond to higher spatial faithfulness of real Grad-CAM and Score-CAM maps (lower Deletion AUC), or does a non-monotonic trade-off emerge?"
         if en else
         "¿Una mayor exactitud entre arquitecturas CNN conlleva mayor fidelidad espacial en mapas Grad-CAM y Score-CAM reales (menor Deletion AUC), o emerge un compromiso no monótono?",
         TEAL, GREEN_SOFT),
        ("RQ3 — Tabular Calibration & Attribution Consistency" if en else "PI3 — Calibración Tabular y Consistencia SHAP",
         "In the UCI tabular extension, how effectively does out-of-fold threshold calibration recover sensitivity under 15.1:1 imbalance, and how consistent are TreeSHAP and Gini rankings with HPV epidemiology?"
         if en else
         "En la extensión tabular (UCI), ¿en qué medida la calibración de umbrales fuera de muestra recupera sensibilidad bajo desbalance 15.1:1, y cuán consistentes son TreeSHAP y Gini con la epidemiología del VPH?",
         ORANGE, ORANGE_SOFT),
    ]
    for i, (t, d, acc, bg) in enumerate(rqs):
        add_card(s, Inches(0.45), Inches(1.85 + i * 1.72), Inches(12.45), Inches(1.52), t, [(None, d)], bg=bg, accent=acc, title_size=16, body_size=13.5)

    # -------------------------------------------------------------------------
    # SLIDE 5: SLR & THEORETICAL FRAMEWORK
    # -------------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    add_chrome(
        s, 5,
        "2. SLR & Theoretical Framework" if en else "2. RSL y Marco Teórico",
        "SLR 2017–2025" if en else "RSL 2017–2025",
        "PRISMA-INSPIRED SEARCH & CORE FOUNDATIONS" if en else "BÚSQUEDA ESTRUCTURADA Y FUNDAMENTOS",
        "Systematic Literature Review & Theoretical Foundations" if en else "Revisión Sistemática y Marco Teórico",
        wm,
    )
    add_card(
        s, Inches(0.45), Inches(1.85), Inches(6.05), Inches(4.95),
        "Systematic Literature Review Protocol" if en else "Protocolo de Revisión Sistemática",
        [
            ("Databases (2017–2025)" if en else "Bases de datos (2017–2025)", "IEEE Xplore, Scopus, PubMed, ScienceDirect."),
            ("Search Axes" if en else "Ejes de búsqueda", "Cytology CNN transfer learning, imbalanced tabular ML, and visual/tabular XAI faithfulness."),
            ("Key Literature Benchmarks" if en else "Benchmarks clave", "SIPaKMeD (Plissiti et al., 2018), Herlev, RIVA (2025), UCI CaCu (Fernandes et al., 2017)."),
            ("Core XAI Foundations" if en else "Fundamentos XAI", "Arrieta et al. (2020), TreeSHAP (Lundberg & Lee, 2017), Grad-CAM (Selvaraju et al., 2017), Score-CAM (Wang et al., 2020)."),
        ],
        bg=LIGHT_BG, accent=NAVY, title_size=16.5, body_size=13.5,
    )
    add_card(
        s, Inches(6.85), Inches(1.85), Inches(6.05), Inches(4.95),
        "Technical Pillars" if en else "Pilares Técnicos",
        [
            ("End-to-End Fine-Tuning" if en else "Fine-Tuning Completo", "Adapts BatchNorm statistics and filters from ImageNet to stained cellular morphology across 5 CNN families."),
            ("Perturbation Faithfulness" if en else "Fidelidad por Perturbación", "Deletion AUC masks top-salient pixels in 50 steps; lower AUC = steeper confidence drop = higher faithfulness."),
            ("Leakage-Free Calibration" if en else "Calibración sin Fuga", "Out-of-fold Youden J optimization inside 5-fold CV separates threshold tuning from held-out test measurement."),
            ("Exact Game-Theoretic Attribution" if en else "Atribución Exacta", "TreeSHAP decomposes XGBoost log-odds additively without Gini's high-cardinality bias."),
        ],
        bg=BLUE_SOFT, accent=BLUE, title_size=16.5, body_size=13.5,
    )

    # -------------------------------------------------------------------------
    # SLIDE 6: STATE OF THE ART & RESEARCH GAPS
    # -------------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    add_chrome(
        s, 6,
        "2. Updated State of the Art" if en else "2. Estado del Arte Actualizado",
        "STATE OF ART" if en else "ESTADO DEL ARTE",
        "CRITICAL SYNTHESIS OF EXISTING APPROACHES" if en else "ANÁLISIS CRÍTICO DE ENFOQUES EXISTENTES",
        "State of the Art and Identified Research Gaps" if en else "Estado del Arte y Brechas de Investigación",
        wm,
    )
    add_table(
        s, Inches(0.45), Inches(1.88), Inches(12.45), Inches(4.85),
        ["Research Line" if en else "Línea", "Current State of the Art" if en else "Estado del arte", "Identified Gap" if en else "Brecha detectada", "Thesis Contribution" if en else "Aporte de la tesis"],
        [
            [
                "CNN Cytology" if en else "CNN Citología",
                "ResNet, Inception, MobileNet, EfficientNet, ViT (92%–98% Acc)." if en else "ResNet, Inception, MobileNet, EfficientNet, ViT (92%–98%).",
                "Mixed frameworks, 1/255 vs. ImageNet, frozen backbones, full/cropped leakage." if en else "Frameworks mixtos, 1/255 vs. ImageNet, capas congeladas y fuga de escala.",
                "Unified PyTorch protocol across 5 CNNs + cross-dataset tests." if en else "Protocolo unificado PyTorch en 5 CNNs + pruebas cruzadas.",
            ],
            [
                "Visual XAI" if en else "XAI Visual",
                "Qualitative Grad-CAM overlays on selected samples." if en else "Mapas Grad-CAM cualitativos en ejemplos seleccionados.",
                "No quantitative faithfulness metrics; accuracy–localization trade-off ignored." if en else "Sin métricas cuantitativas de fidelidad; trade-off no cuantificado.",
                "Real Grad-CAM & Score-CAM audited with Deletion/Insertion AUC." if en else "Grad-CAM y Score-CAM reales auditados con Deletion/Insertion AUC.",
            ],
            [
                "Tabular UCI" if en else "Tabular UCI",
                "RF, XGBoost, SVM with SMOTE." if en else "RF, XGBoost, SVM con SMOTE.",
                "Target leakage (Hinselmann/Schiller/Citology) & uncalibrated p=0.50." if en else "Fuga (exámenes concurrentes) y umbral fijo p=0.50.",
                "Leakage-free pipeline, Dummy baseline, CV Youden & TreeSHAP." if en else "Pipeline sin fuga, Dummy, Youden CV y TreeSHAP.",
            ],
            [
                "Clinical CDSS" if en else "CDSS Clínico",
                "Offline scripts / single-model notebooks." if en else "Scripts aislados / notebooks offline.",
                "No integrated auditable UI combining predictions and XAI." if en else "Sin interfaz integrada que exponga predicciones y XAI auditado.",
                "Interactive Flask prototype (OncoPredict AI)." if en else "Prototipo web Flask (OncoPredict AI).",
            ],
        ],
        font_size=12.2,
        col_widths=[Inches(1.85), Inches(3.2), Inches(3.7), Inches(3.7)],
    )

    # -------------------------------------------------------------------------
    # SLIDE 7: RESEARCH HYPOTHESES
    # -------------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    add_chrome(
        s, 7,
        "3. Research Hypotheses" if en else "3. Hipótesis de Investigación",
        "HYPOTHESES" if en else "HIPÓTESIS",
        "FALSIFIABLE & EXPERIMENTALLY TESTABLE STATEMENTS" if en else "HIPÓTESIS FALSABLES Y EVALUABLES",
        "Research Hypotheses (H1 – H3)" if en else "Hipótesis de Investigación (H1 – H3)",
        wm,
    )
    hyps = [
        ("H1 — Controlled Architectural Convergence" if en else "H1 — Convergencia Arquitectónica Controlada",
         "Under unified PyTorch fine-tuning and ImageNet normalization on SIPaKMeD CROPPED, deeper architectures (ResNet50, InceptionV3) achieve equal or higher Macro F1 and AUC-ROC than AlexNet, proving prior collapse was a pipeline confounder."
         if en else
         "Bajo fine-tuning unificado en PyTorch y normalización ImageNet en SIPaKMeD CROPPED, redes profundas (ResNet50, InceptionV3) logran F1-Macro y AUC-ROC iguales o superiores a AlexNet, probando que el colapso previo era un confusor.",
         NAVY, LIGHT_BG),
        ("H2 — Non-Monotonic Accuracy–Faithfulness Trade-off" if en else "H2 — Compromiso No Monótono Exactitud–Fidelidad",
         "Maximizing CNN accuracy does not strictly minimize Deletion AUC: coarser 7×7 final grids (ResNet50) yield higher Deletion AUC than multi-scale or localized architectures (InceptionV3, AlexNet, MobileNetV2)."
         if en else
         "Maximizar la exactitud CNN no minimiza estrictamente el Deletion AUC: grillas finales 7×7 (ResNet50) obtienen mayor Deletion AUC que arquitecturas multi-escala o localizadas (InceptionV3, AlexNet, MobileNetV2).",
         TEAL, GREEN_SOFT),
        ("H3 — Out-of-Fold Calibration & Attribution Stability" if en else "H3 — Calibración Fuera de Muestra y Consistencia SHAP",
         "Out-of-fold Youden threshold calibration increases UCI test sensitivity over p=0.50 in well-calibrated ensembles (RF), while TreeSHAP and Gini converge on the same top-5 HPV risk factors."
         if en else
         "La calibración Youden fuera de muestra aumenta la sensibilidad en UCI frente a p=0.50 en ensambles calibrados (RF), mientras TreeSHAP y Gini convergen en el mismo Top-5 de factores de VPH.",
         ORANGE, ORANGE_SOFT),
    ]
    for i, (t, d, acc, bg) in enumerate(hyps):
        add_card(s, Inches(0.45), Inches(1.85 + i * 1.72), Inches(12.45), Inches(1.52), t, [(None, d)], bg=bg, accent=acc, title_size=16, body_size=13.5)

    # -------------------------------------------------------------------------
    # SLIDE 8: OBJECTIVES
    # -------------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    add_chrome(
        s, 8,
        "4. Research Objectives" if en else "4. Objetivos de la Investigación",
        "OBJECTIVES" if en else "OBJETIVOS",
        "EXPECTED OUTCOMES & EXECUTION STAGES" if en else "RESULTADOS ESPERADOS Y ETAPAS",
        "General Objective and Specific Objectives (SO1 – SO5)" if en else "Objetivo General y Objetivos Específicos (OE1 – OE5)",
        wm,
    )
    add_callout(
        s, Inches(0.45), Inches(1.82), Inches(12.45), Inches(1.02),
        "General Objective" if en else "Objetivo General",
        "Design, implement, and empirically validate a reproducible benchmarking and explainability framework quantifying the trade-off between diagnostic performance and explanation faithfulness in cervical cytology screening (with a tabular clinical extension)."
        if en else
        "Diseñar, implementar y validar empíricamente un marco reproducible de evaluación comparativa y explicabilidad que cuantifique el compromiso entre rendimiento diagnóstico y fidelidad explicativa en citología cervical (con extensión tabular).",
        bg=BLUE_SOFT, accent=NAVY, font_size=13.5,
    )
    add_table(
        s, Inches(0.45), Inches(3.02), Inches(12.45), Inches(3.85),
        ["ID", "Specific Objective" if en else "Objetivo Específico", "Status" if en else "Estado"],
        [
            ["SO1" if en else "OE1", "Standardize leakage-free pipelines & fixed stratified splits (seed=42) for SIPaKMeD CROPPED & UCI." if en else "Estandarizar pipelines sin fuga y particiones fijas (seed=42) para SIPaKMeD CROPPED y UCI.", "Completed" if en else "Completado"],
            ["SO2" if en else "OE2", "Benchmark 5 pretrained CNNs under unified PyTorch fine-tuning conditions." if en else "Comparar 5 CNNs preentrenadas bajo fine-tuning unificado en PyTorch.", "Completed" if en else "Completado"],
            ["SO3" if en else "OE3", "Audit real Grad-CAM & Score-CAM via Deletion/Insertion AUC (final & intermediate layers)." if en else "Auditar Grad-CAM y Score-CAM reales con Deletion/Insertion AUC (capas finales e intermedias).", "In Progress" if en else "En progreso"],
            ["SO4" if en else "OE4", "Benchmark UCI classifiers vs. Dummy, apply CV threshold calibration & TreeSHAP vs. Gini audit." if en else "Evaluar UCI vs. Dummy, calibrar umbrales en CV y auditar TreeSHAP vs. Gini.", "In Progress" if en else "En progreso"],
            ["SO5" if en else "OE5", "Test cross-dataset generalization (Herlev/RIVA) & integrate audited PyTorch models in OncoPredict AI." if en else "Evaluar generalización cruzada (Herlev/RIVA) e integrar modelos auditados en OncoPredict AI.", "Planned" if en else "Planificado"],
        ],
        font_size=13, col_widths=[Inches(1.0), Inches(9.55), Inches(1.9)],
    )

    # -------------------------------------------------------------------------
    # SLIDE 9: METHODOLOGY
    # -------------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    add_chrome(
        s, 9,
        "5. Methodology" if en else "5. Metodología",
        "METHODOLOGY" if en else "METODOLOGÍA",
        "UNIFIED EXPERIMENTAL PROTOCOL" if en else "PROTOCOLO EXPERIMENTAL UNIFICADO",
        "Confounder-Free PyTorch Pipeline & Tabular Extension" if en else "Protocolo Unificado en PyTorch y Extensión Tabular",
        wm,
    )
    add_card(
        s, Inches(0.45), Inches(1.85), Inches(6.05), Inches(4.95),
        "Primary Domain: SIPaKMeD CROPPED" if en else "Dominio Principal: SIPaKMeD CROPPED",
        [
            ("Data & Split" if en else "Datos y partición", "4,049 single cells (5 classes); stratified 70% Train (2,834) / 15% Val (607) / 15% Test (608), seed=42." if en else "4.049 células (5 clases); 70% Train (2.834) / 15% Val (607) / 15% Test (608), seed=42."),
            ("Unified Training" if en else "Entrenamiento unificado", "PyTorch 2.8 (IMAGENET1K_V1), ImageNet norm, Flip H/V + ±15°, Dropout(0.3)+Linear(5), full fine-tuning." if en else "PyTorch 2.8 (IMAGENET1K_V1), norm ImageNet, Flip H/V + ±15°, Dropout(0.3)+Linear(5), fine-tuning completo."),
            ("Optimization" if en else "Optimización", "AdamW (lr=1e-4, wd=1e-4), batch=32, ReduceLROnPlateau, best checkpoint by val_loss. InceptionV3 at native 299×299." if en else "AdamW (lr=1e-4, wd=1e-4), batch=32, ReduceLROnPlateau, mejor val_loss. InceptionV3 a 299×299 nativo."),
            ("Real XAI Audit" if en else "Auditoría XAI real", "Grad-CAM & batched Score-CAM from final conv layer + 50-step Deletion AUC on identical stratified test subset." if en else "Grad-CAM y Score-CAM por lotes desde última capa conv + Deletion AUC (50 pasos) en igual muestra."),
        ],
        bg=GREEN_SOFT, accent=TEAL, title_size=16, body_size=13,
    )
    add_card(
        s, Inches(6.85), Inches(1.85), Inches(6.05), Inches(4.95),
        "Extension: UCI Tabular Risk Factors" if en else "Extensión: Factores de Riesgo UCI",
        [
            ("Anti-Leakage" if en else "Control anti-fuga", "Removed Hinselmann, Schiller & Citology (32 predictors → Biopsy); 85/15 stratified split (test n=129, 8 positives)." if en else "Eliminadas Hinselmann, Schiller y Citology (32 predictores → Biopsy); split 85/15 (test n=129, 8 positivos)."),
            ("Train-Only Preprocessing" if en else "Preprocesamiento en train", "Median imputation, StandardScaler & SMOTE (1,364 balanced rows) fitted strictly inside training data." if en else "Imputación mediana, StandardScaler y SMOTE (1.364 filas) ajustados estrictamente en entrenamiento."),
            ("Threshold Calibration" if en else "Calibración de umbral", "5-fold stratified CV inside train optimizing Youden's J on out-of-fold probabilities; single test evaluation." if en else "CV estratificada 5-fold en train maximizando índice de Youden; evaluación única en prueba."),
            ("Attribution Audit" if en else "Auditoría de atribución", "Exact TreeSHAP in log-odds (XGBoost) cross-checked against Mean Decrease in Impurity (Random Forest)." if en else "TreeSHAP exacto en log-odds (XGBoost) contrastado con reducción de impureza Gini (Random Forest)."),
        ],
        bg=ORANGE_SOFT, accent=ORANGE, title_size=16, body_size=13,
    )

    # -------------------------------------------------------------------------
    # SLIDE 10: PRELIMINARY RESULTS — 5 CNNs TABLE + CONVERGENCE
    # -------------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    add_chrome(
        s, 10,
        "6. Preliminary Progress (H1)" if en else "6. Avances Preliminares (H1)",
        "RESULTS — H1" if en else "RESULTADOS — H1",
        "CONTROLLED 5-CNN BENCHMARK ON SIPaKMeD (TEST n=608)" if en else "BENCHMARK CONTROLADO DE 5 CNNs EN SIPaKMeD (TEST n=608)",
        "Eliminating Confounders Reverses Prior Rankings" if en else "Eliminar Confusores Revierte el Ranking Previo",
        wm,
    )
    prev_map = {"ResNet50": "33.17%*", "InceptionV3": "41.86%*", "EfficientNet_B0": "94.42%", "AlexNet": "93.63%", "MobileNetV2": "49.35%*"}
    ordered = sorted(fair_data["results"], key=lambda r: r["accuracy"], reverse=True)
    cnn_rows = []
    for r in ordered:
        d = r["accuracy"] - float(prev_map[r["model"]].replace("*", "").replace("%", ""))
        cnn_rows.append([
            r["model"] + (" (299px)" if r["model"] == "InceptionV3" else ""),
            prev_map[r["model"]],
            f"{r['accuracy']:.2f}% (+{d:.1f})",
            f"{r['f1']:.2f}%",
            f"{r['auc_roc']:.2f}%",
            f"{r['total_params']/1e6:.2f} M",
        ])
    add_table(
        s, Inches(0.45), Inches(1.85), Inches(12.45), Inches(3.4),
        ["Architecture" if en else "Arquitectura", "Prior Acc." if en else "Acc. previa", "Unified Acc. (Δ)" if en else "Acc. final (Δ)", "Macro F1" if en else "F1-Macro", "AUC-ROC", "Params"],
        cnn_rows, font_size=13.5, highlight_row=0,
        col_widths=[Inches(2.85), Inches(1.65), Inches(2.65), Inches(1.75), Inches(1.75), Inches(1.8)],
    )
    add_callout(
        s, Inches(0.45), Inches(5.48), Inches(12.45), Inches(1.28),
        "Evidence for H1 (*prior frozen Keras runs)" if en else "Evidencia para H1 (*Keras congelado previo)",
        "ResNet50 (+64.4 pp) and InceptionV3 (+55.5 pp) lead once normalized and fine-tuned in PyTorch. MobileNetV2 (2.23M) and EfficientNet-B0 (4.01M) stay within 1.2 pp using 6×–10× fewer parameters."
        if en else
        "ResNet50 (+64.4 pp) e InceptionV3 (+55.5 pp) lideran al unificar PyTorch y fine-tuning. MobileNetV2 (2.23M) y EfficientNet-B0 (4.01M) quedan a <1.2 pp con 6×–10× menos parámetros.",
        bg=LIGHT_BG, accent=NAVY, font_size=13.5,
    )

    # -------------------------------------------------------------------------
    # SLIDE 11: FIGURE 1 — CONVERGENCE PLOT
    # -------------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    add_chrome(
        s, 11,
        "6. Preliminary Progress (H1)" if en else "6. Avances Preliminares (H1)",
        "CONVERGENCE" if en else "CONVERGENCIA",
        "TEST METRICS & VALIDATION STABILITY OVER 12 EPOCHS" if en else "MÉTRICAS EN PRUEBA Y ESTABILIDAD EN VALIDACIÓN",
        "Controlled 5-CNN Comparison on SIPaKMeD" if en else "Comparación Controlada de las 5 CNNs en SIPaKMeD",
        wm,
    )
    f4 = os.path.join(BASE_DIR, "figura4_comparacion_justa_cnn_sipakmed_EN.png" if en else "figura4_comparacion_justa_cnn_sipakmed.png")
    if os.path.exists(f4):
        s.shapes.add_picture(f4, Inches(0.45), Inches(1.82), width=Inches(12.45))

    # -------------------------------------------------------------------------
    # SLIDE 12: PRELIMINARY RESULTS — REAL XAI + DELETION AUC (H2)
    # -------------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    add_chrome(
        s, 12,
        "6. Preliminary Progress (H2)" if en else "6. Avances Preliminares (H2)",
        "XAI AUDIT — H2" if en else "XAI REAL — H2",
        "REAL GRAD-CAM / SCORE-CAM & DELETION AUC (IDENTICAL n=5)" if en else "GRAD-CAM / SCORE-CAM REALES Y DELETION AUC (n=5 IDÉNTICO)",
        "Trade-off Between Accuracy and Spatial Faithfulness" if en else "Compromiso entre Exactitud y Fidelidad Espacial",
        wm,
    )
    acc_map = {r["model"]: r["accuracy"] for r in fair_data["results"]}
    xai_sorted = sorted(xai_data["xai_metrics"], key=lambda x: x["scorecam_deletion_auc_mean"])
    xai_rows = []
    for x in xai_sorted:
        m = x["model"]
        xai_rows.append([
            m,
            f"{acc_map[m]:.2f}%",
            f"{x['gradcam_deletion_auc_mean']:.4f}",
            f"{x['scorecam_deletion_auc_mean']:.4f}",
        ])
    add_table(
        s, Inches(0.45), Inches(1.85), Inches(6.05), Inches(3.45),
        ["Model" if en else "Modelo", "Acc.", "Grad-CAM (↓)", "Score-CAM (↓)"],
        xai_rows, font_size=12.5, highlight_row=0,
        col_widths=[Inches(1.85), Inches(1.2), Inches(1.5), Inches(1.5)],
    )
    f2 = os.path.join(BASE_DIR, "figura2_explicabilidad_visual_xai_EN.png" if en else "figura2_explicabilidad_visual_xai.png")
    if os.path.exists(f2):
        s.shapes.add_picture(f2, Inches(6.65), Inches(1.85), width=Inches(6.25))

    add_callout(
        s, Inches(0.45), Inches(5.55), Inches(12.45), Inches(1.25),
        "Evidence for H2 (↓ lower Deletion AUC = higher faithfulness)" if en else "Evidencia para H2 (↓ menor Deletion AUC = mayor fidelidad)",
        "ResNet50 leads in accuracy (97.53%) but yields a higher Score-CAM Deletion AUC (0.6161) due to its 7×7 final grid. InceptionV3 achieves the best global balance: 97.37% accuracy and lowest Score-CAM Deletion AUC (0.3926)."
        if en else
        "ResNet50 lidera en exactitud (97.53%) pero presenta mayor Deletion AUC (0.6161) por su grilla final 7×7. InceptionV3 logra el mejor equilibrio global: 97.37% de exactitud y menor Score-CAM Deletion AUC (0.3926).",
        bg=GREEN_SOFT, accent=TEAL, font_size=13.5,
    )

    # -------------------------------------------------------------------------
    # SLIDE 13: WORK PLAN / GANTT CHART
    # -------------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    add_chrome(
        s, 13,
        "7. Work Plan & Milestones" if en else "7. Plan de Trabajo e Hitos",
        "GANTT CHART" if en else "CARTA GANTT",
        "THESIS COMPLETION ROADMAP (OCT 2026 – JUN 2027)" if en else "CRONOGRAMA DE CIERRE DE TESIS (OCT 2026 – JUN 2027)",
        "Work Plan and Remaining Experimental Milestones" if en else "Plan de Trabajo y Próximas Etapas Experimentales",
        wm,
    )
    add_table(
        s, Inches(0.45), Inches(1.85), Inches(12.45), Inches(4.25),
        ["Phase / Milestone" if en else "Etapa / Hito", "Oct–Dec 26", "Jan–Feb 27" if en else "Ene–Feb 27", "Mar–Apr 27" if en else "Mar–Abr 27", "May–Jun 27"],
        [
            ["1. SLR, leakage-free pipelines & 5-CNN SIPaKMeD benchmark" if en else "1. RSL, pipelines sin fuga y benchmark 5 CNN en SIPaKMeD", "Done" if en else "Listo", "", "", ""],
            ["2. Real Grad-CAM/Score-CAM + UCI threshold calibration (RF 75% sens)" if en else "2. Grad-CAM/Score-CAM reales + calibración UCI (RF 75% sens)", "Done" if en else "Listo", "", "", ""],
            ["3. Full-test Deletion/Insertion AUC (95% CI) & ResNet50 layer3 (14×14)" if en else "3. Deletion/Insertion AUC full-test (IC 95%) y ResNet50 layer3 (14×14)", "", "Active" if en else "Activo", "", ""],
            ["4. Slide-grouped splits, cross-dataset (Herlev/RIVA) & Platt calibration" if en else "4. Split por frotis, cruce a Herlev/RIVA y calibración Platt", "", "Prep", "Active" if en else "Activo", ""],
            ["5. OncoPredict AI PyTorch integration, thesis writing & paper submission" if en else "5. Integración PyTorch en OncoPredict AI, tesis final y artículo", "", "", "Prep", "Final"],
        ],
        font_size=12.5, highlight_row=0,
        col_widths=[Inches(6.45), Inches(1.5), Inches(1.5), Inches(1.5), Inches(1.5)],
    )
    add_callout(
        s, Inches(0.45), Inches(6.22), Inches(12.45), Inches(0.68),
        "Tabular Extension Summary (H3)" if en else "Resumen Extensión Tabular (H3)",
        "Out-of-fold Youden calibration lifted RF test sensitivity from 12.5% to 75.0% (p*=0.130); TreeSHAP & Gini matched on Top-5 HPV risk factors (75.6% weight)."
        if en else
        "Calibración Youden en CV subió la sensibilidad de RF de 12.5% a 75.0% (p*=0.130); TreeSHAP y Gini coincidieron en el Top-5 de factores VPH (75.6%).",
        bg=ORANGE_SOFT, accent=ORANGE, font_size=13,
    )

    # -------------------------------------------------------------------------
    # SLIDE 14: QUESTIONS / CLOSING
    # -------------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    set_bg(s, NAVY)
    stripe = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.32), Inches(7.5))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = ORANGE
    stripe.line.fill.background()

    tb = s.shapes.add_textbox(Inches(1.05), Inches(1.75), Inches(11.3), Inches(2.5))
    tf = tb.text_frame
    tf.word_wrap = True
    r1 = tf.paragraphs[0].add_run()
    r1.text = "Thank You — Questions?" if en else "Muchas Gracias — ¿Preguntas?"
    r1.font.size = Pt(48)
    r1.font.bold = True
    r1.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.space_before = Pt(16)
    r2 = p2.add_run()
    r2.text = (
        "Taller de Tesis II — Department of Systems and Computing Engineering (UCN)\n"
        "Repository: https://github.com/j-alexander-acosta/OncoPredict-AI"
        if en else
        "Taller de Tesis II — Departamento de Ingeniería de Sistemas y Computación (UCN)\n"
        "Repositorio: https://github.com/j-alexander-acosta/OncoPredict-AI"
    )
    r2.font.size = Pt(18)
    r2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    tb_ack = s.shapes.add_textbox(Inches(1.05), Inches(5.4), Inches(11.3), Inches(1.2))
    tf = tb_ack.text_frame
    tf.word_wrap = True
    r3 = tf.paragraphs[0].add_run()
    r3.text = "Funding Acknowledgment: " if en else "Agradecimientos: "
    r3.font.size = Pt(14)
    r3.font.bold = True
    r3.font.color.rgb = ORANGE
    r4 = tf.paragraphs[0].add_run()
    r4.text = 'Proyecto "Formación de Capital Humano Avanzado en Inteligencia Artificial para la Revolución Digital de la Región de Antofagasta", BIP 40074839-0.'
    r4.font.size = Pt(14)
    r4.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)

    out_name = "Presentacion_Taller_Tesis_II_EN.pptx" if en else "Presentacion_Taller_Tesis_II_ES.pptx"
    out_path = os.path.join(BASE_DIR, out_name)
    prs.save(out_path)
    print(f"[+] Saved: {out_path} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build_deck("EN")
    build_deck("ES")
