"""
Genera un archivo PowerPoint listo para copiar/insertar en la presentación
INFONOR (Slides_Nuevas_Actualizadas_INFONOR.pptx) con las diapositivas
actualizadas y nuevas enfocadas a Ingenieros de Sistemas y PhDs en CS.
"""

import os
import json
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

NAVY = RGBColor(0x16, 0x3A, 0x5F)
DARK = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x47, 0x55, 0x69)
ORANGE = RGBColor(0xD9, 0x53, 0x1E)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
LIGHT_BG = RGBColor(0xF1, 0xF5, 0xF9)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREEN_BG = RGBColor(0xE6, 0xF4, 0xEA)
RED_BG = RGBColor(0xFD, 0xED, 0xED)


def add_header(slide, section_tag, title, subtitle):
    # Top navy bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.45))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    tb_tag = slide.shapes.add_textbox(Inches(0.5), Inches(0.08), Inches(10), Inches(0.3))
    p = tb_tag.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = section_tag.upper()
    r.font.size = Pt(10.5)
    r.font.bold = True
    r.font.color.rgb = WHITE

    tb_t = slide.shapes.add_textbox(Inches(0.5), Inches(0.55), Inches(12.3), Inches(0.55))
    p = tb_t.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.size = Pt(24)
    r.font.bold = True
    r.font.color.rgb = NAVY

    tb_s = slide.shapes.add_textbox(Inches(0.5), Inches(1.08), Inches(12.3), Inches(0.35))
    p = tb_s.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = subtitle
    r.font.size = Pt(12.5)
    r.font.color.rgb = MUTED


def add_styled_table(slide, left, top, width, height, headers, rows, font_size=11):
    table_shape = slide.shapes.add_table(len(rows) + 1, len(headers), left, top, width, height)
    table = table_shape.table
    for c_idx, h in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER if c_idx > 0 else PP_ALIGN.LEFT
        r = p.add_run()
        r.text = str(h)
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = WHITE

    for r_idx, row in enumerate(rows):
        bg = LIGHT_BG if r_idx % 2 == 1 else WHITE
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if c_idx > 0 else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(val)
            r.font.size = Pt(font_size)
            r.font.bold = (c_idx == 0)
            r.font.color.rgb = DARK
    return table


def add_card(slide, left, top, width, height, title, bullets, bg_color=LIGHT_BG, title_color=NAVY):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    box.fill.solid()
    box.fill.fore_color.rgb = bg_color
    box.line.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.22)
    tf.margin_right = Inches(0.22)
    tf.margin_top = Inches(0.18)

    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = title
    r0.font.size = Pt(15)
    r0.font.bold = True
    r0.font.color.rgb = title_color
    p0.space_after = Pt(8)

    for lead, body in bullets:
        p = tf.add_paragraph()
        p.space_after = Pt(6)
        r1 = p.add_run()
        r1.text = f"• {lead}: "
        r1.font.size = Pt(11.5)
        r1.font.bold = True
        r1.font.color.rgb = DARK
        r2 = p.add_run()
        r2.text = body
        r2.font.size = Pt(11.5)
        r2.font.color.rgb = DARK


def build_slides():
    with open(os.path.join(BASE_DIR, "fair_cnn_sipakmed_results.json"), "r", encoding="utf-8") as f:
        fair_data = json.load(f)
    with open(os.path.join(BASE_DIR, "fair_xai_sipakmed_metrics.json"), "r", encoding="utf-8") as f:
        xai_data = json.load(f)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # -------------------------------------------------------------------------
    # SLIDE 1 (Reemplaza Slide 10): Qué cambió respecto al entrenamiento anterior
    # -------------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    add_header(
        s1,
        "Auditoría Metodológica • Reproducibilidad y Control Experimental",
        "Qué Cambió Respecto al Entrenamiento Anterior",
        "Identificación y eliminación de variables confusoras (confounders) entre frameworks, preprocesamiento y políticas de Transfer Learning",
    )

    add_card(
        s1, Inches(0.5), Inches(1.6), Inches(6.05), Inches(4.75),
        "Entrenamiento Previo (Condiciones Desiguales)",
        [
            ("Frameworks y normalización incompatibles", "AlexNet/EfficientNet en PyTorch usaron normalización ImageNet (μ, σ), mientras ResNet50/MobileNet/InceptionV3 en Keras usaron rescale=1/255 en vez de su preprocess_input nativo."),
            ("Transfer Learning asimétrico", "PyTorch aplicó fine-tuning completo (pesos descongelados); Keras congeló el backbone (base_model.trainable=False), impidiendo adaptar filtros a texturas citológicas."),
            ("Hiperparámetros y partición dispares", "SGD con batch_size=4 vs. Adam con batch_size=32; mezcla de frotis completos y células recortadas (CROPPED) sin partición compartida."),
            ("Efecto observado", "Colapso artificial de ResNet50 (33.17%) e InceptionV3 (41.86%), sesgando la conclusión a favor de AlexNet."),
        ],
        bg_color=RED_BG,
        title_color=RGBColor(0x99, 0x1B, 0x1B),
    )

    add_card(
        s1, Inches(6.78), Inches(1.6), Inches(6.05), Inches(4.75),
        "Protocolo Unificado Actual (Comparación Justa)",
        [
            ("Framework único (PyTorch 2.8)", "Las 5 CNN (ResNet50, InceptionV3, EfficientNet-B0, AlexNet y MobileNetV2) inicializadas con IMAGENET1K_V1 y normalización ImageNet idéntica."),
            ("Partición estricta sin fuga (seed=42)", "Solo células individuales SIPaKMeD CROPPED (4.049): 70% Train (2.834), 15% Val (607), 15% Test aislado (608)."),
            ("Optimización homogénea", "Fine-tuning completo, cabeza Dropout(0.3)+Linear(5), AdamW (lr=1e-4, wd=1e-4), batch_size=32, ReduceLROnPlateau, EarlyStopping por val_loss."),
            ("Excepción nativa documentada", "Resolución 224×224 en 4 redes; 299×299 + pérdida auxiliar (0.4·L_aux) en InceptionV3 por restricción arquitectónica."),
        ],
        bg_color=GREEN_BG,
        title_color=TEAL,
    )

    tb_f = s1.shapes.add_textbox(Inches(0.5), Inches(6.55), Inches(12.3), Inches(0.6))
    p = tb_f.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = "Conclusión metodológica: El bajo rendimiento previo de ResNet50 e InceptionV3 no era una limitación de profundidad, sino un artefacto del pipeline desigual."
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.color.rgb = NAVY

    # -------------------------------------------------------------------------
    # SLIDE 2 (Reemplaza Slide 9): Resultados Comparativos Justos (5 CNNs)
    # -------------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    add_header(
        s2,
        "Dominio Principal • Visión por Computadora (SIPaKMeD CROPPED)",
        "Benchmark Controlado de 5 Arquitecturas CNN (Antes vs. Después)",
        "Evaluación sobre conjunto de prueba reservado (15%, n=608 células en 5 categorías morfológicas)",
    )

    prev_map = {
        "ResNet50": "33.17% (Keras*)",
        "InceptionV3": "41.86% (Keras*)",
        "EfficientNet_B0": "94.42% (PyTorch)",
        "AlexNet": "93.63% (PyTorch)",
        "MobileNetV2": "49.35% (Keras*)",
    }
    sorted_res = sorted(fair_data["results"], key=lambda r: r["accuracy"], reverse=True)
    rows = []
    for r in sorted_res:
        delta = r["accuracy"] - float(prev_map[r["model"]].split("%")[0])
        rows.append([
            r["model"] + (" (299px)" if r["model"] == "InceptionV3" else ""),
            prev_map[r["model"]],
            f"{r['accuracy']:.2f}% (+{delta:.2f} pp)",
            f"{r['sensitivity']:.2f}%",
            f"{r['f1']:.2f}%",
            f"{r['auc_roc']:.2f}%",
            f"{r['total_params']/1e6:.2f} M",
        ])

    add_styled_table(
        s2, Inches(0.5), Inches(1.65), Inches(12.3), Inches(2.9),
        ["Arquitectura", "Acc. Previa", "Acc. Unificada (Δ)", "Sens. Macro", "F1-Macro", "AUC-ROC", "Parámetros"],
        rows, font_size=11.5,
    )

    add_card(
        s2, Inches(0.5), Inches(4.85), Inches(12.3), Inches(2.05),
        "Hallazgos Clave para Ingeniería de Sistemas y Visión por Computadora",
        [
            ("Reversión completa del ranking", "ResNet50 salta de 33.17% a 97.53% (+64.36 pp) e InceptionV3 de 41.86% a 97.37% (+55.51 pp) al descongelar pesos y corregir normalización."),
            ("Frontera de eficiencia paramétrica", "MobileNetV2 (2.23M params, 96.38%) y EfficientNet-B0 (4.01M, 97.20%) logran desempeño casi idéntico a ResNet50 (23.52M) con 6×–10× menos parámetros."),
            ("Convergencia generalizada", "Las 5 arquitecturas superan 96.3% de F1-Macro y 99.8% de AUC-ROC (vs. 20.0% de azar uniforme en 5 clases)."),
        ],
    )

    # -------------------------------------------------------------------------
    # SLIDE 3 (Nueva): Figura 4 — Barras Comparativas y Convergencia
    # -------------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    add_header(
        s3,
        "Dominio Principal • Evidencia Visual de Convergencia",
        "Desempeño en Prueba y Curvas de Validación (Protocolo Unificado)",
        "Comparación directa de Accuracy, F1-Macro, AUC-ROC y estabilidad de entrenamiento durante 12 épocas",
    )
    fig4 = os.path.join(BASE_DIR, "figura4_comparacion_justa_cnn_sipakmed.png")
    if os.path.exists(fig4):
        s3.shapes.add_picture(fig4, Inches(0.45), Inches(1.55), width=Inches(12.4))

    # -------------------------------------------------------------------------
    # SLIDE 4 (Nueva): Matriz de Confusión de ResNet50
    # -------------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    add_header(
        s4,
        "Análisis de Errores • Conjunto de Prueba (n=608)",
        "Matriz de Confusión del Mejor Clasificador (ResNet50 — 97.53%)",
        "593 aciertos y 15 errores sobre 608 células independientes del subconjunto CROPPED",
    )
    fig5 = os.path.join(BASE_DIR, "figura5_matriz_confusion_mejor_cnn.png")
    if os.path.exists(fig5):
        s4.shapes.add_picture(fig5, Inches(0.55), Inches(1.55), height=Inches(5.45))

    add_card(
        s4, Inches(7.5), Inches(1.75), Inches(5.3), Inches(4.8),
        "Lectura de Errores por Clase",
        [
            ("Parabasal (118/118 — 100%)", "Separación completa sin falsos positivos ni falsos negativos."),
            ("Metaplastic y Superficial-Int.", "Solo 1 error en cada clase (118/119 y 124/125)."),
            ("Dyskeratotic (118/122)", "3 confusiones con Koilocytotic y 1 con Superficial-Intermediate."),
            ("Koilocytotic (115/124)", "Concentra el 60% de los errores totales (9/15), distribuido en fronteras morfológicas intermedias."),
        ],
    )

    # -------------------------------------------------------------------------
    # SLIDE 5 (Reemplaza Slide 13): Explicabilidad Visual Real (Grad-CAM & Score-CAM)
    # -------------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    add_header(
        s5,
        "Explicabilidad Visual (XAI) • Reemplazo de Simulación por Mapas Reales",
        "Grad-CAM y Score-CAM Extraídos Directamente de los Pesos Entrenados",
        "Eliminación del mapa sintético anterior; cálculo real sobre la última capa convolucional + métrica Deletion AUC",
    )
    fig2 = os.path.join(BASE_DIR, "figura2_explicabilidad_visual_xai.png")
    if os.path.exists(fig2):
        s5.shapes.add_picture(fig2, Inches(0.45), Inches(1.55), width=Inches(12.4))

    # -------------------------------------------------------------------------
    # SLIDE 6 (Nueva): Tabla Cuantitativa XAI — Compromiso Rendimiento vs. Fidelidad
    # -------------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    add_header(
        s6,
        "Evaluación Cuantitativa de XAI • Trade-off Rendimiento vs. Fidelidad Espacial",
        "Deletion AUC (Grad-CAM y Score-CAM) en las 5 Arquitecturas",
        "Oclusión progresiva en 50 pasos (de mayor a menor saliencia): menor Deletion AUC indica mayor fidelidad espacial",
    )

    acc_map = {r["model"]: r["accuracy"] for r in fair_data["results"]}
    xai_rows = []
    notes_map = {
        "ResNet50": "Máxima exactitud, pero mapa final 7×7 más difuso.",
        "InceptionV3": "Mejor equilibrio global (2.º en Acc, 1.º en Score-CAM).",
        "EfficientNet_B0": "Alta eficiencia (4.0M params), localización intermedia.",
        "AlexNet": "Alta localización espacial con -0.82 pp frente a ResNet50.",
        "MobileNetV2": "Más liviana (2.23M params) con buena localización.",
    }
    xai_sorted = sorted(xai_data["xai_metrics"], key=lambda x: x["scorecam_deletion_auc_mean"])
    for x in xai_sorted:
        m = x["model"]
        xai_rows.append([
            m,
            f"{acc_map[m]:.2f}%",
            f"{x['gradcam_deletion_auc_mean']:.4f} ± {x['gradcam_deletion_auc_std']:.4f}",
            f"{x['scorecam_deletion_auc_mean']:.4f} ± {x['scorecam_deletion_auc_std']:.4f}",
            notes_map.get(m, ""),
        ])

    add_styled_table(
        s6, Inches(0.5), Inches(1.65), Inches(12.3), Inches(3.1),
        ["Arquitectura", "Accuracy (Test)", "Grad-CAM Del-AUC (↓)", "Score-CAM Del-AUC (↓)", "Lectura técnica"],
        xai_rows, font_size=11,
    )

    add_card(
        s6, Inches(0.5), Inches(5.05), Inches(12.3), Inches(1.9),
        "Implicancia para Sistemas de Apoyo a la Decisión Clínica (CDSS)",
        [
            ("Accuracy ≠ Fidelidad Espacial", "ResNet50 lidera en exactitud (97.53%) pero obtiene el Deletion AUC más alto (0.6886) por su grilla final 7×7 y su robustez frente a oclusiones parciales."),
            ("Selección multi-objetivo", "InceptionV3 (97.37% Acc, Score-CAM Del-AUC = 0.3926) y AlexNet (96.71%, 0.4026) ofrecen mapas sustancialmente más localizados para auditoría por patólogos."),
        ],
        bg_color=GREEN_BG,
        title_color=TEAL,
    )

    out_path = os.path.join(BASE_DIR, "Slides_Nuevas_Actualizadas_INFONOR.pptx")
    prs.save(out_path)
    print(f"[+] Presentación complementaria guardada en: {out_path}")


if __name__ == "__main__":
    build_slides()
