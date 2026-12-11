# Preparación de los datos — Kathlen

Fase 3 de CRISP-DM. Responsable: Daner Kathlen Lenny Escalante Sirpa. Rama: `feat/data-preparation`.

## A. Responsabilidad y alcance

Esta fase deja el archivo listo para entrenar, sin decidir el modelo y sin usar la respuesta como si fuera una variable de entrada. La unidad es el episodio: una fila con nivel de triaje, edad, sexo, hora y día. No hay un identificador de persona, así que 15.000 filas no se pueden leer como 15.000 pacientes distintos.

El trabajo de esta rama hace cuatro cosas:

- Inspecciona el CSV y rechaza la corrida si el esquema o los rangos no se cumplen.
- Construye la hora numérica y la variable objetivo.
- Codifica sexo y día con una categoría de referencia fija.
- Separa la matriz de entrada del nivel de triaje, para que el modelo no vea la respuesta.

No imputa valores, no borra filas, no parte la muestra en entrenamiento y prueba, y no escala edad ni hora. La partición y el escalado, si un modelo los necesita, corresponden al modelado y deben calcularse solo con el entrenamiento. Hacerlos aquí y guardar una sola matriz ya partida fijaría una decisión que no es de esta fase.

## B. Archivos originales y destino

Los archivos originales están en https://github.com/MarcariusHD/HOSPITAL-HOBRERO-Miner0S, commit `f7be40c2f59e1dd756c94c9e977f4905d343e612`. Esta rama no los modifica. Se creó desde `main` (`2696480`) porque `develop` todavía no existía. Esos originales quedaron después en `develop`, cuando se integró el historial, y siguen sin formar parte de `feat/data-preparation`.

| Archivo original | Enlace | Qué parte corresponde a esta fase | Acción en esta rama |
|---|---|---|---|
| `dataset_hospital_obredo_triaje.csv` | [Original](https://github.com/MarcariusHD/HOSPITAL-HOBRERO-Miner0S/blob/f7be40c2f59e1dd756c94c9e977f4905d343e612/dataset_hospital_obredo_triaje.csv) | Fuente. Cinco columnas: Nivel de triaje, Edad, Sexo, Hora y Día. | Copiar a `data/raw/dataset_hospital_obredo_triaje.csv` y leerlo sin alterar sus valores. |
| `analisis_triaje_optimizado.py` | [Original](https://github.com/MarcariusHD/HOSPITAL-HOBRERO-Miner0S/blob/f7be40c2f59e1dd756c94c9e977f4905d343e612/analisis_triaje_optimizado.py) | Arma indicadoras con `get_dummies` y `drop_first=True`, y parte entrenamiento y prueba dentro del mismo script de modelado. | Conservar como antecedente. No se edita. La partición no se copia a esta fase. |
| `analisis_triaje_regresion_logistica.py` | [Original](https://github.com/MarcariusHD/HOSPITAL-HOBRERO-Miner0S/blob/f7be40c2f59e1dd756c94c9e977f4905d343e612/analisis_triaje_regresion_logistica.py) | Define `Objetivo_Triaje_45` y codifica sexo y día en el mismo flujo que entrena. | Conservar como antecedente. La definición del objetivo se retoma; el entrenamiento no. |
| `build_complete_notebook.py` | [Original](https://github.com/MarcariusHD/HOSPITAL-HOBRERO-Miner0S/blob/f7be40c2f59e1dd756c94c9e977f4905d343e612/build_complete_notebook.py) | Genera un cuaderno que crea el objetivo, filtra nulos y aplica `get_dummies` con `drop_first=True`. | No se ejecuta ni se modifica. Sirve para ver cómo estaba mezclada la preparación con el modelado. |
| `generar_h3_03_notebook.py` | [Original](https://github.com/MarcariusHD/HOSPITAL-HOBRERO-Miner0S/blob/f7be40c2f59e1dd756c94c9e977f4905d343e612/generar_h3_03_notebook.py) | Misma mezcla: objetivo, indicadoras y `train_test_split` en un generador de cuadernos. | No se ejecuta ni se modifica. |
| `generar_notebook_triaje.py` | [Original](https://github.com/MarcariusHD/HOSPITAL-HOBRERO-Miner0S/blob/f7be40c2f59e1dd756c94c9e977f4905d343e612/generar_notebook_triaje.py) | Codifica `sexo` y `dia` y parte la muestra. Usa nombres de columna distintos de los del CSV de 15.000 filas. | No se usa como entrada. No se adapta a ciegas. |

Archivos de esta contribución, ya en la rama:

| Ruta | Qué guarda |
|---|---|
| `src/data_preparation.py` | Validación, objetivo, indicadoras y escritura de las salidas. |
| `notebooks/03_Data_Preparation.ipynb` | Llama a ese módulo desde la raíz del repositorio. |
| `data/raw/dataset_hospital_obredo_triaje.csv` | Copia de trabajo. 15.000 filas y las cinco columnas originales. |
| `data/processed/episodios_preparados.csv` | Filas originales más `Hora_num` y `Objetivo_Triaje_45`. |
| `data/processed/entradas_modelo.csv` | Edad, Hora_num, Sexo y Día, sin escalar y sin codificar. Es la entrada que debe ir al pipeline. |
| `data/processed/X_triaje.csv` | Misma información ya codificada. Referencia fija: Mujer y lunes. No incluye el nivel de triaje ni el objetivo. |
| `data/processed/y_triaje.csv` | Una columna, `Objetivo_Triaje_45`. |
| `data/processed/reporte_preparacion.txt` | Conteos de la corrida. |
| `docs/03_data_preparation.md` | Este documento. |
| `docs/texto_informe_03.md` | Texto de esta fase para pegar en el informe cuando esté el formato V3-0. No reemplaza el informe del equipo. |
| `tests/test_data_preparation.py` | Comprueba filas, rangos, objetivo, referencia y que la edad no esté escalada. |
| `presentacion/Diapositiva_preparacion_Kathlen.pptx` | Una lámina: controles, transformaciones y objetivo. |

No se publican identificadores de persona. El CSV no los trae. Las salidas repiten edad, sexo, hora y día, que ya estaban en la fuente, y no agregan nombre, documento ni diagnóstico.

## C. Git y GitHub

La rama es `feat/data-preparation`. El commit de la preparación es `16b0a12` («feat: preparar episodios de triaje del Hospital Obrero»), sobre `main`. Este documento entra en un commit `docs:` posterior, en la misma rama.

`develop` se creó después, en `f8521d3`, al integrar el historial del repositorio original. Esta rama no parte de ese `develop` y no está fusionada. Un pull request hacia `develop` mezclaría dos historias. No se abre desde aquí. Tampoco se reescribe la rama con un rebase ni con un push forzado.

Comandos usados para publicar, desde una copia del repositorio colaborativo y con la cuenta LennyKati:

```bat
git fetch origin
git checkout feat/data-preparation
git status
git add docs/03_data_preparation.md
git commit -m "docs: documentar la preparacion de datos y sus limites"
git push origin feat/data-preparation
```

`main` no se toca. El docente pidió que la versión que se entregue quede en `main`, y eso solo ocurre cuando el equipo integre las ramas.

## D. Desarrollo de la contribución

1. Se conserva el criterio ya usado en los generadores del repositorio original: el objetivo vale 1 si el nivel es 4 o 5, y 0 si es 1, 2 o 3.
2. Se conserva la codificación con `drop_first=True`, para no guardar una columna de más por cada categoría. La referencia queda fija: Mujer y lunes. No depende del orden alfabético de una corrida.
3. Se saca esa preparación del script que entrena. `src/data_preparation.py` no importa un modelo, no parte la muestra y no calcula métricas.
4. La hora `HH:MM` pasa a `Hora_num`, un entero de 0 a 23. Los minutos no se conservan en la matriz. Una llegada a las 15:26 y otra a las 15:01 quedan en la hora 15.
5. Los nombres de las indicadoras se escriben sin tilde: `Dia_Martes`, `Dia_Miercoles`, `Dia_Jueves`, `Dia_Viernes`, `Dia_Sabado`, `Dia_Domingo` y `Sexo_Hombre`. Las columnas originales conservan «Día».
6. Si falta una columna, hay un vacío, el triaje sale de 1 a 5, la edad sale de 0 a 120, la hora no tiene formato `HH:MM`, o el sexo o el día traen otra categoría, el script se detiene y no escribe las salidas.
7. Hay 23 pares de filas idénticas: 46 filas en total, 23 de ellas repetidas después de la primera. Se conservan. Sin identificador ni fecha completa, borrarlas podría eliminar un episodio distinto que coincide en las cinco columnas.

### Cómo se genera

Desde la raíz del repositorio, con la rama `feat/data-preparation`:

```bat
py -3 -m pip install pandas
py -3 src\data_preparation.py
```

El cuaderno `notebooks/03_Data_Preparation.ipynb` llama a las mismas funciones. Hay que ejecutarlo desde la raíz, o desde `notebooks/`, porque busca `src/` en la carpeta actual o en la anterior.

### Resultados de la corrida

SHA-256 de `data/raw/dataset_hospital_obredo_triaje.csv` en esta rama: `a48d03f7e62632485c981fc4bfeca9f8b8b50c345c521ed5ec90952226a4dde1`. Un cambio de finales de línea puede cambiar el hash sin cambiar la tabla. Los conteos de abajo salen de los valores, no del hash.

| Indicador | Resultado |
|---|---:|
| Filas | 15.000 |
| Valores vacíos en las cinco columnas | 0 |
| Nivel de triaje | 1 a 5, sin otros valores |
| Edad mínima / máxima | 0 / 89 años |
| Filas idénticas conservadas, además de la primera de cada par | 23 |
| Objetivo 1, triaje 4 o 5 | 8.949 (59,66 %) |
| Objetivo 0, triaje 1, 2 o 3 | 6.051 (40,34 %) |

Columnas de `X_triaje.csv`, en este orden: Edad, Hora_num, Sexo_Hombre, Dia_Martes, Dia_Miercoles, Dia_Jueves, Dia_Viernes, Dia_Sabado, Dia_Domingo.

Una mujer que llega el lunes queda con las siete indicadoras en cero. Esas dos categorías son la referencia, no una fila vacía. El nivel de triaje no está en X. Solo se usa para armar `y_triaje.csv`.

### Lo que esta fase no hace

- No demuestra que el 59,66 % sea el porcentaje del hospital completo. La guía del equipo reporta 1.001.766 episodios y 58,38 % de triaje 4 o 5 en otra base. Ese archivo no es el que lee este script.
- No mide espera, destino ni si un episodio podía ir a un circuito de baja complejidad.
- No equilibra las clases. Hay más objetivos 1 que 0. Corregir ese peso es una decisión de modelado.
- No escala. Un coeficiente de la edad, si alguien lo calcula sobre estos archivos, se lee por año, y el de la hora por hora del reloj.

### Dependencias

La comprensión de los datos informa la calidad: en este archivo no hay vacíos ni categorías fuera de catálogo, y sí hay filas repetidas. Esta fase decide conservarlas. El modelado y la evaluación deben leer `X_triaje.csv` y `y_triaje.csv`, o volver a correr el script, y no volver a meter el nivel de triaje en las entradas. La semilla, el 80/20 y el umbral no se fijan aquí.

## E. Commits

Con la identidad de Kathlen Escalante:

1. `feat: preparar episodios de triaje del Hospital Obrero` — `16b0a12`.
2. `docs: documentar la preparacion de datos y sus limites` — `7057916`.
3. Merge de `origin/develop` en esta rama — `101bdf2` (10 dic 2026).
4. Commits posteriores: pruebas, `entradas_modelo.csv`, acuerdo de columnas, diapositiva y textos para el informe.

La verificación son las pruebas en `tests/test_data_preparation.py` y el reporte que escribe el script.

## F. Pull request

Esta rama ya incluye `develop` (`f8521d3`) por merge. El pull request hacia `develop` agrega solo la preparación.

Título:

`feat: preparar episodios de triaje sin filtrar el objetivo`

El cuerpo dice que la fase es preparación de datos, que X no incluye el nivel de triaje, que se conservan 23 filas repetidas, que no hay partición ni escalado, y que la corrida reproduce 8.949 objetivos 1 y 6.051 objetivos 0. También separa este CSV del Excel español de la rama de modelado y se alinea con Nazareth (`61498b9`) y Marco (`61f5592`).

## I. Alineación del 10 de diciembre de 2026

Orden del equipo: Nazareth y Marco primero; Kathlen después.

- Nazareth, `feat/data-understanding` (`61498b9`), PR #2 abierto: CSV de 15.000 episodios, 59,66 % de triaje 4–5, día 79,17 % / noche 20,83 %, composición 4–5 59,70 % y 59,52 %. Esta rama reproduce esos conteos sobre el mismo CSV.
- Marco, `feat/business-guide` (`61f5592`), sin PR todavía: portada con los cinco integrantes y el docente, objetivo inicial de espera, métrica de negocio distinta de las métricas del modelo, y piloto propuesto sin inventar reducción de espera.
- Los textos listos para el informe están en `docs/texto_informe_03.md`. El formato V3-0 no está en el repositorio; no se inventa aquí.

Esta preparación no imputa edades ni limpia tildes: el CSV de trabajo no lo necesita. Si un texto antiguo de la rúbrica describe otra limpieza, no se aplica a estas 15.000 filas.

## H. Acuerdo de entradas, revisado el 8 de diciembre de 2026 y confirmado el 10

Se leyeron `feat/modeling` (`ddcbd8c`, cuaderno `Modelado_Triaje_RegLogistica_ArbolDecision.ipynb`) y `feat/model-evaluation` (`3fe5dcf`, `src/run_evaluation.py`). No se modificó el código de Hans ni el de Dilan.

Hay dos poblaciones. No se mezclan en una sola matriz ni en una sola cifra.

**CSV de 15.000 episodios.** Lo usa esta fase y la evaluación de Dilan. Antes del pipeline, las columnas son `Edad`, `Hora_num`, `Sexo` y `Día`. El objetivo es `Objetivo_Triaje_45`: 1 si el triaje es 4 o 5, y 0 si es 1, 2 o 3. El nivel de triaje no entra. Dilan rearma esas columnas y ajusta `StandardScaler` y `OneHotEncoder` solo con las 12.000 filas de entrenamiento. Esta fase no le entrega la edad ya escalada.

`X_triaje.csv` deja escrita una codificación con referencia fija: Mujer y lunes. Dilan, en cambio, usa `drop='first'` sin lista de categorías, así que el orden alfabético deja fuera Hombre y domingo. Las columnas no se comparan una a una. Las filas y el objetivo sí son los mismos. Para un pipeline nuevo, la referencia debe fijarse en el código: categorías `Mujer, Hombre` y lunes a domingo, con `drop='first'`, ajustado solo en entrenamiento.

**Excel español de Hans.** No es este CSV. La regresión logística usa `edad`, `hora_sin`, `hora_cos` y `sexo`. El árbol usa `edad`, `hora` y `sexo`. El día no entra. El escalado y el One-Hot van dentro del pipeline y se ajustan con el entrenamiento. El objetivo también vale 1 en triaje 4 o 5. Esas métricas no se informan como si fueran de las 15.000 filas.

## G. Defensa

**¿Qué entrega la preparación de datos?** Una matriz de entrada y una clase, con las reglas de limpieza escritas en código. No entrega un modelo ni una exactitud.

**¿Por qué el nivel de triaje no está en X?** Porque el objetivo se define con ese nivel. Si la columna entrara también como variable, el modelo vería la respuesta y la métrica no mediría nada.

**¿Por qué no borraste las 23 filas repetidas?** Son 23 pares idénticos en las cinco columnas. Sin un código de persona ni una fecha, no se puede saber si son el mismo episodio cargado dos veces o dos episodios distintos. Conservarlas está documentado. Borrarlas sería una decisión sin evidencia.

**¿Por qué mujer y lunes valen cero?** `drop_first=True` deja fuera una categoría de cada variable. Esa categoría es la referencia: el efecto de las demás se lee frente a ella. Cero no significa dato faltante.

**¿Por qué no escalaste la edad?** Para que esta fase no calcule una media o una desviación con las 15.000 filas y después esa escala se use también en la prueba. Si un modelo necesita escala, la calcula solo con su entrenamiento.

**¿Por qué no partiste entrenamiento y prueba?** La partición elige qué filas ve el modelo antes de evaluarse. Guardarla aquí obligaría a Hans y a Dilan a usar un corte que no les corresponde decidir en la preparación. Los archivos traen las 15.000 filas, con X y y alineados.

**¿15:26 y 15:01 quedan iguales?** En `Hora_num`, sí: las dos son la hora 15. El archivo original conserva los minutos en la columna `Hora`.

**¿El 59,66 % es el del hospital?** Es el de estas 15.000 filas. No es el 58,38 % que la guía atribuye a la base de 1.001.766 episodios. Este script no lee esa base.

**¿Qué pasa si el CSV viene mal?** El script no escribe las salidas. Se detiene si falta una columna, hay un vacío, el triaje no está entre 1 y 5, la edad no está entre 0 y 120, la hora no es `HH:MM`, o el sexo o el día traen otra categoría.
