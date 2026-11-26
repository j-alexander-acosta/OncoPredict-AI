"""
Generador de documentos corregidos (.docx) en respuesta a las Observaciones 1 y 2:
  1. Propuesta_Proyecto_Corregida.docx
  2. Informe_Avance_Corregido.docx (con todas las tablas y figuras incrustadas,
     comparación justa de CNNs, Score-CAM/Grad-CAM real y redacción académica sobria).
"""

import os
import json
import pandas as pd
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn


BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def configure_doc(doc: Document):
    for section in doc.sections:
        section.top_margin = Inches(0.85)
        section.bottom_margin = Inches(0.85)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.15


def add_title_block(doc: Document, title: str, subtitle: str, metadata: list):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(title)
    run.bold = True
    run.font.size = Pt(16)
    run.font.color.rgb = RGBColor(0x16, 0x3A, 0x5F)

    p2 = doc.add_paragraph()
    run2 = p2.add_run(subtitle)
    run2.italic = True
    run2.font.size = Pt(11)
    run2.font.color.rgb = RGBColor(0x4A, 0x55, 0x68)
    p2.paragraph_format.space_after = Pt(8)

    for label, value in metadata:
        pm = doc.add_paragraph()
        pm.paragraph_format.space_after = Pt(2)
        r1 = pm.add_run(f"{label}: ")
        r1.bold = True
        r1.font.size = Pt(9.5)
        r2 = pm.add_run(value)
        r2.font.size = Pt(9.5)

    p_line = doc.add_paragraph()
    p_line.paragraph_format.space_before = Pt(4)
    p_line.paragraph_format.space_after = Pt(10)
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="1" w:color="163A5F"/></w:pBdr>')
    p_line._p.get_or_add_pPr().append(pBdr)


def add_h1(doc: Document, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(13)
    r.font.color.rgb = RGBColor(0x16, 0x3A, 0x5F)


def add_h2(doc: Document, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(11)
    r.font.color.rgb = RGBColor(0x2B, 0x54, 0x7E)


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


def add_table(doc: Document, headers: list, rows: list, caption: str = None):
    if caption:
        pc = doc.add_paragraph()
        pc.paragraph_format.space_before = Pt(6)
        pc.paragraph_format.space_after = Pt(3)
        pc.paragraph_format.keep_with_next = True
        rc = pc.add_run(caption)
        rc.bold = True
        rc.font.size = Pt(9.5)
        rc.font.color.rgb = RGBColor(0x33, 0x33, 0x33)

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    # Header row
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = ""
        p = hdr_cells[i].paragraphs[0]
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.space_before = Pt(2)
        r = p.add_run(str(h))
        r.bold = True
        r.font.size = Pt(8.8)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        style_cell_shading(hdr_cells[i], "163A5F")

    # Data rows
    for r_idx, row in enumerate(rows):
        cells = table.rows[r_idx + 1].cells
        bg = "F4F7FA" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            cells[c_idx].text = ""
            p = cells[c_idx].paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.space_before = Pt(2)
            r = p.add_run(str(val))
            r.font.size = Pt(8.5)
            style_cell_shading(cells[c_idx], bg)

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
    r.font.color.rgb = RGBColor(0x44, 0x44, 0x44)


def build_propuesta_docx():
    doc = Document()
    configure_doc(doc)

    add_title_block(
        doc,
        "Propuesta de Proyecto y Definición de Datos (Versión Corregida)",
        "Evaluación Comparativa de Rendimiento y Explicabilidad en Clasificación Citológica de Cáncer Cervicouterino",
        [
            ("Asignatura", "Ciencia de Datos — Universidad Católica del Norte"),
            ("Estudiante", "Jacinto Alexander Acosta Zambrano"),
            ("Profesor Guía", "Dr. Claudio Meneses Villegas"),
            ("Dominio Principal", "Imágenes citológicas (SIPaKMeD — células individuales CROPPED, 5 clases)"),
            ("Extensión Secundaria", "Datos clínicos tabulares (UCI Cervical Cancer Risk Factors, 858 registros)"),
        ],
    )

    add_h1(doc, "1. Definición del Problema y Delimitación del Alcance")
    doc.add_paragraph(
        "El tamizaje del cáncer cervicouterino (CaCu) mediante citología de Papanicolaou requiere distinguir "
        "alteraciones morfológicas sutiles entre células normales, metaplásicas y anormales. Aunque las redes "
        "neuronales convolucionales (CNN) alcanzan exactitudes elevadas en esta tarea, su uso como apoyo "
        "clínico exige verificar si las regiones que motivan cada predicción corresponden a estructuras "
        "celulares relevantes y no a artefactos del fondo."
    )
    doc.add_paragraph(
        "En respuesta a la observación recibida sobre el alcance inicial, el proyecto establece un dominio "
        "principal para asegurar profundidad metodológica y comparabilidad experimental, dejando el segundo "
        "dominio como extensión complementaria:"
    )
    add_bullet(
        doc,
        "Dominio Principal — Imágenes Citológicas (SIPaKMeD): ",
        "4.049 imágenes de células individuales recortadas (subconjunto CROPPED) distribuidas en 5 clases "
        "(Dyskeratotic, Koilocytotic, Metaplastic, Parabasal y Superficial-Intermediate). Se comparan cuatro "
        "arquitecturas CNN preentrenadas en ImageNet (AlexNet, MobileNetV2, ResNet50 y EfficientNet-B0) bajo un "
        "protocolo de entrenamiento idéntico en PyTorch, junto con mapas de explicabilidad visual Grad-CAM y "
        "Score-CAM obtenidos directamente desde los pesos entrenados.",
    )
    add_bullet(
        doc,
        "Extensión — Datos Clínicos Tabulares (UCI): ",
        "858 registros de pacientes con 32 factores de riesgo tras excluir tres exámenes diagnósticos "
        "concurrentes (Hinselmann, Schiller y Citology) para evitar fuga de datos. Se comparan modelos "
        "intrínsecamente interpretables (Regresión Logística y Árbol de Decisión) con modelos de ensamble y "
        "margen (Random Forest, SVM y XGBoost) frente a un clasificador trivial (Dummy), incorporando "
        "explicabilidad post-hoc mediante TreeSHAP e importancia de Gini.",
    )

    add_h1(doc, "2. Pregunta de Investigación")
    doc.add_paragraph(
        "¿Qué arquitectura CNN preentrenada ofrece el mejor equilibrio entre desempeño diagnóstico y fidelidad "
        "explicativa (Grad-CAM y Score-CAM) en la clasificación citológica de células cervicales (SIPaKMeD) bajo "
        "condiciones homogéneas de entrenamiento, y cómo se compara este compromiso con el observado en la "
        "extensión sobre datos clínicos tabulares (UCI)?"
    )

    add_h1(doc, "3. Criterios Explícitos de Comparación: Rendimiento vs. Explicabilidad")
    doc.add_paragraph(
        "Para evitar evaluaciones subjetivas, el proyecto define desde la propuesta las métricas cuantitativas "
        "con las que se comparan tanto el rendimiento predictivo como la explicabilidad en ambos dominios."
    )

    add_table(
        doc,
        ["Dimensión", "Dominio Principal (Imágenes - SIPaKMeD)", "Extensión (Tabular - UCI)"],
        [
            [
                "Rendimiento predictivo",
                "Accuracy, F1-Score Macro, Sensibilidad Macro, Especificidad Macro, Precisión Macro y AUC-ROC Macro (OvR) en prueba (15%, n=608).",
                "Accuracy (frente a Dummy), Sensibilidad (Recall en clase positiva), Especificidad, F1-Score y AUC-ROC en prueba (15%, n=129).",
            ],
            [
                "Costo y complejidad",
                "Número total de parámetros entrenables y tiempo de entrenamiento en el mismo hardware.",
                "Complejidad estructural (lineal / árbol único vs. ensambles de árboles).",
            ],
            [
                "Explicabilidad cuantitativa",
                "Deletion AUC sobre mapas Grad-CAM y Score-CAM reales del modelo (menor valor indica mayor fidelidad espacial).",
                "Atribución media absoluta mean(|SHAP|) en log-odds (XGBoost) frente a reducción de impureza de Gini (Random Forest).",
            ],
            [
                "Auditoría clínica",
                "Inspección visual de los mapas superpuestos para verificar foco en núcleo, halo perinuclear y citoplasma frente al fondo.",
                "Coherencia de las variables principales con factores de riesgo conocidos para CaCu y comparación con coeficientes beta / reglas.",
            ],
        ],
        caption="Tabla 1. Protocolo comparativo de rendimiento predictivo y explicabilidad definido desde la propuesta.",
    )

    add_h2(doc, "3.1. Regla de Decisión Comparativa")
    doc.add_paragraph(
        "La selección del modelo más adecuado no se apoya únicamente en el Accuracy. En el dominio principal "
        "(imágenes), se contrastan conjuntamente F1-Macro, AUC-ROC y Deletion AUC: si dos arquitecturas obtienen "
        "un desempeño predictivo similar, se analiza si la red más profunda sacrifica fidelidad espacial en sus "
        "mapas de activación respecto a arquitecturas más compactas. En la extensión tabular, se evalúa si la "
        "ganancia en AUC-ROC de los ensambles (XGBoost y Random Forest) frente a modelos transparentes (Regresión "
        "Logística y Árbol de Decisión) compensa la necesidad de explicaciones post-hoc con SHAP, prestando "
        "especial atención a la sensibilidad sobre la clase minoritaria."
    )

    add_h1(doc, "4. Protocolo Experimental y Reproducibilidad")
    add_bullet(doc, "Partición estratificada fija (seed=42): ", "70% entrenamiento, 15% validación y 15% prueba en SIPaKMeD; 85% entrenamiento y 15% prueba en UCI.")
    add_bullet(doc, "Igualdad de condiciones entre CNNs: ", "Mismo framework (PyTorch), normalización ImageNet, aumento de datos, fine-tuning completo, AdamW (lr=1e-4, weight_decay=1e-4), batch size 32 y parada temprana sobre pérdida de validación.")
    add_bullet(doc, "Prevención de fuga de datos: ", "Imputación por mediana, escalamiento estándar y sobremuestreo SMOTE ajustados únicamente sobre el conjunto de entrenamiento en UCI; conjunto de prueba intacto en ambos dominios.")

    out_path = os.path.join(BASE_DIR, "Propuesta_Proyecto_Corregida.docx")
    doc.save(out_path)
    print(f"[+] Guardado: {out_path}")


def build_informe_avance_docx():
    with open(os.path.join(BASE_DIR, "fair_cnn_sipakmed_results.json"), "r", encoding="utf-8") as f:
        fair_data = json.load(f)
    with open(os.path.join(BASE_DIR, "fair_xai_sipakmed_metrics.json"), "r", encoding="utf-8") as f:
        xai_data = json.load(f)
    df_tab = pd.read_csv(os.path.join(BASE_DIR, "metricas_reproducidas.csv"))
    df_shap = pd.read_csv(os.path.join(BASE_DIR, "atribucion_shap_xgboost.csv"), sep=";").dropna(how="all")

    doc = Document()
    configure_doc(doc)

    add_title_block(
        doc,
        "Informe de Avance Corregido: Proyecto de Ciencia de Datos",
        "Clasificación Citológica de Cáncer Cervicouterino con Redes Convolucionales (Dominio Principal) y Extensión Tabular Clínica",
        [
            ("Asignatura", "Ciencia de Datos — Universidad Católica del Norte"),
            ("Estudiante", "Jacinto Alexander Acosta Zambrano"),
            ("Profesor Guía", "Dr. Claudio Meneses Villegas"),
            ("Scripts Reproducibles", "entrenamiento_justo_cnn_sipakmed.py | generar_xai_real.py | reproducir_resultados.py"),
            ("Semilla Determinista", "42 (en particiones, inicialización y preprocesamiento)"),
        ],
    )

    # 1. Resumen de alcance y correcciones
    add_h1(doc, "1. Alcance del Estudio y Ajustes Metodológicos")
    doc.add_paragraph(
        "Este informe presenta los resultados del dominio principal —clasificación citológica de células "
        "cervicales del conjunto SIPaKMeD— junto con la extensión sobre datos clínicos tabulares (UCI) y el "
        "prototipo de aplicación web de apoyo al análisis. Respecto a la versión anterior del informe, se "
        "incorporaron tres cambios centrales:"
    )
    add_bullet(
        doc,
        "Comparación controlada entre arquitecturas CNN: ",
        "En la entrega previa, AlexNet se había entrenado en PyTorch con ajuste completo de pesos y normalización "
        "ImageNet, mientras que MobileNet, InceptionV3 y ResNet50 se habían entrenado en Keras con capas base "
        "congeladas y reescalamiento simple (1/255). En esta versión las cinco arquitecturas (AlexNet, "
        "MobileNetV2, ResNet50, EfficientNet-B0 e InceptionV3) se reentrenaron en PyTorch bajo un protocolo "
        "experimental unificado.",
    )
    add_bullet(
        doc,
        "Explicabilidad visual real desde los pesos del modelo: ",
        "Se eliminó el mapa gaussiano sintético que aparecía en la figura anterior y se reemplazó por mapas "
        "Grad-CAM y Score-CAM calculados directamente sobre la última capa convolucional de los modelos "
        "entrenados, evaluados cuantitativamente mediante Deletion AUC.",
    )
    add_bullet(
        doc,
        "Integración de evidencia en el documento: ",
        "Todas las tablas numéricas y figuras generadas por el código se incluyen y comentan directamente en este informe.",
    )

    # 2. Dominio principal: Preprocesamiento y protocolo justo
    add_h1(doc, "2. Dominio Principal: Clasificación Citológica en SIPaKMeD")
    add_h2(doc, "2.1. Preprocesamiento y Protocolo Experimental Unificado")
    doc.add_paragraph(
        "Se trabajó con el subconjunto de células individuales recortadas (CROPPED) de SIPaKMeD, compuesto por "
        "4.049 imágenes en cinco categorías morfológicas: Dyskeratotic (813), Koilocytotic (825), Metaplastic "
        "(793), Parabasal (787) y Superficial-Intermediate (831). Usar únicamente células individuales evita "
        "mezclar campos completos con recortes provenientes del mismo frotis."
    )
    doc.add_paragraph(
        "La muestra se dividió de forma estratificada (seed=42) en 70% entrenamiento (2.834 imágenes), 15% "
        "validación (607 imágenes) y 15% prueba (608 imágenes). El conjunto de prueba se mantuvo aislado hasta "
        "la evaluación final. La Tabla 1 resume las condiciones comunes aplicadas a las cuatro arquitecturas."
    )

    add_table(
        doc,
        ["Componente del protocolo", "Configuración unificada aplicada a las 5 CNNs"],
        [
            ["Framework y pesos base", "PyTorch 2.8 / Torchvision (pesos preentrenados IMAGENET1K_V1)"],
            ["Arquitecturas comparadas", "AlexNet, MobileNetV2, ResNet50, EfficientNet-B0 e InceptionV3"],
            ["Resolución y normalización", "224 × 224 px (299 × 299 px nativo en InceptionV3); media [0.485, 0.456, 0.406], desv. est. [0.229, 0.224, 0.225]"],
            ["Aumento de datos (solo train)", "Volteo horizontal (p=0.5), volteo vertical (p=0.5), rotación aleatoria (±15°)"],
            ["Política de Transfer Learning", "Fine-tuning completo (todas las capas entrenables) + cabeza Dropout(0.3) y capa lineal"],
            ["Optimización y regularización", "AdamW (lr=1e-4, weight_decay=1e-4), CrossEntropyLoss, batch_size=32"],
            ["Planificador y parada temprana", "ReduceLROnPlateau (factor=0.5, patience=2); máximo 12 épocas; selección por menor val_loss"],
        ],
        caption="Tabla 1. Protocolo experimental homogéneo para la comparación justa de arquitecturas CNN en SIPaKMeD.",
    )

    add_h2(doc, "2.2. Resultados Comparativos en Condiciones Justas")
    doc.add_paragraph(
        "La Tabla 2 presenta el rendimiento en el conjunto de prueba reservado (n=608 células) y lo contrasta "
        "con el experimento previo en condiciones desiguales. Cuando se eliminan las diferencias de framework, "
        "normalización y congelamiento de capas, todas las arquitecturas superan el 96% de exactitud y el 99.8% "
        "de AUC-ROC. El cambio más notorio ocurre en ResNet50, que pasa de 33.17% (con capas congeladas y "
        "reescalamiento 1/255 en Keras) a 97.53% (F1-Macro 97.54%), convirtiéndose en la red con mejor desempeño "
        "predictivo. Esto confirma que el bajo rendimiento anterior de ResNet50 y MobileNet no se debía a una "
        "incapacidad intrínseca de las arquitecturas profundas, sino al protocolo desigual de entrenamiento."
    )

    cnn_rows = []
    prev_map = {
        "AlexNet": "93.63% (PyTorch)",
        "MobileNetV2": "49.35% (Keras*)",
        "ResNet50": "33.17% (Keras*)",
        "EfficientNet_B0": "94.42% (PyTorch)",
        "InceptionV3": "41.86% (Keras*)",
    }
    for r in fair_data["results"]:
        params_m = f"{r['total_params'] / 1e6:.2f} M"
        cnn_rows.append([
            r["model"],
            prev_map.get(r["model"], "-"),
            f"{r['accuracy']:.2f}%",
            f"{r['sensitivity']:.2f}%",
            f"{r['specificity']:.2f}%",
            f"{r['f1']:.2f}%",
            f"{r['auc_roc']:.2f}%",
            params_m,
            f"{r['train_time_sec']:.0f} s",
        ])

    add_table(
        doc,
        ["Arquitectura", "Acc. previa (desigual)", "Accuracy", "Sens. Macro", "Espec. Macro", "F1-Macro", "AUC-ROC", "Parámetros", "Tiempo"],
        cnn_rows,
        caption="Tabla 2. Desempeño de las cuatro CNNs en SIPaKMeD (prueba, n=608) bajo condiciones idénticas. *En la entrega previa, MobileNet y ResNet50 se entrenaron con capas congeladas y rescale=1/255.",
    )

    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura4_comparacion_justa_cnn_sipakmed.png"),
        "Figura 1. Comparación controlada de las cuatro arquitecturas CNN en SIPaKMeD (CROPPED): (A) métricas en el conjunto de prueba (n=608) y (B) evolución de la exactitud en validación durante las 12 épocas.",
        width_in=6.3,
    )
    doc.add_paragraph(
        "En la Figura 1 se observa que ResNet50 y EfficientNet-B0 convergen con mayor estabilidad en validación "
        "que AlexNet, aunque la diferencia final en prueba entre las cuatro redes es estrecha (entre 96.38% en "
        "MobileNetV2 y 97.53% en ResNet50). En términos de eficiencia, MobileNetV2 (2.23 M de parámetros) y "
        "EfficientNet-B0 (4.01 M) alcanzan resultados muy cercanos a ResNet50 (23.52 M) con una fracción del "
        "tamaño del modelo."
    )

    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura5_matriz_confusion_mejor_cnn.png"),
        "Figura 2. Matriz de confusión de ResNet50 sobre el conjunto de prueba de SIPaKMeD (n=608 células; 593 aciertos y 15 errores).",
        width_in=5.0,
    )
    doc.add_paragraph(
        "La matriz de confusión de ResNet50 (Figura 2) muestra una clasificación perfecta en células Parabasal "
        "(118/118) y casi perfecta en Metaplastic (118/119) y Superficial-Intermediate (124/125). Los pocos "
        "errores se concentran en Koilocytotic (9 errores sobre 124 casos, distribuidos entre Dyskeratotic, "
        "Metaplastic y Superficial-Intermediate) y Dyskeratotic (4 errores sobre 122), clases que comparten "
        "rasgos morfológicos intermedios en citología cervical."
    )

    # 3. Explicabilidad visual real
    add_h2(doc, "2.3. Explicabilidad Visual Real (Grad-CAM y Score-CAM) y Fidelidad Cuantitativa")
    doc.add_paragraph(
        "Los mapas de activación se calcularon directamente desde la última capa convolucional de cada red "
        "entrenada (features[-1] en AlexNet, MobileNetV2 y EfficientNet-B0; layer4[-1] en ResNet50) mediante "
        "Grad-CAM y Score-CAM. Para evaluar si los mapas reflejan realmente las regiones usadas por la red, se "
        "midió Deletion AUC en 50 pasos de ocultamiento progresivo de píxeles (de mayor a menor activación): un "
        "valor más bajo indica que ocultar la región señalada hace caer con mayor rapidez la confianza de la red."
    )

    xai_rows = []
    acc_by_arch = {r["model"]: f"{r['accuracy']:.2f}%" for r in fair_data["results"]}
    for x in xai_data["xai_metrics"]:
        xai_rows.append([
            x["model"],
            acc_by_arch.get(x["model"], "-"),
            str(x["n_images"]),
            f"{x['gradcam_deletion_auc_mean']:.4f} ± {x['gradcam_deletion_auc_std']:.4f}",
            f"{x['scorecam_deletion_auc_mean']:.4f} ± {x['scorecam_deletion_auc_std']:.4f}",
        ])

    add_table(
        doc,
        ["Arquitectura", "Accuracy (Test)", "Muestra XAI", "Grad-CAM Deletion AUC (↓ mejor)", "Score-CAM Deletion AUC (↓ mejor)"],
        xai_rows,
        caption="Tabla 3. Fidelidad cuantitativa (Deletion AUC) de mapas Grad-CAM y Score-CAM reales generados desde los modelos entrenados.",
    )

    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura2_explicabilidad_visual_xai.png"),
        "Figura 3. Mapas de explicabilidad visual reales (Grad-CAM y Score-CAM) obtenidos desde la última capa convolucional de ResNet50 sobre dos células anormales del conjunto de prueba de SIPaKMeD.",
        width_in=6.3,
    )
    doc.add_paragraph(
        "Los resultados de la Tabla 3 y la Figura 3 muestran un compromiso concreto entre exactitud y fidelidad "
        "espacial. ResNet50 logra la mayor exactitud (97.53%), pero sus mapas de la última capa (resolución "
        "espacial 7×7 antes de interpolación) presentan un Deletion AUC más alto (0.6886 con Score-CAM y 0.7024 "
        "con Grad-CAM), lo que indica activaciones más amplias y difusas. En contraste, InceptionV3 (resolución "
        "nativa 299×299) alcanza la segunda mayor exactitud (97.37%, AUC-ROC 99.89%) junto con el menor Score-CAM "
        "Deletion AUC de las cinco redes (0.3926; Grad-CAM 0.4108), logrando el mejor equilibrio global entre "
        "rendimiento diagnóstico y localización visual. AlexNet (96.71%, Score-CAM 0.4026) y MobileNetV2 (96.38%, "
        "Score-CAM 0.4900) también superan a ResNet50 y EfficientNet-B0 (0.6594) en fidelidad espacial."
    )

    # 4. Extensión Tabular (UCI)
    add_h1(doc, "3. Extensión: Datos Clínicos Tabulares (Dataset UCI)")
    add_h2(doc, "3.1. Preprocesamiento y Prevención de Fuga de Datos")
    doc.add_paragraph(
        "Como extensión complementaria, se analizó el conjunto UCI Cervical Cancer Risk Factors (858 registros, "
        "36 columnas). Se detectaron valores faltantes codificados como '?' en 799 de las 858 pacientes (93.12%); "
        "descartar registros incompletos habría reducido la muestra a solo 59 casos. Por ello, se imputaron los "
        "valores faltantes mediante la mediana calculada exclusivamente sobre el conjunto de entrenamiento. "
        "Además, se eliminaron tres pruebas diagnósticas concurrentes (Hinselmann, Schiller y Citology) para "
        "evitar fuga de información respecto a la variable objetivo (Biopsy), quedando 32 predictores clínicos. "
        "La muestra se dividió en 85% entrenamiento (729 casos: 682 negativos, 47 positivos) y 15% prueba "
        "(129 casos: 121 negativos, 8 positivos; prevalencia de 6.20%). El escalamiento estándar y el "
        "sobremuestreo SMOTE se aplicaron únicamente sobre el entrenamiento (1.364 registros balanceados)."
    )

    add_h2(doc, "3.2. Rendimiento frente al Baseline y Explicabilidad Tabular (SHAP vs. Gini)")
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
        caption="Tabla 4. Rendimiento de modelos tabulares en el conjunto de prueba de UCI (n=129: 121 negativas, 8 positivas) con umbral por defecto (0.50).",
    )

    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura3_curvas_roc_comparativas.png"),
        "Figura 4. Curvas ROC de los modelos tabulares en el conjunto de prueba de UCI (n=129) frente al clasificador trivial (Dummy).",
        width_in=5.2,
    )
    doc.add_paragraph(
        "La Tabla 4 y la Figura 4 ilustran el efecto del desbalance severo de clases (15.1:1). El clasificador "
        "trivial alcanza 93.80% de Accuracy sin detectar ningún caso positivo (Sensibilidad 0.00%, AUC 50.00%). "
        "Con el umbral estándar de 0.50, XGBoost iguala ese 93.80% de Accuracy pero detecta solo 1 de los 8 "
        "casos positivos (Sensibilidad 12.50%), y SVM no detecta ninguno. Sin embargo, las curvas ROC muestran "
        "que Random Forest (AUC = 76.45%) y XGBoost (AUC = 75.41%) sí ordenan mejor el riesgo que la Regresión "
        "Logística (50.93%) y el Árbol de Decisión (58.06%). En la etapa final del trabajo, el ajuste del umbral "
        "de decisión (por ejemplo, hacia valores cercanos a 0.15–0.20) y la validación cruzada estratificada "
        "permitirán evaluar cuánta sensibilidad adicional puede recuperarse sin disparar los falsos positivos."
    )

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
        ["Ranking", "Factor de riesgo (UCI)", "mean(|SHAP|) Test", "Aporte SHAP (%)", "Importancia Gini (RF)"],
        shap_rows,
        caption="Tabla 5. Principales factores de riesgo según atribución TreeSHAP en XGBoost y reducción de impureza de Gini en Random Forest.",
    )

    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura1_importancia_atributos.png"),
        "Figura 5. Comparación de atribución global en la extensión tabular: (A) TreeSHAP en XGBoost (log-odds) y (B) importancia relativa de Gini en Random Forest.",
        width_in=6.3,
    )
    doc.add_paragraph(
        "La Figura 5 y la Tabla 5 muestran consistencia entre ambos métodos de atribución: los cinco factores "
        "principales (número de embarazos, número de parejas sexuales, edad de inicio sexual, años de uso de "
        "anticonceptivos hormonales y edad) concentran el 75.62% de la atribución total de SHAP en prueba y "
        "coinciden con los predictores de mayor peso en Random Forest. Estos atributos se alinean con los "
        "factores epidemiológicos asociados a la exposición y persistencia del VPH, aunque su capacidad "
        "predictiva aislada sigue siendo limitada frente a la información morfológica directa de la citología."
    )

    # 5. Prototipo de Aplicación
    add_h1(doc, "4. Prototipo de Aplicación de Apoyo al Análisis")
    doc.add_paragraph(
        "De forma complementaria a los scripts de experimentación, el repositorio incluye una aplicación web "
        "local implementada en Flask (app.py y model_service.py) que integra la inferencia sobre datos tabulares "
        "e imágenes citológicas junto con la visualización de explicabilidad (SHAP y Score-CAM). En el informe "
        "final se actualizará el servicio de inferencia para cargar los modelos entrenados bajo el protocolo "
        "justo (fair_resnet50_sipakmed.pth y fair_mobilenetv2_sipakmed.pth) e incluir capturas comentadas de su "
        "flujo de uso."
    )

    # 6. Conclusiones y trabajo restante
    add_h1(doc, "5. Conclusiones Parciales y Trabajo para el Informe Final")
    add_bullet(
        doc,
        "Impacto de la comparación justa: ",
        "Al unificar framework, normalización, partición y fine-tuning en SIPaKMeD, ResNet50 (97.53%) y "
        "EfficientNet-B0 (97.20%) superaron a AlexNet (96.71%) y MobileNetV2 (96.38%), corrigiendo el sesgo "
        "experimental de la entrega previa.",
    )
    add_bullet(
        doc,
        "Compromiso rendimiento vs. explicabilidad: ",
        "En imágenes, ResNet50 logra la mayor exactitud pero mapas Score-CAM/Grad-CAM menos localizados "
        "(Deletion AUC 0.6886–0.7024) que AlexNet (0.3994) y MobileNetV2 (0.4900). En tabular, XGBoost y "
        "Random Forest superan en AUC-ROC a modelos intrínsecamente interpretables, pero requieren SHAP para su "
        "auditoría y ajuste de umbral para superar la baja sensibilidad en prueba.",
    )
    add_bullet(
        doc,
        "Próximos pasos acotados: ",
        "Para el informe final se ampliará el cálculo de Deletion AUC a una muestra más grande del conjunto de "
        "prueba (con intervalos de confianza), se probará la extracción de mapas en capas intermedias de ResNet50 "
        "para mejorar su resolución espacial y se ejecutará la calibración de umbrales con validación cruzada "
        "estratificada en la extensión tabular.",
    )

    out_path = os.path.join(BASE_DIR, "Informe_Avance_Corregido.docx")
    doc.save(out_path)
    print(f"[+] Guardado: {out_path}")


if __name__ == "__main__":
    build_propuesta_docx()
    build_informe_avance_docx()
