# Modelado — Hans

Se integra `src/modeling.py` conservando la metodología y adaptando rutas. Regresión logística y árbol usan `data/raw/dataset_hospital_obredo_triaje.csv`; salidas agregadas en `results/modeling/`. Partición 80/20 estratificada, semilla 42; mismas 3.000 filas de prueba que Dilan.

La selección adicional de hiperparámetros usa validación cruzada de cinco particiones solo sobre entrenamiento. El triaje no entra como predictor. El escalado y One-Hot se aprenden dentro del pipeline. La base mayoritaria permanece.

K-means se reproduce por separado con `src/cluster_urgencias.py` y el Excel original recuperado: 80.000 filas de entrenamiento, seis grupos, Silhouette 0,3217. No usa el CSV ni recibe AUC.

Resultados y decisión: `PROYECTO.md`. Detalle: notebooks 04 y 06. El documento original se conserva en `historico/fases_originales/`.
