# Propuesta de Proyecto y Definición de Datos (Versión Corregida)

**Asignatura:** Ciencia de Datos — Universidad Católica del Norte  
**Estudiante:** Jacinto Alexander Acosta Zambrano  
**Profesor Guía:** Dr. Claudio Meneses Villegas  
**Título:** Evaluación Comparativa de Rendimiento y Explicabilidad en Clasificación Citológica de Cáncer Cervicouterino con Redes Neuronales Convolucionales (y Extensión a Datos Clínicos Tabulares)

---

## 1. Definición del Problema y Alcance (Dominio Principal y Extensión)

El cáncer cervicouterino (CaCu) sigue siendo una de las principales causas de mortalidad oncológica femenina prevenible. Aunque los modelos de aprendizaje automático alcanzan tasas altas de acierto en tareas de tamizaje, su adopción en entornos clínicos suele estar limitada por la dificultad para auditar las decisiones que producen.

Para asegurar una evaluación profunda, reproducible y comparable bajo un mismo protocolo experimental, el proyecto fija un **dominio principal** y una **extensión acotada**:

* **Dominio Principal — Imágenes Citológicas (Dataset SIPaKMeD):**  
  Clasificación multiclase de 4.049 células individuales recortadas (`CROPPED`) obtenidas de frotis de Papanicolaou, organizadas en 5 categorías morfológicas: *Dyskeratotic*, *Koilocytotic*, *Metaplastic*, *Parabasal* y *Superficial-Intermediate*.  
  * **Modelos:** Cuatro redes neuronales convolucionales preentrenadas en ImageNet — **AlexNet, MobileNetV2, ResNet50 y EfficientNet-B0** — entrenadas en **condiciones estrictamente idénticas** (mismo framework PyTorch, misma partición estratificada 70/15/15 con semilla fija, misma normalización ImageNet, mismo aumento de datos, fine-tuning completo, optimizador `AdamW`, `batch_size=32` y parada temprana sobre pérdida de validación).  
  * **Explicabilidad visual (XAI):** Generación de mapas de activación directamente desde la última capa convolucional de los modelos entrenados mediante **Grad-CAM** y **Score-CAM**, auditados cuantitativamente con **Deletion AUC**.

* **Dominio de Extensión — Datos Clínicos Tabulares (Dataset UCI Cervical Cancer Risk Factors):**  
  Si el avance del dominio principal lo permite (ya implementado como extensión secundaria), se evalúa un conjunto complementario de 858 registros clínicos con 32 factores de riesgo tras eliminar pruebas diagnósticas concurrentes (*Hinselmann*, *Schiller*, *Citology*) para evitar fuga de datos.  
  * **Modelos:** Baseline trivial (`DummyClassifier`), **Regresión Logística**, **Árbol de Decisión**, **Random Forest**, **SVM** y **XGBoost**.  
  * **Explicabilidad tabular:** Comparación entre interpretabilidad intrínseca (coeficientes de Regresión Logística y reglas del Árbol de Decisión) y atribución *post-hoc* mediante **TreeSHAP** (XGBoost) e importancia de Gini (Random Forest).

---

## 2. Pregunta de Investigación

¿Qué arquitectura de red neuronal convolucional preentrenada logra el mejor equilibrio entre rendimiento diagnóstico y fidelidad explicativa (Grad-CAM / Score-CAM) en la clasificación citológica de células cervicales (SIPaKMeD) bajo un protocolo de entrenamiento homogéneo, y cómo se compara este compromiso frente al dominio tabular clínico (UCI) como extensión?

---

## 3. Protocolo de Comparación: Rendimiento vs. Explicabilidad

Desde esta propuesta se establece de manera explícita cómo se medirán y compararán tanto el rendimiento predictivo como la explicabilidad, evitando evaluaciones puramente cualitativas o subjetivas.

### 3.1. Métricas de Rendimiento Predictivo

Todas las métricas se calculan exclusivamente sobre el conjunto de prueba reservado (15% estratificado, nunca utilizado durante el ajuste ni para la parada temprana):

| Dimensión | Métricas en Dominio Principal (Imágenes - 5 clases) | Métricas en Extensión (Tabular - Binario desbalanceado) |
| :--- | :--- | :--- |
| **Desempeño global** | Accuracy, F1-Score Macro | Accuracy (contrastado con Baseline *Dummy*), F1-Score |
| **Sensibilidad clínica** | Recall Macro (Sensibilidad promedio por clase) | Sensibilidad (Recall de la clase positiva *Biopsy=1*) |
| **Control de falsos positivos** | Especificidad Macro, Precisión Macro | Especificidad, Precisión |
| **Capacidad discriminativa** | AUC-ROC Macro (One-vs-Rest) | AUC-ROC y curvas ROC comparadas contra el azar (0.50) |
| **Costo computacional** | Número de parámetros y tiempo de entrenamiento | Tiempo de ajuste y simplicidad estructural |

### 3.2. Métricas y Criterios de Explicabilidad (XAI)

La explicabilidad se compara en dos niveles (cuantitativo y clínico-estructural):

1. **En Imágenes Citológicas (Dominio Principal — Grad-CAM y Score-CAM):**
   * **Fidelidad cuantitativa (*Deletion AUC*):** Sobre imágenes del conjunto de prueba, se ocultan progresivamente los píxeles ordenados desde mayor a menor importancia según el mapa de activación real del modelo (en 100 pasos) y se mide el área bajo la curva de caída de probabilidad de la clase predicha. **Un Deletion AUC menor indica mayor fidelidad**, porque retirar la región que el mapa señala como relevante derrumba rápidamente la confianza del modelo. Esto permite comparar objetivamente **Score-CAM vs. Grad-CAM** y comparar arquitecturas entre sí.
   * **Inspección morfológica:** Verificación de si las activaciones reales se concentran sobre estructuras celulares pertinentes (núcleo, relación núcleo-citoplasma, halo perinuclear) o sobre el fondo de la lámina.

2. **En Datos Tabulares (Extensión — Intrínseca vs. SHAP):**
   * **Interpretabilidad intrínseca:** Inspección directa de pesos ($\beta$) en Regresión Logística y reglas de corte en Árbol de Decisión.
   * **Atribución *post-hoc* (TreeSHAP):** Magnitud media absoluta $\text{mean}(|\text{SHAP}|)$ en *log-odds* sobre el conjunto de prueba para XGBoost, contrastada con la reducción media de impureza de Gini en Random Forest.
   * **Coherencia epidemiológica:** Verificación de si los factores con mayor peso coinciden con factores de riesgo conocidos para CaCu (edad, historial reproductivo y sexual, uso prolongado de anticonceptivos hormonales, antecedentes de ITS).

### 3.3. Regla de Decisión Comparativa

Un modelo se considera superior únicamente cuando se analiza de forma conjunta su desempeño en el plano **(Rendimiento, Explicabilidad)**:
* En **imágenes**, se prioriza la arquitectura con mayor **F1-Macro y AUC-ROC** que mantenga un **Deletion AUC bajo** (alta fidelidad de sus mapas Grad-CAM/Score-CAM) y un costo computacional razonable.
* En **tabular**, se compara la brecha de discriminación (AUC-ROC y Sensibilidad) entre modelos intrínsecamente interpretables (Regresión Logística, Árbol de Decisión) y ensambles explicados con SHAP (Random Forest, XGBoost), evaluando si la ganancia predictiva justifica la pérdida de transparencia directa.

---

## 4. Plan de Trabajo y Entregables

1. **Preprocesamiento y partición reproducible:** Limpieza, verificación de clases y división estratificada fija (`seed=42`) para SIPaKMeD (`CROPPED`) y UCI.
2. **Entrenamiento homogéneo de CNNs:** Ejecución unificada en PyTorch de AlexNet, MobileNetV2, ResNet50 y EfficientNet-B0 sobre SIPaKMeD con registro de curvas, matrices de confusión y tiempos.
3. **Evaluación XAI real:** Generación de mapas Grad-CAM y Score-CAM desde los pesos entrenados y cálculo de Deletion AUC en imágenes de prueba; cálculo de TreeSHAP en la extensión tabular.
4. **Informe final y código reproducible:** Integración de todas las tablas y figuras comentadas en el documento final y verificación de reproducibilidad completa mediante script único.
