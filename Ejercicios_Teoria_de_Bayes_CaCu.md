# Ejercicios de Teoría de Bayes Aplicados a la Detección Temprana de Cáncer Cervicouterino

Estos dos ejercicios aplican el **Teorema de Bayes** y la **actualización bayesiana secuencial** utilizando los parámetros empíricos reales obtenidos en la investigación (`UCI Cervical Cancer Risk Factors` y `SIPaKMeD CROPPED`).

---

## Ejercicio 1: Teorema de Bayes y la Paradoja de los Falsos Positivos en el Tamizaje Tabular (Random Forest Calibrado — UCI)

### Propuesta (Enunciado)
En el conjunto de prueba estratificado del dataset clínico tabular UCI ($n = 129$ pacientes), la prevalencia real de cáncer cervicouterino confirmado por biopsia (`Biopsy = 1`) es:

$$P(C) = \frac{8}{129} \approx 0.0620 \quad (6.20\%), \qquad P(\neg C) = \frac{121}{129} \approx 0.9380 \quad (93.80\%)$$

Tras aplicar calibración de umbral fuera de muestra mediante validación cruzada 5-fold (índice de Youden, $p^* = 0.130$), el clasificador **Random Forest** obtiene en prueba una **Sensibilidad** de $75.00\%$ ($6/8$) y una **Especificidad** de $64.46\%$ ($78/121$):

$$P(T^+ \mid C) = 0.7500, \qquad P(T^- \mid \neg C) = 0.6446$$

donde $T^+$ representa una alerta positiva emitida por el modelo tabular y $T^-$ un resultado negativo.

**Se pide:**
1. Calcular la probabilidad posterior $P(C \mid T^+)$ de que una paciente con alerta positiva tenga efectivamente cáncer (Valor Predictivo Positivo, VPP).
2. Calcular la probabilidad posterior $P(C \mid T^-)$ de que una paciente con resultado negativo tenga cáncer, y el correspondiente Valor Predictivo Negativo $P(\neg C \mid T^-)$.
3. Interpretar por qué el VPP es bajo a pesar de haber elevado la sensibilidad al $75.00\%$.

---

### Resolución Paso a Paso

**1. Probabilidad posterior ante resultado positivo $P(C \mid T^+)$:**

Primero obtenemos la tasa de falsos positivos (complemento de la especificidad):

$$P(T^+ \mid \neg C) = 1 - P(T^- \mid \neg C) = 1 - 0.6446 = 0.3554 \quad \left(\frac{43}{121}\right)$$

Por el Teorema de la Probabilidad Total, la probabilidad marginal de recibir una alerta positiva es:

$$P(T^+) = P(T^+ \mid C)P(C) + P(T^+ \mid \neg C)P(\neg C)$$

$$P(T^+) = (0.7500)(0.062016) + (0.355372)(0.937984) = 0.046512 + 0.333333 = 0.379845 \quad \left(\frac{49}{129}\right)$$

Aplicando el Teorema de Bayes:

$$P(C \mid T^+) = \frac{P(T^+ \mid C)\,P(C)}{P(T^+)} = \frac{0.046512}{0.379845} \approx \mathbf{0.1224} \quad (\mathbf{12.24\%})$$

*(Nótese que $\frac{6}{49} \approx 12.24\%$, coincidiendo exactamente con la Precisión reportada en la evaluación empírica de Random Forest calibrado).*

**2. Probabilidad posterior ante resultado negativo $P(C \mid T^-)$ y VPN:**

La tasa de falsos negativos es $P(T^- \mid C) = 1 - 0.7500 = 0.2500$, y la probabilidad marginal de resultado negativo es $P(T^-) = 1 - P(T^+) = 0.620155$ ($\frac{80}{129}$):

$$P(C \mid T^-) = \frac{P(T^- \mid C)\,P(C)}{P(T^-)} = \frac{(0.2500)(0.062016)}{0.620155} = \frac{0.015504}{0.620155} = \mathbf{0.0250} \quad (\mathbf{2.50\%})$$

Por lo tanto, el Valor Predictivo Negativo es:

$$\text{VPN} = P(\neg C \mid T^-) = 1 - 0.0250 = \mathbf{0.9750} \quad (\mathbf{97.50\%})$$

**3. Interpretación clínica y computacional:**
Debido a la baja prevalencia basal ($6.20\%$, razón $15.1:1$), incluso una especificidad moderada ($64.46\%$) genera $43$ falsos positivos frente a $6$ verdaderos positivos, limitando el VPP a $12.24\%$. Sin embargo, el triaje tabular casi **duplica** la probabilidad previa de enfermedad (de $6.20\%$ a $12.24\%$) y mantiene un VPN de $97.50\%$, lo que lo hace útil como filtro inicial de priorización, pero insuficiente como diagnóstico definitivo.

---

## Ejercicio 2: Actualización Bayesiana Secuencial Multimodal (Triaje Tabular UCI + Citología CNN InceptionV3 en SIPaKMeD)

### Propuesta (Enunciado)
Considere un flujo de tamizaje en dos etapas (*two-stage CDSS*):
1. **Etapa 1 (Triaje tabular):** Una paciente obtiene una alerta positiva ($T^+$) en el modelo Random Forest calibrado del Ejercicio 1, por lo que su probabilidad *a priori* actualizada al ingresar a la segunda etapa es $P_1(C) = P(C \mid T^+) = 0.1224$ ($P_1(\neg C) = 0.8776$).
2. **Etapa 2 (Citología digital con CNN):** Se analiza su muestra celular con **InceptionV3** (modelo con mejor compromiso rendimiento–XAI en SIPaKMeD bajo el protocolo unificado en PyTorch), cuyos parámetros empíricos son:
   * **Sensibilidad:** $P(I^+ \mid C) = 0.9739$
   * **Especificidad:** $P(I^- \mid \neg C) = 0.9934 \implies P(I^+ \mid \neg C) = 0.0066$

Asumiendo independencia condicional entre los antecedentes clínicos tabulares y la morfología citológica dada la condición real de la paciente ($C$ o $\neg C$):

**Se pide:**
1. Calcular la probabilidad posterior actualizada $P(C \mid T^+, I^+)$ si **InceptionV3 (protocolo unificado)** también clasifica la citología como positiva ($I^+$).
2. Recalcular $P(C \mid T^+, I^+_{\text{ant}})$ si en lugar del modelo corregido se hubiese utilizado **InceptionV3 del entrenamiento desigual anterior en Keras** (Sensibilidad $= 0.4165$, Especificidad $= 0.8531$), y comparar el impacto clínico de la corrección metodológica.

---

### Resolución Paso a Paso

**1. Posterior secuencial con InceptionV3 (protocolo unificado en PyTorch):**

Usando $P_1(C) = 0.1224$ como nuevo *prior*, aplicamos el Teorema de Bayes para la segunda evidencia $I^+$:

$$P(C \mid T^+, I^+) = \frac{P(I^+ \mid C)\,P_1(C)}{P(I^+ \mid C)\,P_1(C) + P(I^+ \mid \neg C)\,P_1(\neg C)}$$

Calculamos cada término:
* Verdadero positivo ponderado: $0.9739 \times 0.1224 = 0.119205$
* Falso positivo ponderado: $0.0066 \times 0.8776 = 0.005792$
* Evidencia total $P(I^+ \mid T^+)$: $0.119205 + 0.005792 = 0.124997$

$$P(C \mid T^+, I^+) = \frac{0.119205}{0.124997} \approx \mathbf{0.9537} \quad (\mathbf{95.37\%})$$

**2. Comparación con InceptionV3 del entrenamiento previo desigual (Keras congelado):**

Con $P(I^+_{\text{ant}} \mid C) = 0.4165$ y tasa de falsos positivos $P(I^+_{\text{ant}} \mid \neg C) = 1 - 0.8531 = 0.1469$:

* Verdadero positivo ponderado: $0.4165 \times 0.1224 = 0.050980$
* Falso positivo ponderado: $0.1469 \times 0.8776 = 0.128919$
* Evidencia total: $0.050980 + 0.128919 = 0.179899$

$$P(C \mid T^+, I^+_{\text{ant}}) = \frac{0.050980}{0.179899} \approx \mathbf{0.2834} \quad (\mathbf{28.34\%})$$

**3. Conclusión del análisis secuencial:**
La integración secuencial de evidencia eleva la certeza diagnóstica desde **$6.20\%$** (prevalencia poblacional) $\to$ **$12.24\%$** (tras triaje tabular calibrado) $\to$ **$95.37\%$** (tras confirmación citológica con InceptionV3 unificado). En contraste, el modelo mal entrenado en Keras solo habría alcanzado **$28.34\%$** de probabilidad posterior, ilustrando cuantitativamente por qué la corrección del protocolo experimental y el control de especificidad son determinantes en un CDSS clínico.
