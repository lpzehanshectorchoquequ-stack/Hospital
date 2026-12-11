# Cómo interpretar las métricas del proyecto

## Dos experimentos separados

La clusterización utiliza el Excel español y crea perfiles por semejanza de edad, horario y sexo. La clasificación utiliza el CSV de 15.000 episodios y trata de predecir si el triaje registrado pertenece a 4–5. Sus poblaciones, objetivos y métricas son diferentes.

## Agrupamiento: Silhouette, inercia y ARI

| Métrica | Qué responde | Qué no demuestra |
|---|---|---|
| Silhouette | Si una observación está más cerca de su grupo que del grupo vecino; rango −1 a 1 | No es porcentaje de aciertos, gravedad clínica ni beneficio operativo |
| Inercia | Suma de distancias cuadradas a los centroides en el espacio de entrenamiento | Disminuye normalmente al aumentar k; por sí sola no justifica elegir más grupos ni comparar espacios distintos |
| ARI | Cuánto coinciden dos particiones sobre las mismas filas, corrigiendo coincidencia por azar | No compara con diagnósticos médicos ni verifica utilidad asistencial |

Silhouette se estima en una muestra fija de 2.500 filas de entrenamiento; no se presenta como evaluación externa. Se elige el mejor candidato cíclico entre k=2–6 que mantenga grupos de al menos 5 % del entrenamiento. Ese rango restringe la elección: k=6 puede indicar que conviene investigar más valores, sin afirmar que sea el óptimo universal.

El ARI entre el modelo elegido y el ajuste alternativo usa semilla 73. Se conserva la implementación original, donde el ajuste alternativo y el ajuste sin sexo usan max_iter=100, mientras la búsqueda principal usa max_iter=150. Por eso se informa como sensibilidad entre ajustes; no se atribuye toda diferencia exclusivamente a la semilla. ARI=1 significa particiones idénticas, alrededor de 0 indica coincidencia parecida a la esperada al azar y puede ser negativo.

## Porcentajes y edades de los perfiles

- Volumen del grupo: número de episodios del grupo / total de episodios válidos para agrupar × 100.
- Triaje 4–5 dentro del grupo: episodios con triaje 4–5 del grupo / episodios con triaje válido del mismo grupo × 100.
- Franja predominante: episodios del grupo en esa franja / todos los episodios del grupo × 100.
- Edad mediana: mitad de los episodios del grupo tiene una edad igual o inferior y mitad igual o superior. No es una regla individual ni un filtro para atender personas.

Los triajes ausentes o fuera de 1–5 pueden pertenecer a un grupo, pero no entran en el denominador de composición por triaje. Las diferencias entre proporciones se expresan en puntos porcentuales. La asociación descriptiva no demuestra causalidad.

## Clasificación: clase positiva y errores

Clase 1 (positiva) = triaje 4–5; clase 0 = triaje 1–3. No todos los niveles 1–3 corresponden a casos críticos. Matriz de confusión con filas reales y columnas predichas:

| | Predicción 0 | Predicción 1 |
|---|---:|---:|
| Real 0 | VN | FP |
| Real 1 | FN | VP |

Un FP es un episodio real de triaje 1–3 predicho como 4–5. Si se propusiera un circuito de menor prioridad, ese error requeriría atención especial. Un FN es el caso contrario. Estas etiquetas no prueban un desenlace clínico.

| Métrica | Cálculo o significado | Lectura necesaria |
|---|---|---|
| Accuracy | (VP+VN)/total | Puede parecer alta al predecir siempre la clase mayoritaria |
| Precision clase 1 | VP/(VP+FP) | Entre las predicciones 4–5, cuántas coinciden con la etiqueta registrada |
| Recall clase 1 | VP/(VP+FN) | De los episodios 4–5 reales, cuántos reconoce |
| F1 clase 1 | 2×precision×recall/(precision+recall) | Resume clase 1, sin mostrar por sí solo los fallos de clase 0 |
| Recall clase 0 | VN/(VN+FP) | Cuántos episodios 1–3 reconoce |
| Balanced accuracy | Media del recall de las dos clases | Expone el fracaso de un clasificador que ignora una clase |
| AUC-ROC | Capacidad de ordenar un positivo por encima de un negativo; los empates cuentan 0,5 | Usa probabilidades, no las decisiones de un solo umbral; cerca de 0,5 no acredita discriminación útil |

Las tasas sin denominador y AUC con una sola clase se registran como indefinidas. El evaluador usa zero_division=0 para precision/recall/F1 cuando no hay denominador, y conserva los soportes para interpretarlas. No se ocultan ni se cambian etiquetas o probabilidades para elevar AUC.

## Decisión respaldada por los resultados de clasificación

Los tres modelos fijos se evaluaron en las mismas 3.000 filas: base mayoritaria, accuracy 59,67 % y AUC 0,5000; logística, 49,33 % y 0,4973; árbol, 59,63 % y 0,4857. Las probabilidades corresponden siempre a clase 1. La preparación se aprende solo con entrenamiento. Los ajustes adicionales de Hans usan validación cruzada sobre entrenamiento.

El árbol ajustado alcanza AUC 0,5154, pero con umbral 0,5 predice clase 1 para todos y reconoce 0 de los 1.210 episodios de clase 0. No se elige un clasificador para derivación individual. La auditoría completa y las matrices están en `docs/05_evaluation.md` y `results/evaluation/auditoria_hans.json`.

El análisis descriptivo y los perfiles exploratorios pueden orientar qué horarios estudiar con datos locales. No se midieron esperas, reducción de congestión, necesidades de personal ni resultados de un piloto. Los modelos no sustituyen la valoración del servicio asistencial.
