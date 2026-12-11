# Evaluación y verificación general — Dilan Jose Paco Garcia

Fase 5 de CRISP-DM. Rama: `feat/model-evaluation`. Revisión: 11 de diciembre de 2026.

## Diseño comprobado

CSV de 15.000 episodios. Entrenamiento: 12.000; prueba: las mismas 3.000 filas para todos los clasificadores y la base. Separación estratificada, semilla 42. Se comprobó el orden de las filas y sus etiquetas contra el CSV. Huella de prueba: `c612a2ca2cd240a644fc58b9a40f537fcd0fa868e7ae0ffa71edb4cf38e4d2b8`.

Clase positiva 1 = triaje 4–5; clase 0 = triaje 1–3. Edad, hora, sexo y día son entradas; el triaje no es predictor. Escalado y codificación se ajustan solo con entrenamiento dentro del pipeline. Umbral fijo 0,5. Hans eligió los hiperparámetros ajustados mediante validación cruzada en entrenamiento, no con prueba. Se conserva su autoría; esta entrega recalcula sus predicciones y reproduce por separado los modelos fijos.

## Resultados en prueba

Precision, recall y F1 corresponden a clase 1. Matrices: filas reales, columnas predichas, orden [0,1].

| Modelo | Accuracy | Precision | Recall | F1 | AUC | Matriz [[VN,FP],[FN,VP]] |
|---|---:|---:|---:|---:|---:|---|
| base_mayoritaria | 0.5967 | 0.5967 | 1.0000 | 0.7474 | 0.5000 | [[0, 1210], [0, 1790]] |
| logistica_fija | 0.4933 | 0.5902 | 0.4933 | 0.5374 | 0.4973 | [[597, 613], [907, 883]] |
| arbol_fijo | 0.5963 | 0.5972 | 0.9933 | 0.7460 | 0.4857 | [[11, 1199], [12, 1778]] |
| logistica_ajustada | 0.4957 | 0.5913 | 0.5011 | 0.5425 | 0.4981 | [[590, 620], [893, 897]] |
| arbol_ajustado | 0.5967 | 0.5967 | 1.0000 | 0.7474 | 0.5154 | [[0, 1210], [0, 1790]] |

## Diagnóstico y decisión

Las etiquetas corresponden al CSV y las probabilidades a la clase 1. La auditoría reproduce accuracy, precision, recall, F1, AUC y matrices de los cinco modelos publicados por Hans (commit `78c1bec22abff0d4263d2338e691ac6cdb048a4f`). No se invirtieron etiquetas, probabilidades ni resultados para subir AUC. La ejecución propia de los tres modelos fijos coincide con Hans.

No se elige ningún clasificador para derivación individual. El árbol ajustado obtiene AUC 0,5154, pero a umbral 0,5 predice clase 1 en todos los episodios y reconoce 0 de los 1.210 episodios de clase 0. La base mayoritaria obtiene exactamente la misma accuracy, 59,67 %. La logística ajustada tampoco aporta una mejora suficiente. Un AUC ligeramente superior a 0,5 no acredita utilidad operativa.

Se elige el análisis descriptivo por hora y triaje para orientar las franjas que deben estudiarse. K-means es un agrupamiento sobre otra población y no tiene AUC de clasificación. No se midieron tiempos de espera ni beneficios de un piloto.

FP = episodio real de triaje 1–3 clasificado como 4–5. FN = episodio real de triaje 4–5 clasificado como 1–3. Los FP merecen especial atención si se propusiera derivar a un circuito de menor prioridad; estos resultados no justifican tal uso. Los niveles 1–3 no equivalen todos a pacientes críticos.

## Comprobaciones

- Cinco pruebas unitarias del evaluador aprobadas.
- Ejecución de `python -m src.run_evaluation` y conciliación con los resultados fijos de Hans.
- Auditoría independiente de las mismas 3.000 filas y de las métricas de cinco modelos.
- Notebook propio ejecutado desde un kernel limpio, sin errores.
- Las dos copias del notebook general se recorrieron hasta el final con errores permitidos para registrar todos los fallos. La sección autónoma de Dilan funciona; los errores históricos se detallan en `reports/evaluation/verificacion_notebooks.json`. No se certifica ejecución limpia del notebook general.

## Coherencia documental e integración pendiente

La guía conserva resultados históricos distintos: logística 49,37 % frente a 49,33 % reproducido y matrices [[596,614],[905,885]] frente a [[597,613],[907,883]]. Para el árbol, [[19,1191],[20,1770]] frente a [[11,1199],[12,1778]]. También afirma predominio diurno superior al 62 %, mientras Nazareth verifica 59,70 % dentro del turno diurno. Deben sustituirse esas cifras en los bloques de sus responsables.

No se encontró informe editable ni formato V3-0. El texto de esta entrega queda listo para que Kathlen lo integre. Marco debe incorporar `docs/diapositiva_evaluacion_Dilan.md` en la presentación final y conciliar la guía. No se modifica su presentación completa.

Actualización de clusterización: se recuperó el script original y se localizó el Excel en los materiales del equipo. La reproducción desde cero coincide con los resultados históricos; véase `docs/CLUSTERIZACION_REPRODUCIBLE.md`. Las ramas de datos, preparación, modelado y negocio aún requieren integración del equipo antes de la comprobación final general.

## Reproducción

```powershell
python -m pip install -r requirements-evaluation.txt
python -m unittest discover -s tests -p test_model_evaluation.py
python -m src.run_evaluation
# Obtener ambos archivos del commit de Hans indicado arriba:
git show 78c1bec:reports/modeling/metricas.json > hans_metricas.json
git show 78c1bec:reports/modeling/predicciones_test.csv > hans_predicciones.csv
python -m src.audit_modeling --report hans_metricas.json --predictions hans_predicciones.csv
```

Para notebooks: instalar `requirements-evaluation-notebooks.txt`, elegir el kernel de Python del entorno y ejecutar desde la raíz. La auditoría recalcula predicciones publicadas; no repite la búsqueda CV. No se añaden predicciones individuales al repositorio en esta entrega, solo agregados.

## Autoría y alcance

Se conserva el historial y el contenido de otros integrantes. Solo se añade la sección de Dilan a las dos copias del notebook general. Las salidas previas de otros autores no se presentan como verificadas. No se dispone de identificadores para comprobar independencia por persona ni de procedencia clínica acreditada del CSV. No se midió validación externa.
