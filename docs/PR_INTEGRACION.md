## Entrega de código integrada y organizada

Integra los aportes de negocio, datos, preparación, modelado y evaluación mediante merges que conservan los commits y la autoría originales. Incluye la clusterización ya reproducida desde el Excel original.

El punto de entrada es `notebooks/00_Proyecto_Final.ipynb`. El CSV queda en una sola ubicación en `data/raw/`; la preparación va a `data/processed/`; módulos a `src/`, notebooks vigentes a `notebooks/`, agregados a `results/` y documentos a `docs/`. Las versiones anteriores se conservan identificadas en `archive/` y `docs/historico/`.

Se añaden README completo, dependencias fijadas para Python 3.12, configuración portable del editor, ejecución de notebooks desde kernels nuevos y conciliación de métricas y fuentes. El notebook general reutiliza los módulos del equipo y sustituye las copias históricas con variables sin inicializar.

## Comprobaciones

- Suite integrada de 29 pruebas aprobada, incluida la comparación entre entradas de Kathlen y Hans.
- Los notebooks vigentes se verifican con `python -m src.verify_project --all`; registro en `results/verification/notebooks.json`.
- Conciliación de cifras, clasificación y clusterización en `results/verification/conciliacion_final.json`.
- Separación del CSV de 15.000 episodios y el Excel español; no se atribuye AUC a K-means ni se afirman beneficios de espera.
- Base mayoritaria conservada y decisión explícita de no recomendar clasificadores para derivación individual.

## Datos externos y alcance

El Excel sigue siendo una entrada externa identificada por SHA-256: no se publica el archivo, filas del Excel ni asignaciones individuales. El README explica cómo proporcionarlo. Los modelos y predicciones por fila se regeneran localmente.

El informe PDF y el deck final quedan reservados para la siguiente etapa. Los materiales históricos no se presentan como entrega final. La procedencia clínica del CSV y la validación local de cualquier piloto siguen pendientes.
