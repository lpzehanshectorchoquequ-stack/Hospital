# Clusterización reproducible del experimento original

## Qué se recuperó y qué se conserva

Se recuperó `cluster_urgencias.py` de la entrega original del equipo de noviembre de 2026 y se contrastó con el Excel disponible en los materiales del proyecto. Se conserva el experimento documentado por Hans: MiniBatchKMeans, 80.000 filas para entrenamiento, k=2–6 y representación cíclica del horario. No se sustituye por el CSV de 15.000 episodios ni se atribuyen los registros españoles al Hospital Obrero.

La integración elimina las rutas personales del notebook y la carga automática de cachés, permite indicar entrada y salida, añade validaciones y registra huellas, entorno y comprobaciones. La autoría del método original del equipo se conserva; Dilan realiza la recuperación y verificación.

## Entrada necesaria

Archivo: `urgencias-hospitalarias-atendidas-20252026.xlsx`.

SHA-256: `c390a996e4595ec04146a9ed676ddf7365e9bc48ac5272c909a9fd85d13223ea`.

Tamaño: 53.781.063 bytes. Once columnas esperadas: fecha de atención, día de semana, hora, triaje, zona básica de salud, ámbito de procedencia, hospital, área, provincia, edad y sexo. La procedencia española se conserva según los materiales originales del equipo; no se ha acreditado aquí un enlace público de descarga ni una licencia de redistribución.

El archivo original se usa como entrada local, sin modificarlo ni incluir sus filas en los resultados publicados. Para reproducir en otro equipo se debe proporcionar ese mismo Excel o una fuente cuya estructura y población estén documentadas. Una huella no sustituye la disponibilidad de los datos.

## Ejecutar

Desde la raíz del repositorio, en el entorno Python del proyecto:

```powershell
python -m src.cluster_urgencias --data "RUTA_AL_EXCEL.xlsx" --out reports/clustering
```

Para ejecutar el notebook, definir la entrada y seleccionar el kernel Python del entorno:

```powershell
$env:URGENCIAS_XLSX = 'RUTA_AL_EXCEL.xlsx'
python -m src.verify_clustering
```

Si el kernel tiene otro nombre, utilizar `--kernel NOMBRE`. También se puede abrir `Clusterizacion_Urgencias_Hospitalarias.ipynb` y ejecutar todas las celdas. El destino predeterminado de entrada es `data/urgencias-hospitalarias-atendidas-20252026.xlsx`. El notebook tarda varios minutos porque lee la hoja y vuelve a entrenar sin cargar resultados previos.

Esta etapa utiliza numpy, pandas, scikit-learn, matplotlib, openpyxl y joblib; la verificación del notebook utiliza nbformat, nbclient e ipykernel. Las versiones exactas ejecutadas quedan en `Resultados.json`. La consolidación del archivo de dependencias y del README se reserva para la siguiente etapa solicitada.

## Resultados reproducidos desde el Excel

| Indicador | Resultado |
|---|---:|
| Filas originales | 1.048.575 |
| Filas válidas para agrupar | 1.048.087 |
| Excluidas por edad ausente | 488 |
| Filas de entrenamiento | 80.000 |
| Muestra para Silhouette | 2.500 |
| Grupos elegidos | 6 |
| Silhouette | 0,3217142224 |
| ARI del ajuste alternativo | 0,5376158859 |
| ARI sin sexo | 0,8295797362 |

Se reprodujeron exactamente los indicadores históricos. Son perfiles exploratorios: el ARI del ajuste alternativo evidencia sensibilidad y k=6 es el límite superior ensayado. Ninguna métrica acredita por sí sola utilidad clínica.

## Explicación de resultados

El perfil C4 tiene mediana de 21 años y predominio de atención entre 18–24 h; su proporción de triaje 4–5 es aproximadamente 73,95 %. C5 tiene mediana de 73 años y predominio entre 00–06 h, con aproximadamente 36,12 %. La diferencia es 37,8 puntos porcentuales. Las edades son medianas de grupo, no filtros ni reglas individuales.

El porcentaje de volumen se divide entre todos los episodios válidos para agrupar. La proporción de triajes 4–5 se divide entre los triajes válidos dentro del grupo. Los 46.764 triajes inválidos de la población agrupada no se usan en ese segundo denominador. En conjunto quedan 1.001.323 episodios con triaje válido; no se confunde esa población con los 1.001.766 del conteo previo sin filtro de edad.

La representación horaria cíclica mantiene próximos los extremos del reloj. Se selecciona dentro del espacio cíclico; no se mezclan sus distancias con las del diagnóstico lineal. Triaje y fecha no definen los grupos. Se conserva el filtro de fecha válida del método original.

## Salidas y verificaciones

- `Perfiles_Clusters.csv`: perfiles y sus denominadores.
- `Seleccion_Clusters.csv`: candidatos, Silhouette, inercia y tamaño del grupo mínimo.
- `Auditoria.json`: esquema, filtros, nulos y muestreo.
- `Resultados.json`: configuración, versiones, métricas y huellas de entrada, código, entrenamiento y etiquetas.
- `graficos/`: tres figuras generadas por el código.
- `verificacion_notebook.json`: ejecución completa desde kernel limpio, sin caché.
- `reproduccion_original.json`: comparación con la entrega histórica y entre las dos ejecuciones nuevas.

El modelo joblib guarda el estimador y las transformaciones; no incluye el DataFrame clínico ni las asignaciones individuales. No se necesita cargarlo para validar los resultados y no se distribuye en el paquete de resultados agregados. Las pruebas verifican entrada ausente, esquema inválido, conciliación de perfiles y que cambiar solo el triaje no cambie los grupos.

## Alcance de esta entrega

Se completa la reproducción de clusterización y la explicación de métricas. No se modifica `main`, no se reorganiza el repositorio ni se certifica todavía el notebook general del equipo. La explicación conjunta está en `docs/METRICAS_Y_RESULTADOS.md`. Los hallazgos solo orientan qué patrones estudiar con datos locales: no se midieron esperas ni efectos operativos.
