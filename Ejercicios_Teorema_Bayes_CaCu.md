# Ejercicios Aplicados del Teorema de Bayes en el Tamizaje de Cáncer Cervicouterino (OncoPredict AI)

**Proyecto de Investigación:** *Evaluación del Compromiso entre Rendimiento Predictivo y Explicabilidad en el Tamizaje de Cáncer Cervicouterino Mediante Redes Neuronales Convolucionales Controladas y Métodos de Atribución Visual y Tabular Post-Hoc*  
**Investigador:** Jacinto Alexander Acosta Zambrano  
**Fuentes empíricas del repositorio:** `tabular_threshold_results.json` (extensión clínica UCI, prueba aislada `n = 129`) y `fair_cnn_sipakmed_results.json` (dominio citológico principal SIPaKMeD CROPPED, prueba aislada `n = 608`).

---

## Ejercicio 1: Inferencia Bayesiana Binaria y Actualización Secuencial en el Flujo Multimodal (Riesgo Clínico Tabular UCI → Confirmación Citológica CNN)

### 1.1. Propuesta (Enunciado del Problema)

En la extensión clínica tabular del sistema de apoyo a la decisión clínica (*OncoPredict AI*), se entrenó un clasificador **Random Forest** sobre el conjunto *UCI Cervical Cancer Risk Factors* eliminando exámenes concurrentes para evitar fuga de datos. Sobre la partición de prueba aislada (`n = 129` pacientes), la prevalencia real de lesión confirmada por biopsia ($B^+$) es de 8 casos frente a 121 biopsias negativas ($B^-$), lo que representa una razón de desbalance de 15.1:1:

$$P(B^+) = \frac{8}{129} \approx 0.062016 \quad (6.20\%), \qquad P(B^-) = \frac{121}{129} \approx 0.937984 \quad (93.80\%)$$

Al calibrar fuera de muestra el umbral de decisión a `p* = 0.130` (maximizando el índice de Youden mediante validación cruzada estratificada de 5 pliegues), el modelo **Random Forest** alcanzó en prueba una sensibilidad de $P(T^+ \mid B^+) = \frac{6}{8} = 0.7500$ (75.00%) y una especificidad de $P(T^- \mid B^-) = \frac{78}{121} \approx 0.644628$ (64.46%).

Para mitigar los falsos positivos del triaje clínico primario, se propone un **protocolo secuencial de dos etapas** dentro de *OncoPredict AI*: toda paciente con alerta tabular positiva ($T^+$) es derivada a citología digital asistida por la red neuronal convolucional **InceptionV3** (arquitectura con mejor equilibrio rendimiento–explicabilidad en SIPaKMeD, *Score-CAM Deletion AUC* = 0.3926), modelando su desempeño diagnóstico con su sensibilidad macro empírica $P(C^+ \mid B^+) = 0.9739$ (97.39%) y especificidad macro $P(C^- \mid B^-) = 0.9934$ (99.34%), asumiendo independencia condicional entre el perfil anamnésico tabular y la morfología celular microscópica dado el estado real de biopsia.

Con base en el Teorema de Bayes, determine:
1. **(a)** La probabilidad *a posteriori* $P(B^+ \mid T^+)$ de que una paciente presente biopsia positiva dado que recibió una alerta positiva en el módulo clínico tabular (Valor Predictivo Positivo de la Etapa 1).
2. **(b)** La probabilidad residual de lesión oculta $P(B^+ \mid T^-)$ y el Valor Predictivo Negativo $P(B^- \mid T^-)$ cuando el módulo tabular clasifica a la paciente como bajo riesgo ($T^-$).
3. **(c)** Mediante **actualización bayesiana secuencial**, la probabilidad *a posteriori* final $P(B^+ \mid T^+, C^+)$ si la paciente derivada tras $T^+$ obtiene además un resultado positivo ($C^+$) en el análisis citológico con **InceptionV3**.

---

### 1.2. Resolución Paso a Paso

#### Definición de eventos y probabilidades conocidas (Etapa 1 — Módulo Tabular UCI)
* $B^+$: Paciente con cáncer/lesión cervical confirmada por biopsia; $P(B^+) = \frac{8}{129} \approx 0.062016$.
* $B^-$: Paciente sin lesión en biopsia; $P(B^-) = \frac{121}{129} \approx 0.937984$.
* $T^+, T^-$: Predicción de riesgo positivo o negativo emitida por Random Forest calibrado (`p* = 0.130`).
* Sensibilidad: $P(T^+ \mid B^+) = \frac{6}{8} = 0.7500 \implies$ Tasa de falsos negativos: $P(T^- \mid B^+) = 1 - \frac{6}{8} = \frac{2}{8} = 0.2500$.
* Especificidad: $P(T^- \mid B^-) = \frac{78}{121} \approx 0.644628 \implies$ Tasa de falsos positivos: $P(T^+ \mid B^-) = 1 - \frac{78}{121} = \frac{43}{121} \approx 0.355372$.

#### Inciso (a): Cálculo de $P(B^+ \mid T^+)$

Primero aplicamos el **Teorema de la Probabilidad Total** para hallar la probabilidad marginal de emitir una alerta positiva $P(T^+)$:

$$P(T^+) = P(T^+ \mid B^+) P(B^+) + P(T^+ \mid B^-) P(B^-)$$

$$P(T^+) = \left(\frac{6}{8}\right)\left(\frac{8}{129}\right) + \left(\frac{43}{121}\right)\left(\frac{121}{129}\right) = \frac{6}{129} + \frac{43}{129} = \frac{49}{129} \approx 0.379845 \quad (37.98\%)$$

Aplicando el **Teorema de Bayes**:

$$P(B^+ \mid T^+) = \frac{P(T^+ \mid B^+) P(B^+)}{P(T^+)} = \frac{\frac{6}{129}}{\frac{49}{129}} = \frac{6}{49} \approx 0.122449 \quad (\mathbf{12.24\%})$$

*(Nota: Este resultado analítico coincide exactamente con la precisión empírica `12.24%` registrada en `tabular_threshold_results.json`, explicando desde la teoría de Bayes por qué una prueba con 75% de sensibilidad presenta baja precisión aislada cuando la prevalencia base es apenas 6.20%).*

#### Inciso (b): Cálculo de $P(B^+ \mid T^-)$ y $P(B^- \mid T^-)$

La probabilidad marginal de un resultado negativo $P(T^-)$ es el complemento de $P(T^+)$:

$$P(T^-) = 1 - P(T^+) = 1 - \frac{49}{129} = \frac{80}{129} \approx 0.620155 \quad (62.02\%)$$

Aplicando el **Teorema de Bayes** para la probabilidad *a posteriori* de omisión diagnóstica $P(B^+ \mid T^-)$:

$$P(B^+ \mid T^-) = \frac{P(T^- \mid B^+) P(B^+)}{P(T^-)} = \frac{\left(\frac{2}{8}\right)\left(\frac{8}{129}\right)}{\frac{80}{129}} = \frac{\frac{2}{129}}{\frac{80}{129}} = \frac{2}{80} = \frac{1}{40} = 0.025000 \quad (\mathbf{2.50\%})$$

Por complemento, el **Valor Predictivo Negativo (VPN)** es:

$$P(B^- \mid T^-) = 1 - P(B^+ \mid T^-) = \frac{39}{40} = 0.975000 \quad (\mathbf{97.50\%})$$

#### Inciso (c): Actualización Bayesiana Secuencial en Etapa 2 (Citología Digital con InceptionV3)

En la actualización bayesiana secuencial bajo independencia condicional dado $B$, la probabilidad *a posteriori* tras la Etapa 1 se convierte en la nueva probabilidad *a priori* para las pacientes derivadas a citología:

$$P_1(B^+) = P(B^+ \mid T^+) = \frac{6}{49} \approx 0.122449, \qquad P_1(B^-) = 1 - \frac{6}{49} = \frac{43}{49} \approx 0.877551$$

Para **InceptionV3** se conocen:
* $P(C^+ \mid B^+) = 0.9739$
* $P(C^+ \mid B^-) = 1 - P(C^- \mid B^-) = 1 - 0.9934 = 0.0066$

Calculamos la probabilidad marginal de citología positiva en el subgrupo derivado $P(C^+ \mid T^+)$:

$$P(C^+ \mid T^+) = P(C^+ \mid B^+) P_1(B^+) + P(C^+ \mid B^-) P_1(B^-)$$

$$P(C^+ \mid T^+) = (0.9739)\left(\frac{6}{49}\right) + (0.0066)\left(\frac{43}{49}\right) = 0.119253 + 0.005792 = 0.125045 \quad (12.50\%)$$

Finalmente, actualizamos mediante el **Teorema de Bayes**:

$$P(B^+ \mid T^+, C^+) = \frac{P(C^+ \mid B^+) P_1(B^+)}{P(C^+ \mid T^+)} = \frac{0.119253}{0.125045} \approx 0.953682 \quad (\mathbf{95.37\%})$$

#### Interpretación para la Investigación
El análisis bayesiano demuestra rigurosamente el rol complementario de ambos dominios en *OncoPredict AI*: el modelo tabular calibrado actúa como un **filtro primario de descarte** seguro (reduce el riesgo de lesión de 6.20% a 2.50%, con VPN = 97.50%), pero no puede utilizarse aisladamente para confirmar enfermedad (VPP = 12.24%). Sin embargo, al acoplar secuencialmente el módulo citológico **InceptionV3** sobre los casos preseleccionados, la probabilidad *a posteriori* escala de 12.24% a **95.37%**, justificando matemáticamente la arquitectura clínica de dos etapas.

---

## Ejercicio 2: Teorema de Bayes Generalizado (Multiclase) bajo Cambio de Distribución *A Priori* (*Prior Shift*) en Citología Cervical (SIPaKMeD → Entorno Hospitalario)

### 2.1. Propuesta (Enunciado del Problema)

En el dominio principal del proyecto, las redes neuronales convolucionales se evaluaron sobre el conjunto de prueba aislado de **SIPaKMeD CROPPED** (`n = 608` células individuales), particionado en $k = 5$ clases morfológicas mutuamente excluyentes y exhaustivas:
* $C_1$: *Dyskeratotic* ($n_1 = 122$, displásica/patológica)
* $C_2$: *Koilocytotic* ($n_2 = 124$, patológica patognomónica de infección por VPH)
* $C_3$: *Metaplastic* ($n_3 = 119$, benigna reactiva)
* $C_4$: *Parabasal* ($n_4 = 118$, epitelial normal atrófica/inmadura)
* $C_5$: *Superficial-Intermediate* ($n_5 = 125$, epitelial normal madura)

A partir de las matrices de confusión empíricas obtenidas en `fair_cnn_sipakmed_results.json` bajo protocolo controlado en PyTorch, la frecuencia con que las arquitecturas **AlexNet** (exactitud global 96.71%, *Score-CAM Deletion AUC* = 0.4026) e **InceptionV3** (exactitud global 97.37%, *Score-CAM Deletion AUC* = 0.3926) emiten la predicción $\hat{Y} = K$ (*Koilocytotic*) para cada clase verdadera $C_i$ es:

| Clase real $C_i$ | Total en prueba ($n_i$) | Predicciones $\hat{Y}=K$ en **AlexNet** | Verosimilitud $P(\hat{Y}_{\text{Alex}}=K \mid C_i)$ | Predicciones $\hat{Y}=K$ en **InceptionV3** | Verosimilitud $P(\hat{Y}_{\text{Inc}}=K \mid C_i)$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| $C_1$ (*Dyskeratotic*) | 122 | 4 | $4/122 \approx 0.032787$ | 3 | $3/122 \approx 0.024590$ |
| $C_2$ (*Koilocytotic*) | 124 | 114 | $114/124 \approx 0.919355$ | 116 | $116/124 \approx 0.935484$ |
| $C_3$ (*Metaplastic*) | 119 | 2 | $2/119 \approx 0.016807$ | 2 | $2/119 \approx 0.016807$ |
| $C_4$ (*Parabasal*) | 118 | 0 | $0/118 = 0.000000$ | 0 | $0/118 = 0.000000$ |
| $C_5$ (*Superficial-Interm.*) | 125 | 1 | $1/125 = 0.008000$ | 0 | $0/125 = 0.000000$ |

Mientras que SIPaKMeD posee clases artificialmente balanceadas ($\approx 20\%$ cada una), al desplegar *OncoPredict AI* en un **laboratorio hospitalario real de tamizaje** (Objetivo Específico 5 — cambio de dominio), la distribución celular *a priori* en frotis rutinarios está fuertemente dominada por células normales:

$$P(C_1) = 0.015 \ (1.5\%), \quad P(C_2) = 0.035 \ (3.5\%), \quad P(C_3) = 0.100 \ (10.0\%), \quad P(C_4) = 0.150 \ (15.0\%), \quad P(C_5) = 0.700 \ (70.0\%)$$

Aplicando el **Teorema de Bayes Generalizado para $k = 5$ clases**:
1. **(a)** Si **AlexNet** clasifica una célula hospitalaria como *Koilocytotic* ($\hat{Y}_{\text{Alex}} = K$), calcule la distribución completa de probabilidades *a posteriori* $P(C_i \mid \hat{Y}_{\text{Alex}} = K)$ para $i = 1, \dots, 5$, y compárela con su precisión aparente en el benchmark balanceado ($114/121 \approx 94.21\%$). Determine qué proporción de las alertas koilocíticas corresponde realmente a células normales *Superficial-Intermediate* ($C_5$).
2. **(b)** Repita la inferencia bayesiana para **InceptionV3** ($\hat{Y}_{\text{Inc}} = K$) bajo las mismas probabilidades *a priori* hospitalarias y compare la probabilidad conjunta *a posteriori* de que la célula auditada sea genuinamente patológica ($C_1 \cup C_2$) entre ambas arquitecturas, vinculando el resultado con la necesidad de auditoría visual mediante **Score-CAM**.

---

### 2.2. Resolución Paso a Paso

La forma generalizada del **Teorema de Bayes** sobre la partición $\{C_1, C_2, C_3, C_4, C_5\}$ establece que, para cada clase $C_i$:

$$P(C_i \mid \hat{Y} = K) = \frac{P(\hat{Y} = K \mid C_i) P(C_i)}{\sum_{j=1}^{5} P(\hat{Y} = K \mid C_j) P(C_j)}$$

#### Inciso (a): Distribución *a posteriori* en entorno hospitalario para AlexNet

1. **Cálculo de probabilidades conjuntas $P(\hat{Y}_{\text{Alex}} = K \cap C_i) = P(\hat{Y}_{\text{Alex}} = K \mid C_i) P(C_i)$:**
   * Para $C_1$ (*Dyskeratotic*): $\left(\frac{4}{122}\right)(0.015) \approx 0.032787 \times 0.015 = 0.000492$
   * Para $C_2$ (*Koilocytotic*): $\left(\frac{114}{124}\right)(0.035) \approx 0.919355 \times 0.035 = 0.032177$
   * Para $C_3$ (*Metaplastic*): $\left(\frac{2}{119}\right)(0.100) \approx 0.016807 \times 0.100 = 0.001681$
   * Para $C_4$ (*Parabasal*): $(0)(0.150) = 0.000000$
   * Para $C_5$ (*Superficial-Intermediate*): $\left(\frac{1}{125}\right)(0.700) = 0.008000 \times 0.700 = 0.005600$

2. **Probabilidad marginal de evidencia $P(\hat{Y}_{\text{Alex}} = K)$ por Probabilidad Total:**

$$P(\hat{Y}_{\text{Alex}} = K) = 0.000492 + 0.032177 + 0.001681 + 0 + 0.005600 = 0.039950 \quad (3.995\%)$$

3. **Probabilidades *a posteriori* $P(C_i \mid \hat{Y}_{\text{Alex}} = K)$:**
   * $P(C_1 \mid \hat{Y}_{\text{Alex}} = K) = \frac{0.000492}{0.039950} \approx 0.012311 \quad (\mathbf{1.23\%})$
   * $P(C_2 \mid \hat{Y}_{\text{Alex}} = K) = \frac{0.032177}{0.039950} \approx 0.805444 \quad (\mathbf{80.54\%})$
   * $P(C_3 \mid \hat{Y}_{\text{Alex}} = K) = \frac{0.001681}{0.039950} \approx 0.042070 \quad (\mathbf{4.21\%})$
   * $P(C_4 \mid \hat{Y}_{\text{Alex}} = K) = \frac{0}{0.039950} = 0.000000 \quad (\mathbf{0.00\%})$
   * $P(C_5 \mid \hat{Y}_{\text{Alex}} = K) = \frac{0.005600}{0.039950} \approx 0.140176 \quad (\mathbf{14.02\%})$

*(Verificación: $1.23\% + 80.54\% + 4.21\% + 0.00\% + 14.02\% = 100.00\%$). Frente al 94.21% observado en el benchmark balanceado, la certeza *a posteriori* de que la célula sea realmente koilocítica cae a **80.54%**, mientras que la falsa alarma originada por células normales Superficial-Intermediate se multiplica por 17 —pasando de $1/121 = 0.83\%$ en SIPaKMeD a **14.02%** en rutina clínica— debido a su alta prevalencia $P(C_5)=0.70$.*

#### Inciso (b): Distribución *a posteriori* en entorno hospitalario para InceptionV3 y comparación clínica

1. **Cálculo de probabilidades conjuntas $P(\hat{Y}_{\text{Inc}} = K \mid C_i) P(C_i)$:**
   * Para $C_1$ (*Dyskeratotic*): $\left(\frac{3}{122}\right)(0.015) \approx 0.024590 \times 0.015 = 0.000369$
   * Para $C_2$ (*Koilocytotic*): $\left(\frac{116}{124}\right)(0.035) \approx 0.935484 \times 0.035 = 0.032742$
   * Para $C_3$ (*Metaplastic*): $\left(\frac{2}{119}\right)(0.100) \approx 0.016807 \times 0.100 = 0.001681$
   * Para $C_4$ (*Parabasal*): $(0)(0.150) = 0.000000$
   * Para $C_5$ (*Superficial-Intermediate*): $(0)(0.700) = 0.000000$

2. **Probabilidad marginal de evidencia $P(\hat{Y}_{\text{Inc}} = K)$:**

$$P(\hat{Y}_{\text{Inc}} = K) = 0.000369 + 0.032742 + 0.001681 + 0 + 0 = 0.034791 \quad (3.479\%)$$

3. **Probabilidades *a posteriori* $P(C_i \mid \hat{Y}_{\text{Inc}} = K)$:**
   * $P(C_1 \mid \hat{Y}_{\text{Inc}} = K) = \frac{0.000369}{0.034791} \approx 0.010602 \quad (\mathbf{1.06\%})$
   * $P(C_2 \mid \hat{Y}_{\text{Inc}} = K) = \frac{0.032742}{0.034791} \approx 0.941091 \quad (\mathbf{94.11\%})$
   * $P(C_3 \mid \hat{Y}_{\text{Inc}} = K) = \frac{0.001681}{0.034791} \approx 0.048307 \quad (\mathbf{4.83\%})$
   * $P(C_4 \mid \hat{Y}_{\text{Inc}} = K) = 0.000000 \quad (\mathbf{0.00\%})$
   * $P(C_5 \mid \hat{Y}_{\text{Inc}} = K) = 0.000000 \quad (\mathbf{0.00\%})$

4. **Probabilidad conjunta *a posteriori* de patología epitelial anormal ($C_1 \cup C_2$, eventos disjuntos):**

$$P(C_1 \cup C_2 \mid \hat{Y}_{\text{Alex}} = K) = 1.23\% + 80.54\% = \mathbf{81.78\%}$$

$$P(C_1 \cup C_2 \mid \hat{Y}_{\text{Inc}} = K) = 1.06\% + 94.11\% = \mathbf{95.17\%}$$

#### Interpretación para la Investigación
Aunque en el conjunto balanceado SIPaKMeD la diferencia de exactitud global entre **InceptionV3** (97.37%) y **AlexNet** (96.71%) parece reducida (+0.66 puntos porcentuales), el Teorema de Bayes revela que bajo *Prior Shift* hospitalario esa brecha se amplifica drásticamente (+13.57 puntos porcentuales en precisión koilocítica *a posteriori*: **94.11% vs. 80.54%**). Además, en los casos residuales de ambigüedad morfológica (como el 4.83% de células *Metaplastic* benignas confundidas con *Koilocytotic*), la mayor fidelidad espacial de **InceptionV3** (*Score-CAM Deletion AUC* = 0.3926) permite al citotecnólogo auditar visualmente si la red activó sobre un verdadero halo perinuclear koilocítico o sobre bordes citoplasmáticos reactivos antes de emitir el informe clínico.
