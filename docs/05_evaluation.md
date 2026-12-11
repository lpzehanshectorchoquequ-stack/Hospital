# Evaluación — Dilan Jose Paco Garcia

La integración ejecuta los modelos de Hans y el evaluador independiente de Dilan sobre las mismas 3.000 filas de prueba. Se comprueban sus índices, etiquetas, accuracy, precision, recall, F1, AUC y matrices. Las transformaciones y búsquedas se ajustan solo con entrenamiento.

Clase positiva 1 = triaje 4–5; clase 0 = triaje 1–3. Matrices: filas reales, columnas predichas [0,1]. FP es episodio 1–3 predicho como 4–5; FN es el inverso. Los niveles 1–3 no equivalen todos a casos críticos.

Logística fija: accuracy 0,4933 y AUC 0,4973; árbol fijo: 0,5963 y 0,4857; base: 0,5967 y 0,5000. Árbol ajustado: AUC 0,5154, pero reconoce 0 de 1.210 episodios de clase 0 al umbral 0,5. No se recomienda un clasificador para derivación individual.

Tabla completa, matrices y ambas clases: `results/evaluation/auditoria_hans.json` y `comparacion_modelos.csv`. Explicación: `METRICAS_Y_RESULTADOS.md`. El notebook general vigente sustituye las copias históricas que dependían de variables sin inicializar; sus fallos anteriores quedan conservados en el archivo histórico, no como estado vigente.
