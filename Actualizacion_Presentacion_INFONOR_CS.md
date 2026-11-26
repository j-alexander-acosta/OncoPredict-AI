# Actualización Técnica de la Presentación (Enfoque: Ingenieros de Sistemas y PhDs en Ciencias de la Computación)

Este documento detalla **exactamente qué modificar y qué agregar** en tu presentación de 15 diapositivas (INFONOR) para reflejar los nuevos experimentos en condiciones controladas, explicar con rigor computacional **qué cambió respecto al entrenamiento anterior** y anticipar preguntas técnicas del comité.

---

## 1. Cambios Obligatorios en Diapositivas Existentes

### Slide 8 — Resultados Empíricos: Datos Tabulares (UCI)
* **Qué agregar:** Añade una primera fila de referencia en la tabla con el **Baseline Trivial (`DummyClassifier(strategy='most_frequent')`)**:
  * Accuracy: `93.80%` | Sensibilidad: `0.00%` | Especificidad: `100.00%` | Precisión: `0.00%` | F1: `0.00%` | AUC-ROC: `50.00%`.
* **Por qué importa para un público de CS:** Demuestra formalmente la *Paradoja del Accuracy*: XGBoost (`93.80%`) empata al clasificador constante en Accuracy, pero sí aprende ordenamiento probabilístico (`AUC-ROC = 75.41%`, Random Forest `76.45%`), lo que justifica la optimización posterior del umbral de decisión (*threshold moving* / *cost-sensitive learning*).

---

### Slide 9 — REEMPLAZAR: Visión por Computadora: Comparación Antes vs. Después (Protocolo Controlado)
> **Importante:** No presentes la tabla antigua donde `ResNet50 (Colapso) = 33.17%` como resultado definitivo, porque un PhD en CS identificará de inmediato que se compararon pipelines incompatibles. En su lugar, presenta la **comparación controlada** contrastada con la ejecución previa (eso muestra rigor científico y capacidad de depuración metodológica).

**Título sugerido:** `6. Visión por Computadora: Corrección del Protocolo Experimental en SIPaKMeD`

**Tabla actualizada (SIPaKMeD `CROPPED`, 4.049 células, split estratificado 70/15/15, Test `n=608`):**

| Arquitectura | Protocolo previo (Desigual) | Protocolo unificado (PyTorch) | F1-Macro | AUC-ROC | Parámetros |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **ResNet50** | 33.17% *(Keras congelado)* | **97.53%** (+64.36 pp) | **97.54%** | 99.88% | 23.52 M |
| **InceptionV3** *(299×299)* | 41.86% *(Keras congelado)* | **97.37%** (+55.51 pp) | **97.38%** | 99.89% | 25.12 M |
| **EfficientNet-B0** | 94.42% *(PyTorch)* | **97.20%** (+2.78 pp) | **97.21%** | **99.90%** | 4.01 M |
| **AlexNet** | 93.63% *(PyTorch)* | **96.71%** (+3.08 pp) | **96.72%** | 99.80% | 57.02 M |
| **MobileNetV2** | 49.35% *(Keras congelado)* | **96.38%** (+47.03 pp) | **96.39%** | 99.86% | **2.23 M** |

* **Figura a insertar (junto o en slide siguiente):** `figura4_comparacion_justa_cnn_sipakmed.png`.

---

### Slide 10 — REEMPLAZAR COMPLETAMENTE: Diagnóstico de Variables Confusoras (*Confounders*) en el Entrenamiento Anterior
> **Eliminar** el título antiguo *"¿Por qué AlexNet superó a redes profundas?"* y la afirmación errónea de que *"ResNet50 colapsó por requerir cientos de miles de imágenes"*.

**Nuevo título:** `7. Auditoría Experimental: Qué Cambió Respecto al Entrenamiento Anterior`

**Contenido en 2 columnas (diseño ideal para ingenieros/PhDs):**

* **Columna Izquierda — Variables confusoras detectadas (Entrenamiento previo):**
  1. **Frameworks y preprocesamiento incompatibles:** AlexNet/EfficientNet en PyTorch usaban normalización ImageNet ($\mu, \sigma$); ResNet50/MobileNet/InceptionV3 en Keras usaban `rescale=1./255` en lugar de su `preprocess_input` nativo (rompiendo la distribución esperada por las capas `BatchNorm` preentrenadas).
  2. **Política de Transfer Learning asimétrica:** PyTorch entrenaba *end-to-end* (pesos descongelados), mientras Keras mantenía `base_model.trainable = False` (*feature extraction* rígido).
  3. **Hiperparámetros y partición dispares:** `batch_size=4` con SGD vs. `batch_size=32` con Adam; sin partición fija de validación/prueba compartida; mezcla de frotis completos y recortes (`CROPPED`) en SIPaKMeD.

* **Columna Derecha — Protocolo unificado aplicado (Entrenamiento actual):**
  1. **Framework único (PyTorch 2.8 / `IMAGENET1K_V1`):** Normalización ImageNet idéntica y *data augmentation* geométrico idéntico (`Flip H/V`, `Rotation ±15°`).
  2. **Fine-tuning completo homogéneo:** Todas las capas descongeladas, cabeza regularizada `Dropout(0.3) + Linear(5)`, `AdamW(lr=1e-4, weight_decay=1e-4)`, `batch_size=32`, `ReduceLROnPlateau` y selección por menor `val_loss`.
  3. **Control estricto de fuga y resolución:** Solo células `CROPPED` (4.049), split estratificado fijo `70/15/15` (`seed=42`, Test `n=608` intacto). Única excepción nativa documentada: `299×299` y pérdida auxiliar (`0.4·L_aux`) en `InceptionV3`.

**Mensaje clave al pie:** *El colapso previo de ResNet50 (33.17%) e InceptionV3 (41.86%) no era una limitación arquitectónica, sino un artefacto experimental causado por capas congeladas y normalización incompatible.*

---

### Slide 11 — Ajustar texto de XAI (de "cualitativa" a "cuantitativa + visual real")
* En el bloque derecho de Slide 11, cambiar `"Grad-CAM en Imágenes (AlexNet)"` por **`"Grad-CAM y Score-CAM reales (5 CNNs) + Deletion AUC"`**:
  * Mapas calculados directamente sobre los tensores de activación de la última capa convolucional (`features[-1]`, `layer4[-1]`, `Mixed_7c`).
  * Auditoría cuantitativa de fidelidad mediante **Deletion AUC** (oclusión progresiva en 50 pasos de mayor a menor saliencia; menor valor = mayor fidelidad espacial).
* En el bloque izquierdo (SHAP), quitar la frase inflada *"Coherencia absoluta con la literatura"* y reemplazarla por **`"Consistencia con factores epidemiológicos asociados a exposición y persistencia de VPH"`**.

---

### Slide 13 — REEMPLAZAR IMAGEN: Eliminar la mancha gaussiana y poner la Figura 2 real + Tabla Deletion AUC
> **Crítico:** Reemplaza inmediatamente la imagen actual de la Slide 13 (era una gaussiana circular sintética) por **`figura2_explicabilidad_visual_xai.png`** (mapas Grad-CAM y Score-CAM reales calculados desde los pesos de ResNet50 sobre `114_02.bmp` y `088_10.bmp` del conjunto de prueba).

**Agregar una Slide 13B (o tabla lateral) — Evaluación Cuantitativa XAI: Compromiso Rendimiento vs. Fidelidad Espacial:**

| Arquitectura | Accuracy (Test) | Grad-CAM Del-AUC (↓) | Score-CAM Del-AUC (↓) | Lectura técnica |
| :--- | :---: | :---: | :---: | :--- |
| **ResNet50** | **97.53%** | 0.7024 | 0.6886 | Mayor exactitud, pero mapa final `7×7` más difuso. |
| **InceptionV3** | **97.37%** | 0.4108 | **0.3926** | **Mejor equilibrio global** (2.º en Acc, 1.º en fidelidad Score-CAM). |
| **EfficientNet-B0** | 97.20% | 0.6407 | 0.6594 | Alta eficiencia paramétrica (4.0M), localización intermedia. |
| **AlexNet** | 96.71% | **0.3994** | 0.4026 | Mapas muy focalizados con ~0.8 pp menos de exactitud. |
| **MobileNetV2** | 96.38% | 0.4921 | 0.4900 | Modelo más liviano (2.23M) con buena localización. |

* **Idea fuerza para PhDs en CS:** Esta tabla responde cuantitativamente la pregunta central de investigación: **maximizar Accuracy no maximiza automáticamente la fidelidad espacial de los mapas CAM**. La resolución espacial del último mapa de características (`7×7` en ResNet50 vs. `8×8` multi-escala en `Mixed_7c` de InceptionV3 o campos receptivos más directos en AlexNet) impacta directamente el *Deletion AUC*.

---

### Slide 14 — CORREGIR Conclusiones (eliminar afirmación obsoleta sobre AlexNet)
* **Reemplazar** la tarjeta 3 (*"Dimensionamiento de Arquitecturas CNN: redes menos profundas como AlexNet evitan el sobreajuste..."*) por:
  * **Igualdad experimental y selección multi-objetivo:** Bajo un protocolo controlado en PyTorch, las 5 CNN superan el **96.3% de exactitud** y **99.8% de AUC-ROC**. **ResNet50** lidera en exactitud (`97.53%`), **MobileNetV2** destaca en eficiencia (`2.23M` params, `96.38%`) e **InceptionV3** logra el mejor compromiso entre exactitud (`97.37%`) y fidelidad explicativa (`Score-CAM Deletion AUC = 0.3926`).
* **Ajustar** la tarjeta 2 (*"XAI como Requisito Obligatorio"*): mencionar explícitamente **evaluación cuantitativa de fidelidad (`Deletion AUC`)** además de la inspección visual, para evitar depender solo de plausibilidad subjetiva.
* **Agregar (opcional en Slide 13C o mención en 14):** Matriz de confusión de ResNet50 (`figura5_matriz_confusion_mejor_cnn.png`: 593/608 aciertos; 118/118 en *Parabasal*; errores concentrados en *Koilocytotic*, 9/124).

---

## 2. Guion Técnico de Defensa ante Preguntas de PhDs en CS (Q&A)

1. **¿Por qué InceptionV3 usó `299×299` si el protocolo era idéntico?**
   * *Respuesta:* En `torchvision`, la arquitectura `InceptionV3` requiere un tensor mínimo de `299×299` para que las reducciones espaciales hasta `Mixed_7c` y la rama `AuxLogits` no colapsen dimensionalmente. Se mantuvo idéntico todo lo demás (misma partición `70/15/15` con `seed=42`, mismas transformaciones, `AdamW`, `batch_size=32`, fine-tuning completo) y se declaró explícitamente esa diferencia nativa en el protocolo.
2. **¿Por qué restringieron SIPaKMeD al subconjunto `CROPPED` (4.049 imágenes)?**
   * *Respuesta:* SIPaKMeD incluye 966 imágenes de campo completo y 4.049 células recortadas de esos mismos frotis. Mezclar ambas en un split aleatorio introduce *data leakage* (células de un frotis en prueba cuya imagen completa estuvo en entrenamiento) y mezcla escalas visuales distintas. Usar `CROPPED` estandariza la tarea a clasificación celular individual. *(Como mejora futura: agrupar el split por ID de frotis origen).*
3. **¿Por qué `Deletion AUC` de ResNet50 (`0.6886`) es peor que el de AlexNet (`0.4026`) o InceptionV3 (`0.3926`) si ResNet50 tiene mayor Accuracy?**
   * *Respuesta:* Porque la exactitud discriminativa y la concentración espacial de la última capa no son monótonas. En ResNet50 (`layer4[-1]`), el campo receptivo efectivo cubre casi toda la imagen sobre una grilla `7×7`, lo que produce mapas más suaves al interpolar a `224×224`; además, la red es más robusta ante oclusiones parciales (la probabilidad tarda más en caer al borrar píxeles, subiendo el área bajo la curva). Evaluar capas intermedias (`layer3`, `14×14`) o añadir *Insertion AUC* es un paso natural de trabajo futuro.
4. **¿Qué pasa con el sobreajuste al hacer fine-tuning completo con 2.834 imágenes de entrenamiento?**
   * *Respuesta:* Se mitigó con pesos preentrenados ImageNet, *data augmentation* geométrico (`Flip H/V`, `±15°`), `Dropout(0.3)`, `weight_decay=1e-4` en `AdamW`, `ReduceLROnPlateau` y selección del *checkpoint* por menor pérdida en validación (`val_loss`), evaluando una única vez en el conjunto de prueba aislado (`n=608`), donde la brecha `val_acc` vs. `test_acc` se mantuvo por debajo de ~1.5 pp en todas las redes.
