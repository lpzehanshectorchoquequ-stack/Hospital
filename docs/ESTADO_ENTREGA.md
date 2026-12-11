# Estado de la integración final

## Código y reproducibilidad

- Aportes de Marco, Nazareth, Kathlen, Hans y Dilan integrados conservando su historial.
- Una fuente CSV original en `data/raw/`; transformaciones en `data/processed/`.
- Módulos en `src/`, siete notebooks vigentes en `notebooks/`, resultados agregados en `results/` y documentación en `docs/`.
- Notebook general con negocio, EDA, preparación, clasificación, evaluación, clusterización, aplicación y límites.
- Dependencias consolidadas en `requirements.txt`; instalación y ejecución en el README raíz.
- Rutas personales retiradas del flujo vigente y de la configuración activa del editor.
- Los materiales antiguos se conservan identificados como históricos.

La prueba completa de ejecución y sus resultados se registran en `results/verification/notebooks.json`. La conciliación de cifras está en `results/verification/conciliacion_final.json`. La suite integrada contiene 29 pruebas de datos, preparación, modelado, clusterización y evaluación.

## Requisito para reproducir en otro equipo

El CSV está incluido. El Excel español debe proporcionarse como entrada externa mediante `URGENCIAS_XLSX` o en la ubicación descrita en el README. Su huella y esquema están documentados. El repositorio no incluye el Excel ni afirma que pueda reconstruirse a partir de métricas. La fuente clínica del CSV requiere confirmación.

## Entregables pendientes de la siguiente etapa

1. Informe final PDF con introducción, objetivos, metodología, resultados y conclusiones. El texto técnico vigente está en `docs/PROYECTO.md`.
2. Presentación final que use los resultados integrados y corrija portada, denominadores y narrativa. Los materiales históricos no son la versión final.
3. Confirmar con el equipo y el servicio la procedencia de los datos y las condiciones de cualquier piloto. No se presenta como implementado ni se afirman mejoras de espera.

El notebook y la documentación mantienen una decisión explícita: ningún clasificador se recomienda para derivación individual; el análisis descriptivo y los perfiles exploratorios sirven para orientar validaciones locales.
