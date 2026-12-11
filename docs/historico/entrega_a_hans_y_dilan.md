# Entrega de Kathlen para Hans y Dilan

Fecha: 10 de diciembre de 2026. Rama: `feat/data-preparation`.

## Para Hans

Archivos:

- `src/data_preparation.py`
- `data/procesado/entradas_modelo.csv` — Edad, Hora_num, Sexo, Día, sin escalar y sin codificar
- `data/procesado/y_triaje.csv` — Objetivo_Triaje_45
- `data/procesado/X_triaje.csv` — referencia fija Mujer y lunes (documentación del formato)
- `data/procesado/episodios_preparados.csv`

Reglas:

1. Fuente: CSV de 15.000 episodios. No es el Excel español.
2. El nivel de triaje no entra como predictor.
3. No uses la edad ya escalada de un archivo único: el escalado se aprende solo con entrenamiento.
4. El objetivo vale 1 en triaje 4 o 5 (8.949) y 0 en 1–3 (6.051).

## Para Dilan

Reglas aplicadas:

1. 0 vacíos; edad 0–89; hora HH:MM; triaje 1–5.
2. 23 filas idénticas conservadas; no se borra ninguna fila; no se imputa.
3. Partición y escalado no se fijan aquí. Si usas pipelines, ajústalos solo con train.
4. Las mismas 15.000 filas que Nazareth midió: 59,66 % de triaje 4–5; día 11.875; noche 3.125.

## Comprobación

```bat
py -3 -m pip install -r requirements-preparacion.txt
py -3 -m unittest tests\test_data_preparation.py
py -3 src\data_preparation.py
```
