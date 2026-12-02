# Ejercicios Sencillos del Teorema de Bayes Aplicados al Examen Médico de Cáncer Cervicouterino

**Orientación:** Tamizaje médico de cáncer cervicouterino (evaluación de probabilidad real de enfermedad, **falsos positivos** y **falsos negativos** en pacientes que asisten a consulta).

---

## Ejercicio 1: Caso de Falso Positivo ("No tiene cáncer, pero el examen aparece como si lo tuviera")

### 1.1. Propuesta (Enunciado)

A un centro de salud asisten **1.000 mujeres** para realizarse un examen médico preventivo de detección de cáncer cervicouterino. De acuerdo con las estadísticas clínicas del estudio:
* El **6%** de las mujeres que acuden realmente **tiene cáncer** ($P(C) = 0.06$, es decir, **60 mujeres**).
* El **94%** restante **no tiene cáncer** ($P(S) = 0.94$, es decir, **940 mujeres sanas**).

El examen médico utilizado tiene el siguiente comportamiento:
* Cuando una paciente **sí tiene cáncer**, el examen la detecta dando positivo el **80%** de las veces ($P(+ \mid C) = 0.80$).
* Cuando una paciente **está sana** (no tiene cáncer), el examen se equivoca en un **15%** de los casos dando un resultado positivo por error, es decir, un **falso positivo** ($P(+ \mid S) = 0.15$).

Si una mujer va al examen médico y su resultado **sale positivo** ("aparece como si tuviera cáncer"):
1. **(a)** ¿Cuántas mujeres de las 1.000 reciben un resultado positivo en total?
2. **(b)** Aplicando el **Teorema de Bayes**, ¿cuál es la probabilidad de que realmente **sí tenga cáncer**?
3. **(c)** ¿Cuál es la probabilidad de que sea un **falso positivo** (que en realidad **no tenga cáncer**, aunque el examen diga que sí)?

---

### 1.2. Resolución Paso a Paso

#### Paso 1: Definición de eventos y datos
* $C$: La paciente **tiene cáncer** $\rightarrow P(C) = 0.06$ (60 de 1.000 mujeres).
* $S$: La paciente **está sana** (no tiene cáncer) $\rightarrow P(S) = 0.94$ (940 de 1.000 mujeres).
* $+$: El examen médico sale **positivo**.
* $P(+ \mid C) = 0.80$ (acierto en enfermas: $0.80 \times 60 = \mathbf{48\text{ mujeres}}$ con cáncer salen positivas).
* $P(+ \mid S) = 0.15$ (**falso positivo** en sanas: $0.15 \times 940 = \mathbf{141\text{ mujeres}}$ sanas salen positivas por error).

#### Paso 2: Cantidad y probabilidad total de exámenes positivos — Inciso (a)
En cantidad de personas, reciben resultado positivo:

$$48\text{ (enfermas reales)} + 141\text{ (sanas con falso positivo)} = \mathbf{189\text{ mujeres}}$$

Expresado con la **Ley de Probabilidad Total**:

$$P(+) = P(+ \mid C) \cdot P(C) + P(+ \mid S) \cdot P(S)$$

$$P(+) = (0.80)(0.06) + (0.15)(0.94) = 0.048 + 0.141 = \mathbf{0.189} \quad (18.9\%)$$

#### Paso 3: Probabilidad de que realmente tenga cáncer — Inciso (b)
Aplicamos el **Teorema de Bayes**:

$$P(C \mid +) = \frac{P(+ \mid C) \cdot P(C)}{P(+)} = \frac{0.048}{0.189} \approx \mathbf{0.2540} \quad (\mathbf{25.40\%})$$

*(Comprobación con personas: de las 189 mujeres con examen positivo, solo $48 / 189 = 25.40\%$ tiene realmente cáncer).*

#### Paso 4: Probabilidad de que sea un Falso Positivo — Inciso (c)
Aplicamos nuevamente el **Teorema de Bayes** para el evento $S$ (estar sana dado que salió positiva):

$$P(S \mid +) = \frac{P(+ \mid S) \cdot P(S)}{P(+)} = \frac{0.141}{0.189} \approx \mathbf{0.7460} \quad (\mathbf{74.60\%})$$

*(Comprobación con personas: $141 / 189 = 74.60\%$).*

#### Interpretación relacionada con la investigación
Si una paciente recibe una alerta positiva en este primer examen, existe solo un **25.40%** de probabilidad de que realmente tenga cáncer y un **74.60%** de que sea un **falso positivo** (141 mujeres sanas alarmadas frente a 48 enfermas reales). Esto ocurre porque la mayoría de las personas que asisten al control están sanas (94%), lo que explica por qué en tamizaje clínico siempre se requiere una prueba confirmatoria más precisa antes de diagnosticar cáncer.

---

## Ejercicio 2: Caso de Falso Negativo ("Aparentemente no tiene cáncer en el examen, pero en realidad sí lo tiene")

### 2.1. Propuesta (Enunciado)

A una jornada hospitalaria de examen citológico (Papanicolaou tradicional) asisten **2.000 mujeres** que presentan antecedentes o síntomas de riesgo. En este grupo de mayor cuidado:
* El **10%** realmente **tiene cáncer cervicouterino** ($P(C) = 0.10$, es decir, **200 mujeres**).
* El **90%** **no tiene cáncer** ($P(S) = 0.90$, es decir, **1.800 mujeres sanas**).

Debido al cansancio visual en la revisión manual de muestras bajo el microscopio, el examen presenta las siguientes probabilidades:
* Si la paciente **sí tiene cáncer**, el examen da positivo el **75%** de las veces, pero **falla en el 25% restante dando negativo** ($P(- \mid C) = 0.25$, caso de **falso negativo**: aparentemente no tiene cáncer, pero sí lo tiene).
* Si la paciente **no tiene cáncer** (está sana), el examen acierta dando negativo en el **95%** de los casos ($P(- \mid S) = 0.95$).

Si una paciente va al médico y su examen **sale negativo** (aparentemente sana):
1. **(a)** ¿A cuántas mujeres de las 2.000 el examen les indica que "aparentemente no tienen cáncer" (resultado negativo)?
2. **(b)** Usando el **Teorema de Bayes**, ¿cuál es la probabilidad de que sea un **falso negativo**, es decir, que aparentemente no tenga cáncer pero **en realidad sí lo tenga**?
3. **(c)** ¿Cuál es la probabilidad de que efectivamente esté sana, y cuántas mujeres enfermas quedan sin detectar en esta jornada?

---

### 2.2. Resolución Paso a Paso

#### Paso 1: Definición de eventos y datos
* $C$: La paciente **tiene cáncer** $\rightarrow P(C) = 0.10$ (200 de 2.000 mujeres).
* $S$: La paciente **está sana** $\rightarrow P(S) = 0.90$ (1.800 de 2.000 mujeres).
* $-$: El examen médico sale **negativo** ("aparentemente sin cáncer").
* $P(- \mid C) = 0.25$ (**falso negativo** en enfermas: $0.25 \times 200 = \mathbf{50\text{ mujeres}}$ tienen cáncer, pero el examen dice que están sanas).
* $P(- \mid S) = 0.95$ (acierto en sanas: $0.95 \times 1.800 = \mathbf{1.710\text{ mujeres}}$ sanas reciben resultado negativo correcto).

#### Paso 2: Cantidad y probabilidad total de exámenes negativos — Inciso (a)
En cantidad de personas, reciben un resultado negativo ("aparentemente no tienen cáncer"):

$$50\text{ (enfermas con falso negativo)} + 1.710\text{ (sanas reales)} = \mathbf{1.760\text{ mujeres}}$$

Con la **Ley de Probabilidad Total**:

$$P(-) = P(- \mid C) \cdot P(C) + P(- \mid S) \cdot P(S)$$

$$P(-) = (0.25)(0.10) + (0.95)(0.90) = 0.025 + 0.855 = \mathbf{0.880} \quad (88.0\%)$$

#### Paso 3: Probabilidad de Falso Negativo (tener cáncer aunque salió negativo) — Inciso (b)
Aplicamos el **Teorema de Bayes**:

$$P(C \mid -) = \frac{P(- \mid C) \cdot P(C)}{P(-)} = \frac{0.025}{0.880} \approx \mathbf{0.0284} \quad (\mathbf{2.84\%})$$

*(Comprobación con personas: de las 1.760 mujeres a las que se les dijo que estaban bien, $50 / 1.760 = 2.84\%$ en realidad sí tiene cáncer).*

#### Paso 4: Probabilidad de estar realmente sana y casos no detectados — Inciso (c)
Por el **Teorema de Bayes** (o por complemento $1 - 0.0284$):

$$P(S \mid -) = \frac{P(- \mid S) \cdot P(S)}{P(-)} = \frac{0.855}{0.880} \approx \mathbf{0.9716} \quad (\mathbf{97.16\%})$$

En términos humanos, aunque cada paciente individual con examen negativo tiene un **97.16%** de probabilidad de estar sana, un **2.84%** corresponde a un **falso negativo**, lo que significa que **50 mujeres con cáncer regresan a su hogar creyendo no tener la enfermedad**.

#### Interpretación relacionada con la investigación
Este ejercicio refleja el problema clínico central que motiva nuestra investigación: un **falso negativo** retrasa el tratamiento oportuno del cáncer cervicouterino. Al apoyar el examen citológico con modelos de Inteligencia Artificial de alta sensibilidad (como las redes neuronales evaluadas en el proyecto, que superan el 97% de detección), se busca reducir al mínimo esas pacientes que aparentemente salen sanas teniendo la enfermedad.
