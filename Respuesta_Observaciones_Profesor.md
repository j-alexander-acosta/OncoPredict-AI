# Respuesta a las Observaciones de la Propuesta y el Informe de Avance

Estimado profesor:

Agradezco la revisión detallada y las observaciones señaladas tanto en la Propuesta de Proyecto como en el Informe de Avance. A continuación detallo las correcciones realizadas para cada punto y los archivos actualizados en el repositorio.

---

## Respuesta a la Observación 1 (Propuesta de Proyecto)

> *Observación:* "Conviene definir un dominio principal para asegurar una evaluación profunda: datos tabulares UCI o imágenes. En tabular, un conjunto razonable sería logística/árbol/RF + SHAP; en imágenes, un dataset principal con una CNN preentrenada + Grad-CAM. Si el avance lo permite, el segundo dominio puede quedar como extensión. Debe definirse desde la propuesta cómo se compararán rendimiento y explicabilidad."

### Solución aplicada (`Propuesta_Proyecto_Corregida.docx` / `Propuesta_Proyecto_Actualizada.md`):
1. **Definición de dominio principal y extensión:**
   * **Dominio principal:** Imágenes citológicas del dataset **SIPaKMeD** (subconjunto `CROPPED` de 4.049 células individuales en 5 clases), evaluando cuatro CNN preentrenadas en ImageNet (**AlexNet, MobileNetV2, ResNet50 y EfficientNet-B0**) junto con explicabilidad visual **Grad-CAM y Score-CAM**.
   * **Extensión:** Datos clínicos tabulares (**UCI Cervical Cancer Risk Factors**, 858 registros, 32 predictores tras excluir exámenes diagnósticos intermedios), comparando modelos intrínsecamente interpretables (Regresión Logística, Árbol de Decisión) con ensambles/SVM (Random Forest, SVM, XGBoost) frente a un Baseline *Dummy*, usando **TreeSHAP** e importancia de **Gini**.
2. **Criterios explícitos para comparar rendimiento y explicabilidad:**
   * Se agregó la **Tabla 1** y la sección **3.1 (Regla de Decisión Comparativa)** en la propuesta, donde se fijan métricas concretas para ambos ejes:
     * *Rendimiento:* Accuracy, F1-Score Macro, Sensibilidad Macro, Especificidad Macro, Precisión Macro y AUC-ROC Macro (OvR) sobre prueba (15% estratificado), más número de parámetros y tiempo de entrenamiento.
     * *Explicabilidad:* En imágenes, fidelidad cuantitativa mediante **Deletion AUC** sobre los mapas Grad-CAM y Score-CAM reales (menor Deletion AUC = mayor fidelidad espacial) más inspección morfológica; en tabular, comparación entre interpretabilidad intrínseca y atribución `mean(|SHAP|)` en *log-odds* contrastada con Gini y coherencia epidemiológica.

---

## Respuesta a la Observación 2 (Avance de Proyecto)

> *Observación:* "El trabajo de fondo es amplio, con modelos tabulares, varias redes, explicabilidad y una aplicación, pero el informe no lo muestra. Para el informe final, lo principal es llevar las figuras y tablas al documento y comentarlas. Hay dos puntos de fondo. La comparación entre arquitecturas no es justa, porque AlexNet se entrenó en condiciones distintas a las demás redes. Y los mapas de explicabilidad tienen que salir del modelo, porque la figura de explicabilidad de la carpeta es una mancha dibujada y no un Score-CAM. Se recomienda evitar frases infladas típicas de la IA, como 'será imperativo' o 'validando que'. En un artículo, un revisor las nota de inmediato."

### Soluciones aplicadas:

1. **Comparación justa entre arquitecturas CNN (`entrenamiento_justo_cnn_sipakmed.py` y `fair_cnn_sipakmed_results.json`):**
   * Se corrigió la desigualdad experimental previa (donde AlexNet se había entrenado en PyTorch con fine-tuning completo y normalización ImageNet, mientras MobileNet, InceptionV3 y ResNet50 se habían entrenado en Keras con capas base congeladas y `rescale=1/255`).
   * Las cuatro arquitecturas (**AlexNet, MobileNetV2, ResNet50 y EfficientNet-B0**) se reentrenaron en **PyTorch** bajo condiciones estrictamente idénticas sobre **SIPaKMeD (`CROPPED`, 4.049 células)**: misma partición estratificada `70/15/15` (`seed=42`, prueba de `n=608` intacta), misma normalización ImageNet, mismo aumento de datos, fine-tuning completo, optimizador `AdamW(lr=1e-4, weight_decay=1e-4)`, `batch_size=32`, `ReduceLROnPlateau` y selección por menor `val_loss`.
   * **Resultado corregido en prueba (`n=608`):**
     * **ResNet50:** Accuracy **97.53%** (antes 33.17%), F1-Macro **97.54%**, AUC-ROC **99.88%**.
     * **InceptionV3 (299×299 nativo):** Accuracy **97.37%** (antes 41.86%), F1-Macro **97.38%**, AUC-ROC **99.89%**.
     * **EfficientNet-B0:** Accuracy **97.20%**, F1-Macro **97.21%**, AUC-ROC **99.90%**.
     * **AlexNet:** Accuracy **96.71%**, F1-Macro **96.72%**, AUC-ROC **99.80%**.
     * **MobileNetV2:** Accuracy **96.38%** (antes 49.35%), F1-Macro **96.39%**, AUC-ROC **99.86%**.
   * Esto confirmó que el bajo rendimiento anterior de ResNet50, InceptionV3 y MobileNet no se debía a su profundidad, sino a las condiciones desiguales de entrenamiento.

2. **Mapas de explicabilidad reales desde el modelo (`generar_xai_real.py`, `xai_modules/score_cam.py`, `xai_modules/grad_cam.py` y `reproducir_resultados.py`):**
   * Se eliminó completamente la simulación gaussiana que generaba `figura2_explicabilidad_visual_xai.png` en `reproducir_resultados.py`.
   * Ahora la Figura 2 se genera directamente desde la última capa convolucional del modelo entrenado en PyTorch (`ResNet50`, `layer4[-1]`) usando **Grad-CAM** y **Score-CAM** reales sobre células del conjunto de prueba (`114_02.bmp` y `088_10.bmp`), acompañados de su métrica cuantitativa **Deletion AUC**.
   * Además, se calculó **Deletion AUC** en las cinco arquitecturas (`fair_xai_sipakmed_metrics.json`), evidenciando un compromiso real entre exactitud y localización: ResNet50 logra la mayor exactitud (97.53%) pero mapas más difusos (Score-CAM Deletion AUC = `0.6886`), mientras que **InceptionV3** (`97.37%` Accuracy, Score-CAM Deletion AUC = **`0.3926`**) logra el mejor equilibrio global entre rendimiento y fidelidad espacial, seguida en localización por AlexNet (`0.4026`) y MobileNetV2 (`0.4900`).

3. **Integración de tablas, figuras y redacción sobria (`Informe_Avance_Corregido.docx`):**
   * Se generó el documento `Informe_Avance_Corregido.docx` incorporando directamente **5 tablas numéricas** y **5 figuras en alta resolución** (comparación controlada de CNNs, matriz de confusión de ResNet50, Grad-CAM/Score-CAM reales, curvas ROC tabulares y atribución SHAP vs. Gini), todas comentadas en el texto, además de una sección descriptiva del prototipo web (`app.py`).
   * Se revisó y reescribió por completo la redacción para mantener un tono académico sobrio y directo, eliminando expresiones infladas como *"será imperativo"*, *"validando que"*, *"coherencia absoluta"* o *"garantizar la integridad"*.
