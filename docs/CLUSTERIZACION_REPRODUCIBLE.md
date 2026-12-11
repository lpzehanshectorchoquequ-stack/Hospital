# Clusterización reproducible del experimento original

Se recuperó el script original del equipo y se conservó el experimento de Hans: Excel español, MiniBatchKMeans y 80.000 filas de entrenamiento. Las ejecuciones nuevas reproducen seis grupos, Silhouette 0,3217142224, ARI entre ajustes 0,5376158859 y ARI sin sexo 0,8295797362.

Entrada externa: `urgencias-hospitalarias-atendidas-20252026.xlsx`, 53.781.063 bytes, SHA-256 `c390a996e4595ec04146a9ed676ddf7365e9bc48ac5272c909a9fd85d13223ea`. Indicarla mediante `URGENCIAS_XLSX` o colocarla en `data/raw/`. La huella identifica el archivo, no sustituye su disponibilidad. No se acredita aquí enlace público ni licencia de redistribución; no se incluye en Git.

Ejecución: `python -m src.cluster_urgencias --data RUTA_AL_EXCEL.xlsx --out results/clustering`. Notebook: `notebooks/06_Clusterizacion.ipynb`. Verificación aislada: `python -m src.verify_clustering --kernel hospital`. El general también vuelve a entrenar sin caché.

Once columnas esperadas; 1.048.575 filas originales y 1.048.087 válidas tras excluir 488 por edad ausente. Edad, horario cíclico y sexo definen distancias; triaje solo describe grupos después de entrenar. Se elige el mayor Silhouette cíclico entre k=2–6 con grupo mínimo del 5 %. Se mantiene el método original de sensibilidad, cuyos ajustes alternativos también difieren en max_iter.

Las salidas agregadas están en `results/clustering/`: auditoría, perfiles, selección, métricas, huellas y figuras. El modelo joblib y las asignaciones del Excel no se publican. Los tests verifican que cambiar el triaje no cambia grupos.

Las proporciones de triaje 4–5 utilizan el triaje válido de cada grupo; los tamaños utilizan el total agrupado. Las edades son medianas, no reglas individuales. Detalle de resultados, límites y aplicación: `PROYECTO.md` y `METRICAS_Y_RESULTADOS.md`. El documento anterior se conserva en `historico/fases_originales/`.
