# Pull request hacia develop

Base: `develop`. Comparar: `feat/data-preparation`.

## Título

`feat: preparar episodios de triaje sin filtrar el objetivo`

## Descripción

Fase 3 de CRISP-DM, preparación de datos (Kathlen), después de Nazareth (`61498b9`) y Marco (`61f5592`).

- CSV de 15.000 episodios. 0 vacíos. Edad 0–89. Se conservan 23 filas idénticas. No se imputa.
- Objetivo 1 = triaje 4 o 5: 8.949 (59,66 %). Objetivo 0: 6.051.
- El triaje no entra en X. Edad y hora sin escalar aquí.
- `entradas_modelo.csv` para el pipeline. `X_triaje.csv` con referencia Mujer y lunes.
- Reproduce los conteos día/noche de Nazareth. No mezcla el Excel español.
- Textos para el informe en `docs/texto_informe_03.md`. Diapositiva en `presentacion/Diapositiva_preparacion_Kathlen.pptx`.

Comprobación:

```bat
py -3 -m pip install -r requirements-preparacion.txt
py -3 -m unittest tests\test_data_preparation.py
py -3 src\data_preparation.py
```
