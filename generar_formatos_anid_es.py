"""
Genera los tres formatos oficiales ANID en español (Carta / US Letter, Arial
10 pt, prosa académica natural sin guiones largos ni listas con títulos en
negrita, incorporando prueba exacta de McNemar y Energy-Based Pointing Game
sobre los contornos de núcleo y citoplasma de SIPaKMeD):
  1. 01_Resumen_Propuesta_ANID_ES.docx       (máx. 1 página)
  2. 02_Investigacion_Propuesta_ANID_ES.docx (máx. 10 páginas, a-f + Referencias)
  3. 03_Recursos_Disponibles_ANID_ES.docx    (máx. 1 página)
"""

import os
import json
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

NAVY = RGBColor(0x14, 0x28, 0x4B)
DARK = RGBColor(0x1F, 0x1F, 0x1F)
MUTED = RGBColor(0x55, 0x55, 0x55)

PROPOSAL_TITLE = (
    "Evaluación de Rendimiento Predictivo y Explicabilidad Espacial en el Tamizaje "
    "Citológico de Cáncer Cervicouterino con Redes Neuronales Convolucionales "
    "Preentrenadas y Métodos de Atribución Post-Hoc"
)
PI_NAME = "Jacinto Alexander Acosta Zambrano"


def new_letter_arial10_doc(margin_in=0.75):
    doc = Document()
    for section in doc.sections:
        section.page_width = Inches(8.5)
        section.page_height = Inches(11.0)
        section.top_margin = Inches(margin_in)
        section.bottom_margin = Inches(margin_in)
        section.left_margin = Inches(margin_in)
        section.right_margin = Inches(margin_in)

    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(10)
    normal.font.color.rgb = DARK
    normal.paragraph_format.space_after = Pt(4.5)
    normal.paragraph_format.line_spacing = 1.12
    return doc


def shade_cell(cell, fill_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def add_section_banner(doc, title_text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run(title_text)
    r.bold = True
    r.font.name = "Arial"
    r.font.size = Pt(12)
    r.font.color.rgb = NAVY
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="2" w:color="14284B"/></w:pBdr>')
    p._p.get_or_add_pPr().append(pBdr)


def add_h1(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Arial"
    r.font.size = Pt(11)
    r.font.color.rgb = NAVY


def add_h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(2.5)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Arial"
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor(0x1E, 0x4E, 0x79)


def add_table(doc, headers, rows, caption=None, font_size=8.5, highlight_row=None):
    if caption:
        pc = doc.add_paragraph()
        pc.paragraph_format.space_before = Pt(5)
        pc.paragraph_format.space_after = Pt(2)
        pc.paragraph_format.keep_with_next = True
        rc = pc.add_run(caption)
        rc.bold = True
        rc.font.name = "Arial"
        rc.font.size = Pt(9)

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(1.5)
        p.paragraph_format.space_after = Pt(1.5)
        r = p.add_run(str(h))
        r.bold = True
        r.font.name = "Arial"
        r.font.size = Pt(font_size)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shade_cell(cell, "14284B")

    for r_idx, row in enumerate(rows):
        bg = "E6F4EA" if (highlight_row is not None and r_idx == highlight_row) else ("F4F7FA" if r_idx % 2 == 1 else "FFFFFF")
        for c_idx, val in enumerate(row):
            cell = table.rows[r_idx + 1].cells[c_idx]
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(1.5)
            p.paragraph_format.space_after = Pt(1.5)
            r = p.add_run(str(val))
            r.font.name = "Arial"
            r.font.size = Pt(font_size)
            if c_idx == 0:
                r.bold = True
            shade_cell(cell, bg)

    ps = doc.add_paragraph()
    ps.paragraph_format.space_after = Pt(3)


def add_figure(doc, img_path, caption, width_in=6.2):
    if not os.path.exists(img_path):
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(img_path, width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(5)
    r = p_cap.add_run(caption)
    r.italic = True
    r.font.name = "Arial"
    r.font.size = Pt(8.5)
    r.font.color.rgb = MUTED


def build_proposal_abstract_es():
    doc = new_letter_arial10_doc(margin_in=0.7)
    add_section_banner(doc, "RESUMEN DE LA PROPUESTA")

    tbl = doc.add_table(rows=2, cols=2)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_rows = [
        ("Nombre del Investigador Principal:", f"{PI_NAME} (Supervisor: Dr. Claudio Meneses Villegas)"),
        ("Título de la Propuesta:", PROPOSAL_TITLE),
    ]
    for idx, (k, v) in enumerate(meta_rows):
        c0, c1 = tbl.rows[idx].cells[0], tbl.rows[idx].cells[1]
        c0.width = Inches(2.35)
        c1.width = Inches(4.75)
        shade_cell(c0, "F1F5F9")
        r0 = c0.paragraphs[0].add_run(k)
        r0.bold = True
        r0.font.name = "Arial"
        r0.font.size = Pt(9.5)
        r1 = c1.paragraphs[0].add_run(v)
        r1.bold = (idx == 1)
        r1.font.name = "Arial"
        r1.font.size = Pt(9.5)

    doc.add_paragraph().paragraph_format.space_after = Pt(3)

    paras = [
        (
            "El cáncer cervicouterino provoca cerca de 340.000 muertes anuales en el mundo, incluidas alrededor "
            "de 550 al año en Chile, en gran parte por cuellos de botella en el tamizaje y la amplia variación de "
            "sensibilidad del Papanicolaou manual (51% a 95%). Aunque las redes neuronales convolucionales (CNN) "
            "y los ensambles de árboles reportan exactitudes altas en conjuntos públicos, su adopción clínica "
            "sigue limitada porque las diferencias entre redes rara vez se contrastan estadísticamente, los mapas "
            "de activación casi nunca se auditan sobre contornos celulares y el desbalance en datos tabulares "
            "enmascara sensibilidades bajas bajo el umbral estándar de 0,50."
        ),
        (
            "El objetivo general de esta propuesta es evaluar de forma conjunta el rendimiento predictivo y la "
            "localización espacial de las explicaciones en modelos de aprendizaje profundo para el tamizaje "
            "citológico de cáncer cervicouterino, complementado con una extensión clínica tabular. La "
            "clasificación celular individual en SIPaKMeD (4.049 recortes en cinco clases con contornos de núcleo "
            "y citoplasma) constituye el dominio principal, mientras que el conjunto UCI de factores de riesgo "
            "(858 pacientes y 32 predictores clínicos) actúa como extensión secundaria."
        ),
        (
            "Se entrenan cinco arquitecturas CNN preentrenadas (AlexNet, MobileNetV2, ResNet50, EfficientNet-B0 "
            "e InceptionV3) bajo un esquema común en PyTorch sobre particiones estratificadas fijas (70% "
            "entrenamiento, 15% validación y 15% prueba; semilla 42). La exactitud se compara mediante intervalos "
            "de confianza de Wilson (95%) y pruebas exactas pareadas de McNemar con corrección de Holm-Bonferroni. "
            "La localización espacial de Grad-CAM y Score-CAM se mide con el Energy-Based Pointing Game (EBPG) "
            "sobre los contornos de núcleo y citoplasma de SIPaKMeD, contrastada con pruebas de Friedman y "
            "Wilcoxon. En UCI se comparan cinco clasificadores frente a un baseline trivial, se calibran umbrales "
            "por índice de Youden en validación cruzada y se auditan atributos con TreeSHAP y Gini."
        ),
        (
            "Los resultados preliminares sobre 608 células de prueba muestran exactitudes estadísticamente "
            "indistinguibles entre las cinco CNN, de 96,38% a 97,53% (todos los p-valores ajustados de McNemar "
            "son 1,00). En cambio, la localización EBPG separa claramente a las redes (Friedman p < 0,001): "
            "EfficientNet-B0 (4,01 millones de parámetros) e InceptionV3 concentran entre 73,5% y 79,2% de su "
            "energía dentro de la célula y entre 14,2% y 18,5% en el núcleo (frente a 7,86% de área geométrica), "
            "mientras AlexNet se comporta de forma similar al azar uniforme (52,4% a 54,1% intracelular). En UCI, "
            "la calibración de umbral eleva la sensibilidad de Random Forest de 12,50% a 75,00%. Se espera generar "
            "pruebas de generalización entre repositorios (Herlev y RIVA), calibración probabilística tabular, un "
            "manuscrito científico y un prototipo abierto de apoyo clínico."
        ),
    ]
    for text in paras:
        p = doc.add_paragraph(text)
        p.paragraph_format.space_after = Pt(4.5)
        p.paragraph_format.line_spacing = 1.1

    p_kw = doc.add_paragraph()
    rk = p_kw.add_run("Palabras clave: ")
    rk.bold = True
    rk.font.size = Pt(9.5)
    rv = p_kw.add_run(
        "Tamizaje de cáncer cervicouterino; Redes neuronales convolucionales; Prueba de McNemar; "
        "Explicabilidad; Grad-CAM; Score-CAM; Energy-Based Pointing Game; TreeSHAP; SIPaKMeD."
    )
    rv.font.size = Pt(9.5)

    out_path = os.path.join(BASE_DIR, "01_Resumen_Propuesta_ANID_ES.docx")
    doc.save(out_path)
    print(f"[+] Guardado: {out_path}")


def build_proposed_research_es():
    with open(os.path.join(BASE_DIR, "fair_cnn_sipakmed_results.json"), "r", encoding="utf-8") as f:
        fair_data = json.load(f)
    with open(os.path.join(BASE_DIR, "mcnemar_cnn_results.json"), "r", encoding="utf-8") as f:
        mcnemar_data = json.load(f)
    with open(os.path.join(BASE_DIR, "ebpg_sipakmed_results.json"), "r", encoding="utf-8") as f:
        ebpg_data = json.load(f)

    doc = new_letter_arial10_doc(margin_in=0.72)
    add_section_banner(doc, "INVESTIGACIÓN PROPUESTA")

    add_h1(doc, "a) Fundamentos Teórico-Conceptuales y Estado del Arte")
    doc.add_paragraph(
        "El cáncer cervicouterino se desarrolla mediante lesiones intraepiteliales progresivas causadas "
        "principalmente por la infección persistente de Virus del Papiloma Humano (VPH) de alto riesgo. Aunque "
        "la citología de Papanicolaou permite intervenir tempranamente, GLOBOCAN estima cerca de 340.000 muertes "
        "anuales en el mundo y DEIS-MINSAL registra alrededor de 550 muertes al año en Chile (9,1 por 100.000 "
        "mujeres). La lectura manual presenta sensibilidad variable (51% a 95%) por la alta densidad celular y "
        "la fatiga del observador. Una revisión sistemática de literatura (2017 a 2025) en IEEE Xplore, Scopus, "
        "PubMed y ScienceDirect mostró que la transferencia de aprendizaje con CNN alcanza entre 91% y 98% de "
        "exactitud en células recortadas como SIPaKMeD (Plissiti et al., 2018), mientras que los ensambles de "
        "árboles predominan en cuestionarios clínicos como UCI (Fernandes et al., 2017)."
    )
    doc.add_paragraph(
        "La clasificación celular cervical distingue células escamosas normales (superficiales-intermedias y "
        "parabasales), reactivas benignas (metaplásicas) y anormales con hipercromasia nuclear, relación "
        "núcleo-citoplasma alterada y halo perinuclear (koilocíticas y disqueratósicas). Cinco familias CNN "
        "abarcan convoluciones secuenciales (AlexNet; Krizhevsky et al., 2012), conexiones residuales "
        "(ResNet50; He et al., 2016), módulos multi-escala a 299x299 con supervisión auxiliar (InceptionV3; "
        "Szegedy et al., 2016), residuales invertidos separables (MobileNetV2; Sandler et al., 2018) y escalado "
        "compuesto (EfficientNet-B0; Tan y Le, 2019). Como las texturas teñidas difieren de fotografías "
        "naturales, el fine-tuning completo con normalización de ImageNet permite adaptar las estadísticas de "
        "normalización por lotes y los filtros convolucionales."
    )
    doc.add_paragraph(
        "La adopción clínica exige además transparencia, interpretabilidad y auditabilidad (Arrieta et al., "
        "2020). En datos tabulares con baja prevalencia positiva (6,2% en UCI), el umbral de 0,50 induce "
        "sensibilidad baja pese a exactitudes altas; por ello el sobremuestreo SMOTE (Chawla et al., 2002) y el "
        "ajuste de umbral se combinan con valores exactos de Shapley mediante TreeSHAP (Lundberg y Lee, 2017). "
        "En visión por computadora, Grad-CAM (Selvaraju et al., 2017) pondera activaciones por gradientes "
        "promediados y Score-CAM (Wang et al., 2020) prescinde de gradientes usando puntajes de inferencia "
        "directa. Sin embargo, la mayoría de los estudios citológicos omite pruebas pareadas de exactitud "
        "(McNemar, 1947) y rara vez mide qué proporción de energía cae dentro de los contornos celulares "
        "mediante el Energy-Based Pointing Game (EBPG) (Wang et al., 2020)."
    )

    add_table(
        doc,
        ["Área", "Estado del arte vigente", "Limitación identificada", "Aporte de la propuesta"],
        [
            ["CNN Citología", "CNNs y ViTs con 92% a 98% de exactitud en células recortadas.", "Esquemas heterogéneos y ordenamientos basados en diferencias mínimas sin contraste estadístico.", "Entrenamiento común en PyTorch de 5 CNN con IC de Wilson y prueba exacta de McNemar."],
            ["XAI Visual", "Superposiciones cualitativas de Grad-CAM en ejemplos aislados.", "Ausencia de evaluación espacial amplia sobre máscaras anatómicas reales.", "Localización EBPG sobre contornos de núcleo y citoplasma en SIPaKMeD (Grad-CAM n=608, Score-CAM n=50)."],
            ["Tabular UCI", "RF, XGBoost y SVM con SMOTE.", "Retención de pruebas concurrentes en algunos estudios y cortes fijos en 0,50.", "32 predictores previos, baseline Dummy, calibración Youden en CV 5-fold y auditoría TreeSHAP."],
        ],
        caption="Tabla 1. Síntesis del estado del arte actualizado, limitaciones y aportes de la propuesta.",
    )

    add_h1(doc, "b) Preguntas de Investigación, Hipótesis y Objetivos")
    doc.add_paragraph(
        "El trabajo plantea tres preguntas de investigación. Primero (PI1), bajo un entrenamiento homogéneo en "
        "PyTorch sobre recortes de SIPaKMeD, ¿presentan cinco arquitecturas CNN representativas diferencias "
        "estadísticamente significativas en exactitud, F1-Macro o AUC-ROC? Segundo (PI2), al evaluar los mapas "
        "de Grad-CAM y Score-CAM sobre los contornos de núcleo y citoplasma mediante EBPG, ¿difieren "
        "significativamente en localización espacial las arquitecturas con exactitud equivalente? Tercero "
        "(PI3), en la extensión tabular UCI, ¿cuánta sensibilidad recupera la calibración de umbrales en "
        "validación cruzada bajo desbalance 15,1:1 y coinciden TreeSHAP y Gini en los predictores principales?"
    )
    doc.add_paragraph(
        "Se formulan tres hipótesis falsables. La hipótesis H1 postula que, bajo condiciones comunes de "
        "fine-tuning en SIPaKMeD, las cinco CNN convergen a exactitudes altas y estadísticamente "
        "indistinguibles (p ajustado de McNemar > 0,05), haciendo necesarios criterios secundarios de "
        "selección. La hipótesis H2 postula que, pese a esa equivalencia en exactitud, las arquitecturas "
        "difieren de forma significativa en la concentración de energía EBPG sobre núcleo y célula completa "
        "(Friedman p < 0,05), superando EfficientNet-B0 e InceptionV3 a AlexNet y ResNet50. La hipótesis H3 "
        "postula que la calibración de umbral por índice de Youden en validación cruzada eleva la sensibilidad "
        "de Random Forest sobre p = 0,50 en UCI, mientras TreeSHAP y Gini coinciden en los mismos cinco "
        "factores de riesgo vinculados al VPH."
    )
    doc.add_paragraph(
        "El objetivo general es diseñar, implementar y validar un marco reproducible de evaluación que mida "
        "conjuntamente desempeño predictivo y localización explicativa anatómica en CNN para citología "
        "cervical, complementado con una extensión clínica tabular. Los objetivos específicos son: (OE1) curar "
        "particiones estratificadas fijas para SIPaKMeD y UCI; (OE2) entrenar cinco CNN en PyTorch bajo un "
        "protocolo común y compararlas con IC de Wilson y prueba de McNemar; (OE3) medir la localización de "
        "Grad-CAM y Score-CAM sobre contornos de núcleo y citoplasma mediante EBPG y pruebas pareadas; (OE4) "
        "comparar clasificadores tabulares frente a un baseline Dummy, calibrar umbrales en CV y contrastar "
        "TreeSHAP con Gini; y (OE5) evaluar generalización cruzada hacia Herlev y RIVA e integrar los modelos "
        "en el prototipo web OncoPredict AI."
    )

    add_h1(doc, "c) Metodología y Validación Preliminar")
    doc.add_paragraph(
        "En SIPaKMeD se utilizan los 4.049 recortes celulares con anotaciones poligonales (Dyskeratotic: 813, "
        "Koilocytotic: 825, Metaplastic: 793, Parabasal: 787 y Superficial-Intermediate: 831), divididos una "
        "sola vez en 70% entrenamiento (2.834), 15% validación (607) y 15% prueba (608) con semilla 42. Las "
        "cinco redes parten de pesos ImageNet-1K en PyTorch 2.8 y se ajustan con fine-tuning completo, "
        "normalización de ImageNet, volteos (p = 0,5) y rotaciones (hasta 15 grados), Dropout(0,3) más capa "
        "lineal, AdamW (lr = 1e-4, decaimiento 1e-4), lote 32 y ReduceLROnPlateau hasta 12 épocas, conservando "
        "el menor error en validación. La entrada es 224x224 salvo en InceptionV3 (299x299 con pérdida auxiliar "
        "0,4). La incertidumbre de exactitud se estima con intervalos de Wilson al 95% (Wilson, 1927) y las "
        "comparaciones por pares con la prueba exacta de McNemar (McNemar, 1947) ajustada por Holm-Bonferroni."
    )
    doc.add_paragraph(
        "Los mapas visuales se obtienen de la última capa convolucional (layer4[-1] en ResNet50, Mixed_7c en "
        "InceptionV3 y features[-1] en AlexNet, MobileNetV2 y EfficientNet-B0). Los polígonos de núcleo y "
        "citoplasma se rasterizan en máscaras disjuntas de núcleo, anillo citoplasmático y fondo (608 de 608 "
        "células válidas; área geométrica media: 7,86% núcleo, 45,51% citoplasma, 53,37% célula y 46,63% "
        "fondo). EBPG cuantifica la proporción de energía en cada región en las 608 células para Grad-CAM y en "
        "50 células estratificadas (10 por clase) para Score-CAM, contrastadas con pruebas de Friedman y "
        "Wilcoxon con ajuste de Holm. En UCI (858 registros) se excluyen Hinselmann, Schiller y Citology, se "
        "ajustan imputación por mediana, escalado y SMOTE dentro del 85% de entrenamiento y se calibran "
        "umbrales Youden en CV de 5 pliegues antes de evaluar una vez en las 129 pacientes de prueba."
    )

    ci_map = {c["model"]: c for c in mcnemar_data["wilson_ci95"]}
    ordered = sorted(fair_data["results"], key=lambda r: r["accuracy"], reverse=True)
    rows = []
    for r in ordered:
        m = r["model"]
        ci = ci_map[m]
        g = ebpg_data["gradcam_ebpg"][m]
        s = ebpg_data["scorecam_ebpg"][m]
        rows.append([
            m + (" (299px)" if m == "InceptionV3" else ""),
            f"{r['accuracy']:.2f}% [{ci['ci95_low_pct']:.1f}, {ci['ci95_high_pct']:.1f}]",
            f"{r['f1']:.2f}%",
            f"{r['total_params']/1e6:.2f} M",
            f"{g['nucleus']['mean_pct']:.2f}% / {g['cell_total']['mean_pct']:.2f}%",
            f"{s['nucleus']['mean_pct']:.2f}% / {s['cell_total']['mean_pct']:.2f}%",
        ])

    add_table(
        doc,
        ["Arquitectura", "Exactitud [IC 95%]", "F1-Macro", "Params", "Grad-CAM Núc / Cél (n=608)", "Score-CAM Núc / Cél (n=50)"],
        rows,
        caption="Tabla 2. Exactitud preliminar en prueba (n=608, todos los p Holm de McNemar = 1,00) y localización EBPG (área geométrica base: 7,86% núcleo / 53,37% célula).",
        highlight_row=2,
    )

    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura_ebpg_localizacion_sipakmed.png"),
        "Figura 1. Distribución de energía (Energy-Based Pointing Game) en núcleo, citoplasma y fondo sobre contornos de SIPaKMeD.",
        width_in=6.1,
    )

    doc.add_paragraph(
        "Los resultados preliminares respaldan H1 y H2. Las diez pruebas pareadas de McNemar entregan p "
        "ajustado igual a 1,00 (menor p sin ajuste = 0,1892 para ResNet50 frente a MobileNetV2, 14 contra 7 "
        "errores discordantes), confirmando equivalencia estadística en exactitud. En cambio, EBPG distingue "
        "claramente la localización entre arquitecturas (Friedman en Grad-CAM p < 1e-236, los 10 pares de "
        "Wilcoxon p < 0,0001; Friedman en Score-CAM célula total p = 2,40e-23, los 10 pares p <= 0,0176). "
        "EfficientNet-B0 (4,01 millones de parámetros) lidera tanto en Grad-CAM (77,45% célula, 15,65% núcleo) "
        "como en Score-CAM (79,24% célula, 18,46% núcleo), seguida por InceptionV3, MobileNetV2 y ResNet50, "
        "mientras AlexNet se aproxima al azar uniforme (52,35% a 54,11% célula). En UCI (H3), la calibración "
        "Youden eleva la sensibilidad de Random Forest de 12,50% a 75,00% (p* = 0,130, 6 de 8 positivos y 43 "
        "falsos positivos), mientras XGBoost (p* = 0,105) permanece en 12,50%, motivando calibración "
        "probabilística explícita en la Fase 3."
    )

    add_h1(doc, "d) Plan de Trabajo y Carta Gantt")
    add_table(
        doc,
        ["Etapa / Actividad", "OE", "Oct-Dic 26", "Ene-Feb 27", "Mar-Abr 27", "May-Jun 27", "Entregable"],
        [
            ["1. RSL, pipelines y benchmark 5 CNN en SIPaKMeD", "OE1-2", "Listo", "", "", "", "Código validado, IC Wilson y McNemar"],
            ["2. EBPG en contornos SIPaKMeD (Grad-CAM y Score-CAM)", "OE3", "Listo", "", "", "", "ebpg_sipakmed_results.json y Figura 1"],
            ["3. EBPG en capas intermedias (ResNet50 layer3) y Score-CAM total", "OE3", "", "Activo", "", "", "Análisis de localización por profundidad"],
            ["4. Split por frotis y cruce a Herlev / RIVA", "OE5", "", "Prep", "Activo", "", "Evaluación de cambio de dominio"],
            ["5. Calibración probabilística tabular (Platt/Isotónica)", "OE4", "", "", "Activo", "", "Umbrales calibrados de tamizaje UCI"],
            ["6. Integración PyTorch/XAI en OncoPredict AI y tesis", "OE5", "", "", "Prep", "Final", "Prototipo CDSS auditable y manuscrito"],
        ],
        caption="Tabla 3. Plan de trabajo y cronograma de hitos (octubre 2026 a junio 2027).",
        font_size=8.2,
    )

    add_h1(doc, "e) Capacidad del Equipo de Investigación")
    doc.add_paragraph(
        "La investigación se realiza en el Departamento de Ingeniería de Sistemas y Computación (DISC) de la "
        "Universidad Católica del Norte (UCN), Antofagasta, Chile, con apoyo del proyecto regional BIP "
        "40074839-0. El Investigador Principal, Jacinto Alexander Acosta Zambrano, ha desarrollado el repositorio "
        "reproducible OncoPredict AI (https://github.com/j-alexander-acosta/OncoPredict-AI) en PyTorch, "
        "Scikit-learn, XGBoost y Flask, implementado módulos propios de Score-CAM por lotes, Grad-CAM y EBPG, "
        "y presentado avances en INFONOR. El Profesor Supervisor, Dr. Claudio Meneses Villegas (DISC-UCN), "
        "aporta trayectoria consolidada en dirección de tesis y publicaciones en aprendizaje automático y "
        "minería de datos."
    )

    add_h1(doc, "f) Novedad Científica y Tecnológica")
    doc.add_paragraph(
        "En el plano científico, esta propuesta combina pruebas pareadas de equivalencia en exactitud (McNemar) "
        "con evaluación espacial EBPG sobre contornos anatómicos reales en cinco familias CNN, demostrando que "
        "redes estadísticamente indistinguibles en precisión pueden diferir en más de 25 puntos porcentuales en "
        "la energía que concentran dentro de la célula. En el plano tecnológico, integra la arquitectura "
        "compacta mejor localizada (EfficientNet-B0), atribución visual y TreeSHAP en un prototipo web abierto "
        "(OncoPredict AI) pensado para auditoría clínica en tamizaje regional."
    )

    add_h1(doc, "Referencias")
    refs = [
        "Arrieta, A. B., Díaz-Rodríguez, N., Del Ser, J., Bennetot, A., Tabik, S., Barbado, A., ... y Herrera, F. (2020). Explainable Artificial Intelligence (XAI): Concepts, taxonomies, opportunities and challenges toward responsible AI. Information Fusion, 58, 82-115.",
        "Chawla, N. V., Bowyer, K. W., Hall, L. O., y Kegelmeyer, W. P. (2002). SMOTE: Synthetic minority over-sampling technique. Journal of Artificial Intelligence Research, 16, 321-357.",
        "Fernandes, K., Cardoso, J. S., y Fernandes, J. (2017). Transfer learning with partial observability applied to cervical cancer screening. IbPRIA, 243-250.",
        "He, K., Zhang, X., Ren, S., y Sun, J. (2016). Deep residual learning for image recognition. IEEE/CVF CVPR, 770-778.",
        "Krizhevsky, A., Sutskever, I., y Hinton, G. E. (2012). ImageNet classification with deep convolutional neural networks. NeurIPS, 25.",
        "Lundberg, S. M., y Lee, S. I. (2017). A unified approach to interpreting model predictions. NeurIPS, 30.",
        "McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. Psychometrika, 12(2), 153-157.",
        "Plissiti, M. E., Dimitrakopoulos, P., Sfikas, G., Nikou, C., Krikoni, O., y Charchanti, A. (2018). SIPaKMeD: A new dataset for feature and image based classification of normal and pathological cervical cells in Pap smear images. IEEE ICIP, 3144-3148.",
        "Sandler, M., Howard, A., Zhu, M., Zhmoginov, A., y Chen, L. C. (2018). MobileNetV2: Inverted residuals and linear bottlenecks. IEEE/CVF CVPR, 4510-4520.",
        "Selvaraju, R. R., Cogswell, M., Das, A., Vedantam, R., Parikh, D., y Batra, D. (2017). Grad-CAM: Visual explanations from deep networks via gradient-based localization. IEEE/CVF ICCV, 618-626.",
        "Szegedy, C., Vanhoucke, V., Ioffe, S., Shlens, J., y Wojna, Z. (2016). Rethinking the inception architecture for computer vision. IEEE/CVF CVPR, 2818-2826.",
        "Tan, M., y Le, Q. (2019). EfficientNet: Rethinking model scaling for convolutional neural networks. ICML, 6105-6114.",
        "Wang, H., Wang, Z., Du, M., Yang, F., Zhang, Z., Ding, S., ... y Hu, X. (2020). Score-CAM: Score-weighted visual explanations for convolutional neural networks. IEEE/CVF CVPR Workshops, 24-25.",
        "Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. Journal of the American Statistical Association, 22(158), 209-212.",
    ]
    for ref in refs:
        p = doc.add_paragraph(ref)
        p.paragraph_format.left_indent = Inches(0.28)
        p.paragraph_format.first_line_indent = Inches(-0.28)
        p.paragraph_format.space_after = Pt(2.5)
        for run in p.runs:
            run.font.name = "Arial"
            run.font.size = Pt(8.6)

    out_path = os.path.join(BASE_DIR, "02_Investigacion_Propuesta_ANID_ES.docx")
    doc.save(out_path)
    print(f"[+] Guardado: {out_path}")


def build_available_resources_es():
    doc = new_letter_arial10_doc(margin_in=0.7)
    add_section_banner(doc, "RECURSOS DISPONIBLES")

    doc.add_paragraph(
        "La Universidad Católica del Norte (UCN), a través de la Facultad de Ingeniería y Ciencias Geológicas "
        "y el Departamento de Ingeniería de Sistemas y Computación (DISC), compromete los recursos humanos, "
        "computacionales, bibliográficos y de infraestructura detallados a continuación para ejecutar la "
        "propuesta y cumplir los objetivos OE1 a OE5."
    )

    add_h2(doc, "1. Recursos Humanos")
    doc.add_paragraph(
        "El Investigador Principal, Jacinto Alexander Acosta Zambrano, compromete dedicación de postgrado para "
        "diseño experimental, entrenamiento de redes neuronales, evaluación de localización XAI, análisis "
        "estadístico y redacción científica, respaldado por el programa regional BIP 40074839-0. La supervisión "
        "académica está a cargo del Dr. Claudio Meneses Villegas (DISC-UCN), junto con la revisión periódica "
        "de la Comisión de Tesis del departamento."
    )

    add_h2(doc, "2. Recursos Materiales, Computacionales y de Infraestructura")
    add_table(
        doc,
        ["Categoría", "Activos institucionales / del proyecto disponibles", "Aporte a la ejecución"],
        [
            ["Hardware de cómputo", "Estación Apple Silicon (ARM64) con GPU Metal (MPS) y equipos de laboratorio del DISC-UCN.", "Permite entrenamiento en PyTorch de 5 CNN, auditoría EBPG (Grad-CAM/Score-CAM) y despliegue local en Flask."],
            ["Software", "Ecosistema abierto (Python 3.9, PyTorch 2.8, Torchvision, Scikit-learn, XGBoost, SciPy, Flask) y repositorio GitHub.", "Sin costos de licencia y con reproducibilidad determinista (semilla 42)."],
            ["Datasets curados", "Copias locales de SIPaKMeD (recortes y contornos de núcleo/citoplasma), Herlev, RIVA (2025) y UCI.", "Habilita evaluación inmediata en dominio principal, extensión tabular y pruebas cruzadas."],
            ["Biblioteca y espacios", "Suscripciones UCN a IEEE Xplore, Scopus, ScienceDirect y PubMed, más salas del DISC.", "Respalda actualización bibliográfica, defensas de comisión y redacción de manuscritos."],
        ],
        caption="Tabla 1. Recursos materiales e institucionales comprometidos por la Universidad Católica del Norte.",
        font_size=8.6,
    )

    add_h2(doc, "3. Complementariedad con los Recursos Solicitados")
    doc.add_paragraph(
        "Los recursos comprometidos por la UCN cubren el hardware base, el software abierto, los conjuntos de "
        "datos, el acceso bibliográfico y la supervisión académica, permitiendo avanzar sin demoras de inicio. "
        "Los recursos adicionales solicitados, como horas de GPU en la nube para escalar Score-CAM de 2.048 "
        "canales a las 608 imágenes completas de prueba y capas intermedias o gastos de difusión en congresos "
        "y revistas, complementan la capacidad instalada sin duplicar inversión."
    )

    out_path = os.path.join(BASE_DIR, "03_Recursos_Disponibles_ANID_ES.docx")
    doc.save(out_path)
    print(f"[+] Guardado: {out_path}")


if __name__ == "__main__":
    build_proposal_abstract_es()
    build_proposed_research_es()
    build_available_resources_es()
