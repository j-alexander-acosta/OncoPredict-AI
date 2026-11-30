"""
Generador del Informe Final de Proyecto de Ciencia de Datos
(Versión revisada en formato de artículo académico, prosa natural sin guiones
largos ni listas con títulos en negrita, con citas completas en el texto,
prueba exacta de McNemar y evaluación Energy-Based Pointing Game sobre los
contornos de núcleo y citoplasma de SIPaKMeD).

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
    normal.paragraph_format.space_after = Pt(5.5)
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
    p_f.paragraph_format.space_after = Pt(40)
    r = p_f.add_run(
        "Facultad de Ingeniería y Ciencias Geológicas\n"
        "Departamento de Ingeniería de Sistemas y Computación"
    )
    r.font.size = Pt(11)
    r.font.color.rgb = MUTED

    p_lbl = doc.add_paragraph()
    p_lbl.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_lbl.paragraph_format.space_after = Pt(12)
    r = p_lbl.add_run("INFORME FINAL DE PROYECTO DE CIENCIA DE DATOS")
    r.bold = True
    r.font.size = Pt(12.5)
    r.font.color.rgb = BLUE

    p_t = doc.add_paragraph()
    p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t.paragraph_format.space_after = Pt(48)
    r = p_t.add_run(
        "Evaluación Comparativa de Rendimiento y Explicabilidad en Clasificación "
        "Citológica de Cáncer Cervicouterino con Redes Neuronales Convolucionales "
        "y Extensión a Datos Clínicos Tabulares"
    )
    r.bold = True
    r.font.size = Pt(17.5)
    r.font.color.rgb = NAVY

    meta = [
        ("Estudiante", "Jacinto Alexander Acosta Zambrano"),
        ("Profesor", "Dr. Brian Keith"),
        ("Asignatura", "Ciencia de Datos"),
        ("Repositorio", "https://github.com/j-alexander-acosta/OncoPredict-AI"),
        ("Fecha", "Noviembre de 2026, Antofagasta, Chile"),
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
    r.font.size = Pt(13)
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
    r.font.size = Pt(11.2)
    r.font.color.rgb = BLUE


def shade_cell(cell, fill_hex: str):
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
        r.font.size = Pt(8.6)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shade_cell(cell, "14284B")

    for r_idx, row in enumerate(rows):
        bg = "E6F4EA" if (highlight_row is not None and r_idx == highlight_row) else ("F4F7FA" if r_idx % 2 == 1 else "FFFFFF")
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
            shade_cell(cell, bg)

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
    with open(os.path.join(BASE_DIR, "mcnemar_cnn_results.json"), "r", encoding="utf-8") as f:
        mcnemar_data = json.load(f)
    with open(os.path.join(BASE_DIR, "ebpg_sipakmed_results.json"), "r", encoding="utf-8") as f:
        ebpg_data = json.load(f)
    with open(os.path.join(BASE_DIR, "tabular_threshold_results.json"), "r", encoding="utf-8") as f:
        thr_data = json.load(f)
    df_tab = pd.read_csv(os.path.join(BASE_DIR, "metricas_reproducidas.csv"))
    df_shap = pd.read_csv(os.path.join(BASE_DIR, "atribucion_shap_xgboost.csv"), sep=None, engine="python").dropna(how="all")

    doc = Document()
    configure_doc(doc)
    add_cover_page(doc)

    # =========================================================================
    # RESUMEN
    # =========================================================================
    add_h1(doc, "Resumen")
    doc.add_paragraph(
        "En este trabajo se compara el desempeño predictivo y la localización espacial de las explicaciones de "
        "cinco redes neuronales convolucionales preentrenadas en la clasificación celular de cáncer "
        "cervicouterino, complementando el análisis con una extensión sobre factores de riesgo clínicos "
        "tabulares. Como dominio principal se utilizó el subconjunto de células individuales recortadas de "
        "SIPaKMeD (4.049 imágenes en cinco categorías), evaluando AlexNet, MobileNetV2, ResNet50, "
        "EfficientNet-B0 e InceptionV3 bajo un esquema común de entrenamiento en PyTorch. En el conjunto de "
        "prueba (n = 608), las cinco arquitecturas obtuvieron exactitudes entre 96,38% y 97,53% y áreas bajo la "
        "curva ROC superiores a 99,80%. La prueba exacta de McNemar con ajuste de Holm-Bonferroni no encontró "
        "diferencias estadísticamente significativas en exactitud entre ningún par de modelos (p ajustado = 1,00 "
        "en todos los pares), lo que indica equivalencia práctica en desempeño global."
    )
    doc.add_paragraph(
        "Para evaluar si las redes atienden a estructuras morfológicas pertinentes, se aplicó el Energy-Based "
        "Pointing Game sobre los contornos de núcleo y citoplasma de SIPaKMeD, usando Grad-CAM en las 608 "
        "células de prueba y Score-CAM en una muestra estratificada de 50 células. A diferencia de la exactitud, "
        "la localización mostró diferencias altamente significativas entre arquitecturas (prueba de Friedman, "
        "p < 0,001). EfficientNet-B0 e InceptionV3 concentraron entre 73,5% y 79,2% de su energía de activación "
        "dentro de la célula (y entre 14,2% y 18,5% en el núcleo, frente a 7,86% de área geométrica), mientras "
        "que AlexNet distribuyó su activación en proporciones similares al azar uniforme (52,4% a 54,1% dentro "
        "de la célula). En la extensión tabular sobre el conjunto UCI (858 registros), la calibración de umbral "
        "mediante validación cruzada aumentó la sensibilidad de Random Forest de 12,50% a 75,00% a costa de "
        "reducir la especificidad a 64,46%, y tanto TreeSHAP como la importancia de Gini coincidieron en los "
        "mismos cinco predictores epidemiológicos."
    )

    # =========================================================================
    # 1. INTRODUCCIÓN
    # =========================================================================
    add_h1(doc, "1. Introducción")
    doc.add_paragraph(
        "El tamizaje citológico mediante Papanicolaou sigue siendo la herramienta principal para detectar "
        "lesiones precursoras de cáncer cervicouterino, pero su sensibilidad presenta una variabilidad amplia "
        "(entre 51% y 95%) debido a la fatiga visual y a la subjetividad inherente a la inspección manual de "
        "miles de células por frotis. El uso de redes neuronales convolucionales (CNN) sobre imágenes digitales "
        "de citología ha alcanzado exactitudes elevadas en conjuntos públicos como SIPaKMeD (Plissiti et al., "
        "2018), mientras que los ensambles de árboles se han aplicado con frecuencia a cuestionarios de "
        "factores de riesgo como el repositorio de la Universidad de California en Irvine (UCI) (Fernandes et "
        "al., 2017)."
    )
    doc.add_paragraph(
        "Sin embargo, en aplicaciones de apoyo diagnóstico la exactitud aislada resulta insuficiente para "
        "decidir qué modelo adoptar (Arrieta et al., 2020). Por un lado, cuando varias arquitecturas alcanzan "
        "tasas de acierto muy cercanas, las diferencias de unos pocos casos pueden deberse al azar muestral y "
        "requieren contraste estadístico pareado (McNemar, 1947). Por otro lado, un modelo puede acertar "
        "apoyándose en regiones del fondo o en artefactos de adquisición en lugar de examinar el núcleo y el "
        "citoplasma celular. La evaluación cuantitativa de mapas de activación mediante métricas de localización "
        "como el Energy-Based Pointing Game (Wang et al., 2020) permite auditar ese comportamiento de forma "
        "objetiva cuando se dispone de segmentaciones anatómicas."
    )
    doc.add_paragraph(
        "Este estudio se centra en una pregunta principal: bajo condiciones de entrenamiento homogéneas en "
        "citología cervical (SIPaKMeD), ¿existen diferencias estadísticamente significativas en rendimiento "
        "predictivo o en localización explicativa entre cinco arquitecturas CNN representativas, y cómo se "
        "contrasta ese comportamiento con la predicción de riesgo sobre datos clínicos tabulares (UCI)? Para "
        "responderla, se fija SIPaKMeD como dominio principal y el conjunto UCI como extensión complementaria."
    )

    # =========================================================================
    # 2. METODOLOGÍA
    # =========================================================================
    add_h1(doc, "2. Metodología")

    add_h2(doc, "2.1. Conjunto de datos citológicos y protocolo de entrenamiento")
    doc.add_paragraph(
        "El repositorio SIPaKMeD (Plissiti et al., 2018) contiene 966 imágenes de campo completo y 4.049 "
        "recortes de células individuales acompañados de sus contornos poligonales de núcleo y citoplasma. En "
        "este trabajo se emplearon únicamente los 4.049 recortes celulares distribuidos en cinco categorías "
        "morfológicas: Dyskeratotic (813), Koilocytotic (825), Metaplastic (793), Parabasal (787) y "
        "Superficial-Intermediate (831). La muestra se dividió una sola vez de forma estratificada (semilla 42) "
        "en 70% para entrenamiento (2.834 imágenes), 15% para validación (607) y 15% para prueba (608)."
    )
    doc.add_paragraph(
        "Se compararon cinco arquitecturas preentrenadas en ImageNet-1K dentro de PyTorch 2.8: AlexNet "
        "(Krizhevsky et al., 2012), ResNet50 (He et al., 2016), InceptionV3 (Szegedy et al., 2016), MobileNetV2 "
        "(Sandler et al., 2018) y EfficientNet-B0 (Tan y Le, 2019). Todas se entrenaron con fine-tuning completo "
        "(todas las capas descongeladas), normalización de ImageNet (media [0,485, 0,456, 0,406] y desviación "
        "estándar [0,229, 0,224, 0,225]), aumento geométrico en entrenamiento (volteo horizontal y vertical con "
        "probabilidad 0,5 y rotación aleatoria de hasta 15 grados), una cabeza de clasificación con Dropout de "
        "0,3 seguida de una capa lineal de cinco salidas, optimizador AdamW (tasa de aprendizaje 1e-4 y "
        "decaimiento de pesos 1e-4), tamaño de lote 32 y planificador ReduceLROnPlateau (factor 0,5 y paciencia "
        "2) durante un máximo de 12 épocas, seleccionando el modelo con menor pérdida en validación. Cuatro "
        "redes recibieron imágenes de 224 por 224 píxeles; InceptionV3 utilizó su entrada nativa de 299 por 299 "
        "píxeles junto con su pérdida auxiliar ponderada por 0,4, según requiere su arquitectura."
    )

    add_table(
        doc,
        ["Componente", "Configuración aplicada a las cinco arquitecturas"],
        [
            ["Framework y pesos", "PyTorch 2.8 / Torchvision, pesos preentrenados IMAGENET1K_V1."],
            ["Partición de datos", "SIPaKMeD CROPPED (4.049 células): 70% train (2.834), 15% val (607), 15% test (608), semilla 42."],
            ["Entrada y normalización", "224 x 224 px (299 x 299 px en InceptionV3); media y desviación estándar de ImageNet."],
            ["Aumento de datos", "Volteo horizontal (p = 0,5), volteo vertical (p = 0,5) y rotación aleatoria (±15°)."],
            ["Optimización", "Fine-tuning completo, Dropout(0,3), AdamW (lr = 1e-4, wd = 1e-4), lote 32, ReduceLROnPlateau, máx. 12 épocas."],
        ],
        caption="Tabla 1. Protocolo experimental común utilizado en el entrenamiento de las cinco redes convolucionales.",
    )

    add_h2(doc, "2.2. Evaluación estadística y localización explicativa (EBPG)")
    doc.add_paragraph(
        "Sobre el conjunto de prueba de 608 imágenes se calcularon exactitud, sensibilidad macro, especificidad "
        "macro, F1-Score macro y AUC-ROC macro (uno contra el resto). Para cuantificar la incertidumbre de la "
        "exactitud se estimaron intervalos de confianza al 95% mediante el método de Wilson (Wilson, 1927). La "
        "comparación pareada entre los diez pares de arquitecturas se realizó con la prueba exacta bilateral de "
        "McNemar (McNemar, 1947), aplicando corrección de Holm-Bonferroni por comparaciones múltiples."
    )
    doc.add_paragraph(
        "Para auditar qué regiones celulares motivan las predicciones se extrajeron mapas de activación desde "
        "la última capa convolucional de cada red (layer4[-1] en ResNet50, Mixed_7c en InceptionV3 y "
        "features[-1] en AlexNet, MobileNetV2 y EfficientNet-B0) mediante Grad-CAM (Selvaraju et al., 2017) y "
        "Score-CAM (Wang et al., 2020). Siguiendo el Energy-Based Pointing Game (EBPG) propuesto por Wang et "
        "al. (2020), se rasterizaron los contornos de núcleo y citoplasma provistos en SIPaKMeD para cada célula "
        "de prueba (608 de 608 contornos válidos), definiendo tres regiones disjuntas: núcleo, anillo "
        "citoplasmático (citoplasma excluyendo el núcleo) y fondo (fuera de la célula). Para cada mapa no "
        "negativo L(x, y) se midió la fracción de energía total sumada dentro de cada región. Grad-CAM se "
        "evaluó en las 608 células completas de prueba y Score-CAM en una muestra estratificada de 50 células "
        "(10 por clase) debido a su mayor costo computacional (hasta 2.048 pases hacia adelante por imagen). "
        "Las diferencias pareadas entre modelos se contrastaron con la prueba global de Friedman y pruebas de "
        "Wilcoxon por pares con ajuste de Holm-Bonferroni."
    )

    add_h2(doc, "2.3. Extensión tabular (conjunto UCI)")
    doc.add_paragraph(
        "El conjunto UCI de factores de riesgo de cáncer cervicouterino (Fernandes et al., 2017) reúne 858 "
        "pacientes y 36 variables, con valores faltantes codificados como '?' en 799 registros (93,12%). Se "
        "excluyeron las tres pruebas diagnósticas concurrentes (Hinselmann, Schiller y Citology) para predecir "
        "la biopsia (Biopsy) a partir de los 32 antecedentes clínicos previos. La muestra se dividió de forma "
        "estratificada (semilla 42) en 85% entrenamiento (729 casos: 682 negativos y 47 positivos) y 15% prueba "
        "(129 casos: 121 negativos y 8 positivos; prevalencia de 6,20%). La imputación por mediana, el escalado "
        "estándar y el sobremuestreo SMOTE (Chawla et al., 2002) se ajustaron sobre el conjunto de "
        "entrenamiento. Se evaluaron Regresión Logística, SVM con kernel RBF, Árbol de Decisión, Random Forest "
        "y XGBoost junto con un clasificador trivial de clase mayoritaria (Dummy). Para compensar el desbalance, "
        "se calibró el umbral de decisión p* mediante validación cruzada estratificada de 5 pliegues dentro del "
        "entrenamiento maximizando el índice de Youden (sensibilidad más especificidad menos uno) y se midió su "
        "efecto una sola vez en prueba. La importancia de variables se analizó con TreeSHAP en XGBoost "
        "(Lundberg y Lee, 2017) y reducción media de impureza de Gini en Random Forest."
    )

    # =========================================================================
    # 3. RESULTADOS EN CITOLOGÍA (DOMINIO PRINCIPAL)
    # =========================================================================
    add_h1(doc, "3. Resultados en Imágenes Citológicas (SIPaKMeD)")

    add_h2(doc, "3.1. Rendimiento predictivo y prueba de McNemar")
    doc.add_paragraph(
        "La Tabla 2 resume el desempeño de las cinco arquitecturas en el conjunto de prueba de 608 células, "
        "junto con sus intervalos de confianza al 95% de Wilson, número de parámetros y tiempo de entrenamiento "
        "en Apple Silicon (MPS). Todas las redes superan el 96,3% de exactitud y el 99,8% de AUC-ROC, muy por "
        "encima del 20% esperado por azar en cinco clases. Sin embargo, los intervalos de confianza se solapan "
        "ampliamente: entre la exactitud más alta (ResNet50, 593 aciertos) y la segunda (InceptionV3, 592 "
        "aciertos) media una sola imagen, y entre ResNet50 y MobileNetV2 (586 aciertos) existen siete imágenes "
        "de diferencia, cifra inferior al margen de error individual de cada modelo (±1,26 a ±1,51 puntos "
        "porcentuales)."
    )

    ci_map = {c["model"]: c for c in mcnemar_data["wilson_ci95"]}
    sorted_cnn = sorted(fair_data["results"], key=lambda r: r["accuracy"], reverse=True)
    cnn_rows = []
    for r in sorted_cnn:
        m = r["model"]
        ci = ci_map[m]
        cnn_rows.append([
            m + (" (299 px)" if m == "InceptionV3" else ""),
            f"{ci['correct']}/{ci['n_test']}",
            f"{r['accuracy']:.2f}%",
            f"[{ci['ci95_low_pct']:.2f}%, {ci['ci95_high_pct']:.2f}%]",
            f"{r['f1']:.2f}%",
            f"{r['auc_roc']:.2f}%",
            f"{r['total_params']/1e6:.2f} M",
            f"{r['train_time_sec']:.0f} s",
        ])

    add_table(
        doc,
        ["Arquitectura", "Aciertos", "Exactitud", "IC 95% (Wilson)", "F1-Macro", "AUC-ROC", "Parámetros", "Tiempo"],
        cnn_rows,
        caption="Tabla 2. Rendimiento de las cinco CNN en SIPaKMeD (conjunto de prueba, n = 608).",
    )

    mcn_rows = []
    for row in mcnemar_data["mcnemar_pairwise"]:
        mcn_rows.append([
            f"{row['model_a']} vs. {row['model_b']}",
            str(row["a_right_b_wrong"]),
            str(row["a_wrong_b_right"]),
            f"{row['diff_images']:+d}",
            f"{row['p_value_exact']:.4f}",
            f"{row['p_value_holm']:.4f}",
        ])

    add_table(
        doc,
        ["Par de modelos (A vs. B)", "A acierta, B falla (b)", "A falla, B acierta (c)", "Diferencia", "p exacto", "p Holm"],
        mcn_rows,
        caption="Tabla 3. Prueba exacta bilateral de McNemar para los diez pares de arquitecturas (n = 608).",
    )

    doc.add_paragraph(
        "La Tabla 3 confirma que ninguna diferencia de exactitud es estadísticamente significativa. El menor "
        "p-valor sin ajuste corresponde a ResNet50 frente a MobileNetV2 (14 contra 7 casos discordantes, "
        "p = 0,1892), y al ajustar por comparaciones múltiples mediante Holm-Bonferroni todos los p-valores son "
        "iguales a 1,00. En consecuencia, no corresponde establecer un ordenamiento de desempeño predictivo "
        "entre estas cinco arquitecturas en SIPaKMeD. La Figura 1 muestra la paridad de las métricas en prueba "
        "y la estabilidad de la convergencia en validación durante las 12 épocas, mientras que la Figura 2 "
        "detalla la matriz de confusión de ResNet50 (593 aciertos y 15 errores, con clasificación completa en "
        "Parabasal y 9 de los 15 errores concentrados en Koilocytotic)."
    )

    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura4_comparacion_justa_cnn_sipakmed.png"),
        "Figura 1. Comparación de métricas en prueba (n = 608) y evolución de la exactitud en validación durante 12 épocas.",
        width_in=6.2,
    )
    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura5_matriz_confusion_mejor_cnn.png"),
        "Figura 2. Matriz de confusión de ResNet50 en el conjunto de prueba de SIPaKMeD (n = 608).",
        width_in=4.8,
    )

    add_h2(doc, "3.2. Localización explicativa sobre contornos celulares (EBPG)")
    doc.add_paragraph(
        "Dado que las cinco arquitecturas son estadísticamente equivalentes en exactitud, la evaluación de "
        "explicabilidad adquiere un papel decisivo para diferenciarlas. En las 608 imágenes de prueba, el "
        "contorno del núcleo ocupa en promedio 7,86% del área total de la imagen, el anillo citoplasmático "
        "45,51%, la célula completa 53,37% y el fondo exterior 46,63%. Esos porcentajes sirven como línea base "
        "de un mapa de activación uniforme al azar."
    )

    ebpg_rows = [
        [
            "Área geométrica (referencia)",
            f"{ebpg_data['geometric_area_baseline_pct']['nucleus']:.2f}%",
            f"{ebpg_data['geometric_area_baseline_pct']['cytoplasm']:.2f}%",
            f"{ebpg_data['geometric_area_baseline_pct']['cell_total']:.2f}%",
            f"{ebpg_data['geometric_area_baseline_pct']['background']:.2f}%",
            f"{ebpg_data['geometric_area_baseline_pct']['nucleus']:.2f}%",
            f"{ebpg_data['geometric_area_baseline_pct']['cell_total']:.2f}%",
        ]
    ]
    ebpg_order = ["EfficientNet_B0", "InceptionV3", "MobileNetV2", "ResNet50", "AlexNet"]
    for m in ebpg_order:
        g = ebpg_data["gradcam_ebpg"][m]
        s = ebpg_data["scorecam_ebpg"][m]
        ebpg_rows.append([
            m,
            f"{g['nucleus']['mean_pct']:.2f}% ± {g['nucleus']['std_pct']:.2f}%",
            f"{g['cytoplasm']['mean_pct']:.2f}%",
            f"{g['cell_total']['mean_pct']:.2f}%",
            f"{g['background']['mean_pct']:.2f}%",
            f"{s['nucleus']['mean_pct']:.2f}% ± {s['nucleus']['std_pct']:.2f}%",
            f"{s['cell_total']['mean_pct']:.2f}%",
        ])

    add_table(
        doc,
        ["Modelo / Referencia", "Grad-CAM Núcleo", "Grad-CAM Citopl.", "Grad-CAM Célula", "Grad-CAM Fondo", "Score-CAM Núcleo", "Score-CAM Célula"],
        ebpg_rows,
        caption="Tabla 4. Distribución media de energía de activación (Energy-Based Pointing Game) en Grad-CAM (n = 608) y Score-CAM (n = 50 estratificadas).",
        highlight_row=1,
    )

    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura_ebpg_localizacion_sipakmed.png"),
        "Figura 3. Proporción media de energía de activación en núcleo, citoplasma y fondo frente al área geométrica de referencia en SIPaKMeD.",
        width_in=6.3,
    )

    doc.add_paragraph(
        "Los resultados de la Tabla 4 y la Figura 3 muestran diferencias muy marcadas en la localización "
        "espacial. En Grad-CAM (n = 608), la prueba de Friedman arroja diferencias altamente significativas "
        "tanto en energía nuclear (chi2 = 1.101,58, p < 1e-236) como en célula total (chi2 = 1.504,81, "
        "p < 1e-300), y todas las comparaciones pareadas de Wilcoxon con ajuste de Holm-Bonferroni son "
        "significativas (p < 0,0001). EfficientNet-B0 encabeza la localización concentrando 77,45% de la "
        "energía dentro de la célula y 15,65% sobre el núcleo (casi el doble del área geométrica nuclear), "
        "seguida de cerca por InceptionV3 (76,19% en célula y 14,42% en núcleo). MobileNetV2 (69,43% en célula) "
        "y ResNet50 (64,68%) ocupan posiciones intermedias. AlexNet, pese a igualar estadísticamente en "
        "exactitud al resto de las redes, concentra únicamente 54,11% en la célula y 6,76% en el núcleo, "
        "comportándose de manera casi idéntica a un mapa uniforme (53,37% y 7,86%)."
    )
    doc.add_paragraph(
        "La evaluación con Score-CAM sobre 50 células estratificadas replica exactamente el mismo ordenamiento "
        "(Friedman en célula total: chi2 = 112,26, p = 2,40e-23; los diez pares de Wilcoxon son significativos "
        "con p ajustado <= 0,0176). EfficientNet-B0 alcanza 79,24% de energía intracelular y 18,46% en el "
        "núcleo (2,35 veces el área geométrica), seguida por InceptionV3 (73,54% y 14,23%), MobileNetV2 "
        "(66,70% y 12,02%), ResNet50 (63,35% y 11,91%) y AlexNet (52,35% y 7,40%). En energía nuclear con "
        "Score-CAM, 9 de los 10 pares son significativos; solo ResNet50 y MobileNetV2 resultan estadísticamente "
        "indistinguibles entre sí (p ajustado = 0,605). La Figura 4 ilustra cualitativamente los mapas de "
        "Grad-CAM y Score-CAM de ResNet50 sobre dos células anormales del conjunto de prueba, evidenciando por "
        "qué una fracción apreciable de su activación (35% a 37%) se extiende fuera del contorno celular."
    )

    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura2_explicabilidad_visual_xai.png"),
        "Figura 4. Ejemplos visuales de Grad-CAM y Score-CAM en ResNet50 sobre dos células anormales del conjunto de prueba (114_02.bmp Dyskeratotic y 088_10.bmp Koilocytotic).",
        width_in=6.2,
    )

    # =========================================================================
    # 4. RESULTADOS EN DATOS TABULARES (EXTENSIÓN UCI)
    # =========================================================================
    add_h1(doc, "4. Resultados en Datos Clínicos Tabulares (Extensión UCI)")

    add_h2(doc, "4.1. Evaluación base y calibración de umbrales")
    doc.add_paragraph(
        "La Tabla 5 presenta el rendimiento de los cinco clasificadores tabulares junto al clasificador trivial "
        "sobre las 129 pacientes de prueba (121 negativas y 8 positivas) con el umbral estándar de 0,50. Debido "
        "al desbalance de 15,1 a 1, predecir siempre la clase mayoritaria alcanza 93,80% de exactitud con 0% de "
        "sensibilidad. XGBoost iguala esa exactitud pero solo detecta un caso positivo (sensibilidad de 12,50%), "
        "y SVM no detecta ninguno. No obstante, las curvas ROC (Figura 5) muestran que Random Forest (AUC-ROC "
        "de 76,45%) y XGBoost (75,41%) ordenan mejor el riesgo que la Regresión Logística (50,93%) y el Árbol "
        "de Decisión (58,06%)."
    )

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
        ["Modelo", "Exactitud", "Sensibilidad", "Especificidad", "F1-Score", "AUC-ROC", "TP/FP/TN/FN"],
        tab_rows,
        caption="Tabla 5. Desempeño de modelos tabulares en prueba (UCI, n = 129) con umbral por defecto de 0,50.",
        highlight_row=0,
    )

    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura3_curvas_roc_comparativas.png"),
        "Figura 5. Curvas ROC de los modelos tabulares frente al clasificador trivial en el conjunto de prueba de UCI (n = 129).",
        width_in=5.0,
    )

    thr_rows = []
    thr_by_model = {}
    for entry in thr_data:
        d = entry["default_050"]
        c = entry["calibrated_oof"]
        thr_by_model[entry["model"]] = c
        thr_rows.append([
            entry["model"],
            f"p = 0,50: Sens {d['sensitivity']:.1f}%, Spec {d['specificity']:.1f}% (TP {d['tp']}/8)",
            f"p* = {c['threshold']:.3f}",
            f"{c['sensitivity']:.2f}%",
            f"{c['specificity']:.2f}%",
            f"{c['f1']:.2f}%",
            f"{c['tp']}/{c['fp']}/{c['tn']}/{c['fn']}",
        ])

    add_table(
        doc,
        ["Modelo", "Referencia (p = 0,50)", "Umbral CV", "Sensibilidad", "Especificidad", "F1-Score", "TP/FP/TN/FN"],
        thr_rows,
        caption="Tabla 6. Efecto de la calibración de umbral por índice de Youden (CV de 5 pliegues en entrenamiento) evaluada en prueba (n = 129).",
    )

    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura6_calibracion_umbrales_uci.png"),
        "Figura 6. Variación de sensibilidad y especificidad según el umbral de decisión para Random Forest y XGBoost en UCI (n = 129).",
        width_in=6.2,
    )

    rf_t = thr_by_model["Random Forest"]["threshold"]
    xgb_t = thr_by_model["XGBoost"]["threshold"]
    doc.add_paragraph(
        f"Al aplicar el umbral seleccionado en validación cruzada (Tabla 6 y Figura 6), Random Forest "
        f"(p* = {rf_t:.3f}) eleva su sensibilidad de 12,50% a 75,00% (6 de 8 casos detectados), reduciendo la "
        f"especificidad de 97,52% a 64,46% (43 falsos positivos sobre 121 controles). En cambio, XGBoost "
        f"(p* = {xgb_t:.3f}) permanece en 12,50% debido a que sus probabilidades tras SMOTE se concentran cerca "
        "de los extremos 0 y 1. Dado que el conjunto de prueba contiene solo ocho casos positivos, cada acierto "
        "o error altera la sensibilidad en 12,5 puntos porcentuales, por lo que estos valores ilustran la "
        "tendencia pero tienen un margen de incertidumbre elevado."
    )

    add_h2(doc, "4.2. Atribución de factores de riesgo (TreeSHAP y Gini)")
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
        ["#", "Factor de riesgo clínico (UCI)", "mean(|SHAP|) Prueba", "Aporte (%)", "Gini (RF)"],
        shap_rows,
        caption="Tabla 7. Ocho principales factores de riesgo según TreeSHAP en XGBoost (85,50% de la atribución total) y Gini en Random Forest.",
    )

    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura1_importancia_atributos.png"),
        "Figura 7. Importancia global de atributos en UCI según TreeSHAP sobre XGBoost y reducción de impureza de Gini sobre Random Forest.",
        width_in=6.2,
    )
    doc.add_paragraph(
        "Tanto TreeSHAP como la importancia de Gini sitúan en los cinco primeros lugares exactamente los mismos "
        "predictores: número de embarazos, número de parejas sexuales, edad de la primera relación sexual, años "
        "de uso de anticonceptivos hormonales y edad (Tabla 7 y Figura 7). Estas cinco variables concentran el "
        "75,62% del impacto absoluto medio de SHAP en prueba (85,50% al incluir las tres siguientes) y "
        "coinciden con factores epidemiológicos vinculados a la exposición y persistencia del virus del "
        "papiloma humano."
    )

    # =========================================================================
    # 5. PROTOTIPO DE APLICACIÓN WEB
    # =========================================================================
    add_h1(doc, "5. Prototipo de Aplicación Web (OncoPredict AI)")
    doc.add_paragraph(
        "De manera complementaria a los experimentos, se desarrolló una aplicación web local en Flask "
        "(app.py y model_service.py) que reúne en una interfaz unificada la inferencia tabular con consenso de "
        "los cinco clasificadores de UCI, el módulo de análisis de imágenes citológicas con visualización de "
        "mapas de activación, un módulo experimental de colposcopía y una vista de comparación de métricas "
        "sincronizada con los resultados del estudio (Figura 8)."
    )
    add_figure(
        doc,
        os.path.join(BASE_DIR, "figura8_interfaz_oncopredict_ai.png"),
        "Figura 8. Vista de comparación de modelos en la aplicación web OncoPredict AI mostrando las métricas actualizadas de las cinco CNN en SIPaKMeD.",
        width_in=6.2,
    )

    # =========================================================================
    # 6. DISCUSIÓN, LIMITACIONES Y CONCLUSIONES
    # =========================================================================
    add_h1(doc, "6. Discusión, Limitaciones y Conclusiones")
    doc.add_paragraph(
        "El contraste conjunto entre la prueba de McNemar y el Energy-Based Pointing Game cambia la selección "
        "del modelo más conveniente. Si se observase únicamente la exactitud puntual, ResNet50 aparecería en "
        "primer lugar (97,53%), pero la diferencia frente a EfficientNet-B0 (97,20%) equivale a solo dos "
        "imágenes en 608 (p exacto = 0,8036) y ninguna diferencia entre las cinco redes resulta significativa. "
        "En cambio, al examinar dónde concentra su energía cada red respecto a los contornos celulares de "
        "SIPaKMeD, EfficientNet-B0 e InceptionV3 superan de manera consistente y estadísticamente significativa "
        "a ResNet50, MobileNetV2 y AlexNet tanto en Grad-CAM (n = 608) como en Score-CAM (n = 50). Dado que "
        "EfficientNet-B0 requiere además 4,01 millones de parámetros (casi seis veces menos que ResNet50 e "
        "InceptionV3), ofrece el mejor compromiso global entre exactitud, costo computacional y localización "
        "morfológica. Por el contrario, el caso de AlexNet advierte que una exactitud alta (96,71%) no asegura "
        "atención sobre la célula, pues casi la mitad de su energía de activación cae en el fondo."
    )
    doc.add_paragraph(
        "El estudio presenta tres limitaciones principales que orientan el trabajo futuro. Primero, aunque "
        "trabajar con los recortes CROPPED evita mezclar campos completos con células aisladas, varias células "
        "recortadas pueden pertenecer a un mismo frotis original; una validación externa más exigente requiere "
        "particiones agrupadas por lámina y pruebas cruzadas hacia repositorios independientes como Herlev o "
        "RIVA. Segundo, Score-CAM se evaluó sobre 50 células estratificadas por su alto costo de inferencia en "
        "redes de 2.048 canales, aunque sus proporciones replicaron con gran cercanía las tendencias obtenidas "
        "con Grad-CAM en las 608 imágenes completas. Tercero, en la extensión tabular la presencia de solo ocho "
        "casos positivos en prueba limita la precisión de la sensibilidad estimada y sugiere incorporar "
        "calibración probabilística explícita (escalado de Platt o regresión isotónica) junto con validación "
        "cruzada repetida."
    )
    doc.add_paragraph(
        "En síntesis, bajo un esquema de entrenamiento homogéneo en SIPaKMeD las cinco arquitecturas CNN "
        "alcanzan exactitudes estadísticamente indistinguibles entre 96,38% y 97,53%, pero difieren "
        "sustancialmente en su focalización sobre el núcleo y el citoplasma. Integrar pruebas estadísticas "
        "pareadas en rendimiento y métricas espaciales sobre contornos anatómicos permite seleccionar modelos "
        "más compactos y auditables, como EfficientNet-B0, mientras que los datos clínicos tabulares aportan "
        "una capa complementaria de estratificación epidemiológica cuando se calibran sus umbrales de decisión."
    )

    # =========================================================================
    # 7. REPRODUCIBILIDAD
    # =========================================================================
    add_h1(doc, "7. Reproducibilidad")
    doc.add_paragraph(
        "Todos los experimentos se ejecutaron con semilla fija igual a 42 en Python 3.9, PyTorch 2.8.0, "
        "Torchvision 0.23.0, Scikit-learn 1.6.1, XGBoost 2.1.4 y SciPy 1.13.1. La Tabla 8 enumera los scripts "
        "del repositorio necesarios para reproducir cada tabla y figura."
    )
    add_table(
        doc,
        ["Script", "Propósito", "Artefactos generados"],
        [
            ["entrenamiento_justo_cnn_sipakmed.py", "Entrenamiento de AlexNet, MobileNetV2, ResNet50 y EfficientNet-B0 en SIPaKMeD.", "fair_cnn_sipakmed_results.json y pesos fair_*.pth."],
            ["entrenar_inceptionv3_sipakmed.py", "Entrenamiento de InceptionV3 (299 x 299) sobre la misma partición.", "Actualiza fair_cnn_sipakmed_results.json e image_metrics.json."],
            ["evaluacion_estadistica_cnn.py", "Intervalos de confianza de Wilson (95%) y prueba exacta de McNemar.", "mcnemar_cnn_results.json."],
            ["evaluacion_ebpg_sipakmed.py", "Energy-Based Pointing Game sobre contornos de SIPaKMeD (Grad-CAM y Score-CAM).", "ebpg_sipakmed_results.json y Figura 3."],
            ["generar_xai_real.py", "Curvas de convergencia, matriz de confusión y ejemplos visuales Grad-CAM/Score-CAM.", "Figuras 1, 2 y 4."],
            ["reproducir_resultados.py y calibracion_umbrales_tabular.py", "Modelos tabulares UCI, TreeSHAP y calibración de umbrales por Youden en CV.", "metricas_reproducidas.csv, tabular_threshold_results.json y Figuras 5, 6 y 7."],
        ],
        caption="Tabla 8. Scripts del repositorio y salidas reproducibles.",
    )

    # =========================================================================
    # REFERENCIAS
    # =========================================================================
    add_h1(doc, "Referencias")
    refs = [
        "Arrieta, A. B., Díaz-Rodríguez, N., Del Ser, J., Bennetot, A., Tabik, S., Barbado, A., ... y Herrera, F. (2020). Explainable Artificial Intelligence (XAI): Concepts, taxonomies, opportunities and challenges toward responsible AI. Information Fusion, 58, 82-115.",
        "Chawla, N. V., Bowyer, K. W., Hall, L. O., y Kegelmeyer, W. P. (2002). SMOTE: Synthetic minority over-sampling technique. Journal of Artificial Intelligence Research, 16, 321-357.",
        "Fernandes, K., Cardoso, J. S., y Fernandes, J. (2017). Transfer learning with partial observability applied to cervical cancer screening. Iberian Conference on Pattern Recognition and Image Analysis (IbPRIA), 243-250.",
        "He, K., Zhang, X., Ren, S., y Sun, J. (2016). Deep residual learning for image recognition. Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), 770-778.",
        "Krizhevsky, A., Sutskever, I., y Hinton, G. E. (2012). ImageNet classification with deep convolutional neural networks. Advances in Neural Information Processing Systems (NeurIPS), 25.",
        "Lundberg, S. M., y Lee, S. I. (2017). A unified approach to interpreting model predictions. Advances in Neural Information Processing Systems (NeurIPS), 30.",
        "McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. Psychometrika, 12(2), 153-157.",
        "Plissiti, M. E., Dimitrakopoulos, P., Sfikas, G., Nikou, C., Krikoni, O., y Charchanti, A. (2018). SIPaKMeD: A new dataset for feature and image based classification of normal and pathological cervical cells in Pap smear images. IEEE International Conference on Image Processing (ICIP), 3144-3148.",
        "Sandler, M., Howard, A., Zhu, M., Zhmoginov, A., y Chen, L. C. (2018). MobileNetV2: Inverted residuals and linear bottlenecks. Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), 4510-4520.",
        "Selvaraju, R. R., Cogswell, M., Das, A., Vedantam, R., Parikh, D., y Batra, D. (2017). Grad-CAM: Visual explanations from deep networks via gradient-based localization. Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV), 618-626.",
        "Szegedy, C., Vanhoucke, V., Ioffe, S., Shlens, J., y Wojna, Z. (2016). Rethinking the inception architecture for computer vision. Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), 2818-2826.",
        "Tan, M., y Le, Q. (2019). EfficientNet: Rethinking model scaling for convolutional neural networks. Proceedings of the 36th International Conference on Machine Learning (ICML), 6105-6114.",
        "Wang, H., Wang, Z., Du, M., Yang, F., Zhang, Z., Ding, S., ... y Hu, X. (2020). Score-CAM: Score-weighted visual explanations for convolutional neural networks. IEEE/CVF CVPR Workshops, 24-25.",
        "Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. Journal of the American Statistical Association, 22(158), 209-212.",
    ]
    for ref in refs:
        p = doc.add_paragraph(ref)
        p.paragraph_format.left_indent = Inches(0.3)
        p.paragraph_format.first_line_indent = Inches(-0.3)
        p.paragraph_format.space_after = Pt(3.5)
        for run in p.runs:
            run.font.size = Pt(9.5)

    out_path = os.path.join(BASE_DIR, "Informe_Final_Proyecto_CaCu.docx")
    doc.save(out_path)
    print(f"[+] Informe Final reescrito y guardado en: {out_path}")


if __name__ == "__main__":
    build_final_report()
