## Aporte de Dilan Jose Paco Garcia — evaluación CRISP-DM

Comprueba las mismas 3.000 filas de prueba y recalcula accuracy, precision, recall, F1, AUC y matrices de cinco variantes publicadas por Hans. Conserva la base mayoritaria y reproduce por separado los modelos fijos.

La decisión es no recomendar clasificadores para derivación individual. El árbol ajustado obtiene AUC 0,5154 pero reconoce 0 de 1.210 episodios de triaje 1–3 con umbral 0,5. Se propone usar el análisis descriptivo como apoyo exploratorio a la planificación.

Incluye sección autónoma de evaluación en ambas copias del notebook general, notebook propio ejecutado, informe de evaluación, auditoría agregada y contenido de diapositiva con guion oral. Se conserva el contenido y la autoría del equipo.

## Validación

- Cinco pruebas unitarias aprobadas y evaluación fija reproducida.
- Auditoría de filas, etiquetas y todas las métricas de cinco modelos: coincide con Hans.
- Notebook de evaluación ejecutado desde kernel limpio: cero errores.
- Ambas copias del notebook general recorridas hasta el final: diez errores históricos por copia; cero errores en la sección de Dilan. Se registran sin ocultarlos.
- Revisión textual del PPTX existente y conciliación con la guía: persisten cifras y afirmaciones históricas que deben corregirse al integrar.

## Pendientes del equipo

Integrar ramas y corregir las celdas históricas que dependen de variables no inicializadas. Marco debe incorporar la diapositiva y conciliar la guía. Kathlen necesita el informe editable y formato V3-0 para integrar el texto. Hans debe aportar el Excel y script de K-means. Estos pendientes impiden certificar una ejecución limpia y coherencia de la entrega grupal final; no impiden verificar los clasificadores del CSV.
