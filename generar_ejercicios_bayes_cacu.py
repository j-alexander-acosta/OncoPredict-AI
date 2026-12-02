"""
Genera la versión sencilla, didáctica y orientada a pacientes que asisten a
examen médico de los 2 ejercicios del Teorema de Bayes para tamizaje de cáncer
cervicouterino (casos de Falso Positivo y Falso Negativo).

Salidas generadas:
  - figura_bayes_cacu_comparativa.png
  - Ejercicios_Teorema_Bayes_CaCu.docx
"""

import os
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


def compute_simple_exercises():
    # Ejercicio 1: 1.000 mujeres, prevalencia 6%, sensibilidad 80%, falso positivo 15%
    n1 = 1000
    p_c1 = 0.06
    p_s1 = 0.94
    p_pos_c1 = 0.80
    p_pos_s1 = 0.15

    enfermas1 = round(n1 * p_c1)                 # 60
    sanas1 = round(n1 * p_s1)                    # 940
    vp1 = round(enfermas1 * p_pos_c1)            # 48 (tienen cáncer y salen +)
    fp1 = round(sanas1 * p_pos_s1)               # 141 (NO tienen cáncer pero salen +)
    tot_pos1 = vp1 + fp1                         # 189

    p_pos1 = p_pos_c1 * p_c1 + p_pos_s1 * p_s1   # 0.189
    p_c_given_pos1 = (p_pos_c1 * p_c1) / p_pos1  # 48/189 = 25.40%
    p_s_given_pos1 = (p_pos_s1 * p_s1) / p_pos1  # 141/189 = 74.60% (Falso Positivo)

    # Ejercicio 2: 2.000 mujeres, prevalencia 10%, falso negativo 25%, especificidad 95%
    n2 = 2000
    p_c2 = 0.10
    p_s2 = 0.90
    p_neg_c2 = 0.25
    p_neg_s2 = 0.95

    enfermas2 = round(n2 * p_c2)                 # 200
    sanas2 = round(n2 * p_s2)                    # 1800
    fn2 = round(enfermas2 * p_neg_c2)            # 50 (tienen cáncer pero salen - : Falso Negativo)
    vn2 = round(sanas2 * p_neg_s2)               # 1710 (sanas y salen -)
    tot_neg2 = fn2 + vn2                         # 1760

    p_neg2 = p_neg_c2 * p_c2 + p_neg_s2 * p_s2   # 0.880
    p_c_given_neg2 = (p_neg_c2 * p_c2) / p_neg2  # 50/1760 = 2.84% (Falso Negativo)
    p_s_given_neg2 = (p_neg_s2 * p_s2) / p_neg2  # 1710/1760 = 97.16%

    return {
        "ej1": {
            "n": n1, "enfermas": enfermas1, "sanas": sanas1,
            "vp": vp1, "fp": fp1, "tot_pos": tot_pos1,
            "p_pos": p_pos1,
            "p_cancer_pos": p_c_given_pos1,
            "p_falso_pos": p_s_given_pos1,
        },
        "ej2": {
            "n": n2, "enfermas": enfermas2, "sanas": sanas2,
            "fn": fn2, "vn": vn2, "tot_neg": tot_neg2,
            "p_neg": p_neg2,
            "p_falso_neg": p_c_given_neg2,
            "p_sana_neg": p_s_given_neg2,
        },
    }


def generate_figure(res, out_path):
    ej1 = res["ej1"]
    ej2 = res["ej2"]

    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, axes = plt.subplots(1, 2, figsize=(13.8, 5.5), dpi=300)

    # Panel (a): Ejercicio 1 - Desglose de las 189 mujeres con examen POSITIVO
    labels_1 = [
        f"Realmente TIENEN cáncer\n({ej1['vp']} de {ej1['tot_pos']} mujeres)",
        f"FALSO POSITIVO: Sanas\npero salieron positivas\n({ej1['fp']} de {ej1['tot_pos']} mujeres)",
    ]
    vals_1 = [ej1["p_cancer_pos"] * 100, ej1["p_falso_pos"] * 100]
    cols_1 = ["#1b7837", "#e66101"]

    bars1 = axes[0].bar(labels_1, vals_1, color=cols_1, edgecolor="#1f1f1f", width=0.50, alpha=0.92)
    for bar, v, cnt in zip(bars1, vals_1, [ej1["vp"], ej1["fp"]]):
        axes[0].text(
            bar.get_x() + bar.get_width() / 2,
            v + 2.2,
            f"{v:.2f}%\n({cnt} pacientes)",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
            color="#14284b",
        )
    axes[0].set_ylim(0, 95)
    axes[0].set_ylabel("Probabilidad (Teorema de Bayes) [%]", fontsize=10, fontweight="bold")
    axes[0].set_title(
        "(a) Ejercicio 1: Examen POSITIVO en 1.000 mujeres\n¿Cuántas tienen cáncer real vs. Falso Positivo?",
        fontsize=10.5,
        fontweight="bold",
        color="#14284b",
        pad=10,
    )
    axes[0].grid(axis="y", linestyle=":", alpha=0.55)

    # Panel (b): Ejercicio 2 - Desglose de las 1.760 mujeres con examen NEGATIVO
    labels_2 = [
        f"FALSO NEGATIVO: Salen sanas\npero SÍ tienen cáncer\n({ej2['fn']} de {ej2['tot_neg']} mujeres)",
        f"Realmente SANAS\n({ej2['vn']} de {ej2['tot_neg']} mujeres)",
    ]
    vals_2 = [ej2["p_falso_neg"] * 100, ej2["p_sana_neg"] * 100]
    cols_2 = ["#d73027", "#2b8cbe"]

    bars2 = axes[1].bar(labels_2, vals_2, color=cols_2, edgecolor="#1f1f1f", width=0.50, alpha=0.92)
    for bar, v, cnt in zip(bars2, vals_2, [ej2["fn"], ej2["vn"]]):
        axes[1].text(
            bar.get_x() + bar.get_width() / 2,
            v + 2.2,
            f"{v:.2f}%\n({cnt} pacientes)",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
            color="#14284b",
        )
    axes[1].set_ylim(0, 114)
    axes[1].set_ylabel("Probabilidad (Teorema de Bayes) [%]", fontsize=10, fontweight="bold")
    axes[1].set_title(
        "(b) Ejercicio 2: Examen NEGATIVO en 2.000 mujeres\n¿Cuántas son Falso Negativo (cáncer oculto) vs. Sanas?",
        fontsize=10.5,
        fontweight="bold",
        color="#14284b",
        pad=10,
    )
    axes[1].grid(axis="y", linestyle=":", alpha=0.55)

    plt.tight_layout()
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"[+] Figura guardada en: {out_path}")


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
    r.font.size = Pt(11.5)
    r.font.color.rgb = NAVY
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="10" w:space="3" w:color="14284B"/></w:pBdr>'
    )
    p._p.get_or_add_pPr().append(pBdr)


def add_h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(7)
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
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shade_cell(cell, "14284B")

    for r_idx, row in enumerate(rows):
        bg = (
            "FFF3CD"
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
            r.font.size = Pt(9)
            if c_idx == 0 or (highlight_row is not None and r_idx == highlight_row):
                r.bold = True
            shade_cell(cell, bg)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(3)


def generate_word_doc(res, fig_path, out_docx):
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

    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.space_after = Pt(3)
    r_inst = p_inst.add_run(
        "UNIVERSIDAD CATÓLICA DEL NORTE — DEPARTAMENTO DE INGENIERÍA DE SISTEMAS Y COMPUTACIÓN\n"
        "Investigación en Curso: Detección y Tamizaje de Cáncer Cervicouterino"
    )
    r_inst.bold = True
    r_inst.font.size = Pt(9.5)
    r_inst.font.color.rgb = NAVY

    add_banner(doc, "EJERCICIOS DEL TEOREMA DE BAYES APLICADOS AL EXAMEN MÉDICO DE CÁNCER")

    doc.add_paragraph(
        "A continuación se desarrollan dos ejercicios prácticos con el Teorema de Bayes orientados a la cantidad "
        "de pacientes que asisten a un examen médico de detección de cáncer cervicouterino, analizando tanto el "
        "caso de Falso Positivo (no tiene cáncer, pero aparece como si lo tuviera) como el caso de Falso Negativo "
        "(aparentemente no tiene cáncer en el examen, pero en realidad sí lo tiene)."
    )

    # =========================================================================
    # EJERCICIO 1: FALSO POSITIVO
    # =========================================================================
    add_banner(doc, "EJERCICIO 1: Caso de Falso Positivo (No tiene cáncer, pero el examen sale positivo)")

    add_h2(doc, "1.1. Propuesta (Enunciado)")
    doc.add_paragraph(
        "A un centro médico asisten 1.000 mujeres para realizarse un examen preventivo de detección de cáncer "
        "cervicouterino. Según las estadísticas clínicas del estudio, el 6% de las pacientes que acuden realmente "
        "tiene cáncer (60 mujeres), mientras que el 94% restante está sana (940 mujeres)."
    )
    doc.add_paragraph(
        "Cuando una mujer sí tiene cáncer, el examen acierta dando resultado positivo el 80% de las veces. Sin "
        "embargo, cuando una mujer está sana (no tiene cáncer), el examen se equivoca un 15% de las veces dando "
        "positivo por error (falso positivo). Si una paciente va al examen médico y su resultado sale positivo:"
    )
    add_bullet(doc, "(a) ", "¿Cuántas mujeres de las 1.000 reciben un resultado positivo en total?")
    add_bullet(doc, "(b) ", "Aplicando el Teorema de Bayes, ¿cuál es la probabilidad de que realmente SÍ tenga cáncer?")
    add_bullet(doc, "(c) ", "¿Cuál es la probabilidad de que sea un Falso Positivo (que NO tenga cáncer aunque el examen indique que sí)?")

    add_h2(doc, "1.2. Resolución Paso a Paso")
    add_bullet(doc, "Eventos y probabilidades base: ", "C = Tiene cáncer, P(C) = 0.06 (60 mujeres);   S = Está sana, P(S) = 0.94 (940 mujeres).")
    add_bullet(doc, "Comportamiento del examen: ", "P(+ | C) = 0.80  (0.80 × 60 = 48 enfermas detectadas)   y   P(+ | S) = 0.15  (0.15 × 940 = 141 sanas con falso positivo).")

    doc.add_paragraph("Inciso (a) — Total de pacientes con resultado positivo y Probabilidad Total P(+):")
    add_formula_box(
        doc,
        "En personas:  48 (enfermas reales) + 141 (sanas con falso positivo) = 189 mujeres con examen positivo\n"
        "P(+) = P(+ | C)·P(C) + P(+ | S)·P(S) = (0.80)(0.06) + (0.15)(0.94) = 0.048 + 0.141 = 0.189  (18.9%)",
    )

    doc.add_paragraph("Incisos (b) y (c) — Aplicación del Teorema de Bayes:")
    add_formula_box(
        doc,
        "Probabilidad de SÍ tener cáncer:   P(C | +) = [P(+ | C)·P(C)] / P(+) = 0.048 / 0.189 = 48/189 ≈ 25.40%\n"
        "Probabilidad de FALSO POSITIVO:    P(S | +) = [P(+ | S)·P(S)] / P(+) = 0.141 / 0.189 = 141/189 ≈ 74.60%",
    )

    add_styled_table(
        doc,
        ["Estado real de la paciente", "Total que asiste", "Salen Positivas (+)", "Salen Negativas (−)", "Probabilidad si salió Positiva"],
        [
            ["Tiene cáncer (C = 6%)", "60 mujeres", "48 (Verdadero Positivo)", "12", "25.40% (tiene cáncer real)"],
            ["No tiene cáncer / Sana (S = 94%)", "940 mujeres", "141 (Falso Positivo)", "799", "74.60% (Falso Positivo)"],
            ["Total general", "1.000 mujeres", "189 mujeres (18.9%)", "811 mujeres (81.1%)", "100.00%"],
        ],
        caption="Tabla 1. Conteo de pacientes y resultado del Teorema de Bayes en el Ejercicio 1.",
        highlight_row=1,
    )

    doc.add_paragraph(
        "Interpretación: De las 189 mujeres cuyo examen salió positivo, solo 48 tienen realmente cáncer (25.40%) y "
        "141 son casos de Falso Positivo (74.60%). Esto demuestra por qué un primer examen positivo de tamizaje no "
        "equivale a tener cáncer, sino que requiere confirmación médica adicional."
    )

    # =========================================================================
    # EJERCICIO 2: FALSO NEGATIVO
    # =========================================================================
    add_banner(doc, "EJERCICIO 2: Caso de Falso Negativo (Aparentemente no tiene cáncer, pero sí lo tiene)")

    add_h2(doc, "2.1. Propuesta (Enunciado)")
    doc.add_paragraph(
        "A una jornada hospitalaria de examen de Papanicolaou asisten 2.000 mujeres con antecedentes o síntomas "
        "de riesgo. En este grupo, el 10% realmente padece cáncer cervicouterino (200 mujeres) y el 90% no tiene "
        "cáncer (1.800 mujeres sanas)."
    )
    doc.add_paragraph(
        "Por fatiga visual en la lectura manual de muestras, cuando una paciente sí tiene cáncer el examen acierta "
        "el 75% de las veces, pero falla en el 25% restante dando un resultado normal o negativo (falso negativo: "
        "aparentemente no tiene cáncer, pero sí lo tiene). En cambio, cuando una paciente está sana, el examen "
        "da correctamente negativo el 95% de las veces. Si una mujer recibe un resultado negativo:"
    )
    add_bullet(doc, "(a) ", "¿A cuántas mujeres de las 2.000 el examen les indica que aparentemente no tienen cáncer (resultado negativo)?")
    add_bullet(doc, "(b) ", "Aplicando el Teorema de Bayes, ¿cuál es la probabilidad de que sea un Falso Negativo (que aparentemente esté sana, pero en realidad SÍ tenga cáncer)?")
    add_bullet(doc, "(c) ", "¿Cuál es la probabilidad de que efectivamente esté sana y cuántas mujeres enfermas quedan sin detectar?")

    add_h2(doc, "2.2. Resolución Paso a Paso")
    add_bullet(doc, "Eventos y probabilidades base: ", "C = Tiene cáncer, P(C) = 0.10 (200 mujeres);   S = Está sana, P(S) = 0.90 (1.800 mujeres).")
    add_bullet(doc, "Resultados negativos del examen: ", "P(− | C) = 0.25  (0.25 × 200 = 50 enfermas con falso negativo)   y   P(− | S) = 0.95  (0.95 × 1.800 = 1.710 sanas correctas).")

    doc.add_paragraph("Inciso (a) — Total de pacientes con resultado negativo y Probabilidad Total P(−):")
    add_formula_box(
        doc,
        "En personas:  50 (enfermas con falso negativo) + 1.710 (sanas reales) = 1.760 mujeres con examen negativo\n"
        "P(−) = P(− | C)·P(C) + P(− | S)·P(S) = (0.25)(0.10) + (0.95)(0.90) = 0.025 + 0.855 = 0.880  (88.0%)",
    )

    doc.add_paragraph("Incisos (b) y (c) — Aplicación del Teorema de Bayes:")
    add_formula_box(
        doc,
        "Probabilidad de FALSO NEGATIVO:   P(C | −) = [P(− | C)·P(C)] / P(−) = 0.025 / 0.880 = 50/1.760 ≈ 2.84%\n"
        "Probabilidad de estar SANA real:  P(S | −) = [P(− | S)·P(S)] / P(−) = 0.855 / 0.880 = 1.710/1.760 ≈ 97.16%",
    )

    add_styled_table(
        doc,
        ["Estado real de la paciente", "Total que asiste", "Salen Negativas (−)", "Salen Positivas (+)", "Probabilidad si salió Negativa"],
        [
            ["Tiene cáncer (C = 10%)", "200 mujeres", "50 (Falso Negativo)", "150", "2.84% (Falso Negativo: cáncer oculto)"],
            ["No tiene cáncer / Sana (S = 90%)", "1.800 mujeres", "1.710 (Verdadero Negativo)", "90", "97.16% (efectivamente sana)"],
            ["Total general", "2.000 mujeres", "1.760 mujeres (88.0%)", "240 mujeres (12.0%)", "100.00%"],
        ],
        caption="Tabla 2. Conteo de pacientes y resultado del Teorema de Bayes en el Ejercicio 2.",
        highlight_row=0,
    )

    doc.add_paragraph(
        "Interpretación para la Investigación: Aunque una paciente con resultado negativo tiene un 97.16% de "
        "probabilidad de estar sana, el 2.84% de Falso Negativo representa a 50 mujeres con cáncer cervicouterino "
        "que vuelven a casa pensando que no tienen nada. Reducir esos falsos negativos mediante apoyo diagnóstico "
        "computacional es precisamente uno de los objetivos centrales de nuestra investigación."
    )

    if os.path.exists(fig_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(6)
        p_img.paragraph_format.space_after = Pt(2)
        p_img.paragraph_format.keep_with_next = True
        p_img.add_run().add_picture(fig_path, width=Inches(6.6))

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_after = Pt(4)
        rc = p_cap.add_run(
            "Figura 1. Comparación visual con el Teorema de Bayes: (a) proporción de cáncer real frente a Falsos "
            "Positivos cuando el examen da positivo; (b) proporción de Falsos Negativos frente a pacientes sanas "
            "cuando el examen da negativo."
        )
        rc.italic = True
        rc.font.size = Pt(8.5)
        rc.font.color.rgb = MUTED

    doc.save(out_docx)
    print(f"[+] Documento Word guardado en: {out_docx}")


def main():
    res = compute_simple_exercises()
    fig_path = os.path.join(BASE_DIR, "figura_bayes_cacu_comparativa.png")
    out_docx = os.path.join(BASE_DIR, "Ejercicios_Teorema_Bayes_CaCu.docx")

    generate_figure(res, fig_path)
    generate_word_doc(res, fig_path, out_docx)

    ej1, ej2 = res["ej1"], res["ej2"]
    print("\n=== RESUMEN DE VERIFICACIÓN ===")
    print(f"Ejercicio 1 (Positivas = {ej1['tot_pos']}): Sí tiene cáncer = {ej1['p_cancer_pos']*100:.2f}% ({ej1['vp']}), Falso Positivo = {ej1['p_falso_pos']*100:.2f}% ({ej1['fp']})")
    print(f"Ejercicio 2 (Negativas = {ej2['tot_neg']}): Falso Negativo = {ej2['p_falso_neg']*100:.2f}% ({ej2['fn']}), Realmente Sana = {ej2['p_sana_neg']*100:.2f}% ({ej2['vn']})")


if __name__ == "__main__":
    main()
