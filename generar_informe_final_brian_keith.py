"""
Generador del Informe Final de Proyecto de Ciencia de Datos
(Informe de Avance mejorado con retroalimentación y resultados finales)
Presentado al Dr. Brian Keith — Universidad Católica del Norte.

Salida: Informe_Final_Proyecto_CaCu.docx
"""

import os
import json
import pandas as pd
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
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = DARK
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.15


def add_cover_page(doc: Document):
    p_u = doc.add_paragraph()
    p_u.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_u.paragraph_format.space_before = Pt(24)
    p_u.paragraph_format.space_after = Pt(4)
    r = p_u.add_run("UNIVERSIDAD CATÓLICA DEL NORTE")
    r.bold = True
    r.font.size = Pt(14)
    r.font.color.rgb = NAVY

    p_f = doc.add_paragraph()
    p_f.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_f.paragraph_format.space_after = Pt(42)
    r = p_f.add_run("Facultad de Ingeniería y Ciencias Geológicas\nDepartamento de Ingeniería de Sistemas y Computación")
    r.font.size = Pt(11)
    r.font.color.rgb = MUTED

    p_lbl = doc.add_paragraph()
    p_lbl.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_lbl.paragraph_format.space_after = Pt(12)
    r = p_lbl.add_run("INFORME FINAL DE PROYECTO DE CIENCIA DE DATOS")
    r.bold = True
    r.font.size = Pt(13)
    r.font.color.rgb = BLUE

    p_t = doc.add_paragraph()
    p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t.paragraph_format.space_after = Pt(14)
    r = p_t.add_run(
        "Evaluación Comparativa de Rendimiento y Explicabilidad en Clasificación "
        "Citológica de Cáncer Cervicouterino con Redes Neuronales Convolucionales "
        "(y Extensión a Datos Clínicos Tabulares)"
    )
    r.bold = True
    r.font.size = Pt(18)
    r.font.color.rgb = NAVY

    p_s = doc.add_paragraph()
    p_s.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_s.paragraph_format.space_after = Pt(48)
    r = p_s.add_run(
        "Versión final consolidada con incorporación de retroalimentación, "
        "protocolo experimental unificado, explicabilidad cuantitativa real y calibración de umbrales"
    )
    r.italic = True
    r.font.size = Pt(11)
    r.font.color.rgb = MUTED

    meta = [
        ("Estudiante", "Jacinto Alexander Acosta Zambrano"),
        ("Profesor", "Dr. Brian Keith"),
        ("Asignatura", "Ciencia de Datos"),
        ("Repositorio", "https://github.com/j-alexander-acosta/OncoPredict-AI"),
        ("Fecha", "Noviembre de 2026 — Antofagasta, Chile"),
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
    p.paragraph_format.space_after = Pt(3)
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
            r.font.size = Pt(8.6)
            if c_idx == 0:
                r.bold = True
            style_cell_shading(cell, bg)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)


def add_figure(doc: Document, img_path: str, caption: str, width_in: float = 6.2):
    if not os.path.exists(img_path):
        doc.add_paragraph(f"[Figura no encontrada: {img_path}]")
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


def build_final_report():
    with open(os.path.join(BASE_DIR, "fair_cnn_sipakmed_results.json"), "r", encoding="utf-8") as f:
        fair_data = json.load(f)
    with open(os.path.join(BASE_DIR, "fair_xai_sipakmed_metrics.json"), "r", encoding="utf-8") as f:
        xai_data = json.load(f)
    with open(os.path.join(BASE_DIR, "tabular_threshold_results.json"), "r", encoding="utf-8") as f:
        thr_data = json.load(f)
    df_tab = pd.read_csv(os.path.join(BASE_DIR, "metricas_reproducidas.csv"))
    df_shap = pd.read_csv(os.path.join(BASE_DIR, "atribucion_shap_xgboost.csv"), sep=None, engine="python").dropna(how="all")

    doc = Document()
    configure_doc(doc)
    add_cover_page(doc)

    # =========================================================================
    # RESUMEN EJECUTIVO
    # =========================================================================
    add_h1(doc, "Resumen Ejecutivo")
    doc.add_paragraph(
        "Este informe presenta los resultados finales del proyecto de Ciencia de Datos sobre detección "
        "temprana de cáncer cervicouterino (CaCu), evaluando el compromiso entre rendimiento predictivo "
        "y explicabilidad algorítmica. A partir de la retroalimentación recibida sobre la propuesta y el "
        "informe de avance, se delimitó un dominio principal —clasificación citológica de 4.049 células "
        "individuales del conjunto SIPaKMeD (subconjunto CROPPED, 5 clases)— y una extensión secundaria "
        "sobre datos clínicos tabulares (UCI Cervical Cancer Risk Factors, 858 registros)."
    )
    doc.add_paragraph(
        "En el dominio principal se corrigió la desigualdad experimental de la entrega previa reentrenando "
        "cinco arquitecturas CNN (ResNet50, InceptionV3, EfficientNet-B0, AlexNet y MobileNetV2) en PyTorch "
        "bajo un protocolo unificado (partición estratificada 70/15/15 con semilla 42, normalización ImageNet, "
        "aumento de datos idéntico, fine-tuning completo y AdamW). Al eliminar las diferencias de framework, "
        "congelamiento de capas y escalado, ResNet50 pasó de 33.17% a 97.53% de exactitud en prueba (n=608, "
        "F1-Macro 97.54%, AUC-ROC 99.88%) e InceptionV3 de 41.86% a 97.37% (AUC-ROC 99.89%), superando todas "
        "las redes el 96.3% de exactitud."
    )
    xai_by_arch_exec = {x["model"]: x for x in xai_data["xai_metrics"]}
    rn_sc_exec = xai_by_arch_exec["ResNet50"]["scorecam_deletion_auc_mean"]
    inc_sc_exec = xai_by_arch_exec["InceptionV3"]["scorecam_deletion_auc_mean"]
    doc.add_paragraph(
        "Para la explicabilidad visual se eliminó la figura sintética anterior y se calcularon mapas Grad-CAM "
        "y Score-CAM directamente desde los pesos entrenados de las cinco arquitecturas, evaluando su fidelidad "
        "mediante Deletion AUC sobre el mismo subconjunto estratificado de prueba (n=5). Los resultados muestran "
        "que mayor exactitud no implica mayor localización espacial: ResNet50 obtuvo la mayor exactitud (97.53%) "
        f"pero un Deletion AUC más alto ({rn_sc_exec:.4f} en Score-CAM), mientras InceptionV3 alcanzó el mejor "
        f"equilibrio global (97.37% de exactitud y menor Score-CAM Deletion AUC = {inc_sc_exec:.4f}). En la "
        "extensión tabular se contrastaron cinco clasificadores frente a un clasificador trivial (Dummy, 93.80% "
        "de exactitud y 0% de sensibilidad), se auditó XGBoost con TreeSHAP y se aplicó calibración de umbrales "
        "mediante validación cruzada 5-fold en entrenamiento, aumentando la sensibilidad en prueba a costa de "
        "un incremento controlado de falsos positivos."
    )

    # =========================================================================
    # SECCIÓN 1: INTRODUCCIÓN, PREGUNTA Y DELIMITACIÓN
    # =========================================================================
    add_h1(doc, "1. Introducción, Pregunta de Investigación y Delimitación del Alcance")
    doc.add_paragraph(
        "El tamizaje citológico mediante Papanicolaou es la herramienta estándar para detectar lesiones "
        "precursoras del cáncer cervicouterino, pero su sensibilidad varía ampliamente (51%–95%) debido a la "
        "carga operativa y la subjetividad en la inspección microscópica. Los modelos de aprendizaje profundo "
        "y aprendizaje automático permiten apoyar este proceso, pero su adopción clínica exige evaluar "
        "conjuntamente su capacidad predictiva y la fidelidad de las explicaciones que generan."
    )

    add_h2(doc, "1.1. Dominio Principal y Extensión")
    add_bullet(
        doc,
        "Dominio Principal — Imágenes Citológicas (SIPaKMeD CROPPED): ",
        "4.049 células individuales recortadas en cinco categorías morfológicas (Dyskeratotic, Koilocytotic, "
        "Metaplastic, Parabasal y Superficial-Intermediate). Se comparan cinco arquitecturas CNN preentrenadas "
        "en ImageNet (ResNet50, InceptionV3, EfficientNet-B0, AlexNet y MobileNetV2) bajo un protocolo "
        "homogéneo en PyTorch, junto con mapas Grad-CAM y Score-CAM reales auditados mediante Deletion AUC.",
    )
    add_bullet(
        doc,
        "Extensión Complementaria — Datos Clínicos Tabulares (UCI): ",
        "858 registros clínicos con 32 factores de riesgo tras excluir tres pruebas diagnósticas concurrentes "
        "(Hinselmann, Schiller y Citology) para evitar fuga de información. Se comparan Regresión Logística, "
        "Árbol de Decisión, SVM, Random Forest y XGBoost frente a un Baseline Dummy, integrando atribución "
        "TreeSHAP, importancia de Gini y calibración de umbrales de decisión.",
    )

    add_h2(doc, "1.2. Pregunta de Investigación y Criterio de Comparación")
    doc.add_paragraph(
        "Pregunta de investigación: ¿Qué arquitectura CNN preentrenada logra el mejor equilibrio entre "
        "rendimiento diagnóstico y fidelidad explicativa (Grad-CAM y Score-CAM) en la clasificación citológica "
        "de células cervicales (SIPaKMeD) bajo condiciones controladas de entrenamiento, y cómo se contrasta "
        "ese compromiso frente al dominio tabular clínico (UCI) como extensión?"
    )

    add_table(
        doc,
        ["Eje de evaluación", "Dominio Principal (Imágenes — SIPaKMeD)", "Extensión (Tabular — UCI)"],
        [
            [
                "Rendimiento predictivo",
                "Accuracy, F1-Macro, Sensibilidad Macro, Especificidad Macro y AUC-ROC Macro (OvR) en prueba (15%, n=608).",
                "Accuracy (vs. Dummy), Sensibilidad en Biopsy=1, Especificidad, F1-Score y AUC-ROC en prueba (15%, n=129).",
            ],
            [
                "Complejidad / costo",
                "Número total de parámetros y tiempo de entrenamiento en el mismo hardware (Apple Silicon MPS).",
                "Simplicidad estructural (lineal / árbol único vs. ensambles de árboles).",
            ],
            [
                "Explicabilidad cuantitativa",
                "Deletion AUC en 50 pasos sobre Grad-CAM y Score-CAM reales (menor valor = mayor fidelidad espacial).",
                "Atribución media absoluta mean(|SHAP|) en log-odds (XGBoost) contrastada con Gini (Random Forest).",
            ],
            [
                "Regla de decisión",
                "Selección multi-objetivo en el plano (F1-Macro / AUC-ROC, Deletion AUC, parámetros).",
                "Contraste de AUC-ROC y sensibilidad calibrada entre modelos intrínsecos y ensambles explicados con SHAP.",
            ],
        ],
        caption="Tabla 1. Protocolo explícito de comparación entre rendimiento predictivo y explicabilidad.",
    )

    # =========================================================================
    # SECCIÓN 2: INCORPORACIÓN DE LA RETROALIMENTACIÓN
    # =========================================================================
    add_h1(doc, "2. Incorporación de la Retroalimentación Recibida")
    doc.add_paragraph(
        "Las observaciones recibidas en la Propuesta de Proyecto y en el Informe de Avance señalaron cuatro "
        "aspectos centrales: delimitación de un dominio principal con criterio explícito de comparación, "
        "desigualdad en el entrenamiento entre AlexNet y el resto de las CNNs, uso de un mapa sintético en "
        "lugar de un Score-CAM real del modelo, y la necesidad de llevar todas las tablas y figuras al "
        "documento comentándolas con redacción académica sobria. La Tabla 2 resume cada acción aplicada."
    )

    add_table(
        doc,
        ["Observación recibida", "Problema diagnosticado", "Solución implementada en esta versión", "Verificación"],
        [
            [
                "Definir dominio principal y criterio de comparación (Propuesta).",
                "Se abarcaban múltiples datasets de imagen y tabular sin jerarquía ni regla formal de comparación.",
                "Se fijó SIPaKMeD (CROPPED) como dominio principal y UCI como extensión; se definió la Tabla 1 (rendimiento + Deletion AUC / SHAP).",
                "Sección 1 y Tabla 1.",
            ],
            [
                "Comparación injusta entre arquitecturas CNN (Avance).",
                "AlexNet usaba PyTorch + fine-tuning + normalización ImageNet; ResNet50, MobileNet e InceptionV3 usaban Keras + capas congeladas + rescale=1/255.",
                "Se reentrenaron las 5 CNNs en PyTorch bajo protocolo unificado (seed=42, split 70/15/15, AdamW, fine-tuning completo).",
                "Secciones 3.1, 4.1 y Tablas 3–4.",
            ],
            [
                "La figura XAI era una mancha dibujada y no un Score-CAM (Avance).",
                "reproducir_resultados.py generaba una gaussiana circular centrada en (112, 112) en lugar de consultar el modelo.",
                "Se eliminó la simulación y se calcularon Grad-CAM y Score-CAM reales desde la última capa convolucional de las 5 redes + Deletion AUC.",
                "Sección 4.3, Tabla 5 y Figura 3.",
            ],
            [
                "Llevar figuras, tablas y la aplicación al informe; evitar frases infladas de IA.",
                "El documento anterior omitía figuras/tablas, no describía app.py y contenía expresiones infladas.",
                "Se incrustaron y comentaron 9 tablas y 6 figuras reales, se agregó la sección de la aplicación web y se depuró el estilo.",
                "Secciones 4–6 y todo el texto.",
            ],
        ],
        caption="Tabla 2. Trazabilidad de las observaciones recibidas y correcciones incorporadas en el Informe Final.",
    )

    # =========================================================================
    # SECCIÓN 3: METODOLOGÍA Y PROTOCOLO EXPERIMENTAL
    # =========================================================================
    add_h1(doc, "3. Metodología y Protocolo Experimental Unificado")

    add_h2(doc, "3.1. Corrección del Pipeline de Visión por Computadora (SIPaKMeD)")
    doc.add_paragraph(
        "El repositorio original de SIPaKMeD contiene 966 imágenes de frotis completos y 4.049 imágenes de "
        "células individuales recortadas (subcarpetas CROPPED). En la entrega previa se cargaban las 5.015 "
        "imágenes mezcladas, lo que combinaba escalas visuales distintas y permitía que una célula apareciera "
        "en entrenamiento dentro de un frotis completo y en prueba como recorte. En esta versión se trabajó "
        "exclusivamente con las 4.049 células individuales CROPPED distribuidas en cinco clases balanceadas: "
        "Dyskeratotic (813), Koilocytotic (825), Metaplastic (793), Parabasal (787) y Superficial-Intermediate (831)."
    )
    doc.add_paragraph(
        "La auditoría del código anterior confirmó tres variables confusoras que invalidaban la comparación "
        "entre redes: (1) ResNet50, MobileNet e InceptionV3 en Keras usaban rescale=1/255 en lugar de su "
        "preprocess_input nativo, descalibrando las estadísticas internas de BatchNorm; (2) mantenían las capas "
        "convolucionales congeladas (trainable=False) frente al fine-tuning completo de AlexNet en PyTorch; y "
        "(3) utilizaban distintos optimizadores, tamaños de lote y particiones. La Tabla 3 detalla el protocolo "
        "homogéneo ejecutado en PyTorch para corregir esa asimetría."
    )

    add_table(
        doc,
        ["Componente", "Configuración unificada aplicada a las 5 CNNs"],
        [
            ["Framework y pesos iniciales", "PyTorch 2.8 / Torchvision — pesos preentrenados IMAGENET1K_V1."],
            ["Arquitecturas evaluadas", "ResNet50, InceptionV3, EfficientNet-B0, AlexNet y MobileNetV2."],
            ["Partición estratificada fija", "70% Train (2.834), 15% Validación (607), 15% Prueba aislada (608), seed=42."],
            ["Resolución y normalización", "224 × 224 px (299 × 299 px nativo en InceptionV3); media [0.485, 0.456, 0.406], std [0.229, 0.224, 0.225]."],
            ["Aumento de datos (solo train)", "RandomHorizontalFlip(0.5), RandomVerticalFlip(0.5), RandomRotation(±15°)."],
            ["Política de Transfer Learning", "Fine-tuning completo (todas las capas entrenables) + Dropout(0.3) y capa lineal de 5 salidas."],
            ["Optimización y parada temprana", "AdamW (lr=1e-4, weight_decay=1e-4), CrossEntropyLoss (+ 0.4·L_aux en InceptionV3), batch_size=32, ReduceLROnPlateau(factor=0.5, patience=2), máx. 12 épocas, mejor checkpoint por val_loss."],
        ],
        caption="Tabla 3. Protocolo experimental controlado aplicado a las cinco arquitecturas CNN sobre SIPaKMeD (CROPPED).",
    )

    add_h2(doc, "3.2. Protocolo de la Extensión Tabular (UCI) y Calibración de Umbrales")
    doc.add_paragraph(
        "El conjunto UCI (858 pacientes, 36 atributos) presentaba valores faltantes codificados como '?' en "
        "799 registros (93.12%); eliminar filas incompletas reduciría la muestra a 59 pacientes. Se excluyeron "
        "tres exámenes diagnósticos concurrentes (Hinselmann, Schiller y Citology) para evitar fuga de datos "
        "hacia la variable objetivo (Biopsy), conservando 32 predictores. La muestra se particionó de forma "
        "estratificada (seed=42) en 85% entrenamiento (729 casos: 682 negativos, 47 positivos) y 15% prueba "
        "(129 casos: 121 negativos, 8 positivos; prevalencia de 6.20%). La imputación por mediana, el escalado "
        "estándar y el sobremuestreo SMOTE (1.364 registros balanceados) se ajustaron estrictamente sobre el "
        "conjunto de entrenamiento."
    )
    doc.add_paragraph(
        "Como mejora final respecto al avance, se implementó la calibración del umbral de decisión (threshold "
        "moving) sin fuga de datos: mediante validación cruzada estratificada 5-fold dentro del conjunto de "
        "entrenamiento (reajustando imputador, escalador y SMOTE en cada fold) se buscó el umbral p* que "
        "maximiza el índice de Youden (J = Sensibilidad + Especificidad - 1) sobre probabilidades fuera de "
        "muestra (out-of-fold), aplicando luego ese único umbral fijo sobre el conjunto de prueba."
    )

    # =========================================================================
    # SECCIÓN 4: RESULTADOS FINALES — DOMINIO PRINCIPAL (SIPaKMeD)
    # =========================================================================
    add_h1(doc, "4. Resultados Finales — Dominio Principal (Imágenes Citológicas, SIPaKMeD)")

    add_h2(doc, "4.1. Benchmark Controlado de Cinco Arquitecturas CNN (Antes vs. Después)")
    doc.add_paragraph(
        "La Tabla 4 presenta el desempeño sobre las 608 células reservadas del conjunto de prueba y lo "
        "contrasta con los resultados desiguales del informe de avance anterior. Al unificar el protocolo en "
        "PyTorch, el ranking se revierte: ResNet50 pasa de 33.17% a 97.53% (+64.36 puntos porcentuales) e "
        "InceptionV3 de 41.86% a 97.37% (+55.51 pp). Todas las arquitecturas superan 96.3% de F1-Macro y "
        "99.8% de AUC-ROC frente al 20.0% esperado por azar uniforme en cinco clases."
    )

    prev_map = {
        "ResNet50": "33.17% (Keras*)",
        "InceptionV3": "41.86% (Keras*)",
        "EfficientNet_B0": "94.42% (PyTorch)",
        "AlexNet": "93.63% (PyTorch)",
        "MobileNetV2": "49.35% (Keras*)",
    }
    sorted_cnn = sorted(fair_data["results"], key=lambda r: r["accuracy"], reverse=True)
    cnn_rows = []
    for r in sorted_cnn:
        prev_v = float(prev_map[r["model"]].split("%")[0])
        delta = r["accuracy"] - prev_v
        cnn_rows.append([
            r["model"] + (" (299px)" if r["model"] == "InceptionV3" else ""),
            prev_map[r["model"]],
            f"{r['accuracy']:.2f}% (+{delta:.2f})",
            f"{r['sensitivity']:.2f}%",
            f"{r['specificity']:.2f}%",
            f"{r['f1']:.2f}%",
            f"{r['auc_roc']:.2f}%",
            f"{r['total_params']/1e6:.2f} M",
            f"{r['train_time_sec']:.0f} s",
        ])

    add_table(
        doc,
        ["Arquitectura", "Acc. previa", "Acc. final (Δ pp)", "Sens.", "Espec.", "F1-Macro", "AUC-ROC", "Params", "Tiempo"],
        cnn_rows,
        caption="Tabla 4. Comparación controlada de las cinco CNNs en SIPaKMeD (prueba, n=608). *En el avance previo se entrenaron en Keras con capas congeladas y rescale=1/255.",
        highlight_row=0,
    )

    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura4_comparacion_justa_cnn_sipakmed.png"),
        "Figura 1. Comparación controlada de las cinco arquitecturas CNN en SIPaKMeD (CROPPED): (A) métricas en el conjunto de prueba (n=608) y (B) curvas de exactitud en validación durante 12 épocas.",
        width_in=6.3,
    )
    doc.add_paragraph(
        "La Figura 1 muestra que ResNet50, InceptionV3, MobileNetV2 y EfficientNet-B0 convergen con mayor "
        "estabilidad en validación que AlexNet, manteniendo una brecha menor a 1.5 puntos porcentuales entre "
        "validación y prueba. Desde el punto de vista de eficiencia, MobileNetV2 (2.23 millones de parámetros, "
        "96.38%) y EfficientNet-B0 (4.01 millones, 97.20%) quedan a menos de 1.2 puntos porcentuales de "
        "ResNet50 (23.52 millones) con entre 6 y 10 veces menos parámetros."
    )

    add_h2(doc, "4.2. Análisis de Errores del Mejor Clasificador (ResNet50)")
    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura5_matriz_confusion_mejor_cnn.png"),
        "Figura 2. Matriz de confusión de ResNet50 sobre el conjunto de prueba de SIPaKMeD (n=608: 593 aciertos y 15 errores).",
        width_in=4.9,
    )
    doc.add_paragraph(
        "La matriz de confusión (Figura 2) confirma un desempeño equilibrado entre las cinco categorías: "
        "Parabasal alcanza 100% de acierto (118/118), mientras Metaplastic (118/119) y Superficial-Intermediate "
        "(124/125) registran un solo error cada una. El 60% de los errores totales (9 de 15) se concentra en "
        "Koilocytotic (3 confundidos con Dyskeratotic, 3 con Metaplastic y 3 con Superficial-Intermediate) y "
        "4 errores en Dyskeratotic, lo que refleja solapamiento morfológico real entre alteraciones celulares "
        "intermedias."
    )

    add_h2(doc, "4.3. Explicabilidad Visual Real (Grad-CAM y Score-CAM) y Fidelidad Cuantitativa")
    doc.add_paragraph(
        "Los mapas de activación se extrajeron directamente de la última capa convolucional de cada red "
        "entrenada (layer4[-1] en ResNet50, Mixed_7c en InceptionV3 y features[-1] en AlexNet, MobileNetV2 y "
        "EfficientNet-B0). Para cuantificar la fidelidad espacial se calculó Deletion AUC en 50 pasos de "
        "ocultamiento progresivo desde los píxeles de mayor activación hacia los de menor activación: un valor "
        "menor indica que retirar la región señalada hace caer con mayor rapidez la confianza de la red."
    )

    acc_map = {r["model"]: r["accuracy"] for r in fair_data["results"]}
    xai_sorted = sorted(xai_data["xai_metrics"], key=lambda x: x["scorecam_deletion_auc_mean"])
    xai_rows = []
    for x in xai_sorted:
        m = x["model"]
        xai_rows.append([
            m,
            f"{acc_map[m]:.2f}%",
            str(x["n_images"]),
            f"{x['gradcam_deletion_auc_mean']:.4f} ± {x['gradcam_deletion_auc_std']:.4f}",
            f"{x['scorecam_deletion_auc_mean']:.4f} ± {x['scorecam_deletion_auc_std']:.4f}",
        ])

    add_table(
        doc,
        ["Arquitectura", "Accuracy (Test)", "Muestra XAI", "Grad-CAM Del-AUC (↓ mejor)", "Score-CAM Del-AUC (↓ mejor)"],
        xai_rows,
        caption="Tabla 5. Fidelidad espacial cuantitativa (Deletion AUC) de Grad-CAM y Score-CAM reales evaluados sobre el mismo subconjunto estratificado de 5 imágenes de prueba (una por clase) en las cinco arquitecturas.",
        highlight_row=0,
    )

    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura2_explicabilidad_visual_xai.png"),
        "Figura 3. Mapas Grad-CAM y Score-CAM reales obtenidos desde layer4[-1] de ResNet50 sobre dos células anormales del conjunto de prueba (114_02.bmp Dyskeratotic y 088_10.bmp Koilocytotic).",
        width_in=6.3,
    )
    xai_by_arch = {x["model"]: x for x in xai_data["xai_metrics"]}
    rn_sc = xai_by_arch["ResNet50"]["scorecam_deletion_auc_mean"]
    rn_gc = xai_by_arch["ResNet50"]["gradcam_deletion_auc_mean"]
    inc_sc = xai_by_arch["InceptionV3"]["scorecam_deletion_auc_mean"]
    alx_sc = xai_by_arch["AlexNet"]["scorecam_deletion_auc_mean"]
    mob_sc = xai_by_arch["MobileNetV2"]["scorecam_deletion_auc_mean"]
    doc.add_paragraph(
        "La Tabla 5 y la Figura 3 responden directamente la pregunta central del estudio: exactitud predictiva "
        "y fidelidad espacial no evolucionan de forma monótona. Evaluadas sobre el mismo subconjunto "
        "estratificado de cinco células de prueba (una por categoría), ResNet50 logra la mayor exactitud "
        f"(97.53%), pero sus mapas de la última capa (grilla 7×7 antes de interpolar) presentan un Deletion "
        f"AUC más alto ({rn_sc:.4f} con Score-CAM y {rn_gc:.4f} con Grad-CAM), lo que refleja activaciones "
        "más amplias y mayor tolerancia a oclusiones parciales. En la Figura 3 se aprecia esa variabilidad: "
        "en Koilocytotic (088_10.bmp), Score-CAM localiza bien el cuerpo celular y el halo perinuclear "
        "(Deletion AUC = 0.397 frente a 0.453 en Grad-CAM), pero en Dyskeratotic (114_02.bmp) la activación "
        "se desplaza parcialmente hacia el borde (0.636). En cambio, InceptionV3 (299×299, bloque "
        "multi-escala Mixed_7c) alcanza el mejor equilibrio global: segunda en exactitud (97.37%, AUC-ROC "
        f"99.89%) y primera en fidelidad Score-CAM ({inc_sc:.4f}), seguida en localización por AlexNet "
        f"({alx_sc:.4f}) y MobileNetV2 ({mob_sc:.4f})."
    )

    # =========================================================================
    # SECCIÓN 5: RESULTADOS FINALES — EXTENSIÓN TABULAR (UCI)
    # =========================================================================
    add_h1(doc, "5. Resultados Finales — Extensión Tabular (Dataset UCI)")

    add_h2(doc, "5.1. Comparación Frente al Baseline Trivial (Umbral Estándar 0.50)")
    tab_rows = []
    for _, row in df_tab.iterrows():
        tab_rows.append([
            row["Modelo"],
            row["Accuracy"].split(" ")[0],
            row["Sensibilidad"].split(" ")[0],
            row["Especificidad"].split(" ")[0],
            row["F1-Score"].split(" ")[0],
            row["AUC-ROC"].split(" ")[0],
            f"{int(row['TP'])}/{int(row['FP'])}/{int(row['TN'])}/{int(row['FN'])}",
        ])

    add_table(
        doc,
        ["Modelo", "Accuracy", "Sensibilidad", "Especificidad", "F1-Score", "AUC-ROC", "TP/FP/TN/FN"],
        tab_rows,
        caption="Tabla 6. Desempeño de modelos tabulares en el conjunto de prueba de UCI (n=129: 121 negativas, 8 positivas) con umbral por defecto (0.50).",
        highlight_row=0,
    )

    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura3_curvas_roc_comparativas.png"),
        "Figura 4. Curvas ROC de los cinco modelos tabulares frente al clasificador trivial (Dummy) en el conjunto de prueba de UCI (n=129).",
        width_in=5.1,
    )
    doc.add_paragraph(
        "Con el umbral estándar de 0.50, el clasificador trivial obtiene 93.80% de Accuracy sin detectar ningún "
        "caso positivo (Sensibilidad 0.00%, AUC 50.00%). XGBoost iguala ese 93.80% pero detecta solo 1 de 8 "
        "casos positivos (Sensibilidad 12.50%), mientras SVM no detecta ninguno. Sin embargo, las curvas ROC "
        "(Figura 4) confirman que Random Forest (AUC = 76.45%) y XGBoost (AUC = 75.41%) superan claramente a "
        "los modelos intrínsecamente transparentes (Regresión Logística 50.93%, Árbol de Decisión 58.06%)."
    )

    add_h2(doc, "5.2. Resultados de la Calibración de Umbrales (Threshold Moving en CV 5-Fold)")
    thr_rows = []
    thr_by_model = {}
    for entry in thr_data:
        d = entry["default_050"]
        c = entry["calibrated_oof"]
        thr_by_model[entry["model"]] = c
        thr_rows.append([
            entry["model"],
            f"p=0.50 → Sens {d['sensitivity']:.1f}% | Spec {d['specificity']:.1f}% | TP={d['tp']}/8, FP={d['fp']}",
            f"p*={c['threshold']:.3f}",
            f"{c['sensitivity']:.2f}%",
            f"{c['specificity']:.2f}%",
            f"{c['f1']:.2f}%",
            f"{c['tp']}/{c['fp']}/{c['tn']}/{c['fn']}",
        ])

    add_table(
        doc,
        ["Modelo", "Referencia (p=0.50)", "Umbral CV (p*)", "Sensib. final", "Especif. final", "F1 final", "TP/FP/TN/FN"],
        thr_rows,
        caption="Tabla 7. Efecto de la calibración de umbrales (índice de Youden en CV 5-fold sobre train) evaluada en el conjunto de prueba de UCI (n=129).",
    )

    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura6_calibracion_umbrales_uci.png"),
        "Figura 5. Curvas de Sensibilidad y Especificidad en función del umbral de decisión para Random Forest y XGBoost sobre UCI (prueba, n=129).",
        width_in=6.2,
    )
    rf_t = thr_by_model["Random Forest"]["threshold"]
    xgb_t = thr_by_model["XGBoost"]["threshold"]
    doc.add_paragraph(
        "La Tabla 7 y la Figura 5 muestran tanto la utilidad como los límites de calibrar el umbral sin fuga "
        "de datos. En Random Forest, trasladar el corte al umbral óptimo estimado en validación cruzada "
        f"(p* = {rf_t:.3f}) eleva la sensibilidad en prueba de 12.50% (1/8) a 75.00% (6/8 casos detectados), "
        "reduciendo la especificidad de 97.52% a 64.46% (43 falsos positivos sobre 121 controles sanos). En "
        f"cambio, en XGBoost (p* = {xgb_t:.3f}) la sensibilidad se mantiene en 12.50% porque las probabilidades "
        "predichas tras SMOTE quedan fuertemente polarizadas cerca de 0 y 1 (sobreconfianza probabilística), "
        "y en Regresión Logística (AUC 50.93%) el ajuste de umbral no recupera discriminación. En conjunto, "
        "estos resultados confirman que los datos tabulares auto-reportados sirven como tamizaje preliminar "
        "de riesgo mediante Random Forest calibrado, pero no sustituyen la capacidad diagnóstica directa de "
        "la citología digital."
    )

    add_h2(doc, "5.3. Explicabilidad Tabular (TreeSHAP vs. Importancia de Gini)")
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
        doc,
        ["#", "Factor de riesgo clínico (UCI)", "mean(|SHAP|) Test", "Aporte (%)", "Gini (RF)"],
        shap_rows,
        caption="Tabla 8. Top-8 factores de riesgo según TreeSHAP en XGBoost (85.50% de la atribución total en prueba) contrastados con Gini en Random Forest.",
    )

    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura1_importancia_atributos.png"),
        "Figura 6. Atribución global en datos tabulares: (A) impacto medio |SHAP| en log-odds sobre XGBoost y (B) importancia relativa de Gini en Random Forest.",
        width_in=6.3,
    )
    doc.add_paragraph(
        "Ambos métodos coinciden exactamente en los cinco predictores principales (número de embarazos, número "
        "de parejas sexuales, edad de primera relación sexual, años de uso de anticonceptivos hormonales y "
        "edad), que concentran el 75.62% de la atribución total de TreeSHAP en prueba (y 85.50% al incluir las "
        "tres variables siguientes). La concordancia entre un método exacto basado en valores de Shapley "
        "evaluado fuera de muestra y la reducción de impureza en Random Forest respalda la estabilidad de estas "
        "atribuciones, alineadas con factores epidemiológicos asociados a la exposición y persistencia del VPH."
    )

    # =========================================================================
    # SECCIÓN 6: PROTOTIPO DE APLICACIÓN WEB
    # =========================================================================
    add_h1(doc, "6. Prototipo de Aplicación Web (OncoPredict AI)")
    doc.add_paragraph(
        "El repositorio incluye una aplicación web local implementada en Flask (app.py y model_service.py) "
        "diseñada para demostrar el flujo integrado de predicción y explicabilidad en un entorno interactivo. "
        "La interfaz ofrece cuatro vistas principales: (1) inferencia clínica individual sobre los 32 factores "
        "del dataset UCI con consenso de los cinco clasificadores y niveles de riesgo estratificados; (2) "
        "análisis de imágenes citológicas con visualización de mapas de activación; (3) módulo experimental de "
        "colposcopía macroscópica; y (4) panel de Benchmark Comparativo de Modelos, sincronizado con "
        "image_metrics.json y los resultados del protocolo justo de las cinco CNNs en SIPaKMeD, además de la "
        "fila de referencia del Baseline Dummy en datos tabulares."
    )

    # =========================================================================
    # SECCIÓN 7: DISCUSIÓN CRÍTICA Y LIMITACIONES
    # =========================================================================
    add_h1(doc, "7. Discusión Crítica y Limitaciones")
    add_bullet(
        doc,
        "Partición a nivel de célula recortada vs. frotis origen: ",
        "Restringir SIPaKMeD a CROPPED eliminó la mezcla con frotis completos, pero varias células recortadas "
        "pueden provenir de la misma lámina. Una validación externa más estricta requiere particionar por ID "
        "de frotis o evaluar generalización cruzada directa hacia RIVA o Herlev.",
    )
    add_bullet(
        doc,
        "Resolución de la última capa convolucional y métricas XAI: ",
        "El Deletion AUC se calculó sobre una muestra estratificada de prueba por costo computacional de "
        "Score-CAM (2.048 canales en ResNet50 e InceptionV3). Extender la evaluación a todo el conjunto de "
        "prueba, sumar Insertion AUC y probar capas intermedias de mayor resolución (como layer3 14×14 en "
        "ResNet50) permitiría precisar aún más la localización visual.",
    )
    add_bullet(
        doc,
        "Tamaño muestral en la extensión tabular: ",
        "El conjunto de prueba de UCI cuenta únicamente con 8 casos positivos (Biopsy=1), por lo que cada "
        "paciente mal clasificada mueve la sensibilidad en 12.5 puntos porcentuales. Sus métricas deben "
        "interpretarse con cautela y complementarse con validación cruzada repetida.",
    )

    # =========================================================================
    # SECCIÓN 8: CONCLUSIONES Y TRABAJO FUTURO
    # =========================================================================
    add_h1(doc, "8. Conclusiones y Trabajo Futuro")
    add_bullet(
        doc,
        "Impacto decisivo de la igualdad experimental: ",
        "Unificar framework, normalización ImageNet, partición estratificada y fine-tuning completo en SIPaKMeD "
        "corrigió diferencias de hasta 64.4 puntos porcentuales (ResNet50: 33.17% → 97.53%; InceptionV3: "
        "41.86% → 97.37%), demostrando que el colapso observado en el avance era un artefacto del pipeline.",
    )
    add_bullet(
        doc,
        "Selección multi-objetivo entre rendimiento y explicabilidad: ",
        "ResNet50 lidera en exactitud (97.53%), MobileNetV2 destaca en eficiencia paramétrica (2.23M parámetros, "
        "96.38%) e InceptionV3 ofrece el mejor compromiso global entre exactitud (97.37%, AUC-ROC 99.89%) y "
        "fidelidad espacial en explicabilidad (Score-CAM Deletion AUC = 0.3926).",
    )
    add_bullet(
        doc,
        "Complementariedad entre dominios: ",
        "La citología digital supera ampliamente a los factores tabulares auto-reportados en discriminación "
        "diagnóstica, aunque el dominio tabular calibrado con umbrales y auditado con TreeSHAP aporta valor "
        "como capa previa de priorización epidemiológica.",
    )
    add_bullet(
        doc,
        "Trabajo futuro: ",
        "Evaluación cruzada entre datasets (entrenar en SIPaKMeD y probar en Herlev/RIVA), extracción de mapas "
        "CAM en capas intermedias de ResNet50 junto a Insertion AUC, e integración de flujos Human-in-the-Loop "
        "en la aplicación web con los cinco checkpoints PyTorch unificados.",
    )

    # =========================================================================
    # SECCIÓN 9: REPRODUCIBILIDAD
    # =========================================================================
    add_h1(doc, "9. Reproducibilidad y Organización del Código")
    doc.add_paragraph(
        "Todos los valores numéricos, tablas y figuras presentados en este informe son reproducibles de forma "
        "determinista (semilla 42) ejecutando los scripts del repositorio (Python 3.9, PyTorch 2.8.0, "
        "Torchvision 0.23.0, Scikit-learn 1.6.1, XGBoost 2.1.4):"
    )
    add_table(
        doc,
        ["Script", "Función principal", "Salidas generadas"],
        [
            ["entrenamiento_justo_cnn_sipakmed.py", "Entrena AlexNet, MobileNetV2, ResNet50 y EfficientNet-B0 en PyTorch (SIPaKMeD CROPPED).", "fair_cnn_sipakmed_results.json y pesos fair_*.pth."],
            ["entrenar_inceptionv3_sipakmed.py", "Entrena InceptionV3 (299×299) bajo el mismo split y protocolo en PyTorch.", "Actualiza fair_cnn_sipakmed_results.json e image_metrics.json."],
            ["generar_xai_real.py", "Calcula Grad-CAM, Score-CAM y Deletion AUC reales desde los pesos entrenados.", "fair_xai_sipakmed_metrics.json y Figuras 1, 2 y 3."],
            ["reproducir_resultados.py", "Ejecuta el pipeline tabular UCI, Baseline Dummy y TreeSHAP.", "metricas_reproducidas.csv, atribucion_shap_xgboost.csv y Figuras 4 y 6."],
            ["calibracion_umbrales_tabular.py", "Optimiza umbrales p* por Youden en CV 5-fold sin fuga de datos.", "tabular_threshold_results.json y Figura 5."],
            ["app.py / model_service.py", "Servidor web interactivo OncoPredict AI (puerto 5001).", "Interfaz de inferencia y tablas de benchmark sincronizadas."],
        ],
        caption="Tabla 9. Scripts reproducibles del proyecto y artefactos que generan.",
    )

    # =========================================================================
    # REFERENCIAS
    # =========================================================================
    add_h1(doc, "Referencias")
    refs = [
        "Arrieta, A. B., Díaz-Rodríguez, N., Del Ser, J., Bennetot, A., Tabik, S., Barbado, A., ... & Herrera, F. (2020). Explainable Artificial Intelligence (XAI): Concepts, taxonomies, opportunities and challenges toward responsible AI. Information Fusion, 58, 82–115.",
        "Fernandes, K., Cardoso, J. S., & Fernandes, J. (2017). Transfer learning with partial observability applied to cervical cancer screening. Iberian Conference on Pattern Recognition and Image Analysis (IbPRIA), 243–250.",
        "He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep residual learning for image recognition. IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), 770–778.",
        "Lundberg, S. M., & Lee, S. I. (2017). A unified approach to interpreting model predictions. Advances in Neural Information Processing Systems (NeurIPS), 30.",
        "Plissiti, M. E., Dimitrakopoulos, P., Sfikas, G., Nikou, C., Krikoni, O., & Charchanti, A. (2018). SIPaKMeD: A new dataset for feature and image based classification of normal and pathological cervical cells in Pap smear images. IEEE International Conference on Image Processing (ICIP), 3144–3148.",
        "Selvaraju, R. R., Cogswell, M., Das, A., Vedantam, R., Parikh, D., & Batra, D. (2017). Grad-CAM: Visual explanations from deep networks via gradient-based localization. IEEE International Conference on Computer Vision (ICCV), 618–626.",
        "Szegedy, C., Vanhoucke, V., Ioffe, S., Shlens, J., & Wojna, Z. (2016). Rethinking the inception architecture for computer vision. IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), 2818–2826.",
        "Wang, H., Wang, Z., Du, M., Yang, F., Zhang, Z., Ding, S., ... & Hu, X. (2020). Score-CAM: Score-weighted visual explanations for convolutional neural networks. IEEE/CVF CVPR Workshops, 24–25.",
    ]
    for ref in refs:
        p = doc.add_paragraph(ref)
        p.paragraph_format.left_indent = Inches(0.3)
        p.paragraph_format.first_line_indent = Inches(-0.3)
        p.paragraph_format.space_after = Pt(4)
        for run in p.runs:
            run.font.size = Pt(9.5)

    out_path = os.path.join(BASE_DIR, "Informe_Final_Proyecto_CaCu.docx")
    doc.save(out_path)
    print(f"[+] Informe Final guardado exitosamente en: {out_path}")


if __name__ == "__main__":
    build_final_report()
