"""
Genera los tres documentos oficiales en formato ANID en español (tamaño Carta /
US Letter, Arial 10 pt, sin texto instructivo en azul/naranja, respetando
los límites máximos de páginas):
  1. 01_Resumen_Propuesta_ANID_ES.docx       (máx. 1 página)
  2. 02_Investigacion_Propuesta_ANID_ES.docx (máx. 10 páginas, secciones a–f + Referencias)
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
    "Evaluación del Compromiso entre Rendimiento Predictivo y Explicabilidad en el "
    "Tamizaje de Cáncer Cervicouterino Mediante Redes Neuronales Convolucionales "
    "Controladas y Métodos de Atribución Visual y Tabular Post-Hoc"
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


def add_bullet(doc, lead, body):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.1
    if lead:
        r1 = p.add_run(lead)
        r1.bold = True
        r1.font.name = "Arial"
        r1.font.size = Pt(10)
    r2 = p.add_run(body)
    r2.font.name = "Arial"
    r2.font.size = Pt(10)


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


def add_figure(doc, img_path, caption, width_in=6.3):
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


# =============================================================================
# 1. RESUMEN DE LA PROPUESTA (Máx. 1 página, Carta, Arial 10)
# =============================================================================
def build_proposal_abstract_es():
    doc = new_letter_arial10_doc(margin_in=0.7)
    add_section_banner(doc, "RESUMEN DE LA PROPUESTA (PROPOSAL ABSTRACT)")

    tbl = doc.add_table(rows=2, cols=2)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_rows = [
        ("Nombre del Investigador Principal:", f"{PI_NAME} (Profesor Supervisor: Dr. Claudio Meneses Villegas)"),
        ("Título de la Propuesta:", PROPOSAL_TITLE),
    ]
    for idx, (k, v) in enumerate(meta_rows):
        c0, c1 = tbl.rows[idx].cells[0], tbl.rows[idx].cells[1]
        c0.width = Inches(2.35)
        c1.width = Inches(4.75)
        shade_cell(c0, "F1F5F9")
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(2)
        r0 = p0.add_run(k)
        r0.bold = True
        r0.font.name = "Arial"
        r0.font.size = Pt(9.5)

        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(2)
        r1 = p1.add_run(v)
        r1.bold = (idx == 1)
        r1.font.name = "Arial"
        r1.font.size = Pt(9.5)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)

    paragraphs = [
        (
            "Planteamiento del Problema: ",
            "El cáncer cervicouterino provoca cerca de 340.000 muertes anuales en el mundo (alrededor de 550 al año "
            "en Chile), asociadas principalmente a cuellos de botella en el tamizaje y a la amplia variabilidad en la "
            "sensibilidad del Papanicolaou manual (51%–95%). Aunque las redes neuronales convolucionales (CNN) y los "
            "ensambles de árboles reportan exactitudes elevadas en conjuntos públicos, su adopción en sistemas de "
            "apoyo a la decisión clínica (CDSS) enfrenta tres limitaciones metodológicas: (i) variables confusoras "
            "entre pipelines heterogéneos que invalidan la comparación entre arquitecturas, (ii) uso de mapas de "
            "saliencia cualitativos sin auditoría cuantitativa de fidelidad espacial, y (iii) desbalance severo en "
            "datos clínicos tabulares donde el umbral fijo 0.50 produce alta exactitud (>93%) pero sensibilidad "
            "cercana a cero."
        ),
        (
            "Objetivos: ",
            "El objetivo general es diseñar, implementar y validar empíricamente un marco reproducible de evaluación "
            "comparativa y explicabilidad que cuantifique el compromiso entre rendimiento diagnóstico y fidelidad "
            "explicativa en el tamizaje de cáncer cervicouterino. Los objetivos específicos comprenden: (1) construir "
            "pipelines sin fuga de datos para citología celular (SIPaKMeD CROPPED, dominio principal) y factores "
            "clínicos tabulares (UCI, extensión complementaria); (2) comparar cinco CNNs preentrenadas bajo un "
            "protocolo unificado en PyTorch; (3) auditar mapas reales de Grad-CAM y Score-CAM con métricas de "
            "perturbación (Deletion e Insertion AUC); (4) aplicar calibración de umbrales fuera de muestra y "
            "TreeSHAP en datos tabulares; y (5) evaluar generalización entre datasets (SIPaKMeD → Herlev/RIVA) e "
            "integrar los modelos auditados en el prototipo web OncoPredict AI."
        ),
        (
            "Metodología: ",
            "El dominio principal emplea 4.049 células individuales recortadas de SIPaKMeD (CROPPED) en cinco "
            "categorías morfológicas, divididas con estratificación fija (70% entrenamiento, 15% validación, 15% "
            "prueba aislada, seed=42). Cinco arquitecturas (ResNet50, InceptionV3 a 299×299 nativo, EfficientNet-B0, "
            "AlexNet y MobileNetV2) se entrenan de extremo a extremo en PyTorch con idéntica normalización ImageNet, "
            "aumento geométrico, AdamW y selección por pérdida de validación. Se extraen mapas Grad-CAM y Score-CAM "
            "reales evaluados con Deletion AUC en 50 pasos. En la extensión UCI (858 registros, 32 predictores sin "
            "fuga), cinco clasificadores se contrastan frente a un baseline trivial, se auditan con TreeSHAP/Gini y "
            "se calibran mediante índice de Youden en validación cruzada 5-fold."
        ),
        (
            "Avances Preliminares y Resultados Esperados: ",
            "Los experimentos controlados preliminares ya demuestran que eliminar variables confusoras revierte el "
            "ranking previo —elevando ResNet50 de 33.17% a 97.53% e InceptionV3 de 41.86% a 97.37% en prueba— y "
            "revela un compromiso no monótono entre exactitud y fidelidad espacial: InceptionV3 obtiene el mejor "
            "equilibrio global (97.37% de exactitud, 99.89% de AUC-ROC y menor Score-CAM Deletion AUC = 0.3926 frente "
            "a 0.6161 en ResNet50). En UCI, la calibración fuera de muestra eleva la sensibilidad de Random Forest "
            "de 12.50% a 75.00% (p*=0.130). Se espera entregar una guía de selección multi-objetivo, evaluación XAI "
            "a escala completa y en capas intermedias, evidencia de generalización cruzada, un manuscrito científico "
            "y un prototipo CDSS abierto y auditable."
        ),
    ]

    for lead, body in paragraphs:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.08
        r1 = p.add_run(lead)
        r1.bold = True
        r1.font.name = "Arial"
        r1.font.size = Pt(9.8)
        r2 = p.add_run(body)
        r2.font.name = "Arial"
        r2.font.size = Pt(9.8)

    p_kw = doc.add_paragraph()
    p_kw.paragraph_format.space_before = Pt(2)
    rk = p_kw.add_run("Palabras clave: ")
    rk.bold = True
    rk.font.size = Pt(9.5)
    rv = p_kw.add_run(
        "Tamizaje de cáncer cervicouterino; Redes neuronales convolucionales; IA Explicable (XAI); Grad-CAM; "
        "Score-CAM; Deletion AUC; TreeSHAP; Calibración de umbrales; SIPaKMeD."
    )
    rv.font.size = Pt(9.5)

    out_path = os.path.join(BASE_DIR, "01_Resumen_Propuesta_ANID_ES.docx")
    doc.save(out_path)
    print(f"[+] Guardado: {out_path}")


# =============================================================================
# 2. INVESTIGACIÓN PROPUESTA (Máx. 10 páginas, Carta, Arial 10, secciones a–f)
# =============================================================================
def build_proposed_research_es():
    with open(os.path.join(BASE_DIR, "fair_cnn_sipakmed_results.json"), "r", encoding="utf-8") as f:
        fair_data = json.load(f)
    with open(os.path.join(BASE_DIR, "fair_xai_sipakmed_metrics.json"), "r", encoding="utf-8") as f:
        xai_data = json.load(f)

    doc = new_letter_arial10_doc(margin_in=0.72)
    add_section_banner(doc, "INVESTIGACIÓN PROPUESTA (PROPOSED RESEARCH)")

    # a) Fundamentos teórico-conceptuales y estado del arte
    add_h1(doc, "a) Fundamentos Teórico-Conceptuales y Estado del Arte que Sustentan la Propuesta")

    add_h2(doc, "a.1. Contexto Clínico y Revisión Sistemática de Literatura")
    doc.add_paragraph(
        "El cáncer cervicouterino (CaCu) evoluciona mediante lesiones precursoras intraepiteliales originadas "
        "principalmente por la infección persistente de Virus del Papiloma Humano (VPH) de alto riesgo. Aunque "
        "la citología de Papanicolaou (Pap) permite intervenir de manera oportuna, GLOBOCAN estima cerca de "
        "340.000 muertes anuales en el mundo y DEIS–MINSAL reporta alrededor de 550 muertes al año en Chile "
        "(incidencia de 9.1 por 100.000 mujeres). La inspección microscópica manual presenta una sensibilidad "
        "muy variable (51%–95%) debido a la alta densidad celular por frotis, heterogeneidad de tinción y "
        "fatiga visual."
    )
    doc.add_paragraph(
        "Para fundamentar la propuesta se ejecutó una revisión sistemática de literatura (2017–2025) en IEEE "
        "Xplore, Scopus, PubMed y ScienceDirect mediante la consulta ('cervical cancer' OR 'Pap smear' OR "
        "'cytology') AND ('deep learning' OR 'CNN' OR 'machine learning') AND ('explainable' OR 'XAI' OR "
        "'Grad-CAM' OR 'Score-CAM' OR 'SHAP'). Los estudios empíricos revisados por pares sobre repositorios "
        "públicos (SIPaKMeD, Herlev, RIVA, UCI) se sintetizaron en tres ejes: (1) transfer learning con CNN en "
        "citología, (2) modelado tabular desbalanceado y (3) fidelidad cuantitativa en XAI."
    )

    add_h2(doc, "a.2. Fundamentos Teórico-Conceptuales")
    add_bullet(
        doc,
        "Morfología Citológica y Transfer Learning en CNNs: ",
        "La clasificación celular cervical distingue células escamosas normales (superficiales-intermedias y "
        "parabasales), reactivas benignas (metaplásicas) y anormales con hipercromasia nuclear, relación "
        "núcleo–citoplasma alterada y halo perinuclear (koilocíticas y disqueratósicas) (Plissiti et al., 2018). "
        "El transfer learning inicializa pesos desde ImageNet-1K en cinco paradigmas: convoluciones secuenciales "
        "(AlexNet), conexiones residuales (ResNet50; He et al., 2016), módulos multi-escala con supervisión "
        "auxiliar a 299×299 (InceptionV3; Szegedy et al., 2016), residuales invertidos separables (MobileNetV2; "
        "Sandler et al., 2018) y escalado compuesto (EfficientNet-B0; Tan & Le, 2019). Dado que las texturas "
        "citológicas teñidas difieren de imágenes naturales, se requiere fine-tuning completo con normalización "
        "ImageNet consistente para adaptar Batch Normalization y filtros convolucionales.",
    )
    add_bullet(
        doc,
        "Aprendizaje Tabular Desbalanceado y Calibración: ",
        "En datos clínicos de baja prevalencia positiva (~6.2% en UCI; Fernandes et al., 2017), el corte por "
        "defecto p = 0.50 produce la paradoja del accuracy. SMOTE (Chawla et al., 2002) balancea el conjunto de "
        "entrenamiento en el espacio de atributos, pero altera las probabilidades a priori y puede inducir "
        "sobreconfianza en modelos de boosting. La calibración fuera de muestra (maximizando el índice de "
        "Youden J = Sensibilidad + Especificidad − 1 en validación cruzada) separa la elección del punto de "
        "operación de la evaluación final.",
    )
    add_bullet(
        doc,
        "Inteligencia Artificial Explicable (XAI) y Fidelidad Cuantitativa: ",
        "De acuerdo con Arrieta et al. (2020), la confianza clínica se apoya en transparencia, interpretabilidad "
        "y auditabilidad. En modelos basados en árboles, TreeSHAP (Lundberg & Lee, 2017) calcula valores "
        "exactos de Shapley en espacio log-odds. En CNNs, Grad-CAM (Selvaraju et al., 2017) pondera mapas "
        "convolucionales por gradientes promediados, mientras Score-CAM (Wang et al., 2020) prescinde de "
        "gradientes ponderando cada máscara de activación por la probabilidad obtenida en inferencia directa. "
        "La fidelidad espacial se audita objetivamente con Deletion AUC: al ocultar progresivamente píxeles de "
        "mayor a menor saliencia, un AUC menor indica caída más rápida de confianza y mayor fidelidad.",
    )

    add_h2(doc, "a.3. Estado del Arte Actualizado y Brechas de Investigación")
    add_table(
        doc,
        ["Área de investigación", "Estado del arte vigente", "Brecha / limitación detectada", "Aporte de la propuesta"],
        [
            [
                "CNN en citología (SIPaKMeD / Herlev / RIVA)",
                "CNNs y ViTs con 92%–98% de exactitud en células recortadas; desempeño menor en 8 clases Bethesda (RIVA).",
                "Frameworks heterogéneos, normalización inconsistente (1/255 vs. ImageNet), backbones congelados y mezcla de frotis/recortes.",
                "Protocolo unificado en PyTorch sin confusores en 5 familias CNN sobre SIPaKMeD CROPPED + validación cruzada entre datasets.",
            ],
            [
                "XAI visual en patología digital",
                "Superposiciones cualitativas de Grad-CAM sobre ejemplos seleccionados.",
                "Ausencia de métricas de fidelidad por perturbación y escasa cuantificación del trade-off exactitud–localización.",
                "Grad-CAM y Score-CAM reales auditados con Deletion/Insertion AUC sobre muestra estratificada idéntica en las 5 CNNs.",
            ],
            [
                "Riesgo clínico tabular (UCI)",
                "RF, XGBoost y SVM combinados con SMOTE.",
                "Fuga de datos recurrente (conservar Hinselmann/Schiller/Citology o SMOTE previo al split) y umbral fijo 0.50.",
                "Pipeline sin fuga, contraste con Baseline Dummy, calibración Youden 5-fold en CV y auditoría TreeSHAP vs. Gini.",
            ],
        ],
        caption="Tabla 1. Síntesis crítica del estado del arte actualizado, brechas y aportes de la propuesta.",
    )

    # b) Preguntas, hipótesis y objetivos
    add_h1(doc, "b) Preguntas de Investigación, Hipótesis y Objetivos")

    add_h2(doc, "b.1. Preguntas de Investigación")
    add_bullet(doc, "PI1: ", "Bajo un protocolo unificado en PyTorch, ¿cómo se comparan cinco arquitecturas CNN preentrenadas en F1-Macro, AUC-ROC y eficiencia paramétrica sobre citología celular individual (SIPaKMeD CROPPED)?")
    add_bullet(doc, "PI2: ", "¿Una mayor exactitud entre arquitecturas CNN se traduce en mayor fidelidad espacial de mapas Grad-CAM y Score-CAM reales (menor Deletion AUC), o emerge un compromiso no monótono?")
    add_bullet(doc, "PI3: ", "En la extensión tabular (UCI), ¿en qué medida la calibración de umbrales fuera de muestra recupera sensibilidad bajo desbalance 15.1:1, y cuán consistentes son las atribuciones TreeSHAP y Gini?")

    add_h2(doc, "b.2. Hipótesis de Investigación Evaluables Experimentalmente")
    add_bullet(
        doc,
        "H1 (Convergencia Arquitectónica bajo Protocolo Controlado): ",
        "Bajo idéntico framework, normalización ImageNet, partición estratificada fija y fine-tuning completo "
        "en SIPaKMeD CROPPED, las arquitecturas profundas residuales y multi-escala (ResNet50, InceptionV3) "
        "alcanzan un F1-Macro y AUC-ROC iguales o superiores a arquitecturas más superficiales (AlexNet), "
        "demostrando que el colapso previo obedecía a confusores del pipeline y no a la profundidad de la red.",
    )
    add_bullet(
        doc,
        "H2 (Compromiso No Monótono entre Exactitud y Fidelidad Espacial): ",
        "Maximizar la exactitud en redes profundas no minimiza estrictamente el Deletion AUC; las arquitecturas "
        "con grillas convolucionales finales más gruesas (ResNet50 en 7×7) exhiben mayor Deletion AUC (mapas "
        "más difusos) que arquitecturas multi-escala o más localizadas (InceptionV3, AlexNet, MobileNetV2), "
        "haciendo necesaria una selección multi-objetivo para despliegues clínicos auditables.",
    )
    add_bullet(
        doc,
        "H3 (Calibración Fuera de Muestra y Consistencia de Atribución Tabular): ",
        "En datos clínicos UCI desbalanceados, la calibración de umbral por índice de Youden en validación "
        "cruzada aumenta la sensibilidad en prueba frente a p = 0.50 en ensambles bien calibrados (Random "
        "Forest), mientras el boosting tras SMOTE (XGBoost) requiere calibración probabilística explícita; "
        "simultáneamente, TreeSHAP y Gini convergen en los mismos cinco factores de riesgo vinculados al VPH.",
    )

    add_h2(doc, "b.3. Objetivo General y Objetivos Específicos")
    doc.add_paragraph(
        "Objetivo General: Diseñar, implementar y validar empíricamente un marco reproducible de evaluación "
        "comparativa y explicabilidad que cuantifique el compromiso entre exactitud diagnóstica y fidelidad "
        "explicativa en modelos de aprendizaje profundo para el tamizaje citológico de cáncer cervicouterino, "
        "complementado con una extensión clínica tabular."
    )
    add_bullet(doc, "OE1: ", "Estandarizar el preprocesamiento sin fuga y particiones estratificadas fijas (seed=42) para SIPaKMeD CROPPED (dominio principal) y UCI (extensión tabular).")
    add_bullet(doc, "OE2: ", "Entrenar y comparar cinco CNNs preentrenadas (ResNet50, InceptionV3, EfficientNet-B0, AlexNet, MobileNetV2) bajo condiciones homogéneas de fine-tuning en PyTorch.")
    add_bullet(doc, "OE3: ", "Generar mapas reales Grad-CAM y Score-CAM desde los pesos entrenados y evaluar su fidelidad espacial mediante Deletion AUC (e Insertion AUC en capas finales e intermedias).")
    add_bullet(doc, "OE4: ", "Evaluar cinco clasificadores tabulares frente a un Baseline Dummy en UCI, ejecutar calibración de umbrales en CV 5-fold y auditar la consistencia entre TreeSHAP y Gini.")
    add_bullet(doc, "OE5: ", "Evaluar generalización cruzada entre datasets (SIPaKMeD → Herlev/RIVA) con agrupación por frotis cuando exista trazabilidad, e integrar los modelos auditados en OncoPredict AI.")

    # c) Metodología
    add_h1(doc, "c) Metodología y Validación Preliminar")

    add_h2(doc, "c.1. Protocolo del Dominio Principal (SIPaKMeD CROPPED — 5 CNNs + XAI Real)")
    doc.add_paragraph(
        "Para evitar fuga entre escalas de frotis completos (966 imágenes) y células recortadas, se emplean "
        "exclusivamente las 4.049 células individuales de SIPaKMeD CROPPED (Dyskeratotic: 813, Koilocytotic: "
        "825, Metaplastic: 793, Parabasal: 787, Superficial-Intermediate: 831), particionadas una sola vez de "
        "forma estratificada (seed=42) en 70% entrenamiento (2.834), 15% validación (607) y 15% prueba aislada "
        "(608). Todas las redes usan pesos PyTorch 2.8 IMAGENET1K_V1, normalización ImageNet (media [0.485, "
        "0.456, 0.406], desv. est. [0.229, 0.224, 0.225]), aumento geométrico idéntico en train (volteos H/V "
        "p=0.5, rotación ±15°), cabeza Dropout(0.3)+Linear(5), fine-tuning completo, AdamW (lr=1e-4, "
        "weight_decay=1e-4), batch size 32, ReduceLROnPlateau (factor=0.5, patience=2), máx. 12 épocas y "
        "selección por menor pérdida de validación. La entrada es 224×224 salvo en InceptionV3, que exige "
        "resolución nativa 299×299 y pérdida auxiliar (0.4·L_aux) en torchvision."
    )
    doc.add_paragraph(
        "La explicabilidad visual extrae activaciones reales de la última capa convolucional (layer4[-1] en "
        "ResNet50, Mixed_7c en InceptionV3 y features[-1] en AlexNet, MobileNetV2 y EfficientNet-B0). Tanto "
        "Grad-CAM como Score-CAM por lotes se evalúan mediante Deletion AUC en 50 pasos sobre el mismo "
        "subconjunto estratificado de prueba (una célula por clase en la fase preliminar, ampliándose al "
        "conjunto completo de prueba junto con Insertion AUC y layer3 14×14 de ResNet50 en la Fase 2)."
    )

    add_h2(doc, "c.2. Extensión Tabular Complementaria (UCI)")
    doc.add_paragraph(
        "En UCI (858 pacientes, 36 atributos) se eliminan los exámenes diagnósticos concurrentes (Hinselmann, "
        "Schiller, Citology) para evitar fuga de datos hacia Biopsy, conservando 32 predictores. Tras la "
        "división estratificada 85/15 (train n=729; test n=129 con 8 positivos, razón 15.1:1), la imputación "
        "por mediana, el escalado estándar y SMOTE (1.364 registros balanceados) se ajustan estrictamente en "
        "entrenamiento. Regresión Logística, SVM (RBF), Árbol de Decisión, Random Forest y XGBoost se comparan "
        "frente a un Dummy Trivial; los umbrales p* se calibran mediante CV estratificada 5-fold dentro de "
        "train (índice de Youden) y XGBoost se audita con TreeSHAP exacto."
    )

    add_h2(doc, "c.3. Resultados Preliminares Controlados que Respaldan la Factibilidad")
    xai_map = {x["model"]: x for x in xai_data["xai_metrics"]}
    prev_map = {
        "ResNet50": "33.17%*",
        "InceptionV3": "41.86%*",
        "EfficientNet_B0": "94.42%",
        "AlexNet": "93.63%",
        "MobileNetV2": "49.35%*",
    }
    ordered = sorted(fair_data["results"], key=lambda r: r["accuracy"], reverse=True)
    rows = []
    for r in ordered:
        m = r["model"]
        xm = xai_map[m]
        rows.append([
            m + (" (299px)" if m == "InceptionV3" else ""),
            prev_map[m],
            f"{r['accuracy']:.2f}%",
            f"{r['f1']:.2f}%",
            f"{r['auc_roc']:.2f}%",
            f"{r['total_params']/1e6:.2f} M",
            f"{xm['gradcam_deletion_auc_mean']:.4f}",
            f"{xm['scorecam_deletion_auc_mean']:.4f}",
        ])

    add_table(
        doc,
        ["Arquitectura", "Acc. previa", "Acc. unificada", "F1-Macro", "AUC-ROC", "Params", "Grad-CAM (↓)", "Score-CAM (↓)"],
        rows,
        caption="Tabla 2. Resultados preliminares controlados en SIPaKMeD CROPPED (prueba n=608) y Deletion AUC real (subconjunto estratificado idéntico, n=5). *Ejecuciones previas en Keras con capas congeladas y rescale=1/255.",
        highlight_row=1,
    )

    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura4_comparacion_justa_cnn_sipakmed.png"),
        "Figura 1. Benchmark controlado preliminar de 5 CNNs en SIPaKMeD (prueba n=608) y curvas de exactitud en validación.",
        width_in=6.0,
    )
    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura2_explicabilidad_visual_xai.png"),
        "Figura 2. Mapas reales Grad-CAM y Score-CAM calculados desde ResNet50 (layer4[-1]) sobre células de prueba.",
        width_in=6.0,
    )

    doc.add_paragraph(
        "Los datos preliminares respaldan H1–H3: unificar el protocolo en PyTorch incrementó ResNet50 en "
        "+64.36 pp e InceptionV3 en +55.51 pp; InceptionV3 alcanzó el mejor equilibrio rendimiento–fidelidad "
        "(97.37% de exactitud y Score-CAM Deletion AUC de 0.3926 frente a 0.6161 en ResNet50); y la calibración "
        "Youden fuera de muestra en UCI elevó la sensibilidad de Random Forest de 12.50% a 75.00% (p*=0.130, "
        "6/8 positivos), mientras XGBoost (p*=0.105) se mantuvo en 12.50% por sobreconfianza post-SMOTE, "
        "motivando la calibración probabilística (Platt/isotónica) en la Fase 3."
    )

    # d) Plan de trabajo / Carta Gantt
    add_h1(doc, "d) Plan de Trabajo y Carta Gantt")
    add_table(
        doc,
        ["Etapa / Actividad", "OE", "Oct–Dic 26", "Ene–Feb 27", "Mar–Abr 27", "May–Jun 27", "Entregable"],
        [
            ["1. RSL, pipelines sin fuga y diseño del protocolo", "OE1", "██ Listo", "", "", "", "Scripts validados e informe Taller Tesis II"],
            ["2. Benchmark controlado 5 CNN en SIPaKMeD", "OE2", "██ Listo", "", "", "", "fair_cnn_sipakmed_results.json y pesos"],
            ["3. Grad-CAM/Score-CAM reales + Del-AUC inicial", "OE3", "██ Listo", "", "", "", "xai_modules/ y auditoría XAI preliminar"],
            ["4. Deletion/Insertion AUC full-test y layer3", "OE3", "", "████", "", "", "Comparación estadística XAI (IC 95%)"],
            ["5. Split por frotis y cruce a Herlev / RIVA", "OE5", "", "██", "████", "", "Benchmark de cambio de dominio"],
            ["6. Calibración probabilística tabular (Platt/Iso)", "OE4", "", "", "████", "", "Umbrales calibrados de tamizaje UCI"],
            ["7. Integración PyTorch/XAI en OncoPredict AI", "OE5", "", "", "██", "██", "Prototipo web CDSS auditable"],
            ["8. Manuscrito de tesis y artículo científico", "Todos", "", "", "", "████", "Tesis final y artículo sometido"],
        ],
        caption="Tabla 3. Carta Gantt y cronograma de hitos (octubre 2026 – junio 2027).",
        font_size=8.2,
    )

    # e) Capacidad del equipo de investigación
    add_h1(doc, "e) Antecedentes que Demuestran la Capacidad del Equipo de Investigación")
    doc.add_paragraph(
        "La investigación se desarrolla en el Departamento de Ingeniería de Sistemas y Computación (DISC) de "
        "la Universidad Católica del Norte (UCN), Antofagasta, Chile, con apoyo del proyecto regional "
        "'Formación de Capital Humano Avanzado en Inteligencia Artificial para la Revolución Digital de la "
        "Región de Antofagasta' (BIP 40074839-0)."
    )
    add_bullet(
        doc,
        "Investigador Principal (Jacinto Alexander Acosta Zambrano): ",
        "Estudiante de postgrado en Ciencia de Datos / Computación en UCN con capacidad probada de desarrollo "
        "de extremo a extremo en PyTorch, Scikit-learn, XGBoost, Flask e implementación de módulos XAI. Ha "
        "construido el repositorio reproducible OncoPredict AI (https://github.com/j-alexander-acosta/OncoPredict-AI), "
        "implementado módulos propios de Score-CAM por lotes, Grad-CAM y Deletion AUC, y presentado avances "
        "en la XVII Conferencia Internacional de Computación e Informática del Norte de Chile (INFONOR).",
    )
    add_bullet(
        doc,
        "Profesor Supervisor (Dr. Claudio Meneses Villegas): ",
        "Académico titular del DISC–UCN con amplia trayectoria en dirección de tesis y publicaciones en "
        "aprendizaje automático, minería de datos e inteligencia artificial aplicada, aportando supervisión "
        "metodológica, revisión experimental y orientación editorial.",
    )

    # f) Novedad científica o tecnológica
    add_h1(doc, "f) Novedad Científica y Tecnológica de la Propuesta")
    add_bullet(
        doc,
        "Novedad Científica — Cuantificación Controlada del Compromiso Exactitud–Fidelidad: ",
        "A diferencia de estudios previos en citología cervical que reportan exactitud aislada o mapas de calor "
        "anecdóticos, esta propuesta aísla el efecto arquitectónico de los confusores de framework/normalización "
        "y demuestra empíricamente que las redes más exactas (ResNet50) no producen necesariamente las "
        "explicaciones espacialmente más fieles, estableciendo un criterio multi-objetivo (Accuracy/F1 vs. "
        "Deletion/Insertion AUC).",
    )
    add_bullet(
        doc,
        "Novedad Tecnológica — Prototipo CDSS Dual Auditable (OncoPredict AI): ",
        "Integra modelos PyTorch reproducibles, explicabilidad visual real sin gradientes (Score-CAM) y con "
        "gradientes (Grad-CAM), y atribuciones TreeSHAP en una interfaz web orientada a auditoría clínica "
        "transparente, sentando la base técnica para flujos Human-in-the-Loop en tamizaje regional.",
    )

    # Referencias
    add_h1(doc, "Referencias")
    refs = [
        "Arrieta, A. B., Díaz-Rodríguez, N., Del Ser, J., Bennetot, A., Tabik, S., Barbado, A., ... & Herrera, F. (2020). Explainable Artificial Intelligence (XAI): Concepts, taxonomies, opportunities and challenges toward responsible AI. Information Fusion, 58, 82–115.",
        "Chawla, N. V., Bowyer, K. W., Hall, L. O., & Kegelmeyer, W. P. (2002). SMOTE: Synthetic minority over-sampling technique. Journal of Artificial Intelligence Research, 16, 321–357.",
        "Fernandes, K., Cardoso, J. S., & Fernandes, J. (2017). Transfer learning with partial observability applied to cervical cancer screening. Iberian Conference on Pattern Recognition and Image Analysis (IbPRIA), 243–250.",
        "He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep residual learning for image recognition. IEEE/CVF CVPR, 770–778.",
        "Lundberg, S. M., & Lee, S. I. (2017). A unified approach to interpreting model predictions. Advances in Neural Information Processing Systems (NeurIPS), 30.",
        "Plissiti, M. E., Dimitrakopoulos, P., Sfikas, G., Nikou, C., Krikoni, O., & Charchanti, A. (2018). SIPaKMeD: A new dataset for feature and image based classification of normal and pathological cervical cells in Pap smear images. IEEE ICIP, 3144–3148.",
        "Sandler, M., Howard, A., Zhu, M., Zhmoginov, A., & Chen, L. C. (2018). MobileNetV2: Inverted residuals and linear bottlenecks. IEEE/CVF CVPR, 4510–4520.",
        "Selvaraju, R. R., Cogswell, M., Das, A., Vedantam, R., Parikh, D., & Batra, D. (2017). Grad-CAM: Visual explanations from deep networks via gradient-based localization. IEEE/CVF ICCV, 618–626.",
        "Szegedy, C., Vanhoucke, V., Ioffe, S., Shlens, J., & Wojna, Z. (2016). Rethinking the inception architecture for computer vision. IEEE/CVF CVPR, 2818–2826.",
        "Tan, M., & Le, Q. (2019). EfficientNet: Rethinking model scaling for convolutional neural networks. ICML, 6105–6114.",
        "Wang, H., Wang, Z., Du, M., Yang, F., Zhang, Z., Ding, S., ... & Hu, X. (2020). Score-CAM: Score-weighted visual explanations for convolutional neural networks. IEEE/CVF CVPR Workshops, 24–25.",
    ]
    for ref in refs:
        p = doc.add_paragraph(ref)
        p.paragraph_format.left_indent = Inches(0.28)
        p.paragraph_format.first_line_indent = Inches(-0.28)
        p.paragraph_format.space_after = Pt(2.5)
        for run in p.runs:
            run.font.name = "Arial"
            run.font.size = Pt(8.8)

    out_path = os.path.join(BASE_DIR, "02_Investigacion_Propuesta_ANID_ES.docx")
    doc.save(out_path)
    print(f"[+] Guardado: {out_path}")


# =============================================================================
# 3. RECURSOS DISPONIBLES (Máx. 1 página, Carta, Arial 10)
# =============================================================================
def build_available_resources_es():
    doc = new_letter_arial10_doc(margin_in=0.7)
    add_section_banner(doc, "RECURSOS DISPONIBLES (AVAILABLE RESOURCES)")

    doc.add_paragraph(
        "La Institución Patrocinante —Universidad Católica del Norte (UCN), a través de la Facultad de "
        "Ingeniería y Ciencias Geológicas y el Departamento de Ingeniería de Sistemas y Computación (DISC)— "
        "compromete los siguientes recursos humanos, computacionales, bibliográficos y de infraestructura para "
        "asegurar el desarrollo adecuado de la investigación y el cumplimiento de los objetivos (OE1–OE5)."
    )

    add_h2(doc, "1. Recursos Humanos Comprometidos por la Institución Patrocinante")
    add_bullet(
        doc,
        "Investigador Principal (Tesista de Postgrado): ",
        "Jacinto Alexander Acosta Zambrano, con dedicación comprometida para diseño experimental, entrenamiento "
        "de redes profundas, desarrollo de módulos XAI, análisis estadístico y redacción científica, respaldado "
        "por el programa regional de capital humano avanzado BIP 40074839-0.",
    )
    add_bullet(
        doc,
        "Profesor Supervisor y Comisión de Tesis: ",
        "Dr. Claudio Meneses Villegas (DISC–UCN) a cargo de la dirección metodológica, validación experimental "
        "y orientación de publicaciones, junto con la evaluación periódica de la Comisión de Tesis del DISC–UCN.",
    )

    add_h2(doc, "2. Recursos Materiales, Computacionales y de Infraestructura")
    add_table(
        doc,
        ["Categoría de recurso", "Activos institucionales / del proyecto disponibles", "Aporte a la ejecución"],
        [
            [
                "Hardware de cómputo",
                "Estación de trabajo Apple Silicon (ARM64) con aceleración GPU Metal (MPS) y estaciones de laboratorio del DISC–UCN.",
                "Permite entrenamiento unificado en PyTorch de 5 CNNs (ya ejecutado en SIPaKMeD) y despliegue local de Flask.",
            ],
            [
                "Software y reproducibilidad",
                "Ecosistema open-source (Python 3.9, PyTorch 2.8, Torchvision, Scikit-learn, XGBoost, Flask) y repositorio GitHub OncoPredict-AI.",
                "Sin costos de licenciamiento; garantiza reproducibilidad determinista (seed=42) y auditoría modular XAI.",
            ],
            [
                "Datasets públicos curados",
                "Copias locales estructuradas de SIPaKMeD (CROPPED y frotis completos), Herlev, RIVA (2025) y UCI Cervical Cancer.",
                "Habilita experimentos inmediatos en dominio principal, extensión tabular y pruebas de generalización cruzada.",
            ],
            [
                "Infraestructura bibliográfica y física",
                "Suscripciones de Biblioteca UCN (IEEE Xplore, Scopus, ScienceDirect, PubMed) y espacios de trabajo/salas del DISC.",
                "Respalda actualización continua de la RSL, defensas ante comisión y redacción de artículos.",
            ],
        ],
        caption="Tabla 1. Resumen de recursos materiales e institucionales comprometidos.",
        font_size=8.6,
    )

    add_h2(doc, "3. Complementariedad con los Recursos Solicitados")
    doc.add_paragraph(
        "Los recursos institucionales comprometidos por la UCN cubren íntegramente el hardware base, software "
        "abierto, datasets curados, acceso bibliográfico y supervisión académica, eliminando retrasos de puesta "
        "en marcha (la Fase 1 ya se encuentra completada). Eventuales recursos adicionales solicitados —como "
        "horas de cómputo GPU en la nube para ampliar Score-CAM de 2.048 canales a las 608 imágenes completas "
        "de prueba y capas intermedias, o gastos de difusión científica (inscripción en congresos y publicación "
        "open-access)— complementan directamente la base instalada sin duplicar inversión, maximizando la "
        "eficiencia y el impacto científico del proyecto."
    )

    out_path = os.path.join(BASE_DIR, "03_Recursos_Disponibles_ANID_ES.docx")
    doc.save(out_path)
    print(f"[+] Guardado: {out_path}")


if __name__ == "__main__":
    build_proposal_abstract_es()
    build_proposed_research_es()
    build_available_resources_es()
