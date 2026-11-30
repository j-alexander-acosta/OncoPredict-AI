"""
Script reproducible para el cálculo exacto, visualización gráfica (300 DPI) y
generación del documento Word formal (estilo UCN / ANID) de 2 ejercicios
aplicados del Teorema de Bayes orientados a la investigación en curso
(OncoPredict AI: Dominio Citológico SIPaKMeD + Extensión Tabular UCI).

Entradas reales del repositorio:
  - tabular_threshold_results.json
  - fair_cnn_sipakmed_results.json
  - fair_xai_sipakmed_metrics.json

Salidas generadas:
  - figura_bayes_cacu_comparativa.png
  - Ejercicios_Teorema_Bayes_CaCu.docx
"""

import os
import json
from fractions import Fraction
import numpy as np

os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib_cache"
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

NAVY = RGBColor(0x14, 0x28, 0x4B)
BLUE = RGBColor(0x1E, 0x4E, 0x79)
DARK = RGBColor(0x22, 0x22, 0x22)
MUTED = RGBColor(0x55, 0x55, 0x55)


# =============================================================================
# 1. EXTRACCIÓN EMPÍRICA Y RESOLUCIÓN BAYESIANA EXACTA
# =============================================================================
def compute_bayesian_exercises():
    with open(os.path.join(BASE_DIR, "tabular_threshold_results.json"), "r", encoding="utf-8") as f:
        tab_data = json.load(f)
    with open(os.path.join(BASE_DIR, "fair_cnn_sipakmed_results.json"), "r", encoding="utf-8") as f:
        cnn_data = json.load(f)
    with open(os.path.join(BASE_DIR, "fair_xai_sipakmed_metrics.json"), "r", encoding="utf-8") as f:
        xai_data = json.load(f)

    rf_entry = next(m for m in tab_data if m["model"] == "Random Forest")["calibrated_oof"]
    tp, fp, tn, fn = rf_entry["tp"], rf_entry["fp"], rf_entry["tn"], rf_entry["fn"]
    n_pos = tp + fn  # 8
    n_neg = tn + fp  # 121
    n_tot = n_pos + n_neg  # 129

    # Ejercicio 1: Bayes binario + actualización secuencial
    p_b_pos = Fraction(n_pos, n_tot)            # 8/129
    p_b_neg = Fraction(n_neg, n_tot)            # 121/129
    se_rf = Fraction(tp, n_pos)                 # 6/8 = 3/4
    sp_rf = Fraction(tn, n_neg)                 # 78/121
    fpr_rf = 1 - sp_rf                          # 43/121
    fnr_rf = 1 - se_rf                          # 2/8 = 1/4

    p_t_pos = se_rf * p_b_pos + fpr_rf * p_b_neg          # 49/129
    p_b_pos_given_t_pos = (se_rf * p_b_pos) / p_t_pos     # 6/49

    p_t_neg = 1 - p_t_pos                                 # 80/129
    p_b_pos_given_t_neg = (fnr_rf * p_b_pos) / p_t_neg    # 2/80 = 1/40
    p_b_neg_given_t_neg = 1 - p_b_pos_given_t_neg         # 39/40

    # Etapa 2: Confirmación citológica con InceptionV3
    inc_entry = next(r for r in cnn_data["results"] if r["model"] == "InceptionV3")
    alex_entry = next(r for r in cnn_data["results"] if r["model"] == "AlexNet")
    xai_map = {x["model"]: x for x in xai_data["xai_metrics"]}

    se_inc = inc_entry["sensitivity"] / 100.0   # 0.9739
    sp_inc = inc_entry["specificity"] / 100.0   # 0.9934
    fpr_inc = round(1.0 - sp_inc, 6)            # 0.0066

    prior2_pos = float(p_b_pos_given_t_pos)
    prior2_neg = 1.0 - prior2_pos
    p_c_pos_given_t_pos = se_inc * prior2_pos + fpr_inc * prior2_neg
    post2_pos = (se_inc * prior2_pos) / p_c_pos_given_t_pos

    # Ejercicio 2: Bayes multiclase (k = 5) bajo Prior Shift hospitalario
    cm_alex = alex_entry["confusion_matrix"]
    cm_inc = inc_entry["confusion_matrix"]
    row_totals = [sum(row) for row in cm_inc]   # [122, 124, 119, 118, 125], sum = 608
    n_sipakmed_test = sum(row_totals)

    # Columna k_idx = 1 corresponde a predicción Y_hat = Koilocytotic
    k_idx = 1
    alex_k_counts = [cm_alex[i][k_idx] for i in range(5)]  # [4, 114, 2, 0, 1]
    inc_k_counts = [cm_inc[i][k_idx] for i in range(5)]    # [3, 116, 2, 0, 0]

    lik_alex = [Fraction(alex_k_counts[i], row_totals[i]) for i in range(5)]
    lik_inc = [Fraction(inc_k_counts[i], row_totals[i]) for i in range(5)]

    priors_bench = [Fraction(row_totals[i], n_sipakmed_test) for i in range(5)]
    priors_hosp = [
        Fraction(15, 1000),   # C1: Dyskeratotic (1.5%)
        Fraction(35, 1000),   # C2: Koilocytotic (3.5%)
        Fraction(100, 1000),  # C3: Metaplastic (10.0%)
        Fraction(150, 1000),  # C4: Parabasal (15.0%)
        Fraction(700, 1000),  # C5: Superficial-Intermediate (70.0%)
    ]

    def bayes_multiclass(liks, priors):
        joints = [liks[i] * priors[i] for i in range(5)]
        evidence = sum(joints)
        posts = [joints[i] / evidence for i in range(5)]
        return joints, evidence, posts

    _, ev_alex_bench, post_alex_bench = bayes_multiclass(lik_alex, priors_bench)
    joints_alex_hosp, ev_alex_hosp, post_alex_hosp = bayes_multiclass(lik_alex, priors_hosp)

    _, ev_inc_bench, post_inc_bench = bayes_multiclass(lik_inc, priors_bench)
    joints_inc_hosp, ev_inc_hosp, post_inc_hosp = bayes_multiclass(lik_inc, priors_hosp)

    return {
        "ej1": {
            "n_tot": n_tot,
            "n_pos": n_pos,
            "n_neg": n_neg,
            "threshold_rf": rf_entry["threshold"],
            "p_b_pos": p_b_pos,
            "p_b_neg": p_b_neg,
            "se_rf": se_rf,
            "sp_rf": sp_rf,
            "fpr_rf": fpr_rf,
            "fnr_rf": fnr_rf,
            "p_t_pos": p_t_pos,
            "p_b_pos_given_t_pos": p_b_pos_given_t_pos,
            "p_t_neg": p_t_neg,
            "p_b_pos_given_t_neg": p_b_pos_given_t_neg,
            "p_b_neg_given_t_neg": p_b_neg_given_t_neg,
            "se_inc": se_inc,
            "sp_inc": sp_inc,
            "fpr_inc": fpr_inc,
            "p_c_pos_given_t_pos": p_c_pos_given_t_pos,
            "post2_pos": post2_pos,
        },
        "ej2": {
            "class_names": [
                "C1: Dyskeratotic",
                "C2: Koilocytotic",
                "C3: Metaplastic",
                "C4: Parabasal",
                "C5: Superf.-Interm.",
            ],
            "row_totals": row_totals,
            "alex_acc": alex_entry["accuracy"],
            "inc_acc": inc_entry["accuracy"],
            "alex_scorecam": xai_map["AlexNet"]["scorecam_deletion_auc_mean"],
            "inc_scorecam": xai_map["InceptionV3"]["scorecam_deletion_auc_mean"],
            "alex_k_counts": alex_k_counts,
            "inc_k_counts": inc_k_counts,
            "lik_alex": lik_alex,
            "lik_inc": lik_inc,
            "priors_bench": priors_bench,
            "priors_hosp": priors_hosp,
            "joints_alex_hosp": joints_alex_hosp,
            "ev_alex_hosp": ev_alex_hosp,
            "post_alex_bench": post_alex_bench,
            "post_alex_hosp": post_alex_hosp,
            "joints_inc_hosp": joints_inc_hosp,
            "ev_inc_hosp": ev_inc_hosp,
            "post_inc_bench": post_inc_bench,
            "post_inc_hosp": post_inc_hosp,
        },
    }


# =============================================================================
# 2. GENERACIÓN DE FIGURA COMPARATIVA A PRIORI VS. A POSTERIORI (300 DPI)
# =============================================================================
def generate_figure(res, out_path):
    ej1 = res["ej1"]
    ej2 = res["ej2"]

    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.8), dpi=300)

    # --- Panel (a): Evolución de P(B+) en Ejercicio 1 ---
    stages = [
        "Riesgo post-descarte\nP(B+ | T−)\n[RF negativo]",
        "Prevalencia a priori\nP(B+)\n[Cohorte UCI]",
        "Posteriori Etapa 1\nP(B+ | T+)\n[RF p*=0.130]",
        "Posteriori Etapa 2\nP(B+ | T+, C+)\n[+ InceptionV3]",
    ]
    vals_ej1 = [
        float(ej1["p_b_pos_given_t_neg"]) * 100,
        float(ej1["p_b_pos"]) * 100,
        float(ej1["p_b_pos_given_t_pos"]) * 100,
        ej1["post2_pos"] * 100,
    ]
    colors_ej1 = ["#2b8cbe", "#7b8a97", "#e68619", "#14284b"]

    bars_a = axes[0].bar(stages, vals_ej1, color=colors_ej1, edgecolor="#1f1f1f", width=0.56, alpha=0.92)
    axes[0].axhline(float(ej1["p_b_pos"]) * 100, color="#7b8a97", linestyle="--", linewidth=1.1, label="Prevalencia base (6.20%)")
    for bar, v in zip(bars_a, vals_ej1):
        axes[0].text(
            bar.get_x() + bar.get_width() / 2,
            v + 2.0,
            f"{v:.2f}%",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
            color="#14284b",
        )

    axes[0].set_ylim(0, 108)
    axes[0].set_ylabel("Probabilidad de Biopsia Positiva P(B+) [%]", fontsize=10, fontweight="bold")
    axes[0].set_title(
        "(a) Ejercicio 1: Actualización Bayesiana Secuencial\nFlujo Multimodal Tabular (UCI) → Citológico (InceptionV3)",
        fontsize=10.5,
        fontweight="bold",
        color="#14284b",
        pad=10,
    )
    axes[0].grid(axis="y", linestyle=":", alpha=0.55)
    axes[0].legend(loc="upper left", fontsize=8.8, frameon=True)
    axes[0].tick_params(axis="x", labelsize=8.6)

    # --- Panel (b): Distribución A Priori vs. A Posteriori Multiclase (Ejercicio 2) ---
    x = np.arange(5)
    w = 0.26
    prior_h = [float(p) * 100 for p in ej2["priors_hosp"]]
    post_alex = [float(p) * 100 for p in ej2["post_alex_hosp"]]
    post_inc = [float(p) * 100 for p in ej2["post_inc_hosp"]]

    b_pr = axes[1].bar(x - w, prior_h, w, label="A priori Hospitalario P(Ci)", color="#94a3b8", edgecolor="#1f1f1f", alpha=0.9)
    b_al = axes[1].bar(x, post_alex, w, label="Posteriori AlexNet P(Ci | Ŷ=K)", color="#d95f02", edgecolor="#1f1f1f", alpha=0.9)
    b_in = axes[1].bar(x + w, post_inc, w, label="Posteriori InceptionV3 P(Ci | Ŷ=K)", color="#1b7837", edgecolor="#1f1f1f", alpha=0.9)

    for bars in [b_pr, b_al, b_in]:
        for bar in bars:
            h = bar.get_height()
            if h >= 0.8:
                axes[1].text(
                    bar.get_x() + bar.get_width() / 2,
                    h + 1.4,
                    f"{h:.1f}%",
                    ha="center",
                    va="bottom",
                    fontsize=7.8,
                    fontweight="bold",
                )

    axes[1].set_xticks(x)
    axes[1].set_xticklabels(ej2["class_names"], fontsize=8.5, rotation=12, ha="right")
    axes[1].set_ylim(0, 108)
    axes[1].set_ylabel("Probabilidad por Clase Morfológica [%]", fontsize=10, fontweight="bold")
    axes[1].set_title(
        "(b) Ejercicio 2: Bayes Multiclase bajo Prior Shift Hospitalario\nAlerta Koilocítica (Ŷ = Koilocytotic): AlexNet vs. InceptionV3",
        fontsize=10.5,
        fontweight="bold",
        color="#14284b",
        pad=10,
    )
    axes[1].grid(axis="y", linestyle=":", alpha=0.55)
    axes[1].legend(loc="upper right", fontsize=8.5, frameon=True)

    plt.tight_layout()
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"[+] Figura guardada en: {out_path}")


# =============================================================================
# 3. CONSTRUCCIÓN DEL DOCUMENTO WORD FORMAL (ESTILO UCN / ANID)
# =============================================================================
def shade_cell(cell, fill_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def add_banner(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Arial"
    r.font.size = Pt(12)
    r.font.color.rgb = NAVY
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="10" w:space="3" w:color="14284B"/></w:pBdr>'
    )
    p._p.get_or_add_pPr().append(pBdr)


def add_h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Arial"
    r.font.size = Pt(10.5)
    r.font.color.rgb = BLUE


def add_formula_box(doc, formula_text):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.rows[0].cells[0]
    cell.width = Inches(6.7)
    shade_cell(cell, "F4F7FA")
    tcBdr = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:left w:val="single" w:sz="16" w:space="0" w:color="1E4E79"/>'
        f'<w:top w:val="none"/><w:right w:val="none"/><w:bottom w:val="none"/>'
        f'</w:tcBorders>'
    )
    cell._tc.get_or_add_tcPr().append(tcBdr)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(formula_text)
    r.bold = True
    r.font.name = "Cambria Math"
    r.font.size = Pt(10)
    r.font.color.rgb = NAVY

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(2)


def add_bullet(doc, lead, body):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.12
    if lead:
        r1 = p.add_run(lead)
        r1.bold = True
        r1.font.name = "Arial"
        r1.font.size = Pt(9.8)
    r2 = p.add_run(body)
    r2.font.name = "Arial"
    r2.font.size = Pt(9.8)


def add_styled_table(doc, headers, rows, caption=None, highlight_row=None):
    if caption:
        pc = doc.add_paragraph()
        pc.paragraph_format.space_before = Pt(5)
        pc.paragraph_format.space_after = Pt(2)
        pc.paragraph_format.keep_with_next = True
        rc = pc.add_run(caption)
        rc.bold = True
        rc.font.name = "Arial"
        rc.font.size = Pt(9)
        rc.font.color.rgb = NAVY

    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.style = "Table Grid"

    for i, h in enumerate(headers):
        cell = tbl.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i > 0 else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(str(h))
        r.bold = True
        r.font.name = "Arial"
        r.font.size = Pt(8.8)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shade_cell(cell, "14284B")

    for r_idx, row in enumerate(rows):
        bg = (
            "E6F4EA"
            if (highlight_row is not None and r_idx == highlight_row)
            else ("F4F7FA" if r_idx % 2 == 1 else "FFFFFF")
        )
        for c_idx, val in enumerate(row):
            cell = tbl.rows[r_idx + 1].cells[c_idx]
            cell.text = ""
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx > 0 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(str(val))
            r.font.name = "Arial"
            r.font.size = Pt(8.8)
            if c_idx == 0 or (highlight_row is not None and r_idx == highlight_row):
                r.bold = True
            shade_cell(cell, bg)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(3)


def generate_word_doc(res, fig_path, out_docx):
    ej1 = res["ej1"]
    ej2 = res["ej2"]

    doc = Document()
    for section in doc.sections:
        section.page_width = Inches(8.5)
        section.page_height = Inches(11.0)
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.8)
        section.right_margin = Inches(0.8)

    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(10)
    normal.font.color.rgb = DARK
    normal.paragraph_format.space_after = Pt(4.5)
    normal.paragraph_format.line_spacing = 1.14

    # Encabezado institucional
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.space_after = Pt(2)
    r_inst = p_inst.add_run(
        "UNIVERSIDAD CATÓLICA DEL NORTE — FACULTAD DE INGENIERÍA Y CIENCIAS GEOLÓGICAS\n"
        "Departamento de Ingeniería de Sistemas y Computación (DISC)"
    )
    r_inst.bold = True
    r_inst.font.size = Pt(9.5)
    r_inst.font.color.rgb = NAVY

    add_banner(doc, "EJERCICIOS APLICADOS DEL TEOREMA DE BAYES ORIENTADOS A LA INVESTIGACIÓN EN CURSO")

    # Tabla de metadatos del proyecto
    meta_tbl = doc.add_table(rows=3, cols=2)
    meta_tbl.style = "Table Grid"
    meta_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_rows = [
        ("Investigación en Curso:", "Evaluación del Compromiso entre Rendimiento Predictivo y Explicabilidad en el Tamizaje de Cáncer Cervicouterino (OncoPredict AI)"),
        ("Investigador / Supervisor:", "Jacinto Alexander Acosta Zambrano  |  Prof. Guía: Dr. Claudio Meneses Villegas"),
        ("Fuentes de Datos Reales:", "Extensión Clínica Tabular UCI (prueba aislada n = 129) y Dominio Citológico Principal SIPaKMeD CROPPED (prueba aislada n = 608)"),
    ]
    for idx, (k, v) in enumerate(meta_rows):
        c0, c1 = meta_tbl.rows[idx].cells[0], meta_tbl.rows[idx].cells[1]
        c0.width = Inches(2.0)
        c1.width = Inches(4.9)
        shade_cell(c0, "F1F5F9")
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(2)
        rk = p0.add_run(k)
        rk.bold = True
        rk.font.size = Pt(9)
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(2)
        rv = p1.add_run(v)
        rv.font.size = Pt(9)

    doc.add_paragraph().paragraph_format.space_after = Pt(3)

    # =========================================================================
    # EJERCICIO 1
    # =========================================================================
    add_banner(doc, "EJERCICIO 1: Inferencia Bayesiana Binaria y Actualización Secuencial Multimodal (UCI → Citología CNN)")

    add_h2(doc, "1.1. Propuesta (Enunciado del Ejercicio)")
    doc.add_paragraph(
        "En la extensión clínica tabular de OncoPredict AI sobre el conjunto UCI Cervical Cancer Risk Factors "
        "(eliminando exámenes diagnósticos concurrentes para evitar fuga de datos), la partición aislada de "
        "prueba (n = 129 pacientes) contiene 8 casos confirmados por biopsia (B+) y 121 biopsias negativas (B−), "
        "lo que refleja una prevalencia base de P(B+) = 8/129 ≈ 6.20% (razón de desbalance 15.1:1). "
        "Al calibrar fuera de muestra el umbral del clasificador Random Forest a p* = 0.130 mediante el índice "
        "de Youden en validación cruzada estratificada de 5 pliegues, el modelo alcanzó en prueba una sensibilidad "
        "P(T+ | B+) = 6/8 = 75.00% y una especificidad P(T− | B−) = 78/121 ≈ 64.46%."
    )
    doc.add_paragraph(
        "Para controlar los falsos positivos del triaje primario sin sacrificar sensibilidad, se plantea un "
        "protocolo secuencial de dos etapas en OncoPredict AI: toda paciente con alerta tabular positiva (T+) "
        "es derivada en segunda etapa al módulo citológico digital basado en InceptionV3 (arquitectura con mejor "
        "equilibrio rendimiento–fidelidad espacial en SIPaKMeD, Score-CAM Deletion AUC = 0.3926), caracterizada "
        "por una sensibilidad macro P(C+ | B+) = 0.9739 (97.39%) y especificidad macro P(C− | B−) = 0.9934 "
        "(99.34%), asumiendo independencia condicional dado el estado real de biopsia."
    )
    add_bullet(doc, "(a) ", "Determine la probabilidad a posteriori P(B+ | T+) de biopsia positiva ante una alerta positiva del módulo clínico tabular (Valor Predictivo Positivo de la Etapa 1).")
    add_bullet(doc, "(b) ", "Calcule la probabilidad residual de lesión oculta P(B+ | T−) y el Valor Predictivo Negativo P(B− | T−) cuando el modelo tabular clasifica a la paciente como bajo riesgo (T−).")
    add_bullet(doc, "(c) ", "Aplique actualización bayesiana secuencial para determinar la probabilidad a posteriori final P(B+ | T+, C+) si la paciente derivada obtiene también un resultado citológico positivo (C+) en InceptionV3.")

    add_h2(doc, "1.2. Resolución Paso a Paso")
    add_bullet(doc, "Probabilidades a priori (cohorte UCI): ", "P(B+) = 8/129 ≈ 0.062016 (6.20%)  y  P(B−) = 121/129 ≈ 0.937984 (93.80%).")
    add_bullet(doc, "Tasas del módulo tabular (Random Forest, p* = 0.130): ", "P(T+ | B+) = 6/8 = 0.7500;  P(T− | B+) = 2/8 = 0.2500;  P(T− | B−) = 78/121 ≈ 0.644628;  P(T+ | B−) = 43/121 ≈ 0.355372.")

    doc.add_paragraph("Inciso (a) — Probabilidad total de alerta positiva P(T+) y probabilidad a posteriori P(B+ | T+):")
    add_formula_box(
        doc,
        "P(T+) = P(T+ | B+)·P(B+) + P(T+ | B−)·P(B−) = (6/8)(8/129) + (43/121)(121/129) = 49/129 ≈ 0.379845 (37.98%)\n"
        "P(B+ | T+) = [P(T+ | B+)·P(B+)] / P(T+) = (6/129) / (49/129) = 6/49 ≈ 0.122449  (12.24%)",
    )

    doc.add_paragraph("Inciso (b) — Riesgo residual ante resultado negativo P(B+ | T−) y Valor Predictivo Negativo P(B− | T−):")
    add_formula_box(
        doc,
        "P(T−) = 1 − P(T+) = 1 − 49/129 = 80/129 ≈ 0.620155 (62.02%)\n"
        "P(B+ | T−) = [P(T− | B+)·P(B+)] / P(T−) = (2/129) / (80/129) = 2/80 = 0.025000  (2.50%)\n"
        "VPN = P(B− | T−) = 1 − 0.025000 = 39/40 = 0.975000  (97.50%)",
    )

    doc.add_paragraph(
        "Inciso (c) — Actualización Bayesiana Secuencial en Etapa 2 (InceptionV3): "
        "La probabilidad a posteriori tras T+ se convierte en la nueva probabilidad a priori P₁(B+) = 6/49 ≈ 0.122449 "
        "y P₁(B−) = 43/49 ≈ 0.877551, con P(C+ | B+) = 0.9739 y P(C+ | B−) = 1 − 0.9934 = 0.0066:"
    )
    add_formula_box(
        doc,
        "P(C+ | T+) = (0.9739)(6/49) + (0.0066)(43/49) = 0.119253 + 0.005792 = 0.125045 (12.50%)\n"
        "P(B+ | T+, C+) = [P(C+ | B+)·P₁(B+)] / P(C+ | T+) = 0.119253 / 0.125045 ≈ 0.953682  (95.37%)",
    )

    add_styled_table(
        doc,
        ["Etapa del Flujo Clínico", "Evidencia Observada", "Fracción Exacta / Cálculo", "Probabilidad de Biopsia Positiva", "Rol Clínico en OncoPredict AI"],
        [
            ["Línea base poblacional", "Sin prueba previa", "8 / 129", "6.20%", "Prevalencia a priori (desbalance 15.1:1)"],
            ["Etapa 1 (RF p* = 0.130)", "Alerta negativa (T−)", "2 / 80", "2.50% (VPN = 97.50%)", "Filtro primario seguro de descarte"],
            ["Etapa 1 (RF p* = 0.130)", "Alerta positiva (T+)", "6 / 49", "12.24%", "Triaje sensible (requiere confirmación)"],
            ["Etapa 2 (+ InceptionV3)", "Doble positividad (T+, C+)", "0.119253 / 0.125045", "95.37%", "Alta certeza para derivación a colposcopia/biopsia"],
        ],
        caption="Tabla 1. Síntesis de la evolución de probabilidades a priori y a posteriori en el Ejercicio 1.",
        highlight_row=3,
    )

    # =========================================================================
    # EJERCICIO 2
    # =========================================================================
    add_banner(doc, "EJERCICIO 2: Teorema de Bayes Multiclase (k = 5) bajo Cambio de Distribución A Priori (SIPaKMeD → Hospital)")

    add_h2(doc, "2.1. Propuesta (Enunciado del Ejercicio)")
    doc.add_paragraph(
        "En el dominio citológico principal (SIPaKMeD CROPPED, prueba aislada n = 608), cada célula pertenece a "
        "una de k = 5 categorías morfológicas mutuamente excluyentes y exhaustivas: C₁ (Dyskeratotic, n₁ = 122), "
        "C₂ (Koilocytotic, n₂ = 124), C₃ (Metaplastic, n₃ = 119), C₄ (Parabasal, n₄ = 118) y C₅ "
        "(Superficial-Intermediate, n₅ = 125). De las matrices de confusión empíricas obtenidas bajo protocolo "
        "unificado en PyTorch, las verosimilitudes condicionales P(Ŷ = K | Cᵢ) de que AlexNet (exactitud 96.71%) "
        "e InceptionV3 (exactitud 97.37%) clasifiquen una célula como Koilocytotic (Ŷ = K) son: "
        "en AlexNet [4/122, 114/124, 2/119, 0/118, 1/125] y en InceptionV3 [3/122, 116/124, 2/119, 0/118, 0/125]."
    )
    doc.add_paragraph(
        "Mientras el benchmark SIPaKMeD está balanceado (~20% por clase), en un laboratorio hospitalario real de "
        "tamizaje cervical (Objetivo Específico 5 — cambio de dominio) la distribución celular a priori está "
        "fuertemente concentrada en epitelio normal: P(C₁) = 0.015 (1.5%), P(C₂) = 0.035 (3.5%), P(C₃) = 0.100 "
        "(10.0%), P(C₄) = 0.150 (15.0%) y P(C₅) = 0.700 (70.0%). Aplicando el Teorema de Bayes Generalizado:"
    )
    add_bullet(doc, "(a) ", "Calcule la distribución completa a posteriori P(Cᵢ | Ŷ_Alex = K) en rutina hospitalaria para AlexNet y determine qué porcentaje de las alertas koilocíticas corresponde en realidad a células normales Superficial-Intermediate (C₅).")
    add_bullet(doc, "(b) ", "Calcule la distribución a posteriori P(Cᵢ | Ŷ_Inc = K) para InceptionV3 en el mismo entorno hospitalario, compare la probabilidad conjunta de patología epitelial P(C₁ ∪ C₂ | Ŷ = K) frente a AlexNet y vincule el hallazgo con la auditoría visual mediante Score-CAM.")

    add_h2(doc, "2.2. Resolución Paso a Paso")
    add_formula_box(
        doc,
        "Teorema de Bayes Generalizado (k = 5):   P(Cᵢ | Ŷ = K) = [P(Ŷ = K | Cᵢ)·P(Cᵢ)] / Σⱼ₌₁⁵ P(Ŷ = K | Cⱼ)·P(Cⱼ)",
    )

    doc.add_paragraph("Inciso (a) — Probabilidades conjuntas, evidencia marginal y distribución a posteriori en AlexNet:")
    add_formula_box(
        doc,
        "P(Ŷ_Alex = K) = (4/122)(0.015) + (114/124)(0.035) + (2/119)(0.100) + (0)(0.150) + (1/125)(0.700)\n"
        "P(Ŷ_Alex = K) = 0.000492 + 0.032177 + 0.001681 + 0 + 0.005600 = 0.039950  (3.995%)\n"
        "⇒ P(C₂ | Ŷ_Alex=K) = 0.032177 / 0.039950 = 80.54%   |   P(C₅ | Ŷ_Alex=K) = 0.005600 / 0.039950 = 14.02%",
    )

    doc.add_paragraph("Inciso (b) — Probabilidades conjuntas, evidencia marginal y distribución a posteriori en InceptionV3:")
    add_formula_box(
        doc,
        "P(Ŷ_Inc = K) = (3/122)(0.015) + (116/124)(0.035) + (2/119)(0.100) + 0 + 0 = 0.034791  (3.479%)\n"
        "⇒ P(C₂ | Ŷ_Inc=K) = 0.032742 / 0.034791 = 94.11%   |   P(C₅ | Ŷ_Inc=K) = 0.00%\n"
        "Patología conjunta P(C₁ ∪ C₂ | Ŷ=K):   InceptionV3 = 95.17%   vs.   AlexNet = 81.78%",
    )

    ej2_rows = []
    for i in range(5):
        ej2_rows.append([
            ej2["class_names"][i],
            f"{float(ej2['priors_bench'][i])*100:.2f}%",
            f"{float(ej2['priors_hosp'][i])*100:.1f}%",
            f"{ej2['alex_k_counts'][i]}/{ej2['row_totals'][i]} ({float(ej2['lik_alex'][i]):.4f})",
            f"{float(ej2['post_alex_hosp'][i])*100:.2f}%",
            f"{ej2['inc_k_counts'][i]}/{ej2['row_totals'][i]} ({float(ej2['lik_inc'][i]):.4f})",
            f"{float(ej2['post_inc_hosp'][i])*100:.2f}%",
        ])

    add_styled_table(
        doc,
        [
            "Clase Celular Cᵢ",
            "Prior SIPaKMeD",
            "Prior Hospital",
            "Verosim. AlexNet",
            "Post. AlexNet",
            "Verosim. InceptionV3",
            "Post. InceptionV3",
        ],
        ej2_rows,
        caption="Tabla 2. Comparación bayesiana multiclase bajo cambio de distribución a priori (SIPaKMeD → Entorno Hospitalario).",
        highlight_row=1,
    )

    doc.add_paragraph(
        f"Interpretación Investigativa y Vínculo con XAI: En el benchmark balanceado, la brecha de exactitud entre "
        f"InceptionV3 ({ej2['inc_acc']:.2f}%) y AlexNet ({ej2['alex_acc']:.2f}%) es de apenas +0.66 pp; sin embargo, "
        f"bajo Prior Shift hospitalario el Teorema de Bayes revela una ventaja de +13.57 pp en certeza koilocítica "
        f"a posteriori (94.11% vs. 80.54%), eliminando el 14.02% de falsas alarmas sobre células normales C₅. "
        f"Para el 4.83% residual de confusión con células Metaplastic benignas (C₃), la superior fidelidad espacial "
        f"de InceptionV3 (Score-CAM Deletion AUC = {ej2['inc_scorecam']:.4f} frente a {ej2['alex_scorecam']:.4f} en AlexNet) "
        f"permite auditar visualmente si la red focalizó un halo perinuclear patológico o bordes citoplasmáticos reactivos."
    )

    # Inserción de figura comparativa
    if os.path.exists(fig_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(6)
        p_img.paragraph_format.space_after = Pt(2)
        p_img.paragraph_format.keep_with_next = True
        p_img.add_run().add_picture(fig_path, width=Inches(6.75))

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_after = Pt(4)
        rc = p_cap.add_run(
            "Figura 1. Síntesis gráfica de inferencia bayesiana en OncoPredict AI: (a) actualización secuencial "
            "de P(B+) en el flujo bimodal UCI → InceptionV3; (b) distribuciones a priori vs. a posteriori multiclase "
            "bajo cambio de dominio hospitalario para alertas koilocíticas."
        )
        rc.italic = True
        rc.font.size = Pt(8.5)
        rc.font.color.rgb = MUTED

    doc.save(out_docx)
    print(f"[+] Documento Word guardado en: {out_docx}")


def main():
    res = compute_bayesian_exercises()
    fig_path = os.path.join(BASE_DIR, "figura_bayes_cacu_comparativa.png")
    out_docx = os.path.join(BASE_DIR, "Ejercicios_Teorema_Bayes_CaCu.docx")

    generate_figure(res, fig_path)
    generate_word_doc(res, fig_path, out_docx)

    ej1 = res["ej1"]
    ej2 = res["ej2"]
    print("\n=== RESUMEN DE VERIFICACIÓN MATEMÁTICA ===")
    print(f"Ej.1 (a) P(B+ | T+)       = {ej1['p_b_pos_given_t_pos']} ({float(ej1['p_b_pos_given_t_pos'])*100:.2f}%)")
    print(f"Ej.1 (b) P(B+ | T-)       = {ej1['p_b_pos_given_t_neg']} ({float(ej1['p_b_pos_given_t_neg'])*100:.2f}%), VPN = {float(ej1['p_b_neg_given_t_neg'])*100:.2f}%")
    print(f"Ej.1 (c) P(B+ | T+, C+)   = {ej1['post2_pos']*100:.2f}%")
    print(f"Ej.2 (a) AlexNet Post C2  = {float(ej2['post_alex_hosp'][1])*100:.2f}%, Falsa alarma C5 = {float(ej2['post_alex_hosp'][4])*100:.2f}%")
    print(f"Ej.2 (b) IncepV3 Post C2  = {float(ej2['post_inc_hosp'][1])*100:.2f}%, Patología C1∪C2 = {(float(ej2['post_inc_hosp'][0])+float(ej2['post_inc_hosp'][1]))*100:.2f}%")


if __name__ == "__main__":
    main()
