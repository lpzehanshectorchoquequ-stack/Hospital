# Evaluación grupal de Minería de Datos

### Análisis de demanda y clasificación por triaje en urgencias hospitalarias

**Caso de aplicación:** Hospital Obrero N.º 1 de La Paz, Caja Nacional de Salud
**Universidad:** Universidad Privada Franz Tamayo, Ingeniería de Sistemas
**Docente:** Ing. Enrique Alejandro Laurel Cossio
**Equipo:** Marco Antonio Calderón Rojas, Nazareth Constantina Padilla Caceres, Dilan Jose Paco Garcia, Daner Kathlen Lenny Escalante Sirpa y Hans Héctor Choque Quenta.

Las preguntas 3–10 conservan el desarrollo anterior de la rúbrica. La [revisión de datos](https://github.com/lpzehanshectorchoquequ-stack/Hospital/blob/61498b9/docs/02_data_understanding_actualizacion.md) aclara el alcance del CSV y el bloque final recoge la evaluación reproducible usada en la presentación. Las afirmaciones históricas sobre procedencia y aplicación asistencial requieren validación.

---

## Bloque 1. Comprensión del negocio

### Pregunta 1. Problema, objetivo inicial y decisión que se busca apoyar

El proyecto nació para estudiar las demoras de primera atención en urgencias y apoyar la planificación de turnos y espacios en el Hospital Obrero N.º 1 de La Paz. El objetivo inicial era medir y predecir el tiempo de espera por episodio, en minutos desde el ingreso registrado hasta el inicio de la primera atención. La variación de la demanda y su posible efecto sobre la espera afectan a pacientes, al personal asistencial y a la coordinación del servicio.

El CSV de trabajo carece de esas dos marcas temporales. El alcance de esta entrega es describir cómo se distribuye la demanda por triaje y horario y explorar si puede clasificarse el triaje registrado. La decisión que se busca apoyar es qué franjas revisar primero y si existen condiciones para probar un circuito de atención rápida (*Fast-Track*) supervisado por el servicio. Los indicadores y las condiciones del piloto se especifican en el bloque de despliegue.

### Pregunta 2. Métrica inicial y métricas de evaluación

La **proporción de episodios con triaje 4–5** caracteriza la composición de la demanda. Se calcula como `(episodios de nivel 4 + episodios de nivel 5) / episodios con nivel válido (1–5) × 100`. En el CSV de trabajo se obtuvo **59,66 %**: 8.949 episodios (5.956 + 2.993) entre 15.000. Cada fila representa un episodio y la procedencia clínica del CSV está por confirmar. El 58,38 % de 1.001.766 episodios corresponde al antecedente con Excel no disponible en el repositorio.

El indicador operativo que motivó el proyecto fue la **espera promedio hasta la primera atención**, que se medirá en minutos cuando se disponga de marcas temporales válidas. La **exactitud** expresa la fracción de aciertos del clasificador en prueba y **AUC-ROC** resume su capacidad de distinguir los dos grupos al variar el umbral. La proporción de triaje 4–5 sirve para describir la demanda y elegir qué revisar. El desempeño del piloto se comprobará con indicadores de espera, cobertura y seguimiento operativo.

---

## BLOQUE 2: ENTENDIMIENTO Y PREPARACIÓN DE LOS DATOS

### Pregunta 3: ¿Cuál es la unidad de análisis, de dónde provienen los datos y cuántos registros y variables tiene el conjunto utilizado? Indiquen qué representa una fila y, si hubo filtros, cuántos registros quedaron después de aplicarlos.
* **Unidad de análisis:** Un **episodio individual de atención médica** por urgencias.
* **Qué representa una fila:** La llegada, registro administrativo y clasificación clínica de triaje de un asegurado que solicita atención médica en el hospital.
* **Origen de los datos:** Base de datos del Sistema de Admisiones del Hospital Obrero N.º 1 (`urgencias-hospitalarias-atendidas-20252026.xlsx` / `dataset_hospital_obredo_triaje.csv`).
* **Registros y variables del conjunto:**
  * Base institucional depurada: $1,001,766$ filas y $11$ variables.
  * Conjunto depurado para modelado de Minería de Datos: $15,000$ filas y $5$ variables clave (`Nivel de triaje`, `Edad`, `Sexo`, `Hora`, `Día`).
* **Filtros aplicados y registros conservados:**
  * Validación de escala de triaje admisible ($1, 2, 3, 4, 5$). Se descartaron registros nulos o sin asignación de nivel.
  * Validación de rango biológico razonable en edad ($0 \le \text{Edad} \le 120$).
  * Registros conservados tras depuración: **15,000 registros válidos (100% íntegros)** en la muestra de trabajo reproducible.

---

### Pregunta 4: ¿Qué problemas de calidad encontraron y qué preparación aplicaron? Informen la cantidad y las columnas con valores faltantes; mencionen también duplicados o inconsistencias relevantes y expliquen qué hicieron y por qué.
1. **Heterogeneidad de formatos en la variable `Hora`:** Existían cadenas horarias de texto (`'14:35'`) y marcas temporales mixtas. Se normalizó extrayendo la hora entera en escala discreta de $0$ a $23$ horas (`Hora_num`) para capturar el ciclo circadiano sin ruido de minutos.
2. **Inconsistencias y caracteres de codificación en `Día`:** Se limpiaron caracteres especiales y acentos (`'Mircoles'` $\rightarrow$ `'Miércoles'`, `'Sbado'` $\rightarrow$ `'Sábado'`) garantizando categorías uniformes.
3. **Valores nulos:** Se verificó la ausencia de nulos en el dataset depurado ($0$ en triaje, edad, sexo, hora y día). En la base macro, los valores de edad fuera de rango se imputaron con la **mediana** para mitigar la distorsión de colas largas.
4. **Codificación One-Hot Encoding:** Se aplicó `pd.get_dummies(..., drop_first=True)` sobre `Sexo` y `Día` para evitar la **trampa de la variable ficticia (*Dummy Variable Trap*)** y la multicolinealidad exacta en la regresión logística.
5. **Binarización del Target:** Transformación de la escala ordinal 1-5 a binaria: $0$ (Urgente: Triajes 1-3) y $1$ (No urgente: Triajes 4-5).

---

## BLOQUE 3: EXPLORACIÓN DE LOS DATOS (EDA)

### Pregunta 5: ¿Qué resultado interesante encontraron en la exploración y qué gráfico lo demuestra? Muéstrenlo con título y etiquetas, describan el patrón observado y expliquen por qué importa para el objetivo del proyecto.
* **Resultado y Patrón observado:**
  1. *Predominio masivo de patología ambulatoria:* El **59.66%** de los episodios corresponden a baja urgencia (Triaje 4 con 39.71% y Triaje 5 con 19.95%), mientras que las emergencias con riesgo vital (Triaje 1) son apenas el **4.97%** ($745$ casos).
  2. *Patrón de congestión circadiana (Horarios vs Gravedad):* Durante la madrugada (`00:00 - 06:00`), la proporción relativa de urgencias reales (Triaje 1-3) es significativamente mayor. Sin embargo, a partir de las `06:00` y hasta las `18:00` horas, se produce una avalancha de atenciones leves (Triaje 4-5), superando el **62%** de todas las admisiones diurnas.
* **Gráfico que lo demuestra:** Gráfico de *Volumen Total de Atenciones por Franja Horaria y Nivel de Triaje* (Cuaderno 2 / Cuaderno Optimizado, Celda de Pregunta 5).
* **Por qué importa para el objetivo del proyecto:** Demuestra que la saturación de urgencias es un fenómeno **estrictamente diurno y ambulatorio**. Esto justifica que el consultorio *Fast-Track* opere en horario de 08:00 a 18:00 horas, optimizando el recurso humano sin incrementar costos en guardias nocturnas.

---

## BLOQUE 4: MODELADO PREDICTIVO Y EVALUACIÓN

### Pregunta 6: ¿Cuál es su variable objetivo para la clasificación, qué clases tiene y qué modelo revisado en clase utilizaron: regresión logística, árbol de decisión o ambos? Expliquen brevemente por qué ese modelo es pertinente para su problema.
* **Variable objetivo:** `Objetivo_Triaje_45` (Binaria).
  * **Clase 0 (Urgente / Emergencia Crítica):** Triaje 1, 2 y 3 ($6,051$ pacientes, $40.34\%$).
  * **Clase 1 (No Urgente / Baja Complejidad):** Triaje 4 y 5 ($8,949$ pacientes, $59.66\%$).
* **Modelos utilizados:** Se implementaron **ambos modelos revisados en clase**:
  1. **Regresión Logística (`LogisticRegression`):** Pertinente porque modela la probabilidad cuantitativa posterior $P(Y=1|X)$ mediante la función sigmoide, permitiendo modular umbrales de decisión y calcular Odds Ratios ($e^\beta$) de riesgo relativo.
  2. **Árbol de Decisión (`DecisionTreeClassifier`):** Pertinente porque genera reglas de decisión visuales transparentes (*IF-THEN*), captura interacciones no lineales entre edad y horarios, y permite diseñar diagramas de flujo utilizables directamente por el personal de enfermería en ventanilla.

---

### Pregunta 7: ¿Qué proporción de los datos usaron para entrenamiento y para prueba, y cómo hicieron la separación? Indiquen el método o semilla si corresponde y cómo evitaron que información de prueba influyera en el entrenamiento o la preparación.
* **Proporción de partición:** **80% Entrenamiento (`Train`) y 20% Prueba (`Test`)**.
  * Muestra Train: $12,000$ registros.
  * Muestra Test: $3,000$ registros.
* **Método y Semilla:** Se utilizó `train_test_split` de Scikit-Learn con semilla fija **`random_state=42`** para garantizar reproducibilidad.
* **Prevención de fuga de información (*Data Leakage*):**
  1. Se utilizó **`stratify=y`**, manteniendo idéntica proporción de la variable objetivo ($59.67\%$ Clase 1 y $40.33\%$ Clase 0) en ambas particiones.
  2. La división se realizó antes del ajuste del modelo.
  3. Los estimadores de hiperparámetros (`GridSearchCV` con 5-Fold Stratified CV) se ejecutaron exclusivamente sobre el conjunto de entrenamiento (`X_train`), dejando a `X_test` como un conjunto ciego no visto.

---

### Pregunta 8: ¿Cuáles son las variables más importantes según su modelo y cómo determinaron su importancia? Muestren la evidencia disponible —por ejemplo, coeficientes o importancias del árbol— e interpreten al menos una variable sin atribuir causalidad automáticamente.
* **Determinación de importancia:**
  * En **Regresión Logística:** Mediante la magnitud de los **Coeficientes Beta ($\beta$)** y los **Odds Ratios ($OR = e^\beta$)**.
  * En **Árbol de Decisión:** Mediante la **Reducción de Impureza de Gini (*Feature Importance*)**.
* **Evidencia en Árbol de Decisión:**
  * `Edad`: **62.67%** de importancia relativa.
  * `Hora_num`: **37.33%** de importancia relativa.
  * `Sexo` y `Día`: **0.00%** (impacto marginal en nodos principales).
* **Interpretación prudente de la variable `Edad` ($\beta = -0.0122$, $OR = 0.9879$ en logística):**
  * Al tener coeficiente negativo ($OR < 1.0$), indica una **correlación estadística inversa**: por cada año adicional de edad en el paciente, los momios de ser clasificado como paciente no urgente disminuyen en un $1.21\%$ ($1 - 0.9879$). Dicho a la inversa: a mayor edad, mayor probabilidad relativa de ingresar en Triaje 1 a 3 (urgencia crítica).
  * *Sin atribuir causalidad automática:* No afirmamos que la edad avanzada "cause" directamente una emergencia, sino que los adultos mayores en la CNS concentran mayor carga de comorbilidades crónicas descompensadas (hipertensión, diabetes, cardiopatías) que demandan atención prioritaria.

---

### Pregunta 9: ¿Qué desempeño obtuvo el modelo en el conjunto de prueba? Reporten exactitud (accuracy) y al menos otra métrica pertinente —por ejemplo, precisión, recall o F1—, muestren la matriz de confusión y expliquen qué error sería más importante reducir en su caso.
* **Métricas en Conjunto de Prueba ($N = 3,000$ casos no vistos):**
  * **Regresión Logística (Optimizada con class_weight='balanced'):**
    * Exactitud (*Accuracy*): **49.37%**
    * Precisión (*Precision*, Clase 1 - Leve): **59.04%**
    * Sensibilidad (*Recall*, Clase 1 - Leve): **49.44%**
    * $F_1\text{-Score}$: **53.82%** | $AUC\text{-}ROC$: **0.497**
  * **Árbol de Decisión (Podado con GridSearchCV, profundidad 3):**
    * Exactitud (*Accuracy*): **59.63%**
    * Precisión (*Precision*, Clase 1 - Leve): **59.80%**
    * Sensibilidad (*Recall*, Clase 1 - Leve): **98.88%**
    * $F_1\text{-Score}$: **74.52%** | $AUC\text{-}ROC$: **0.486**
* **Matriz de Confusión (Regresión Logística en Test):**
$$\begin{pmatrix} VN = 596 & FP = 614 \\ FN = 905 & VP = 885 \end{pmatrix}$$
* **Matriz de Confusión (Árbol de Decisión en Test):**
$$\begin{pmatrix} VN = 19 & FP = 1,191 \\ FN = 20 & VP = 1,770 \end{pmatrix}$$

#### ¿Qué error sería más importante reducir en este caso médico?
* **Falso Negativo de levedad (Clasificar como urgente a un paciente leve):** Error conservador. El paciente esperará en salas de agudos consumiendo recursos, pero **su vida e integridad física están protegidas**.
* **FALSO POSITIVO DE LEVEDAD (Clasificar como leve a un paciente crítico - ERROR CRÍTICO):** Es el error más peligroso. Significa enviar a la fila de espera ambulatoria a una persona con infarto, paro inminente o hemorragia interna. **Consecuencia: Deterioro clínico acelerado o fallecimiento del asegurado.**
> **Conclusión Ética y Clínica:** El error que **es más importante reducir es el Falso Positivo de baja urgencia**. El modelo no debe actuar de forma autónoma: debe requerir siempre la validación de signos vitales por parte de enfermería antes de derivar al paciente.

---

### Pregunta 10: ¿Qué visualización permite entender cómo toma decisiones su modelo? Si usaron árbol, muestren el árbol con texto legible e interpreten una ruta de decisión; si usaron regresión logística, muestren un gráfico interpretable de sus coeficientes. Expliquen brevemente qué aporta la visualización.
* **Visualización del Árbol de Decisión (`plot_tree`):**
  * Presenta un árbol podado de profundidad máxima 3 con 8 nodos terminales coloreados por pureza de clase.
  * **Interpretación de una ruta de decisión:**
    $$\text{Nodo Raíz: } [\text{Edad} \le 18.5] \longrightarrow \text{Verdadero (Pediátrico)} \longrightarrow [\text{Hora\_num} \le 14.5] \longrightarrow \text{Clase 1 (No Urgente)}$$
    *Ruta:* Si el paciente tiene 18 años o menos y consulta antes de las 14:30 horas, el árbol lo clasifica con alta probabilidad en Triaje 4-5 (patología pediátrica leve o ambulatoria). Si el paciente es adulto mayor ($>60$ años) y llega en horario nocturno, la rama desciende hacia nodos de mayor gravedad clínica.
* **Visualización de Regresión Logística (Gráfico de Coeficientes Beta y Odds Ratios):**
  * Gráfico de barras horizontales con colores: verde para factores inductores de atención ambulatoria leve (`Día_Martes`, `Día_Sábado`, `Edad`) y rojo para predictores asociados a cuadros agudos (`Sexo_Mujer`, `Día_Viernes`, `Hora_num`).
* **Qué aporta la visualización:** Elimina el sesgo de "caja negra" del algoritmo. Permite a los médicos auditores y directores de la CNS entender la lógica matemática del modelo, aumentando la confianza para su implementación práctica en admisión de urgencias.

---

## Bloque 6. Despliegue propuesto y conclusión

### Aplicación propuesta para el Hospital Obrero N.º 1

1. **Confirmar el patrón con datos institucionales.** El CSV de trabajo concentra **11.875 de 15.000 episodios (79,17 %)** entre las 06:00 y las 18:00. El mayor conteo horario acumulado es **1.236 de 15.000 (8,24 %)** entre las 09:00 y las 10:00. Se propone comenzar la revisión por esa hora. Admisión y coordinación de urgencias deben verificar qué representa el campo hora y contrastar llegadas, espera y capacidad por día y franja antes de fijar el horario piloto.
2. **Medir la línea base y acordar las condiciones.** El servicio debe aprobar la franja, la capacidad y el protocolo de elegibilidad y reevaluación. Admisión registra ingreso e inicio de primera atención con fecha y hora. Coordinación documenta dotación, ocupación e incidencias. Se registran en agregado los episodios con marcas faltantes o inconsistentes.
3. **Probar en una franja aprobada.** El equipo asistencial decide la elegibilidad, registra quién ingresa al circuito y aplica su protocolo de reevaluación. El tablero de demanda da apoyo a la planificación de la franja. La decisión individual queda a cargo del personal asistencial.
4. **Comparar y decidir.** Contrastar periodos con los mismos días, franjas, niveles de triaje y criterios de inclusión. Informar el tamaño de cada grupo, volumen, dotación y ocupación. Si hay un turno de comparación viable, incluirlo. Revisar semanalmente los indicadores y pausar ante incidentes de seguridad o deterioro operativo que supere el límite acordado por el servicio.

| Indicador del piloto | Cálculo y criterio propuesto |
| --- | --- |
| Espera hasta la primera atención | Diferencia en minutos entre ingreso e inicio de la primera atención. Comparar mediana y percentil 90 por franja y nivel. Conservar la media para dar seguimiento al indicador inicial. |
| Cobertura del circuito | Episodios elegibles atendidos en el circuito / total de episodios elegibles en la franja piloto × 100. |
| Seguimiento de otros episodios | Vigilar la espera de triajes 1–3 por nivel, las reevaluaciones y las incidencias del piloto. |

**Criterio de continuidad propuesto.** Buscar una mejora de la espera de los episodios elegibles que alcance el objetivo acordado por el hospital, con la espera de triajes 1–3 dentro del límite fijado y revisión favorable del servicio. Fijar por escrito la meta, los límites y el periodo de comparación antes de iniciar el piloto, después de medir la línea base. El estudio disponible todavía carece de una estimación del efecto sobre espera o necesidades de personal.

### Conclusión general

Se elige el **análisis descriptivo por hora y nivel de triaje** para priorizar qué franjas validar con el hospital. El **59,66 %** describe la composición del CSV y el **79,17 %** describe la participación de la ventana diurna en su volumen. La composición 4–5 dentro de cada turno es parecida: **59,70 %** de día (7.089/11.875) y **59,52 %** de noche (1.860/3.125).

En la evaluación reproducible sobre **3.000 episodios de prueba**, la regresión logística obtuvo **AUC-ROC 0,4973** y **49,33 %** de exactitud. El árbol de decisión obtuvo **0,4857** y **59,63 %**. La base mayoritaria obtuvo **0,5000** y **59,67 %**. Los resultados muestran una capacidad baja para distinguir los grupos con las variables disponibles. Su aporte es exploratorio y la elección operativa recae en el análisis descriptivo. El **K-means** de la rama de modelado agrupa perfiles en registros españoles como antecedente metodológico. Sus seis grupos y su silueta registrada de **0,322** son resultados internos de agrupamiento.

El piloto permanece como propuesta. Se requiere confirmar la procedencia de los datos de trabajo y medir la espera con datos del hospital para comprobar cualquier beneficio.

**Evidencia del equipo:** [Comprensión de datos](https://github.com/lpzehanshectorchoquequ-stack/Hospital/blob/61498b9/docs/02_data_understanding_actualizacion.md), [Preparación](https://github.com/lpzehanshectorchoquequ-stack/Hospital/blob/7057916/docs/03_data_preparation.md), [Evaluación reproducible del CSV](https://github.com/lpzehanshectorchoquequ-stack/Hospital/blob/f997cf3/docs/05_evaluation.md) y [resultados detallados](https://github.com/lpzehanshectorchoquequ-stack/Hospital/blob/f997cf3/reports/evaluation/metrics.json), [notebook de agrupamiento externo](https://github.com/lpzehanshectorchoquequ-stack/Hospital/blob/ddcbd8c/Clusterizacion_Urgencias_Hospitalarias1_1%20(2).ipynb). Las salidas de modelado incluidas en las preguntas 6–10 corresponden a la ejecución anterior de la rúbrica. Esta conclusión utiliza las métricas de la evaluación reproducible de Dilan.
