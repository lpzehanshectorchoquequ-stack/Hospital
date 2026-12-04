# 03. Preparación de datos

Fase CRISP-DM: Data Preparation. Responsable: Kathlen. Rama: `feat/data-preparation`.

## Entrada

`data/dataset_hospital_obredo_triaje.csv`, con 15.000 episodios de triaje del Hospital Obrero N.º 1. Columnas originales: Nivel de triaje, Edad, Sexo, Hora y Día.

## Validación

- No hay valores vacíos.
- El nivel de triaje está entre 1 y 5.
- La edad está entre 0 y 89 años, dentro del rango aceptado de 0 a 120.
- La hora está en formato HH:MM y la hora numérica queda entre 0 y 23.
- Sexo solo tiene Mujer y Hombre. Día solo tiene lunes a domingo.
- Hay 23 filas repetidas exactas. Se conservan: el archivo no trae un identificador de paciente, así que una fila igual puede ser otro episodio.

## Variables que quedan para el modelado

- `Hora_num`: la hora de `Hora`, de 0 a 23.
- `Objetivo_Triaje_45`: 1 si el triaje es 4 o 5, y 0 si es 1, 2 o 3. En esta base son 8.949 casos (59,66%) y 6.051 casos (40,34%).
- Sexo y Día pasan a variables indicadoras. La referencia es Mujer y Lunes, para no repetir una categoría de más.
- `X_triaje.csv` lleva Edad, Hora_num y esas indicadoras. El nivel de triaje no entra ahí, porque de esa columna sale el objetivo.
- Edad y Hora_num se dejan sin escalar. Si el modelo necesita escala, se calcula solo con los datos de entrenamiento.

## Salidas

- `data/procesado/episodios_preparados.csv`
- `data/procesado/X_triaje.csv`
- `data/procesado/y_triaje.csv`
- `data/procesado/reporte_preparacion.txt`

## Cómo se vuelve a generar

Desde la carpeta `Hospital`:

```bat
py -3 -m pip install pandas
py -3 src\data_preparation.py
```
