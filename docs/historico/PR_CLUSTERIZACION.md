## Clusterización reproducible y explicación de métricas

El notebook dependía de un script ausente y de una ruta personal al Excel; además configuraba 1.000.000 de filas aunque sus salidas correspondían a 80.000. Se recupera el script original del equipo y se conserva el experimento comprobado por Hans, con entrada configurable y entrenamiento desde cero sin caché.

Se añade código de validación, huellas de entrada/código/entrenamiento/etiquetas, perfiles agregados, selección de k y figuras regeneradas. El notebook explica preparación, Silhouette, ARI, inercia, denominadores, hallazgos y límites. El evaluador supervisado recibe comentarios que aclaran sus métricas sin modificar resultados.

## Validación

- Lectura completa del Excel original y entrenamiento de 80.000 filas: reproduce exactamente seis grupos, Silhouette 0,3217142224, ARI 0,5376158859 y sensibilidad sin sexo 0,8295797362.
- Tres pruebas de clusterización: fuente ausente, esquema inválido e invariancia de las etiquetas al cambiar solo el triaje, con conciliación de perfiles.
- Cinco pruebas previas del evaluador supervisado conservadas.
- Comparación con los resultados históricos y segunda ejecución completa desde el notebook documentadas en reports/clustering.

## Alcance y dependencia de datos

El Excel español se mantiene como entrada externa configurable; su SHA-256 y esquema están documentados. No se publica el Excel, filas clínicas ni asignaciones individuales. Los datos españoles no se mezclan con el CSV de 15.000 episodios. K-means se evalúa como agrupamiento; no recibe AUC de clasificación. No se atribuyen efectos sobre espera o utilidad clínica.

Esta rama incluye el aporte previo de Dilan (PR #4). La organización general de carpetas, dependencias, README, integración en main, notebook general y PDF se reservan para las siguientes etapas solicitadas por el usuario.
