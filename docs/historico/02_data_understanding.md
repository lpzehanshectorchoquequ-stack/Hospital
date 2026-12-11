# Comprensión de los datos — Nazareth

> Registro histórico de la entrega del 4 de diciembre. Para la revisión del
> 10 de diciembre, comparación día/noche y contenido corregido del notebook,
> informe y diapositiva, consultar [la actualización](02_data_understanding_actualizacion.md).

## A. Responsabilidad y alcance

Fase 2 de CRISP-DM: conocer la estructura, distribución y calidad de los datos antes de prepararlos o entrenar modelos. La unidad de análisis se interpreta como un episodio de atención; no hay identificadores para contar pacientes únicos.

Esta contribución implementa EDA de triaje, edad, sexo y demanda horaria. Comunica anomalías a preparación de datos y distribuciones al resto del proyecto. No entrena modelos, no imputa datos y no cambia los CSV originales.

## Inspección de los repositorios

Inspección realizada el 4 de diciembre de 2026 mediante clones completos y lectura de archivos, no sólo de sus nombres.

- Original: https://github.com/MarcariusHD/HOSPITAL-HOBRERO-Miner0S
- Referencia original inspeccionada: `f7be40c2f59e1dd756c94c9e977f4905d343e612`.
- Colaborativo: https://github.com/lpzehanshectorchoquequ-stack/Hospital
- `main`: `2696480ab0321f0db65b628711bd5bb6c1d4543d`.
- Ramas remotas observadas: `main`, `feat/data-preparation`, `feat/modeling`, `feat/model-evaluation`. No existían `develop` ni `feat/data-understanding` en la inspección inicial.
- `feat/model-evaluation` (`3fe5dcf`) contiene el commit original `f7be40c` y su historial. No tiene a `main` como ancestro y no hay ancestro común entre `main` y `f7be40c`. Con autorización posterior de Nazareth se creó `develop` desde `main` y se integró el historial original mediante el merge `f8521d3`, conservando ambas raíces y sin fusionar las otras ramas de funcionalidades.
- `feat/data-preparation` tiene un CSV en `data/dataset_hospital_obredo_triaje.csv`. Comparado mediante pandas, sus 15.000 filas y cinco columnas son iguales a las del CSV raíz original. Los bytes difieren; no se presupone igualdad de hashes.
- El acceso de lectura está comprobado. Los permisos de escritura de la cuenta de la usuaria no están comprobados. GitHub CLI no está instalado en este entorno.

## B. Archivos originales y destino previsto

Los destinos corresponden a esta contribución en `feat/data-understanding`, creada desde el `develop` integrado; `main` permanece en su versión anterior. Todos los originales indicados están en la raíz del repositorio original.

| Archivo y ruta original | Enlace verificado | Destino previsto | Acción | Parte correspondiente a Nazareth |
|---|---|---|---|---|
| `01_Analisis_Descriptivo_Triaje.ipynb` | [Original](https://github.com/MarcariusHD/HOSPITAL-HOBRERO-Miner0S/blob/f7be40c2f59e1dd756c94c9e977f4905d343e612/01_Analisis_Descriptivo_Triaje.ipynb) | Misma ruta raíz | Modificar | Conservar conteos 1–5; incorporar auditoría, edad, sexo y conclusiones calculadas. |
| `02_Analisis_Horarios_Franjas.ipynb` | [Original](https://github.com/MarcariusHD/HOSPITAL-HOBRERO-Miner0S/blob/f7be40c2f59e1dd756c94c9e977f4905d343e612/02_Analisis_Horarios_Franjas.ipynb) | Misma ruta raíz | Modificar | Conservar franjas y gráficos; validar minutos, completar categorías ausentes y proteger bases vacías. |
| `CalculoTriaje.py` | [Original](https://github.com/MarcariusHD/HOSPITAL-HOBRERO-Miner0S/blob/f7be40c2f59e1dd756c94c9e977f4905d343e612/CalculoTriaje.py) | Se conserva en su ruta tras la integración | Conservar; refactorizar su lógica descriptiva en módulo común | Conteo de niveles y porcentaje 4+5. La interfaz Tkinter permanece como antecedente. |
| `HorarioDeIda.py` | [Original](https://github.com/MarcariusHD/HOSPITAL-HOBRERO-Miner0S/blob/f7be40c2f59e1dd756c94c9e977f4905d343e612/HorarioDeIda.py) | Se conserva en su ruta tras la integración | Conservar; retomar agrupación temporal | Franjas de seis horas y tabla cruzada. No se importa directamente porque inicia una GUI al importarse. |
| `HorarioDeIda2.py` | [Original](https://github.com/MarcariusHD/HOSPITAL-HOBRERO-Miner0S/blob/f7be40c2f59e1dd756c94c9e977f4905d343e612/HorarioDeIda2.py) | Se conserva en su ruta tras la integración | Conservar; retomar conteos y porcentajes | Diferenciar porcentaje del total y porcentaje dentro de franja. El nuevo módulo acepta sólo el formato verificado del CSV. |
| `dataset_hospital_obredo_triaje.csv` | [Original](https://github.com/MarcariusHD/HOSPITAL-HOBRERO-Miner0S/blob/f7be40c2f59e1dd756c94c9e977f4905d343e612/dataset_hospital_obredo_triaje.csv) | Ruta existente integrada; alternativa ya presente en otra rama: `data/dataset_hospital_obredo_triaje.csv` | Leer sin modificar ni duplicar | Fuente del EDA; no se incluye en el paquete de contribución. |
| `analisis_triaje_optimizado.py` | [Original](https://github.com/MarcariusHD/HOSPITAL-HOBRERO-Miner0S/blob/f7be40c2f59e1dd756c94c9e977f4905d343e612/analisis_triaje_optimizado.py) | Sin cambios | Conservar | Funciones de validación y conteo como referencia; excluir entrenamiento, muestreo para ML y métricas del alcance de este PR. |
| `analisis_triaje_optimizado.ipynb` | [Original](https://github.com/MarcariusHD/HOSPITAL-HOBRERO-Miner0S/blob/f7be40c2f59e1dd756c94c9e977f4905d343e612/analisis_triaje_optimizado.ipynb) | Sin cambios | Conservar como antecedente | Sus cifras fijas de 1.001.766 registros y 58,38 % no son resultados recalculados con este CSV. Algunas celdas de gráficos contienen sólo marcadores. |
| `h3_03_evaluacion1_grupal_proyecto_crisp.ipynb` | [Original](https://github.com/MarcariusHD/HOSPITAL-HOBRERO-Miner0S/blob/f7be40c2f59e1dd756c94c9e977f4905d343e612/h3_03_evaluacion1_grupal_proyecto_crisp.ipynb) | Sin cambios | Conservar como referencia compartida | Bloques de descripción/calidad y EDA, especialmente celdas 3–9 (índices desde cero). No duplicar entrenamiento ni evaluación. |

Archivos nuevos del paquete:

| Ruta propuesta | Acción y propósito |
|---|---|
| `src/data_understanding.py` | Crear lógica compartida y CLI reproducible sin GUI. |
| `tests/test_data_understanding.py` | Crear verificaciones de límites horarios, categorías ausentes, bases vacías, denominadores y preservación de datos. |
| `requirements-eda.txt` | Crear dependencias de EDA y ejecución de cuadernos. |
| `docs/02_data_understanding.md` | Crear trazabilidad, método, resultados, límites y defensa. |
| `reports/eda/*.csv`, `calidad.json`, `*.png` | Crear únicamente resultados agregados reproducibles: diez tablas, un JSON y seis gráficos. |

## C. Git y GitHub

La guía `GUIA_NAZARETH.txt`, entregada fuera del paquete, contiene los comandos de clonación, comprobación de acceso, fetch, actualización de `develop`, creación de `feat/data-understanding`, inspección de originales, incorporación selectiva, revisión, commits, push y PR.

Se creó `develop` con ambos historiales en el merge `f8521d3` y desde allí se creó `feat/data-understanding`. La contribución se divide en commits de implementación, cuadernos/resultados y documentación. No se fusionó la funcionalidad en `main`.

## D. Desarrollo técnico realizado

1. Se conserva el cálculo por conteos de triaje y el esquema de franjas de los originales. Las nuevas funciones separan análisis, exportación y visualización, sin iniciar una ventana al importarse.
2. Se contabilizan nulos y valores inválidos antes de aplicar máscaras analíticas. Los errores de triaje no eliminan episodios de las distribuciones demográficas ni del total horario si la hora es válida.
3. Se valida triaje 1–5; edad 0–120 como criterio exploratorio; hora estricta `HH:MM`; sexo `Mujer/Hombre`; día según las siete categorías observadas. El módulo no normaliza ni imputa valores. Un formato horario distinto debe acordarse y añadirse explícitamente.
4. Se añaden frecuencias de edad, sexo, edad × sexo, hora y día; resumen de edad; cruce franja × triaje; cinco barras de conteos y una gráfica porcentual apilada.
5. Se completan niveles y franjas ausentes con conteo cero. Un porcentaje con denominador cero queda indefinido (`None` en JSON, celda vacía en CSV); la gráfica temporal señala las franjas sin datos.
6. El porcentaje 4+5 usa los conteos completos antes de redondear. Los textos dependen de los resultados; se elimina la conclusión fija sobre saturación del cuaderno 01.
7. Se exporta el SHA-256 del archivo leído y la versión de pandas, sin ruta privada ni filas individuales.

### Denominadores

- Triaje: sólo episodios con nivel 1–5.
- Sexo y día: todos los episodios; valores ajenos al catálogo o nulos van a `Sin categoría válida`.
- Edad y edad × sexo: sólo episodios con edad en 0–120 años.
- Hora y franja: todos los episodios con hora válida.
- Composición de triaje por franja: sólo episodios con ambos campos válidos; cada franja usa su propio total.

Los conteos de inválidos incluyen nulos y pueden solaparse entre variables; no deben sumarse para inferir episodios únicos excluidos.

### Ejecución

Desde la raíz del repositorio, después de integrar el paquete:

```powershell
python -m pip install -r requirements-eda.txt
python src/data_understanding.py --input dataset_hospital_obredo_triaje.csv --output reports/eda
python -m unittest discover -s tests -p test_data_understanding.py -v
```

Si el dataset integrado está en `data/`, usar esa ruta en `--input`. Los cuadernos buscan primero `data/dataset_hospital_obredo_triaje.csv`, luego el CSV raíz. `EDA_INPUT` permite elegir una ruta explícita. Ejecutar los cuadernos desde la raíz del repositorio. Los resultados existentes de `reports/eda` se regeneran.

### Resultados comprobados con el CSV original

Hash de la copia local leída: `7831ba8f696d9fec4a09db223574c8a5e2a003b0e1b2919f79d846fdfc6bb567`. Un cambio de finales de línea puede cambiar el hash sin cambiar los valores; comprobar también el contenido tabular.

| Indicador | Resultado |
|---|---:|
| Episodios / variables | 15.000 / 5 |
| Nulos en cada una de las cinco columnas | 0 |
| Triaje, edad, hora, sexo o día fuera de los criterios documentados | 0 en cada variable |
| Combinaciones repetidas después de su primera aparición, cinco columnas | 23 |
| Triaje 1 | 745 (4,97 %) |
| Triaje 2 | 1.533 (10,22 %) |
| Triaje 3 | 3.773 (25,15 %) |
| Triaje 4 | 5.956 (39,71 %) |
| Triaje 5 | 2.993 (19,95 %) |
| Triaje 4 + 5 | 8.949 / 15.000 = 59,66 % |
| Sexo registrado: Mujer / Hombre | 7.822 / 7.178 |
| Edad media / mediana | 44,4268 / 44 años |
| Edad mínima / máxima | 0 / 89 años |
| Franja [00,06) | 1.292 (8,61 %) |
| Franja [06,12) | 6.089 (40,59 %) |
| Franja [12,18) | 5.786 (38,57 %) |
| Franja [18,24) | 1.833 (12,22 %) |

Interpretación: en este archivo predominan los niveles 4 y 5 y hay más episodios registrados entre 06:00 y 12:00. No se puede inferir saturación, causa de las consultas, elegibilidad clínica para Fast-Track ni resultados de implementación sólo con estas variables.

### Verificaciones y dependencias

- Cuatro pruebas unitarias: esquema incompleto; límites horarios y denominadores independientes; dataset vacío; horas inválidas, repeticiones y categorías ausentes. Pasaron las cuatro.
- CLI ejecutada con las 15.000 filas originales y seis gráficos generados.
- Ambos cuadernos ejecutados de principio a fin, sin errores de celda; ver `reports/eda/verificacion.json` para el resultado final de comprobación.
- Entorno de validación: Python 3.13.15, pandas 3.0.6, matplotlib 3.11.2, nbformat 5.11.1 y nbclient 0.11.0. Los rangos de requirements admiten otras versiones; no se afirma haberlas probado todas.
- Dependencias de integración: acuerdo del administrador sobre `develop` e historiales, ubicación canónica del CSV y significado de variables. Preparación de datos recibe las anomalías y decide cualquier transformación; este módulo sólo las reporta.
- No se añadieron registros individuales al paquete. Los reportes son agregados. La procedencia clínica, consentimiento de uso y representatividad del CSV no quedaron demostrados por inspeccionar el repositorio.

## E. Commits propuestos

Commits de contribución sobre `develop` integrado, usando la identidad de Nazareth ya configurada en Git y revisando el diff de cada grupo:

1. `feat: implementar EDA reproducible de triaje y controles de calidad` — módulo, dependencias y pruebas que verifican su comportamiento.
2. `feat: ampliar cuadernos EDA con edad sexo y demanda horaria` — los dos cuadernos adaptados y resultados agregados.
3. `docs: documentar comprension de datos y limites del analisis` — este documento.

Si se cambian archivos después, ajustar el mensaje al diff real. No hacer commits para simular actividad.

## F. Pull request preparado

Origen: `feat/data-understanding`. Destino: `develop`. El título y cuerpo completos se entregan en `PR_NAZARETH.txt`, fuera del paquete para que no se añadan por accidente al repositorio. Sus pruebas describen la preparación local; se deben confirmar en la rama final antes de abrirlo.

## G. Defensa: conceptos y posibles preguntas

**¿Qué aporta la comprensión de datos?** Describe qué información hay, cómo se distribuye y qué problemas presenta. Permite tomar decisiones de preparación y evaluar si las variables disponibles apoyan los objetivos del proyecto.

**¿Qué representa una fila?** Se interpreta como un episodio registrado. Sin ID de persona no puedo decir que 15.000 filas sean 15.000 pacientes distintos.

**¿Cómo calculaste 59,66 %?** `(5956 + 2993) / 15000 * 100`. El denominador son los episodios con triaje válido; no sumé porcentajes ya redondeados.

**¿Ese resultado prueba que el hospital está saturado?** No. Necesitaría capacidad, tiempos de espera y servicio, periodo de observación y verificación de procedencia. Es una distribución de niveles en un CSV.

**¿Por qué no borraste 23 duplicados?** Son combinaciones iguales de edad, sexo, hora, día y triaje. Dos episodios diferentes pueden coincidir. No hay ID ni fecha completa para resolverlo.

**¿Por qué hay diferentes denominadores?** Un episodio con triaje inválido puede tener hora válida. Excluirlo del volumen horario sesgaría el análisis; sólo se excluye del cruce que requiere ambos campos.

**¿Qué pasa con 05:59, 06:00, 12:00 y 18:00?** Caen en franjas 0, 1, 2 y 3 respectivamente. Las franjas incluyen su inicio y excluyen su fin. `24:00` y `12:99` se consideran inválidas con este contrato.

**¿Qué pasa si falta un nivel o una franja?** Su conteo es cero; no falla la selección de columnas. Una franja sin episodios no tiene porcentaje ni nivel dominante interpretable.

**¿Qué diferencia hay entre volumen y porcentaje dentro de la franja?** El volumen cuenta episodios. La composición divide cada nivel por el total de su franja. Franjas con volúmenes muy distintos pueden tener proporciones similares.

**¿Qué es mediana y por qué reportarla junto a media?** La mediana divide las observaciones ordenadas en dos mitades y es menos sensible a extremos. La media resume el valor promedio. Aquí son 44 y 44,4268 años respectivamente.

**¿Por qué un módulo común?** Ambos cuadernos usan las mismas reglas y cálculos; así evito cambios divergentes y puedo probar la lógica sin abrir Tkinter.

**¿Las reglas de calidad prueban validez clínica?** No. Verifican consistencia con un contrato de datos; ausencia de nulos y valores fuera de rango no equivale a exactitud ni representatividad.

**¿Qué es SHA-256?** Una huella de los bytes del archivo que ayuda a identificar la entrada exacta. No certifica el origen de los datos.

**¿Por qué no usaste 1.001.766 episodios del otro cuaderno?** Ese archivo y sus resultados no están validados por esta ejecución. El EDA se calcula sobre el CSV disponible de 15.000 filas.

**¿Dónde nace mi rama y hacia dónde va el PR?** Nace de `develop` actualizado y el PR vuelve a `develop`. La entrega estable llegará a `main` por el flujo del equipo.

**¿Por qué no crear la rama directamente desde `main`?** Había dos historiales independientes y faltaba `develop`. Primero se integraron ambas historias mediante un merge; después se creó la rama de funcionalidad desde esa base.

**¿Cómo se respeta la autoría?** Integrando el historial original, manteniendo sus commits y documentando los archivos de procedencia. No se cambian autores ni fechas para atribuirse el trabajo anterior.
