# Comprensión de datos — actualización del 10 de diciembre de 2026

Responsable: Nazareth Constantina Padilla Caceres. Esta actualización complementa
el registro histórico `02_data_understanding.md` con la revisión del repositorio
actual. La rama existente se conserva y `origin/develop` ya es su ancestro.

## Procedencia y conjuntos que no deben mezclarse

| Entrada | Evidencia disponible | Tamaño y variables | Uso permitido en esta entrega |
|---|---|---|---|
| `dataset_hospital_obredo_triaje.csv` | Archivo leído; procedencia clínica y periodo no acreditados | 15.000 filas; Nivel de triaje, Edad, Sexo, Hora, Día | Resultados descriptivos recalculados |
| Copia dentro de `h3_03_evaluacion1_grupal_proyecto_crisp/` | Igualdad de valores y SHA-256 comprobadas | Las mismas 15.000 filas y cinco columnas | Es una copia, no otra población ni 15.000 episodios adicionales |
| `urgencias-hospitalarias-atendidas-20252026.xlsx` | Ausente; `Clusterizacion_Urgencias_Hospitalarias.ipynb` lo describe como español | Once variables declaradas: fecha de atención, día de semana, hora, triaje, zona básica de salud, ámbito de procedencia, hospital, área, provincia, edad y sexo; no verificadas en el Excel | Antecedente metodológico; no atribuir sus registros al Hospital Obrero |

Ambas copias CSV tienen SHA-256
`7831ba8f696d9fec4a09db223574c8a5e2a003b0e1b2919f79d846fdfc6bb567`.
La presentación declara 1.001.766 registros y 58,38 %; el notebook de clustering
declara aproximadamente 1.048.087 filas válidas y configura entrenamiento de
hasta 1.000.000. Ninguna de esas cantidades se recalculó sin el Excel y el script
faltante. Hans debe resolver la diferencia con los 80.000 mencionados en los antecedentes.
No se acredita que el CSV sea una muestra del Excel.

## Texto de comprensión de datos para integrar al informe

Se analizaron 15.000 episodios de un CSV de trabajo con cinco variables. Una fila
se interpreta como episodio, sin posibilidad de contar personas únicas. El archivo
no contiene identificador, fecha completa ni tiempos de espera. Su origen clínico,
periodo y representatividad deben confirmarse antes de extrapolar al hospital.
Triaje es ordinal (1–5), edad se registra en años, sexo es categórico, hora utiliza
HH:MM y día identifica el día de semana.

La métrica inicial se calculó como episodios con triaje 4–5 divididos entre episodios
con triaje válido: (5.956 + 2.993) / 15.000 × 100 = **59,66 %**. No hay nulos ni
valores fuera de los criterios exploratorios documentados. Se conservaron 23
combinaciones repetidas después de la primera aparición, pues sin identificador
no prueban duplicados administrativos. Estas comprobaciones no certifican exactitud
clínica ni representatividad.

Se definió día como [06:00,18:00) y noche como [18:00,06:00), dos ventanas de 12 horas.
El día concentra 11.875/15.000 = **79,17 %** de los episodios con hora válida y
la noche 3.125/15.000 = **20,83 %**. El porcentaje de triajes 4–5 dentro de cada turno
es 7.089/11.875 = **59,70 %** de día y 1.860/3.125 = **59,52 %** de noche.
La diferencia descriptiva es de 0,18 puntos porcentuales. No se concluye una mayor
complejidad nocturna ni significación estadística a partir de este contraste.

El máximo horario es [09:00,10:00), con 1.236/15.000 = **8,24 %**. Es el conteo
acumulado del archivo para esa hora, no atenciones por día ni ocupación simultánea.
No se midieron saturación, demoras o efectos de Fast-Track.

## Denominadores y tablas de respaldo

| Resultado | Denominador |
|---|---|
| Triaje y métrica inicial | Episodios con nivel 1–5 |
| Hora, franja y volumen día/noche | Episodios con hora válida |
| Composición 4–5 dentro de turno | Episodios de ese turno con hora y triaje válidos |
| Composición de cada franja | Episodios de esa franja con hora y triaje válidos |
| Edad | Episodios con edad entre 0 y 120 años |
| Sexo y día de semana | Todos los episodios, incluyendo categoría inválida explícita |

Los resultados están en `results/eda/`: `triaje.csv`, `hora.csv`, `franja.csv`,
`dia_noche.csv`, `franja_triaje.csv` y los demás agregados demográficos.
Cada hora incluye su inicio y excluye el inicio siguiente; cada franja también.
Cuando el denominador es cero, el porcentaje queda indefinido, no se reporta como cero.

## Contenido corregido de la diapositiva 3

**Título: Comprensión de datos y EDA**

- CSV de trabajo: **15.000 episodios · 5 variables**. Origen clínico por confirmar.
- **59,66 %** con triaje 4–5: **8.949 / 15.000** con triaje válido.
- **Día 06–18 h: 79,17 %** del volumen; **noche 18–06 h: 20,83 %**.
- Triaje 4–5 dentro del turno: **59,70 % día · 59,52 % noche**.
- Sin nulos; 23 combinaciones repetidas conservadas. No hay tiempos de espera.

Gráfico recomendado: `results/eda/dia_noche.png`; respaldo `dia_noche.csv`.
Pie: porcentajes de volumen sobre 15.000 episodios con hora válida; composición
4–5 sobre el triaje válido de cada turno. No mezclar con el Excel español ausente.
La presentación original de cuatro diapositivas se conserva: Marco integra este
bloque en su organización final, sin añadir diapositivas automáticamente.

## Exposición breve

“Mi parte fue comprobar los datos y explicar sus porcentajes. El CSV contiene
15.000 episodios y cinco variables; no podemos afirmar que sean pacientes únicos.
La métrica inicial es 8.949 episodios con triaje 4–5 entre 15.000 con triaje válido:
59,66 %. El 79,17 % del volumen se registra entre las seis y las dieciocho horas,
pero la proporción de triajes 4–5 es similar en ambos turnos. Estos resultados
describen el CSV; no miden esperas ni prueban saturación del Hospital Obrero.”

## Integración pendiente del equipo

- Marco: usar estas cifras en negocio y sustituir el contenido de la diapositiva 3.
- Kathlen: incorporar el texto anterior al informe final; no se encontró un informe editable.
- Hans: aportar Excel y script reproducible para auditar la fuente española y su experimento.
- Dilan: ejecutar el notebook completo después de integrar preparación y modelado.
  Esta entrega comprueba por separado las celdas `nazareth-eda`, que no requieren
  variables de modelos ya creadas. No certifica ejecución de las otras secciones.

Verificación actual: `results/eda/verificacion_actualizacion.json`. Los registros
del 4 de diciembre en `verificacion.json` y el documento anterior son históricos.
