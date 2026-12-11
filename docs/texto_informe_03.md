# Textos para el informe — Kathlen (preparación) e integración de Nazareth

Estos bloques son para el informe del equipo. No inventan el formato V3-0: ese formato no está en el repositorio. Cuando exista la plantilla, se pegan sin cambiar las cifras. Marco ya dejó el objetivo y la portada en `feat/business-guide` (`61f5592`).

## Portada y objetivo (Marco, referencia)

- Título: Análisis de demanda y clasificación por triaje en urgencias hospitalarias.
- Caso: Hospital Obrero N.º 1 de La Paz, Caja Nacional de Salud.
- Docente: Ing. Enrique Alejandro Laurel Cossio.
- Integrantes: Marco Antonio Calderón Rojas, Nazareth Constantina Padilla Caceres, Dilan Jose Paco Garcia, Daner Kathlen Lenny Escalante Sirpa y Hans Héctor Choque Quenta.
- Objetivo inicial: medir y predecir la espera hasta la primera atención. El CSV no trae esas marcas temporales. El alcance actual describe la demanda por triaje y horario y explora la clasificación del triaje registrado.

## Comprensión de los datos (texto de Nazareth, 10 dic 2026)

Se analizaron 15.000 episodios de un CSV de trabajo con cinco variables. Una fila se interpreta como episodio, sin posibilidad de contar personas únicas. El archivo no contiene identificador, fecha completa ni tiempos de espera. Su origen clínico, periodo y representatividad deben confirmarse antes de extrapolar al hospital. Triaje es ordinal (1–5), edad se registra en años, sexo es categórico, hora utiliza HH:MM y día identifica el día de semana.

La métrica inicial se calculó como episodios con triaje 4–5 divididos entre episodios con triaje válido: (5.956 + 2.993) / 15.000 × 100 = **59,66 %**. No hay nulos ni valores fuera de los criterios exploratorios documentados. Se conservaron 23 combinaciones repetidas después de la primera aparición, pues sin identificador no prueban duplicados administrativos.

Se definió día como [06:00,18:00) y noche como [18:00,06:00). El día concentra 11.875/15.000 = **79,17 %** de los episodios y la noche 3.125/15.000 = **20,83 %**. El porcentaje de triajes 4–5 dentro de cada turno es 7.089/11.875 = **59,70 %** de día y 1.860/3.125 = **59,52 %** de noche. El máximo horario es [09:00,10:00), con 1.236/15.000 = **8,24 %**. Estos resultados describen el CSV; no miden espera ni saturan el Hospital Obrero.

Fuente: `docs/02_data_understanding_actualizacion.md` en `feat/data-understanding` (`61498b9`).

## Preparación de los datos (Kathlen)

La fuente de esta fase es el mismo CSV de 15.000 episodios. En esta rama, `data/raw/dataset_hospital_obredo_triaje.csv` y `dataset_hospital_obredo_triaje.csv` tienen los mismos valores. El hash de bytes puede cambiar con los finales de línea; los conteos no.

No hay valores vacíos. El triaje está entre 1 y 5, la edad entre 0 y 89 años, la hora en HH:MM, y el sexo y el día dentro de sus categorías. No se elimina ninguna fila y no se imputa. Hay 23 filas idénticas a una fila anterior; se conservan.

La hora pasa a un entero de 0 a 23. El objetivo vale 0 si el triaje es 1, 2 o 3 (6.051; 40,34 %) y 1 si es 4 o 5 (8.949; 59,66 %). El nivel de triaje no entra como predictor. La edad y la hora no se escalan aquí: el escalado y las variables indicadoras se aprenden solo con el entrenamiento. En `X_triaje.csv`, mujer y lunes son la referencia.

Esta preparación no limpia tildes inexistentes ni imputa edades: en el CSV de trabajo no hace falta. El Excel español de Hans es otra población y no se mezcla con estas salidas.
