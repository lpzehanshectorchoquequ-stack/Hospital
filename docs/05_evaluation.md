# Evaluación de modelos de triaje — Dilan

Fase 5 de CRISP-DM. Rama: `feat/model-evaluation`.

## Procedencia y autoría

Se conserva el historial original de Nazareth y demás autores desde `f7be40c2f59e1dd756c94c9e977f4905d343e612`. Se toman como referencia los bloques de métricas, matriz y ROC de `03_Modelo_Regresion_Logistica_Triaje.ipynb` y `analisis_triaje_regresion_logistica.py`. La evaluación modular, pruebas y comparación base constituyen este aporte. Los archivos originales no se modifican.

## Reproducción

Desde la raíz del repositorio, instalar `requirements-evaluation.txt` y ejecutar:

```powershell
python -m pip install -r requirements-evaluation.txt
python -m unittest discover -s tests -p test_model_evaluation.py
python -m src.run_evaluation
```

El notebook `notebooks/05_Model_Evaluation.ipynb` utiliza esos mismos módulos.

## Diseño

CSV original: 15.000 episodios. Train/test estratificado 80/20, semilla 42. Ambos modelos y la base reciben exactamente las mismas 3.000 filas de test. El triaje queda fuera de las entradas. Edad, hora, sexo y día son los predictores; el escalado y codificación se ajustan solo con train dentro de pipelines. Los hiperparámetros y el umbral 0,5 se fijan antes de evaluar test; no se seleccionan usando test. Este experimento no replica la búsqueda de hiperparámetros original ni utiliza el Excel del modelado colaborativo.

Clase 0 = triaje 1–3; clase 1 = triaje 4–5. Matrices: filas reales, columnas predichas, orden [0,1]. Precision/recall/F1 de la tabla corresponden a clase 1; el JSON también incluye clase 0.

| Modelo | Accuracy | Precision | Recall | F1 | AUC | Recall clase 0 |
|---|---:|---:|---:|---:|---:|---:|
| base_mayoritaria | 0.5967 | 0.5967 | 1.0000 | 0.7474 | 0.5000 | 0.0000 |
| regresion_logistica | 0.4933 | 0.5902 | 0.4933 | 0.5374 | 0.4973 | 0.4934 |
| arbol_decision | 0.5963 | 0.5972 | 0.9933 | 0.7460 | 0.4857 | 0.0091 |

## Errores y conclusión

FP significa triaje real 1–3 predicho como 4–5; FN significa el caso inverso. No todos los niveles 1–3 equivalen a casos críticos. La base acierta 59,67% por predecir siempre clase 1 y no reconoce ningún caso clase 0. Ningún modelo supera la accuracy de la base; AUC está próxima a 0,5. Estos resultados no respaldan una derivación automática a Fast-Track ni demuestran reducción de esperas.

No se han medido tiempos de espera, costos ni resultados asistenciales. Falta verificar la procedencia clínica del CSV, validar en otra muestra y acordar con el equipo una fuente única: la rama de modelado colaborativa espera un Excel diferente. No se calculan intervalos de confianza en esta entrega. No hay identificadores de paciente para verificar independencia por persona. Las filas repetidas se conservan como episodios potencialmente distintos.

## Verificaciones

Cinco pruebas unitarias ejecutadas: conteos manuales, predicciones perfectas/invertidas, clasificador constante, una sola clase y entradas inválidas. El script de evaluación se ejecutó correctamente. `reports/evaluation/metrics.json` registra versiones, hash del dataset, hash de índices de test y parámetros. Solo se publican métricas agregadas nuevas.

## Integración pendiente

No existía `develop` remota al revisar. La base `develop` es únicamente local y apunta al commit original; el administrador debe integrar el historial y crear la rama remota antes del PR. No fusionar con `main`.
