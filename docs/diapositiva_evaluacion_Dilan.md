# Evaluación: ningún clasificador justifica la derivación individual

**CSV de 15.000 episodios · mismas 3.000 filas de prueba · clase positiva: triaje 4–5**

| Modelo | Accuracy | Precision | Recall | F1 | AUC |
|---|---:|---:|---:|---:|---:|
| Logística fija | 49,33 % | 59,02 % | 49,33 % | 53,74 % | 0,4973 |
| Árbol fijo | 59,63 % | 59,72 % | 99,33 % | 74,60 % | 0,4857 |
| Árbol ajustado con entrenamiento | 59,67 % | 59,67 % | 100,00 % | 74,74 % | 0,5154 |

**Decisión:** usar el análisis descriptivo para orientar qué franjas estudiar. Los clasificadores no respaldan la derivación individual a Fast-Track.

El árbol ajustado reconoce **0 de 1.210 episodios de triaje 1–3** al umbral 0,5. Un AUC ligeramente mayor que 0,5 no demuestra utilidad suficiente.

Fuente: evaluación reproducible de Dilan y auditoría de las predicciones de Hans. Precision, recall y F1 corresponden a clase 1. La base mayoritaria (accuracy 59,67 %, AUC 0,5000) permanece en código e informe. K-means se evalúa aparte como agrupamiento de otra población.

## Guion oral (aproximadamente un minuto)

“Mi parte fue comparar los modelos usando exactamente los mismos tres mil episodios de prueba. Consideramos positiva la clase de triajes cuatro y cinco. Revisé las etiquetas, las probabilidades y que las transformaciones se aprendieran solo con entrenamiento. La logística y el árbol fijo tienen AUC cercano o inferior a cero coma cinco. El árbol ajustado alcanza cero coma cinco uno cinco cuatro, pero con el umbral usado no reconoce ningún episodio de triaje uno a tres. Por eso no elegimos un clasificador para derivar pacientes. Elegimos el análisis descriptivo como apoyo exploratorio a la planificación. No medimos reducción de espera y el piloto sigue siendo una propuesta.”

## Integración para Marco

Reemplazar el bloque de evaluación existente con este contenido, sin aumentar automáticamente el número de diapositivas. No presentar la logística fija y el árbol ajustado como un mismo experimento sin indicar el ajuste. No atribuir AUC al agrupamiento. El informe conserva la tabla completa y todas las matrices.
