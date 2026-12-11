# Modelado — Hans

Fase 4 de CRISP-DM. Rama: `feat/modeling`.

## 1. Qué datos usa cada método (no se mezclan)

| | K-means | Regresión logística | Árbol de decisión |
|---|---|---|---|
| Tipo | Agrupamiento (no supervisado) | Clasificación | Clasificación |
| Fuente | Excel español de urgencias (1.048.575 filas; 1.048.087 válidas) | `dataset_hospital_obredo_triaje.csv` (15.000 episodios) | el mismo CSV |
| Entrenamiento | 80.000 filas; luego se asigna grupo a las 1.048.087 filas válidas | 12.000 filas | 12.000 filas |
| Prueba | no aplica | 3.000 filas | las mismas 3.000 filas |
| Medidas | Silhouette y ARI | accuracy, precision, recall, F1, AUC, matriz de confusión | igual |
| Código | `Clusterizacion_Urgencias_Hospitalarias.ipynb` + `cluster_urgencias.py` | `src/modeling.py`, `notebooks/04_Modeling.ipynb` | igual |

K-means **no tiene AUC**: no predice una etiqueta. Su calidad se mide con Silhouette (separación interna) y ARI (estabilidad).

El CSV de 15.000 episodios y el Excel español son poblaciones distintas. Ninguna cifra de uno se usa para el otro. La procedencia clínica del CSV sigue sin verificarse (tarea de Nazareth).

## 2. Los 80.000 y el 1.000.000: cuál es la cifra comprobada

- El notebook ya ejecutado muestra `train_n: 80000` y `Entrenamiento: 80000`, con la huella SHA-256 del Excel (`c390a996…`).
- La línea `CONFIG['train_n'] = 1_000_000` y el texto «hasta 1.000.000, ≈95 %» se añadieron después. Esas salidas nunca se volvieron a generar con 1.000.000, así que ese experimento no está comprobado.
- **Cifra usada: 80.000** (≈7,6 % de las 1.048.087 filas válidas). El notebook y su texto ya lo dicen. Ampliar a 1.000.000 queda como posible mejora, sin resultados.
- Comprobación cruzada con las diapositivas: 1.048.575 − 46.809 triajes inválidos = 1.001.766, que coincide con el total de la diapositiva. Con los denominadores del agrupamiento (1.001.323) el porcentaje de triaje 4–5 también es 58,38 %.

## 3. Cómo se ejecuta realmente el agrupamiento (según el notebook ejecutado)

- Se leen las 11 columnas del Excel. Se excluyen 488 filas con edad ausente o fuera de 0–120; no se imputa nada.
- Se entrena con una muestra aleatoria de 80.000 filas, semilla 42.
- Variables: edad y hora estandarizadas (hora como seno/coseno para que 23:59 y 00:00 queden cerca) y sexo One-Hot con peso 0,5. El triaje, las fechas y la geografía no definen los grupos.
- Algoritmo: `MiniBatchKMeans`, k de 2 a 6. Se elige el mayor Silhouette del espacio cíclico con grupos de al menos 5 %: k = 6, Silhouette 0,322 (separación moderada).
- Estabilidad: ARI 0,538 entre inicializaciones (limitada) y 0,830 al omitir el sexo. Por eso son **seis perfiles exploratorios**, no una segmentación estable.
- Para ejecutarlo hace falta `cluster_urgencias.py` (colocarlo en `src/`) y el Excel (en `data/` o con la variable `URGENCIAS_XLSX`). **Ese script no estaba en el repositorio; es una dependencia pendiente.**

## 4. Clasificadores: resultados (CSV de 15.000)

Partición 80/20 estratificada, semilla 42, idéntica a la de Dilan (huella de filas de prueba `c612a2ca…`). Clase 1 = triaje 4–5 (59,66 %).

| Modelo | Accuracy | AUC | Recall clase 1 |
|---|---:|---:|---:|
| Base mayoritaria | 0,5967 | 0,5000 | 1,00 |
| Regresión logística (parámetros fijos) | 0,4933 | 0,4973 | 0,49 |
| Árbol (parámetros fijos) | 0,5963 | 0,4857 | 0,99 |
| Regresión logística (ajustada con train) | 0,4957 | 0,4981 | 0,50 |
| Árbol (ajustado con train) | 0,5967 | 0,5154 | 1,00 |

**Revisión de AUC bajos** (comprobar antes de buscar mejoras):

1. Etiquetas, probabilidades y preparación están bien: la clase positiva es la columna 1, el triaje no entra a X, el escalado se aprende solo con entrenamiento, y mis entradas son idénticas a `entradas_modelo.csv` y `y_triaje.csv` de Kathlen.
2. Mi código reproduce las métricas de Dilan con sus parámetros.
3. Ninguna variable se relaciona con el objetivo: AUC de edad 0,500 y de hora 0,489; sexo p = 0,44; día p = 0,97; hora en 24 categorías p = 0,37.
4. Se ajustaron hiperparámetros **solo con validación cruzada sobre entrenamiento**. El AUC de validación (0,509 y 0,511) es casi igual al de etiquetas barajadas (0,499 ± 0,007).
5. En 3.000 filas de prueba, un modelo sin información da un AUC entre 0,479 y 0,521. Los cinco AUC están dentro de esa banda.

**Conclusión técnica:** con edad, hora, sexo y día no hay señal para predecir triaje 4–5 en este CSV, y el ajuste legítimo no la crea. No se buscaron más mejoras con las etiquetas de prueba. La decisión sobre qué modelo elegir, o que ninguno es adecuado, es de Dilan.

## 5. Gráfico de perfiles simplificado

`reports/clustering/perfiles_simple.png`. Cada barra es un grupo de atenciones parecidas; la etiqueta dice qué porcentaje del total representa y su mediana de edad; la barra es el porcentaje de triaje 4–5 dentro del grupo (entre triajes conocidos); la línea punteada es el 58,4 % global. La edad es la mediana del grupo y describe al grupo, no se aplica a una persona. Se genera con `python -m src.grafico_perfiles` a partir de `reports/clustering/perfiles_80000.csv`, que sale de la tabla del notebook ejecutado.

## 6. Texto para la diapositiva de modelado

**Modelado: tres métodos, tres fuentes**
- **K-means (agrupamiento):** Excel español, entrenado con 80.000 filas y aplicado a 1.048.087. Seis grupos exploratorios; separación moderada (Silhouette 0,32) y estabilidad limitada (ARI 0,54). No predice triaje ni tiene AUC.
- **Regresión logística y árbol (clasificación):** CSV de 15.000 episodios; 12.000 de entrenamiento y 3.000 de prueba, las mismas para ambos.
- **Resultado:** AUC entre 0,49 y 0,52, dentro de lo que daría el azar (0,48–0,52). Ningún modelo supera la exactitud de la base (59,7 %). Ajustar hiperparámetros con validación cruzada no cambió esto.
- **Qué significa:** con edad, hora, sexo y día no se puede predecir el triaje 4–5 en este CSV. No se recomienda usar estos modelos para derivar pacientes.

## 7. Cómo reproducir

```bat
py -3 -m pip install -r requirements-modeling.txt
py -3 -m unittest tests.test_modeling -v
py -3 -m src.modeling
py -3 -m src.grafico_perfiles
```

`src.modeling` escribe en `reports/modeling/`: `metricas.json` (parámetros, huellas, versiones y métricas), `predicciones_test.csv` y `busqueda_hiperparametros.csv`.

## 8. Pendientes con otros integrantes

- **Hans:** copiar `cluster_urgencias.py` a `src/` y ejecutar el notebook de clusterización con el Excel para confirmar que reproduce las cifras de 80.000.
- **Dilan:** decidir qué modelo se elige o por qué ninguno; revisar `predicciones_test.csv` (columnas de cada modelo).
- **Kathlen:** cuando su rama esté en `develop`, la prueba `test_entradas_y_objetivo_coinciden...` se activa sola.
- **Nazareth:** confirmar la procedencia del CSV de 15.000 episodios.
- **Marco:** usar el texto de la sección 6 y la imagen de la sección 5.

## 9. Versión anterior retirada

La primera versión de modelado (`Modelado_Triaje_RegLogistica_ArbolDecision.ipynb`) usaba el Excel español y no la fuente común del equipo, por lo que se reemplazó por `notebooks/04_Modeling.ipynb`. Sigue disponible en el historial de git.

---

## Pull request hacia `develop`

**Título:** `feat: modelado reproducible con fuente única y K-means separado de la clasificación`

**Descripción:**
- Regresión logística y árbol sobre el CSV de 15.000 episodios, con la misma partición que Dilan; ajuste de hiperparámetros solo con entrenamiento.
- Diagnóstico de AUC bajos: sin señal detectable en edad, hora, sexo y día.
- K-means: se usa la cifra comprobada de 80.000 filas; se quita la ruta personal; tabla que separa agrupamiento y clasificación.
- Gráfico de perfiles simplificado con su tabla de respaldo.
- 14 pruebas en `tests/test_modeling.py`.
- Pendiente: `cluster_urgencias.py` en `src/`.
