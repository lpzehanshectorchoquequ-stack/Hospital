# 📌 Entrega Oficial Hito 3: Evaluación Grupal del Proyecto (CRISP-DM Fases 1 a 4)
**Archivo de Entrega Principal:** `h3_03_evaluacion1_grupal_proyecto_crisp.ipynb`  
**Institución:** Hospital Obrero N.º 1 de La Paz — Caja Nacional de Salud (CNS)  
**Tema:** Análisis de demanda y clasificación por triaje en urgencias hospitalarias

**Docente:** Ing. Enrique Alejandro Laurel Cossio

---

## 👥 Integrantes del Equipo
1. **Marco Antonio Calderón Rojas**
2. **Nazareth Constantina Padilla Caceres**
3. **Dilan Jose Paco Garcia**
4. **Daner Kathlen Lenny Escalante Sirpa**
5. **Hans Héctor Choque Quenta**

---

## 🗂️ Contenido de esta Carpeta de Entrega

1. **[`h3_03_evaluacion1_grupal_proyecto_crisp.ipynb`](./h3_03_evaluacion1_grupal_proyecto_crisp.ipynb):**
   * Cuaderno Jupyter oficial totalmente ejecutado con salidas visibles, tablas y gráficos en alta resolución.
   * Responde de forma secuencial y fundamentada las **10 preguntas obligatorias** de la rúbrica (Fases 1 a 4 de CRISP-DM).
   * Contiene los modelos de **Regresión Logística** y **Árboles de Decisión**, con matriz de confusión, curva ROC, importancias de variables y diagramas de flujo.
2. **[`GUIA_EVALUACION_10_PREGUNTAS_CRISP_DM.md`](./GUIA_EVALUACION_10_PREGUNTAS_CRISP_DM.md):**
   * Documento de síntesis y guía de defensa oral con las respuestas redactadas punto por punto, fórmulas matemáticas, valores medidos y distribución de preguntas para el equipo.
3. **[`dataset_hospital_obredo_triaje.csv`](./dataset_hospital_obredo_triaje.csv):**
   * Dataset íntegro depurado con 15,000 registros para garantizar la reproducibilidad autónoma del cuaderno en cualquier entorno.
4. **[`03_Modelo_Regresion_Logistica_Triaje.ipynb`](./03_Modelo_Regresion_Logistica_Triaje.ipynb):**
   * Cuaderno complementario centrado en el ajuste detallado y validación de hiperparámetros con Regresión Logística.

---

## Resumen de la contribución de negocio y despliegue

- **59,66 %** de episodios con triaje 4–5 (8.949 de 15.000 con nivel válido). La procedencia clínica del CSV de trabajo está por confirmar.
- **79,17 %** del volumen se registró entre las 06:00 y las 18:00 (11.875 de 15.000 episodios). [Comprensión de datos](https://github.com/lpzehanshectorchoquequ-stack/Hospital/blob/61498b9/docs/02_data_understanding_actualizacion.md).
- El cuaderno conserva la ejecución de la rúbrica original. La [evaluación reproducible](https://github.com/lpzehanshectorchoquequ-stack/Hospital/blob/f997cf3/docs/05_evaluation.md) que sustenta el cierre del proyecto obtuvo AUC-ROC de **0,4973** en regresión logística y **0,4857** en árbol, frente a **0,5000** en la base mayoritaria.
- El bloque de despliegue propone validar la demanda con el hospital, medir la espera real y comparar un piloto de atención rápida dirigido por el servicio.
