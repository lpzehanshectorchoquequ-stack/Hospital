"""Evaluación CRISP-DM: 0 = triaje 1-3; 1 = triaje 4-5.

Referencia: bloques de evaluación de 03_Modelo_Regresion_Logistica_Triaje.ipynb
y analisis_triaje_regresion_logistica.py, commit original f7be40c.
"""
import numpy as np
from sklearn.metrics import (accuracy_score, balanced_accuracy_score,
    precision_recall_fscore_support, roc_auc_score, confusion_matrix)


def evaluar(y_true, probabilidades, umbral=0.5):
    """Métricas binarias con clase positiva 1 (triaje 4–5).

    Accuracy: fracción total de aciertos. Precision de clase 1: TP/(TP+FP).
    Recall de clase 1: TP/(TP+FN). F1: media armónica de precision y recall.
    Balanced accuracy promedia el recall de ambas clases, para mostrar errores
    que oculta la clase mayoritaria. AUC usa probabilidades sin umbral: mide
    ordenamiento entre clases; 0,5 equivale al ordenamiento aleatorio esperado.
    No mide beneficios clínicos ni disminución de espera.

    Matriz: filas reales y columnas predichas, orden [0,1]. FP significa un
    episodio 1–3 predicho como 4–5; FN es el caso contrario. AUC y tasas sin
    denominador devuelven None. Precision/F1 sin predicciones se fijan en 0
    mediante zero_division=0 y se interpretan junto con los soportes.
    """
    y = np.asarray(y_true)
    p = np.asarray(probabilidades, dtype=float)
    if y.ndim != 1 or p.ndim != 1 or len(y) == 0 or len(y) != len(p):
        raise ValueError("Se necesitan vectores no vacíos de igual longitud")
    if not np.isin(y, [0, 1]).all():
        raise ValueError("Las etiquetas deben ser 0 o 1")
    if not np.isfinite(p).all() or ((p < 0) | (p > 1)).any():
        raise ValueError("Las probabilidades deben ser finitas y estar entre 0 y 1")
    if not np.isfinite(umbral) or not 0 <= umbral <= 1:
        raise ValueError("El umbral debe estar entre 0 y 1")
    # El umbral cambia las decisiones; AUC se calcula con p, no con pred.
    pred = (p >= umbral).astype(int)
    cm = confusion_matrix(y, pred, labels=[0, 1])
    tn, fp, fn, tp = map(int, cm.ravel())
    precision, recall, f1, soporte = precision_recall_fscore_support(
        y, pred, labels=[0, 1], zero_division=0)
    ambas = len(np.unique(y)) == 2
    return {
        "n": len(y), "umbral": float(umbral),
        "accuracy": float(accuracy_score(y, pred)),
        "balanced_accuracy": float(balanced_accuracy_score(y, pred)) if ambas else None,
        "auc_roc": float(roc_auc_score(y, p)) if ambas else None,
        "matriz_confusion": cm.tolist(),
        "tn": tn, "fp": fp, "fn": fn, "tp": tp,
        "tasa_fp": fp / (tn + fp) if tn + fp else None,
        "tasa_fn": fn / (fn + tp) if fn + tp else None,
        "por_clase": {str(i): {"precision": float(precision[i]),
            "recall": float(recall[i]), "f1": float(f1[i]),
            "soporte": int(soporte[i])} for i in [0, 1]},
    }
