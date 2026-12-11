# Datos originales y preparados

`raw/dataset_hospital_obredo_triaje.csv` es la única copia de entrada del CSV de 15.000 episodios. Las copias anteriores se comprobaron iguales por valores antes de retirar las ubicaciones duplicadas. Se conservan las 23 combinaciones repetidas como episodios potencialmente distintos.

`processed/` contiene las salidas de `python -m src.data_preparation`. El triaje no entra como predictor; las variables sin escalar se utilizan en los pipelines.

El Excel español no se incluye en Git. Colocarlo en `raw/urgencias-hospitalarias-atendidas-20252026.xlsx` o indicarlo con `URGENCIAS_XLSX`. SHA-256 del experimento: `c390a996e4595ec04146a9ed676ddf7365e9bc48ac5272c909a9fd85d13223ea`.

La procedencia clínica, el periodo y la representatividad del CSV requieren confirmación. No se presume una relación de muestreo con el Excel ni se mezclan resultados.
