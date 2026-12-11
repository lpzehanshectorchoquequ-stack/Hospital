# Proyecto final: demanda y triaje en urgencias hospitalarias

## Introducción y objetivo

El equipo estudia patrones de demanda y triaje como apoyo exploratorio a la planificación del Hospital Obrero N.º 1 de La Paz. El objetivo original era estudiar la espera hasta primera atención. El CSV disponible no contiene ingreso e inicio de atención; no permite calcular minutos de espera ni probar una mejora operativa.

La entrega actual describe demanda, explora clasificación del triaje registrado y reproduce agrupamiento en una fuente española separada. La aplicación local y el piloto siguen siendo propuestas que requieren datos del servicio y validación asistencial.

## Metodología CRISP-DM y responsabilidades

| Fase | Responsable original | Implementación vigente |
|---|---|---|
| Comprensión del negocio y despliegue | Marco Antonio Calderón Rojas | Narrativa del notebook general y esta síntesis |
| Comprensión de datos y gráficos | Nazareth Constantina Padilla Caceres | src/data_understanding.py |
| Preparación | Daner Kathlen Lenny Escalante Sirpa | src/data_preparation.py |
| Modelado | Hans Héctor Choque Quenta | src/modeling.py y método de clusterización del equipo |
| Evaluación y verificación | Dilan Jose Paco Garcia | src/model_evaluation.py, src/audit_modeling.py y verificadores |

Se integran las ramas con merges, sin reescribir autores. El método original de clusterización se recuperó de una entrega anterior del equipo. El flujo unificado está en `notebooks/00_Proyecto_Final.ipynb`; los originales y sus registros de trabajo se conservan en `archive/` y `docs/historico/`.

## Datos y preparación

El CSV contiene 15.000 episodios con triaje, edad, sexo, hora y día. No hay nulos ni valores fuera de los criterios exploratorios aplicados. Se conservan 23 combinaciones repetidas después de la primera porque, sin identificador ni fecha completa, no prueban duplicación administrativa. La procedencia clínica, periodo y representatividad requieren confirmación. No se cuentan personas únicas ni se atribuye el CSV al Excel español sin evidencia.

La preparación crea hora numérica y el objetivo 1 para triajes 4–5, 0 para 1–3. El triaje queda fuera de las entradas. La matriz explícita de preparación usa Mujer y lunes como referencias fijas; los pipelines de clasificación conservan la codificación original de Hans y Dilan, ajustada en entrenamiento. No se comparan coeficientes de codificaciones distintas como si fueran columnas idénticas.

El Excel español tiene 1.048.575 filas originales y once columnas. Se excluyen 488 episodios por edad ausente y quedan 1.048.087 para agrupar. No se mezclan estas observaciones con el CSV. El Excel alcanza el máximo de filas de una hoja: no se acredita cobertura completa de su fuente.

## Resultados descriptivos

| Resultado | Numerador / denominador | Valor |
|---|---|---:|
| Métrica inicial: triaje 4–5 | 8.949 / 15.000 episodios con triaje válido | 59,66 % |
| Volumen diurno 06–18 h | 11.875 / 15.000 con hora válida | 79,17 % |
| Volumen nocturno 18–06 h | 3.125 / 15.000 con hora válida | 20,83 % |
| Triaje 4–5 dentro del día | 7.089 / 11.875 | 59,70 % |
| Triaje 4–5 dentro de la noche | 1.860 / 3.125 | 59,52 % |
| Pico 09–10 h | 1.236 / 15.000 | 8,24 % |

La mayor participación diurna en el volumen no implica una mayor composición de triajes 4–5: la diferencia entre turnos es descriptivamente de 0,18 puntos porcentuales. El pico es acumulado del archivo, no atenciones por día ni ocupación simultánea. Estos conteos no prueban saturación ni demoras.

## Clasificación y evaluación

Se usan las mismas 3.000 filas de prueba para la base, la logística y el árbol. Partición 80/20 estratificada, semilla 42; transformaciones aprendidas solo con las 12.000 filas de entrenamiento. La búsqueda de hiperparámetros utiliza validación cruzada de cinco particiones sobre entrenamiento. El umbral 0,5 no se ajusta con prueba.

Clase positiva 1 = triaje 4–5. Precision, recall y F1 siguientes se refieren a esa clase.

| Modelo | Accuracy | Precision | Recall | F1 | AUC |
|---|---:|---:|---:|---:|---:|
| Base mayoritaria | 0,5967 | 0,5967 | 1,0000 | 0,7474 | 0,5000 |
| Logística fija | 0,4933 | 0,5902 | 0,4933 | 0,5374 | 0,4973 |
| Árbol fijo | 0,5963 | 0,5972 | 0,9933 | 0,7460 | 0,4857 |
| Logística ajustada | 0,4957 | 0,5913 | 0,5011 | 0,5425 | 0,4981 |
| Árbol ajustado | 0,5967 | 0,5967 | 1,0000 | 0,7474 | 0,5154 |

Las matrices y ambos recalls se guardan en `results/evaluation/auditoria_hans.json`; la comparación está en `results/evaluation/comparacion_modelos.csv`. Se recalculan métricas desde probabilidades y se comprueban índices y etiquetas contra la fuente. La ejecución independiente de los modelos fijos de Dilan coincide con la de Hans.

Un FP es triaje real 1–3 predicho como 4–5; FN es el caso inverso. No todos los niveles 1–3 equivalen a casos críticos. El árbol ajustado predice clase 1 para todos al umbral usado y reconoce 0 de 1.210 episodios de clase 0. El AUC ligeramente superior a 0,5 no demuestra utilidad suficiente. **No se elige ningún clasificador para derivación individual.**

## Clusterización y perfiles

MiniBatchKMeans se entrena en 80.000 observaciones aleatorias del Excel español. Usa edad estandarizada, seno/coseno del horario estandarizados y sexo One-Hot ponderado 0,5. Triaje se utiliza después para describir perfiles, nunca como entrada ni para elegir k.

Se evalúan k=2–6. Se elige el mayor Silhouette en el espacio cíclico con grupos de al menos 5 % del entrenamiento. Resultado: seis grupos, Silhouette 0,3217142224, ARI entre ajustes 0,5376158859 y ARI al omitir sexo 0,8295797362. El ARI alternativo conserva también diferencias de max_iter del método original; no aísla solo el efecto de la semilla. Los perfiles son exploratorios y sensibles a la configuración; k=6 es el límite superior evaluado.

C4 tiene mediana de 21 años y predominio 18–24 h; aproximadamente 73,95 % de sus triajes válidos son 4–5. En C5, con mediana de 73 años y predominio 00–06 h, la proporción es 36,12 %. La diferencia es 37,8 puntos porcentuales. Las medianas describen grupos y no son reglas para pacientes individuales.

El volumen de cada grupo se divide entre 1.048.087 episodios agrupados. La composición de triaje utiliza únicamente triajes válidos del grupo. Tras el filtro de edad hay 1.001.323 episodios con triaje válido y 46.764 con triaje no válido. K-means no recibe AUC de clasificación. Las dos fuentes no se suman ni se presentan como un mismo experimento.

## Visualización y narrativa

Las figuras están en `results/eda/`, `results/evaluation/` y `results/clustering/`. Los títulos describen el hallazgo, las etiquetas mantienen numerador y denominador, y los porcentajes de composición se separan de los de volumen. Se usa proximidad entre etiquetas y datos, semejanza de color dentro de cada serie y continuidad temporal para orientar la lectura. Se conserva la línea base en las comparaciones y no se ocultan los errores de clase 0.

## Aplicación propuesta y conclusión

Se elige el análisis descriptivo para priorizar qué franjas validar con el servicio, comenzando por estudiar el pico 09–10 h sin fijar de antemano un horario de piloto. Los perfiles españoles aportan un antecedente para investigar patrones locales, sin transferirlos automáticamente a Bolivia.

Antes de un piloto: confirmar procedencia y significado de la hora, registrar ingreso e inicio de atención, medir la línea base, acordar elegibilidad y reevaluación, y documentar dotación, volumen y ocupación. Comparar periodos equivalentes por días, franjas y triaje.

Indicadores propuestos: media, mediana y percentil 90 de espera; atendidos elegibles / elegibles de la franja; espera de niveles 1–3 por nivel, reevaluaciones e incidencias. Las metas y límites se acuerdan por escrito después de medir la línea base y antes de comenzar. No se inventan reducciones de espera ni porcentajes de médicos adicionales. El piloto no está implementado.

## Reproducibilidad y límites de entrega

El README contiene instalación y ejecución. `requirements.txt` fija las dependencias del entorno validado con Python 3.12. Cada notebook se ejecuta desde kernel nuevo y el general concilia cifras. El Excel es una entrada externa con huella documentada; no se afirma que la clonación por sí sola lo incluya. Se publican agregados, no las filas del Excel ni sus asignaciones individuales.

La procedencia del CSV, la disponibilidad externa y licencia del Excel, la falta de identificadores para independencia por persona, la ausencia de variables clínicas y espera y la falta de validación externa limitan las conclusiones. El PDF final y el deck final quedan para la siguiente etapa; la presentación histórica no sustituye ninguno de ellos.
