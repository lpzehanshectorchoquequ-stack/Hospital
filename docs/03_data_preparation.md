# Preparación — Kathlen

Se conserva `src/data_preparation.py`, adaptando las rutas a `data/raw/` y `data/processed/`. Se validan esquema, nulos, tipos, rangos y categorías, sin borrar episodios del CSV verificado. Se conservan 23 combinaciones repetidas por falta de evidencia de duplicación administrativa.

La entrada al pipeline tiene Edad, Hora_num, Sexo y Día. Objetivo 1 = triaje 4–5; triaje no entra como predictor. La matriz explícita de referencia Mujer/lunes permanece como salida documental. Los pipelines ajustan codificación y escalado solo en entrenamiento. La comprobación de entradas de Kathlen con Hans está activa en las pruebas.

Notebook: `notebooks/03_Data_Preparation.ipynb`. El texto original y los registros de rama se conservan en `historico/fases_originales/`. El formato del informe PDF se prepara después.
