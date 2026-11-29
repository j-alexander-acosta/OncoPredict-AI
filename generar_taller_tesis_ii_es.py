"""
Genera el Informe de Avance de Investigación para Taller de Tesis II en Español,
siguiendo una estructura académica de referencia ANID/CORFO y cubriendo todos
los apartados mínimos exigidos:
  1. Título Tentativo
  2. Resumen
  3. Introducción (Motivación, Contexto, Planteamiento, Relevancia y Preguntas)
  4. Revisión Sistemática de Literatura (RSL)
  5. Marco Teórico
  6. Estado del Arte Actualizado y Brechas de Investigación
  7. Hipótesis de Investigación (Evaluables Experimentalmente)
  8. Objetivo General y Objetivos Específicos
  9. Avances Experimentales Preliminares y Plan de Trabajo (Hitos ANID)
  10. Referencias

Salida: Informe_Avance_Taller_Tesis_II_ES.docx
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
BLUE = RGBColor(0x1E, 0x4E, 0x79)
DARK = RGBColor(0x22, 0x22, 0x22)
MUTED = RGBColor(0x55, 0x55, 0x55)


def configure_doc(doc: Document):
    for section in doc.sections:
        section.top_margin = Inches(0.85)
        section.bottom_margin = Inches(0.85)
        section.left_margin = Inches(0.95)
        section.right_margin = Inches(0.95)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = DARK
    normal.paragraph_format.space_after = Pt(5.5)
    normal.paragraph_format.line_spacing = 1.15


def add_cover_page(doc: Document):
    p_u = doc.add_paragraph()
    p_u.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_u.paragraph_format.space_before = Pt(20)
    p_u.paragraph_format.space_after = Pt(4)
    r = p_u.add_run("UNIVERSIDAD CATÓLICA DEL NORTE")
    r.bold = True
    r.font.size = Pt(14)
    r.font.color.rgb = NAVY

    p_f = doc.add_paragraph()
    p_f.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_f.paragraph_format.space_after = Pt(36)
    r = p_f.add_run(
        "Facultad de Ingeniería y Ciencias Geológicas\n"
        "Departamento de Ingeniería de Sistemas y Computación\n"
        "Asignatura: Taller de Tesis II — Evaluación Cualitativa de Avance y Progreso"
    )
    r.font.size = Pt(10.5)
    r.font.color.rgb = MUTED

    p_tag = doc.add_paragraph()
    p_tag.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tag.paragraph_format.space_after = Pt(10)
    r = p_tag.add_run("PROPUESTA E INFORME DE AVANCE DE INVESTIGACIÓN (REFERENCIA ANID / CORFO)")
    r.bold = True
    r.font.size = Pt(11.5)
    r.font.color.rgb = BLUE

    p_t = doc.add_paragraph()
    p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t.paragraph_format.space_after = Pt(14)
    r = p_t.add_run(
        "Título Tentativo:\n"
        "Evaluación del Compromiso entre Rendimiento Predictivo y Explicabilidad en el "
        "Tamizaje de Cáncer Cervicouterino Mediante Redes Neuronales Convolucionales "
        "Controladas y Métodos de Atribución Visual y Tabular Post-Hoc"
    )
    r.bold = True
    r.font.size = Pt(17)
    r.font.color.rgb = NAVY

    p_s = doc.add_paragraph()
    p_s.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_s.paragraph_format.space_after = Pt(42)
    r = p_s.add_run(
        "Documento Escrito de Avance de Investigación para Evaluación Cualitativa de la Comisión"
    )
    r.italic = True
    r.font.size = Pt(10.5)
    r.font.color.rgb = MUTED

    meta = [
        ("Estudiante", "Jacinto Alexander Acosta Zambrano"),
        ("Profesor Supervisor", "Dr. Claudio Meneses Villegas"),
        ("Asignatura", "Taller de Tesis II"),
        ("Fecha de Entrega", "23 de diciembre de 2026"),
        ("Repositorio de Código", "https://github.com/j-alexander-acosta/OncoPredict-AI"),
        ("Ciudad", "Antofagasta, Chile"),
    ]
    for k, v in meta:
        pm = doc.add_paragraph()
        pm.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pm.paragraph_format.space_after = Pt(4)
        rk = pm.add_run(f"{k}: ")
        rk.bold = True
        rk.font.size = Pt(10.5)
        rv = pm.add_run(v)
        rv.font.size = Pt(10.5)

    doc.add_page_break()


def add_h1(doc: Document, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(13.5)
    r.font.color.rgb = NAVY
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="2" w:color="14284B"/></w:pBdr>')
    p._p.get_or_add_pPr().append(pBdr)


def add_h2(doc: Document, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(11.5)
    r.font.color.rgb = BLUE


def add_bullet(doc: Document, lead: str, body: str):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3.5)
    if lead:
        r1 = p.add_run(lead)
        r1.bold = True
    p.add_run(body)


def style_cell_shading(cell, fill_hex: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def add_table(doc: Document, headers: list, rows: list, caption: str = None, highlight_row: int = None):
    if caption:
        pc = doc.add_paragraph()
        pc.paragraph_format.space_before = Pt(7)
        pc.paragraph_format.space_after = Pt(3)
        pc.paragraph_format.keep_with_next = True
        rc = pc.add_run(caption)
        rc.bold = True
        rc.font.size = Pt(9.5)
        rc.font.color.rgb = DARK

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(str(h))
        r.bold = True
        r.font.size = Pt(8.8)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        style_cell_shading(cell, "14284B")

    for r_idx, row in enumerate(rows):
        if highlight_row is not None and r_idx == highlight_row:
            bg = "E6F4EA"
        else:
            bg = "F4F7FA" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            cell = table.rows[r_idx + 1].cells[c_idx]
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(str(val))
            r.font.size = Pt(8.5)
            if c_idx == 0:
                r.bold = True
            style_cell_shading(cell, bg)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)


def add_figure(doc: Document, img_path: str, caption: str, width_in: float = 6.1):
    if not os.path.exists(img_path):
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(img_path, width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(7)
    r = p_cap.add_run(caption)
    r.italic = True
    r.font.size = Pt(9)
    r.font.color.rgb = MUTED


def build_spanish_thesis_report():
    with open(os.path.join(BASE_DIR, "fair_cnn_sipakmed_results.json"), "r", encoding="utf-8") as f:
        fair_data = json.load(f)
    with open(os.path.join(BASE_DIR, "fair_xai_sipakmed_metrics.json"), "r", encoding="utf-8") as f:
        xai_data = json.load(f)

    doc = Document()
    configure_doc(doc)
    add_cover_page(doc)

    # =========================================================================
    # 1. TÍTULO TENTATIVO Y 2. RESUMEN
    # =========================================================================
    add_h1(doc, "1. Título Tentativo")
    p_tt = doc.add_paragraph()
    r = p_tt.add_run(
        "Evaluación del Compromiso entre Rendimiento Predictivo y Explicabilidad en el "
        "Tamizaje de Cáncer Cervicouterino Mediante Redes Neuronales Convolucionales "
        "Controladas y Métodos de Atribución Visual y Tabular Post-Hoc"
    )
    r.bold = True
    r.font.size = Pt(11.5)
    r.font.color.rgb = NAVY

    add_h1(doc, "2. Resumen")
    doc.add_paragraph(
        "El cáncer cervicouterino (CaCu) continúa siendo una de las principales causas prevenibles de "
        "mortalidad oncológica femenina en el mundo, con cerca de 340.000 muertes anuales concentradas en "
        "países de ingresos medios y bajos. Aunque los modelos de aprendizaje automático y aprendizaje profundo "
        "alcanzan altas tasas de acierto en citología digital y registros clínicos, su transferencia a sistemas "
        "de apoyo a la decisión clínica (CDSS) enfrenta tres problemas abiertos: (i) variables confusoras entre "
        "pipelines de entrenamiento heterogéneos que distorsionan la comparación entre arquitecturas, "
        "(ii) dependencia de mapas de saliencia puramente cualitativos sin métricas objetivas de fidelidad "
        "espacial, y (iii) efectos de desbalance severo en datos tabulares donde una exactitud alta oculta una "
        "sensibilidad cercana a cero."
    )
    doc.add_paragraph(
        "Esta tesis estudia el compromiso entre desempeño diagnóstico y fidelidad explicativa cuantitativa en "
        "el tamizaje temprano de CaCu. Para asegurar profundidad metodológica, se define como dominio principal "
        "la clasificación celular individual sobre SIPaKMeD (subconjunto CROPPED: 4.049 células en cinco "
        "categorías morfológicas) y como extensión complementaria la predicción clínica tabular sobre el "
        "conjunto UCI Cervical Cancer Risk Factors (858 registros, 32 predictores sin fuga de datos). Cinco "
        "redes neuronales convolucionales preentrenadas —ResNet50, InceptionV3, EfficientNet-B0, AlexNet y "
        "MobileNetV2— se evalúan bajo un protocolo unificado en PyTorch junto con mapas reales de Grad-CAM y "
        "Score-CAM auditados mediante Deletion AUC. Los experimentos preliminares controlados muestran que "
        "eliminar las variables confusoras revierte el ranking previo (elevando ResNet50 de 33.17% a 97.53% e "
        "InceptionV3 de 41.86% a 97.37% en prueba) y evidencia una relación no monótona entre exactitud y "
        "localización: InceptionV3 logra el mejor equilibrio global (97.37% de exactitud, 99.89% de AUC-ROC y "
        "menor Score-CAM Deletion AUC = 0.3926 frente a 0.6161 en ResNet50). En la extensión tabular, la "
        "calibración de umbrales fuera de muestra (índice de Youden en validación cruzada) incrementa la "
        "sensibilidad de Random Forest de 12.50% a 75.00%, mientras TreeSHAP y Gini convergen en los mismos "
        "cinco predictores epidemiológicos. Estos avances establecen la base empírica para estudios de "
        "selección multi-objetivo y generalización entre dominios en la siguiente etapa de la tesis."
    )
    p_kw = doc.add_paragraph()
    rk = p_kw.add_run("Palabras clave: ")
    rk.bold = True
    p_kw.add_run(
        "Tamizaje de cáncer cervicouterino; Redes neuronales convolucionales; Inteligencia Artificial Explicable "
        "(XAI); Grad-CAM; Score-CAM; Deletion AUC; TreeSHAP; Calibración de umbrales; SIPaKMeD."
    )

    # =========================================================================
    # 3. INTRODUCCIÓN
    # =========================================================================
    add_h1(doc, "3. Introducción")

    add_h2(doc, "3.1. Motivación y Contexto Clínico")
    doc.add_paragraph(
        "El cáncer cervicouterino se desarrolla a través de una progresión gradual de lesiones intraepiteliales "
        "asociadas principalmente a la infección persistente por el Virus del Papiloma Humano (VPH) de alto "
        "riesgo. Dado que esta evolución toma varios años, el tamizaje poblacional mediante citología de "
        "Papanicolaou permite prevenir la mayoría de los casos invasores cuando las alteraciones celulares se "
        "detectan a tiempo. Sin embargo, estimaciones de GLOBOCAN registran cerca de 340.000 muertes anuales en "
        "el mundo y estadísticas nacionales en Chile (DEIS–MINSAL) informan alrededor de 550 muertes al año "
        "(incidencia de 9.1 por cada 100.000 mujeres). Un cuello de botella central del tamizaje es la "
        "inspección microscópica manual: cada lámina contiene decenas de miles de células y la sensibilidad "
        "reportada del Papanicolaou oscila entre 51% y 95% por subjetividad interobservador, calidad de "
        "tinción y fatiga visual."
    )

    add_h2(doc, "3.2. Planteamiento del Problema")
    doc.add_paragraph(
        "El aprendizaje profundo mediante transferencia de aprendizaje en CNNs ha logrado exactitudes elevadas "
        "en conjuntos públicos de citología como SIPaKMeD y Herlev, mientras los ensambles de árboles se han "
        "empleado ampliamente en cuestionarios de factores de riesgo como el dataset UCI. Pese a ello, tres "
        "problemas técnicos dificultan tanto la comparación científica rigurosa como la adopción clínica:"
    )
    add_bullet(
        doc,
        "Variables confusoras en comparaciones experimentales: ",
        "Es frecuente encontrar estudios que mezclan frameworks, esquemas de normalización, políticas de "
        "congelamiento del backbone y particiones distintas. En nuestra propia auditoría preliminar, comparar "
        "un modelo PyTorch entrenado de extremo a extremo con normalización ImageNet frente a modelos Keras con "
        "capas base congeladas y reescalamiento simple [0, 1] generó caídas artificiales de más de 55 puntos "
        "porcentuales en redes profundas (ResNet50 e InceptionV3), induciendo conclusiones erróneas.",
    )
    add_bullet(
        doc,
        "Explicabilidad visual no verificada cuantitativamente: ",
        "Menos del 5% de las publicaciones en imágenes médicas evalúan la fidelidad de sus mapas de saliencia "
        "con métricas cuantitativas. La inspección visual aislada está expuesta al sesgo de confirmación, y "
        "arquitecturas profundas con mapas finales de baja resolución (7×7) pueden producir activaciones "
        "difusas aun teniendo alta exactitud.",
    )
    add_bullet(
        doc,
        "Paradoja del accuracy en datos clínicos tabulares desbalanceados: ",
        "En muestras con baja prevalencia positiva (~6.2% en UCI), un umbral fijo de 0.50 produce exactitudes "
        "superiores al 93% prediciendo casi exclusivamente la clase negativa y omitiendo la mayoría de los "
        "casos positivos reales.",
    )

    add_h2(doc, "3.3. Relevancia y Delimitación del Alcance")
    doc.add_paragraph(
        "Abordar estas brechas aporta valor metodológico en Inteligencia Artificial aplicada a salud y "
        "relevancia práctica para el tamizaje regional. Desde lo metodológico, se propone un protocolo "
        "reproducible y libre de confusores que mide de forma conjunta rendimiento diagnóstico y fidelidad "
        "explicativa. Desde lo clínico, entrega criterios multi-objetivo para seleccionar modelos auditables y "
        "eficientes en entornos con recursos limitados. Para asegurar profundidad, se establece la clasificación "
        "citológica celular en SIPaKMeD (CROPPED) como dominio principal y la predicción clínica tabular en UCI "
        "como extensión complementaria."
    )

    add_h2(doc, "3.4. Preguntas de Investigación")
    add_bullet(
        doc,
        "PI1 (Rendimiento Predictivo Controlado): ",
        "Bajo un protocolo de entrenamiento unificado (mismo framework, partición fija, normalización ImageNet, "
        "aumento de datos y fine-tuning completo), ¿cómo se comparan cinco arquitecturas CNN preentrenadas "
        "(ResNet50, InceptionV3, EfficientNet-B0, AlexNet y MobileNetV2) en exactitud, F1-Macro, AUC-ROC y "
        "eficiencia paramétrica sobre células cervicales individuales (SIPaKMeD)?",
    )
    add_bullet(
        doc,
        "PI2 (Compromiso Rendimiento–Explicabilidad): ",
        "¿Una mayor exactitud de clasificación entre arquitecturas CNN conlleva mayor fidelidad espacial en sus "
        "mapas de explicabilidad post-hoc (Grad-CAM y Score-CAM) medida mediante perturbación progresiva "
        "(Deletion AUC), o emerge un compromiso medible entre ambos objetivos?",
    )
    add_bullet(
        doc,
        "PI3 (Extensión Tabular y Calibración de Umbrales): ",
        "En el dominio tabular clínico complementario (UCI), ¿en qué medida la calibración de umbrales fuera de "
        "muestra (sin fuga de datos) permite recuperar sensibilidad bajo desbalance severo, y cuán consistentes "
        "son las atribuciones TreeSHAP con la importancia de Gini y los factores epidemiológicos conocidos?",
    )

    # =========================================================================
    # 4. REVISIÓN SISTEMÁTICA DE LITERATURA
    # =========================================================================
    add_h1(doc, "4. Revisión Sistemática de Literatura")
    doc.add_paragraph(
        "Se realizó una revisión estructurada de literatura inspirada en directrices PRISMA para sintetizar los "
        "avances científicos en aprendizaje automático, aprendizaje profundo y XAI aplicados al tamizaje de "
        "cáncer cervicouterino entre 2017 y 2025, consultando artículos revisados por pares en cuatro bases de "
        "datos académicas: IEEE Xplore, Scopus, PubMed y ScienceDirect."
    )

    add_table(
        doc,
        ["Componente de la revisión", "Especificación"],
        [
            ["Bases de datos consultadas", "IEEE Xplore, Scopus, PubMed y ScienceDirect (2017–2025)."],
            ["Cadena de búsqueda base", '("cervical cancer" OR "Pap smear" OR "cytology") AND ("deep learning" OR "CNN" OR "machine learning") AND ("explainable" OR "XAI" OR "Grad-CAM" OR "Score-CAM" OR "SHAP")'],
            ["Criterios de inclusión", "Artículos revisados por pares en inglés o español que evalúen datasets públicos (SIPaKMeD, Herlev, RIVA, UCI) con métricas cuantitativas y/o evaluación de XAI."],
            ["Criterios de exclusión", "Preprints sin revisión por pares ni validación experimental, trabajos basados únicamente en datos privados no reproducibles o revisiones sin experimentos propios."],
            ["Ejes de síntesis", "(1) Clasificación citológica con CNN y transfer learning; (2) Manejo de desbalance y fuga de datos en tabular; (3) Métricas de fidelidad en XAI visual y tabular."],
        ],
        caption="Tabla 1. Protocolo de Revisión Sistemática de Literatura (RSL) y criterios de selección.",
    )

    add_h2(doc, "4.1. Síntesis de Principales Avances Científicos")
    add_bullet(
        doc,
        "Aprendizaje profundo en citología cervical: ",
        "Desde la publicación de SIPaKMeD (Plissiti et al., 2018), el transfer learning con ResNet, "
        "InceptionV3, DenseNet, MobileNet y EfficientNet se consolidó como el enfoque dominante, reportando "
        "exactitudes de 91% a 98% en células recortadas. Repositorios recientes con múltiples anotadores como "
        "RIVA (2025) muestran que la clasificación en campos completos bajo el Sistema Bethesda (8 clases) "
        "presenta una dificultad sustancialmente mayor que las células aisladas.",
    )
    add_bullet(
        doc,
        "Modelado tabular de factores de riesgo: ",
        "A partir de Fernandes et al. (2017), numerosos estudios evaluaron Regresión Logística, SVM, Random "
        "Forest y XGBoost sobre UCI. Sin embargo, una falla metodológica extendida en la literatura consiste en "
        "conservar exámenes diagnósticos concurrentes (Hinselmann, Schiller, Citology) como predictores o "
        "aplicar SMOTE antes de dividir entrenamiento y prueba, introduciendo fuga de datos.",
    )
    add_bullet(
        doc,
        "Inteligencia Artificial Explicable en oncología: ",
        "Arrieta et al. (2020) estructuraron XAI en torno a transparencia, interpretabilidad y auditabilidad. "
        "En imágenes médicas, Grad-CAM (Selvaraju et al., 2017) sigue siendo la técnica más usada, mientras "
        "Score-CAM (Wang et al., 2020) surgió para evitar saturación y ruido de gradientes. No obstante, la "
        "mayoría de trabajos en citología solo muestran ejemplos visuales aislados sin evaluar fidelidad "
        "mediante Deletion AUC o Insertion AUC.",
    )

    # =========================================================================
    # 5. MARCO TEÓRICO
    # =========================================================================
    add_h1(doc, "5. Marco Teórico")

    add_h2(doc, "5.1. Citología Cervical y Sistema Bethesda")
    doc.add_paragraph(
        "La citología cervical clasifica células escamosas normales (superficiales-intermedias y parabasales), "
        "cambios reactivos benignos (metaplásicas) y células anormales caracterizadas por agrandamiento "
        "nuclear, hipercromasia, irregularidad del contorno nuclear y halo perinuclear (koilocíticas y "
        "disqueratósicas). Distinguir estas categorías exige capturar simultáneamente texturas nucleares finas "
        "y la relación geométrica núcleo–citoplasma."
    )

    add_h2(doc, "5.2. Transferencia de Aprendizaje y Arquitecturas CNN")
    doc.add_paragraph(
        "La transferencia de aprendizaje inicializa los pesos convolucionales desde modelos preentrenados en "
        "ImageNet-1K y los adapta al dominio médico mediante extracción de características (capas base "
        "congeladas) o fine-tuning completo (actualización de todos los pesos con tasa de aprendizaje baja). "
        "Dado que las texturas celulares teñidas difieren de objetos naturales, el fine-tuning completo con "
        "normalización consistente permite recalibrar las estadísticas de Batch Normalization y los filtros de "
        "alto nivel. Se analizan cinco familias representativas: convoluciones secuenciales clásicas (AlexNet), "
        "conexiones residuales (ResNet50; He et al., 2016), módulos multi-escala con supervisión auxiliar a "
        "resolución 299×299 (InceptionV3; Szegedy et al., 2016), residuales invertidos separables en "
        "profundidad (MobileNetV2) y escalado compuesto eficiente (EfficientNet-B0)."
    )

    add_h2(doc, "5.3. Aprendizaje Tabular Desbalanceado y Calibración de Umbrales")
    doc.add_paragraph(
        "Bajo desbalance severo (razón 15.1:1 en prueba de UCI), el entrenamiento estándar con umbral fijo 0.50 "
        "sesga las predicciones hacia la clase mayoritaria. SMOTE equilibra el entrenamiento sintetizando "
        "observaciones minoritarias por interpolación, pero altera las probabilidades a priori y puede generar "
        "sobreconfianza probabilística en algoritmos de boosting. El ajuste de umbral (threshold moving) "
        "corrige este efecto seleccionando un punto de corte p* sobre probabilidades fuera de muestra en "
        "validación cruzada —por ejemplo maximizando el índice de Youden (J = Sensibilidad + Especificidad − 1)— "
        "sin acceder al conjunto de prueba."
    )

    add_h2(doc, "5.4. Explicabilidad (XAI) y Fidelidad Cuantitativa")
    add_bullet(
        doc,
        "TreeSHAP (Atribución Tabular): ",
        "Basado en valores de Shapley de la teoría de juegos cooperativos (Lundberg & Lee, 2017), descompone "
        "de forma exacta cada predicción en espacio log-odds en contribuciones aditivas por variable, evitando "
        "el sesgo de cardinalidad de la reducción media de impureza de Gini.",
    )
    add_bullet(
        doc,
        "Grad-CAM y Score-CAM (Atribución Visual): ",
        "Grad-CAM pondera los mapas de características de una capa convolucional objetivo mediante el promedio "
        "espacial de los gradientes de la clase predicha. Score-CAM prescinde de gradientes: proyecta cada "
        "canal activado como máscara sobre la imagen de entrada y pondera su aporte por la probabilidad "
        "resultante en el pase hacia adelante.",
    )
    add_bullet(
        doc,
        "Deletion AUC (Fidelidad Cuantitativa): ",
        "Oculta progresivamente los píxeles de mayor a menor relevancia atribuida en K pasos, registrando la "
        "caída de probabilidad de la clase predicha. Un Deletion AUC menor indica una caída más rápida y, por "
        "tanto, mayor fidelidad espacial del mapa de activación.",
    )

    # =========================================================================
    # 6. ESTADO DEL ARTE ACTUALIZADO Y BRECHAS
    # =========================================================================
    add_h1(doc, "6. Estado del Arte Actualizado y Brechas de Investigación")
    doc.add_paragraph(
        "Aunque los enfoques actuales reportan desempeños altos en benchmarks aislados, persisten brechas "
        "metodológicas concretas en comparabilidad, auditoría cuantitativa de XAI y control de fuga de datos. "
        "La Tabla 2 sintetiza las líneas vigentes, sus limitaciones y las oportunidades que aborda esta tesis."
    )

    add_table(
        doc,
        ["Línea de investigación", "Estado del arte vigente", "Brecha / limitación identificada", "Oportunidad abordada en la tesis"],
        [
            [
                "CNN en citología celular (SIPaKMeD / Herlev)",
                "Fine-tuning de ResNet, Inception, MobileNet, EfficientNet y ViT (92%–98% Acc).",
                "Frameworks heterogéneos, preprocesamiento inconsistente y mezcla de frotis con recortes.",
                "Protocolo unificado en PyTorch (mismo split, normalización, aumento y AdamW) en 5 familias CNN.",
            ],
            [
                "XAI visual en patología digital",
                "Superposiciones cualitativas de Grad-CAM sobre ejemplos seleccionados.",
                "Ausencia de métricas de fidelidad por perturbación y escaso estudio del trade-off exactitud–localización.",
                "Comparación directa Grad-CAM vs. Score-CAM auditada con Deletion AUC sobre idéntica muestra estratificada.",
            ],
            [
                "Riesgo clínico tabular (UCI)",
                "Random Forest, XGBoost y SVM combinados con SMOTE.",
                "Fuga de datos recurrente (conservar Hinselmann/Schiller/Citology o SMOTE previo al split) y corte fijo 0.50.",
                "Pipeline sin fuga, contraste con Baseline Dummy, calibración Youden en CV y auditoría TreeSHAP vs. Gini.",
            ],
            [
                "Prototipos de apoyo clínico",
                "Scripts aislados o notebooks fuera de línea.",
                "Falta de interfaces integradas que expongan predicciones junto con explicaciones auditadas.",
                "Prototipo web interactivo en Flask (OncoPredict AI) con consenso tabular, inferencia visual y benchmark sincronizado.",
            ],
        ],
        caption="Tabla 2. Análisis crítico del estado del arte actualizado, brechas identificadas y aporte de la tesis.",
    )

    # =========================================================================
    # 7. HIPÓTESIS DE INVESTIGACIÓN
    # =========================================================================
    add_h1(doc, "7. Hipótesis de Investigación")
    doc.add_paragraph(
        "Con base en el marco teórico y las brechas detectadas, se plantean tres hipótesis falsables "
        "susceptibles de verificación experimental formal:"
    )

    add_bullet(
        doc,
        "H1 (Convergencia Arquitectónica bajo Protocolo Controlado): ",
        "Al entrenar cinco arquitecturas CNN preentrenadas (ResNet50, InceptionV3, EfficientNet-B0, AlexNet y "
        "MobileNetV2) sobre citología celular individual (SIPaKMeD CROPPED) bajo idéntico framework, "
        "normalización ImageNet, partición estratificada y fine-tuning completo, las redes profundas residuales "
        "y multi-escala (ResNet50 e InceptionV3) alcanzarán un F1-Macro y AUC-ROC iguales o superiores a "
        "arquitecturas menos profundas (AlexNet), refutando el colapso aparente observado con capas congeladas.",
    )
    add_bullet(
        doc,
        "H2 (Compromiso No Monótono entre Exactitud y Fidelidad Explicativa): ",
        "Maximizar la exactitud de clasificación en redes profundas no minimiza de forma monótona el Deletion "
        "AUC; en particular, arquitecturas con grillas convolucionales finales más gruesas (como ResNet50 en "
        "7×7) presentarán mayor Deletion AUC (menor localización espacial) que arquitecturas multi-escala o de "
        "campos receptivos más directos (InceptionV3, AlexNet, MobileNetV2), exigiendo criterios multi-objetivo "
        "de selección para despliegues clínicos auditables.",
    )
    add_bullet(
        doc,
        "H3 (Calibración de Umbrales sin Fuga y Consistencia de Atribución Tabular): ",
        "En el dominio tabular desbalanceado (UCI), ajustar el umbral de decisión mediante optimización de "
        "Youden fuera de muestra en ensambles con buen ordenamiento probabilístico (Random Forest, XGBoost) "
        "incrementará de forma sustantiva la sensibilidad en prueba frente al umbral 0.50 —condicionado a la "
        "calibración probabilística del modelo—, mientras que TreeSHAP y Gini coincidirán en el conjunto "
        "principal de predictores epidemiológicos asociados al VPH.",
    )

    add_table(
        doc,
        ["Hipótesis", "Variables independientes", "Métricas dependientes", "Procedimiento de validación"],
        [
            ["H1", "Arquitectura CNN (5 modelos) y régimen de entrenamiento (desigual vs. unificado).", "Accuracy, F1-Macro, Sensibilidad Macro, AUC-ROC y parámetros.", "Benchmark controlado en SIPaKMeD CROPPED (70/15/15, seed=42) y pruebas cruzadas."],
            ["H2", "Arquitectura CNN y método XAI (Grad-CAM vs. Score-CAM; capa final vs. intermedia).", "Deletion AUC (50 pasos), Insertion AUC (planificado) y localización visual.", "Curvas de perturbación sobre subconjuntos estratificados idénticos en las 5 CNNs."],
            ["H3", "Clasificador tabular (5 modelos + Dummy) y umbral (0.50 vs. p* CV).", "Sensibilidad, Especificidad, F1, AUC-ROC, concordancia Top-k SHAP/Gini.", "Validación cruzada estratificada 5-fold dentro de train; evaluación única en prueba (n=129)."],
        ],
        caption="Tabla 3. Operacionalización experimental de las hipótesis de investigación.",
    )

    # =========================================================================
    # 8. OBJETIVO GENERAL Y OBJETIVOS ESPECÍFICOS
    # =========================================================================
    add_h1(doc, "8. Objetivo General y Objetivos Específicos")

    add_h2(doc, "8.1. Objetivo General")
    doc.add_paragraph(
        "Diseñar, implementar y validar empíricamente un marco reproducible de evaluación comparativa y "
        "explicabilidad que cuantifique el compromiso entre rendimiento diagnóstico y fidelidad explicativa en "
        "modelos de aprendizaje profundo para el tamizaje citológico de cáncer cervicouterino, con una "
        "extensión complementaria hacia datos clínicos tabulares."
    )

    add_h2(doc, "8.2. Objetivos Específicos")
    add_bullet(
        doc,
        "OE1 (Curación de Datos sin Fuga y Estandarización del Protocolo): ",
        "Construir pipelines reproducibles y libres de fuga de datos para citología celular individual "
        "(SIPaKMeD CROPPED) y factores de riesgo tabulares (UCI), eliminando variables confusoras.",
    )
    add_bullet(
        doc,
        "OE2 (Benchmark Controlado de Arquitecturas CNN): ",
        "Entrenar y comparar cinco arquitecturas CNN preentrenadas (ResNet50, InceptionV3, EfficientNet-B0, "
        "AlexNet y MobileNetV2) bajo condiciones homogéneas de fine-tuning en PyTorch, analizando desempeño, "
        "patrones de error y eficiencia paramétrica.",
    )
    add_bullet(
        doc,
        "OE3 (Auditoría Cuantitativa de Explicabilidad Visual): ",
        "Implementar y contrastar mapas reales Grad-CAM y Score-CAM extraídos directamente de los pesos "
        "entrenados, midiendo su fidelidad espacial mediante Deletion AUC (y extendiendo en la siguiente fase a "
        "Insertion AUC y capas convolucionales intermedias).",
    )
    add_bullet(
        doc,
        "OE4 (Extensión Tabular, Calibración de Umbrales y Auditoría SHAP): ",
        "Evaluar cinco clasificadores tabulares frente a un clasificador trivial en UCI, aplicar calibración de "
        "umbrales fuera de muestra ante el desbalance severo y contrastar atribuciones TreeSHAP con Gini.",
    )
    add_bullet(
        doc,
        "OE5 (Generalización entre Datasets e Integración en Prototipo CDSS): ",
        "Evaluar robustez cruzada entre repositorios (SIPaKMeD → Herlev / RIVA) con partición agrupada por "
        "frotis cuando exista trazabilidad, e integrar los modelos y módulos XAI auditados en el prototipo web "
        "OncoPredict AI.",
    )

    # =========================================================================
    # 9. AVANCES EXPERIMENTALES PRELIMINARES Y PLAN DE TRABAJO
    # =========================================================================
    add_h1(doc, "9. Avances Experimentales Preliminares y Plan de Trabajo")
    doc.add_paragraph(
        "En coherencia con los objetivos formativos de Taller de Tesis II, se cuenta ya con validación empírica "
        "reproducible que respalda la viabilidad de H1–H3. La Tabla 4 resume el benchmark controlado de las "
        "cinco CNNs en SIPaKMeD CROPPED (prueba n = 608 células) junto con su fidelidad cuantitativa Grad-CAM "
        "y Score-CAM (Deletion AUC sobre el mismo subconjunto estratificado de 5 células)."
    )

    xai_map = {x["model"]: x for x in xai_data["xai_metrics"]}
    prev_map = {
        "ResNet50": "33.17%*",
        "InceptionV3": "41.86%*",
        "EfficientNet_B0": "94.42%",
        "AlexNet": "93.63%",
        "MobileNetV2": "49.35%*",
    }
    ordered = sorted(fair_data["results"], key=lambda r: r["accuracy"], reverse=True)
    prog_rows = []
    for r in ordered:
        m = r["model"]
        xm = xai_map[m]
        prog_rows.append([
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
        ["Arquitectura", "Acc. previa", "Acc. unificada", "F1-Macro", "AUC-ROC", "Params", "Grad-CAM Del-AUC (↓)", "Score-CAM Del-AUC (↓)"],
        prog_rows,
        caption="Tabla 4. Resultados preliminares controlados en SIPaKMeD CROPPED (prueba n = 608) y fidelidad XAI real (subconjunto estratificado idéntico, n = 5). *Ejecuciones previas en Keras con capas congeladas y rescale=1/255.",
        highlight_row=1,
    )

    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura4_comparacion_justa_cnn_sipakmed.png"),
        "Figura 1. Benchmark controlado preliminar de las cinco CNNs en SIPaKMeD (CROPPED): desempeño en prueba (n = 608) y curvas de validación durante 12 épocas.",
        width_in=6.1,
    )
    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura2_explicabilidad_visual_xai.png"),
        "Figura 2. Mapas Grad-CAM y Score-CAM reales calculados desde ResNet50 (layer4[-1]) sobre células de prueba de SIPaKMeD con sus respectivos Deletion AUC.",
        width_in=6.1,
    )

    doc.add_paragraph(
        "Estos resultados respaldan inicialmente H1 y H2: unificar el protocolo revirtió el colapso previo de "
        "ResNet50 (+64.36 pp) e InceptionV3 (+55.51 pp), mientras InceptionV3 se perfiló como el mejor "
        "candidato multi-objetivo (97.37% de exactitud y menor Score-CAM Deletion AUC = 0.3926 frente a 0.6161 "
        "en ResNet50). En la extensión tabular (H3), la calibración Youden en validación cruzada elevó la "
        "sensibilidad de Random Forest de 12.50% a 75.00% (p* = 0.130, 6/8 casos detectados, 43 falsos "
        "positivos), mientras XGBoost (p* = 0.105) se mantuvo en 12.50% por sobreconfianza probabilística tras "
        "SMOTE, lo que motiva incorporar calibración de probabilidades (Platt / isotónica) en la siguiente fase."
    )

    add_h2(doc, "9.1. Plan de Trabajo y Cronograma (Hitos de Cierre de Tesis)")
    add_table(
        doc,
        ["Etapa", "Actividades planificadas", "Entregable esperado", "Período"],
        [
            ["Fase 1 (Completada)", "RSL, pipelines sin fuga, benchmark justo 5 CNN en SIPaKMeD, Grad-CAM/Score-CAM reales + Deletion AUC, calibración de umbrales UCI, prototipo Flask.", "Código validado, informe Taller de Tesis II y defensa oral.", "Oct–Dic 2026"],
            ["Fase 2", "Ampliar evaluación de fidelidad XAI a todo el conjunto de prueba (Deletion e Insertion AUC con IC 95%); probar capas intermedias (ResNet50 layer3 14×14).", "Comparación estadística de fidelidad XAI por profundidad.", "Ene–Feb 2027"],
            ["Fase 3", "Partición agrupada por frotis y generalización entre datasets (SIPaKMeD → Herlev / RIVA); calibración probabilística (Platt/Isotónica) en tabular.", "Evaluación de robustez ante cambio de dominio y umbrales calibrados.", "Mar–Abr 2027"],
            ["Fase 4", "Integración final de los modelos PyTorch en OncoPredict AI, redacción del manuscrito de tesis y envío de artículo científico.", "Memoria/Tesis final y manuscrito sometido a revista o congreso.", "May–Jun 2027"],
        ],
        caption="Tabla 5. Plan de trabajo por fases alineado con estándares de ejecución de proyectos ANID/CORFO.",
    )

    # =========================================================================
    # 10. REFERENCIAS
    # =========================================================================
    add_h1(doc, "10. Referencias")
    refs = [
        "Arrieta, A. B., Díaz-Rodríguez, N., Del Ser, J., Bennetot, A., Tabik, S., Barbado, A., ... & Herrera, F. (2020). Explainable Artificial Intelligence (XAI): Concepts, taxonomies, opportunities and challenges toward responsible AI. Information Fusion, 58, 82–115.",
        "Chawla, N. V., Bowyer, K. W., Hall, L. O., & Kegelmeyer, W. P. (2002). SMOTE: Synthetic minority over-sampling technique. Journal of Artificial Intelligence Research, 16, 321–357.",
        "Fernandes, K., Cardoso, J. S., & Fernandes, J. (2017). Transfer learning with partial observability applied to cervical cancer screening. Iberian Conference on Pattern Recognition and Image Analysis (IbPRIA), 243–250.",
        "He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep residual learning for image recognition. Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), 770–778.",
        "Lundberg, S. M., & Lee, S. I. (2017). A unified approach to interpreting model predictions. Advances in Neural Information Processing Systems (NeurIPS), 30.",
        "Plissiti, M. E., Dimitrakopoulos, P., Sfikas, G., Nikou, C., Krikoni, O., & Charchanti, A. (2018). SIPaKMeD: A new dataset for feature and image based classification of normal and pathological cervical cells in Pap smear images. IEEE International Conference on Image Processing (ICIP), 3144–3148.",
        "Sandler, M., Howard, A., Zhu, M., Zhmoginov, A., & Chen, L. C. (2018). MobileNetV2: Inverted residuals and linear bottlenecks. Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), 4510–4520.",
        "Selvaraju, R. R., Cogswell, M., Das, A., Vedantam, R., Parikh, D., & Batra, D. (2017). Grad-CAM: Visual explanations from deep networks via gradient-based localization. Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV), 618–626.",
        "Szegedy, C., Vanhoucke, V., Ioffe, S., Shlens, J., & Wojna, Z. (2016). Rethinking the inception architecture for computer vision. Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), 2818–2826.",
        "Tan, M., & Le, Q. (2019). EfficientNet: Rethinking model scaling for convolutional neural networks. Proceedings of the 36th International Conference on Machine Learning (ICML), 6105–6114.",
        "Wang, H., Wang, Z., Du, M., Yang, F., Zhang, Z., Ding, S., ... & Hu, X. (2020). Score-CAM: Score-weighted visual explanations for convolutional neural networks. IEEE/CVF CVPR Workshops, 24–25.",
    ]
    for ref in refs:
        p = doc.add_paragraph(ref)
        p.paragraph_format.left_indent = Inches(0.3)
        p.paragraph_format.first_line_indent = Inches(-0.3)
        p.paragraph_format.space_after = Pt(4)
        for run in p.runs:
            run.font.size = Pt(9.5)

    out_path = os.path.join(BASE_DIR, "Informe_Avance_Taller_Tesis_II_ES.docx")
    doc.save(out_path)
    print(f"[+] Informe Taller de Tesis II (Español) guardado en: {out_path}")


if __name__ == "__main__":
    build_spanish_thesis_report()
