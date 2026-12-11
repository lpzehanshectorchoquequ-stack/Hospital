"""Modelado supervisado (fase 4 de CRISP-DM): regresión logística y árbol de decisión.

Responsable: Hans. Rama: feat/modeling.

Fuente: dataset_hospital_obredo_triaje.csv (15.000 episodios). NO usa el Excel español
del K-means. Clase 1 = triaje 4 o 5; clase 0 = triaje 1, 2 o 3.

Reglas del experimento:
- La partición train/test es la misma que usa Dilan (80/20, estratificada, semilla 42),
  y es la misma para los dos modelos y para la base mayoritaria.
- El triaje nunca entra como variable de entrada.
- Escalado y codificación se aprenden solo con train (dentro del Pipeline).
- Los hiperparámetros se eligen solo con validación cruzada sobre train; test se usa
  una única vez, para informar.

Ejecutar desde la raíz del repositorio:  python -m src.modeling
"""
import hashlib
import json
import os
import platform
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from scipy.stats import chi2_contingency
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, confusion_matrix,
                             f1_score, precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

RAIZ = Path(__file__).resolve().parents[1]

CONFIG = {
    "seed": 42,
    "test_size": 0.20,
    "umbral": 0.5,
    "cv_folds": 5,
    "scoring": "roc_auc",
    "permutaciones": 30,
    # Ruta relativa a la raíz del repo; se puede cambiar con la variable URGENCIAS_CSV.
    "fuente": os.environ.get("URGENCIAS_CSV", "data/raw/dataset_hospital_obredo_triaje.csv"),
    "salida": "results/modeling",
    # Parámetros fijados antes de mirar test (los mismos que usa Dilan en su evaluación).
    "parametros_fijos": {
        "regresion_logistica": {"C": 1.0, "class_weight": "balanced", "max_iter": 1000},
        "arbol_decision": {"max_depth": 3, "min_samples_leaf": 20},
    },
    # Rejillas de búsqueda: se evalúan solo con validación cruzada sobre train.
    "rejilla_logistica": {"clf__C": [0.01, 0.1, 1, 10, 100], "clf__class_weight": [None, "balanced"]},
    "rejilla_arbol": {"clf__max_depth": [2, 3, 4, 5, 6, 8],
                      "clf__min_samples_leaf": [20, 50, 100, 200, 500]},
}

COLUMNAS_CSV = ["Nivel de triaje", "Edad", "Sexo", "Hora", "Día"]
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
ENTRADAS = ["Edad", "Hora_num", "Sexo", "Día"]  # el triaje NO está aquí


# ----------------------------------------------------------------------------- datos
def ruta_fuente():
    ruta = Path(CONFIG["fuente"])
    return ruta if ruta.is_absolute() else RAIZ / ruta


def cargar(ruta=None):
    ruta = Path(ruta) if ruta else ruta_fuente()
    if not ruta.exists():
        raise FileNotFoundError(f"No está el archivo {ruta}. Define URGENCIAS_CSV o usa la raíz del repo.")
    datos = pd.read_csv(ruta, encoding="utf-8")
    faltan = [c for c in COLUMNAS_CSV if c not in datos.columns]
    if faltan:
        raise ValueError("Faltan columnas: " + ", ".join(faltan))
    return datos


def sha256_contenido(ruta):
    """Huella del contenido con finales de línea normalizados (\\r\\n == \\n)."""
    return hashlib.sha256(Path(ruta).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def preparar(datos):
    """Devuelve X (Edad, Hora_num, Sexo, Día), y (1 = triaje 4–5) y un control de calidad."""
    if datos[COLUMNAS_CSV].isna().any().any():
        raise ValueError("El CSV tiene valores vacíos.")
    triaje = pd.to_numeric(datos["Nivel de triaje"], errors="raise")
    if not triaje.isin([1, 2, 3, 4, 5]).all():
        raise ValueError("Nivel de triaje fuera de 1 a 5.")
    edad = pd.to_numeric(datos["Edad"], errors="raise")
    if not edad.between(0, 120).all():
        raise ValueError("Edad fuera de 0 a 120.")
    hora = pd.to_datetime(datos["Hora"], format="%H:%M", errors="raise").dt.hour
    if not set(datos["Sexo"]) <= {"Mujer", "Hombre"} or not set(datos["Día"]) <= set(DIAS):
        raise ValueError("Sexo o Día con categorías inesperadas.")
    X = pd.DataFrame({"Edad": edad, "Hora_num": hora.astype(int),
                      "Sexo": datos["Sexo"], "Día": datos["Día"]})
    y = triaje.isin([4, 5]).astype(int)
    control = {"filas": int(len(X)), "objetivo_1": int(y.sum()), "objetivo_0": int((1 - y).sum()),
               "pct_objetivo_1": round(100 * float(y.mean()), 2),
               "filas_repetidas_conservadas": int(datos[COLUMNAS_CSV].duplicated().sum())}
    return X, y, control


def particion(y):
    """Misma partición para todos los modelos (idéntica a la de la evaluación de Dilan)."""
    idx = np.arange(len(y))
    train, test = train_test_split(idx, test_size=CONFIG["test_size"], stratify=y,
                                   random_state=CONFIG["seed"])
    return train, test


def hash_indices(indices):
    return hashlib.sha256(np.asarray(indices, dtype="<i8").tobytes()).hexdigest()


# --------------------------------------------------------------------------- modelos
def preprocesamiento(escalar=True):
    """Se ajusta solo con los datos que reciba fit (train).

    El árbol no necesita escalar (cortar «edad <= 40» da lo mismo con o sin escala), y sin escalar
    sus reglas se leen en años y horas reales.
    """
    return ColumnTransformer([
        ("numericas", StandardScaler() if escalar else "passthrough", ["Edad", "Hora_num"]),
        ("categoricas", OneHotEncoder(handle_unknown="ignore", drop="first"), ["Sexo", "Día"]),
    ])


def pipeline_logistica(**params):
    clf = LogisticRegression(solver="lbfgs", random_state=CONFIG["seed"], **{"max_iter": 1000, **params})
    return Pipeline([("prep", preprocesamiento()), ("clf", clf)])


def pipeline_arbol(**params):
    clf = DecisionTreeClassifier(criterion="gini", random_state=CONFIG["seed"], **params)
    return Pipeline([("prep", preprocesamiento(escalar=False)), ("clf", clf)])


def probabilidad_clase_1(modelo, X):
    columna = list(modelo.classes_).index(1)
    return modelo.predict_proba(X)[:, columna]


def metricas(y_true, proba, umbral=None):
    umbral = CONFIG["umbral"] if umbral is None else umbral
    y = np.asarray(y_true)
    pred = (np.asarray(proba) >= umbral).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    ambas = len(np.unique(y)) == 2
    return {"n": int(len(y)), "accuracy": float(accuracy_score(y, pred)),
            "balanced_accuracy": float(balanced_accuracy_score(y, pred)),
            "precision_clase1": float(precision_score(y, pred, zero_division=0)),
            "recall_clase1": float(recall_score(y, pred, zero_division=0)),
            "f1_clase1": float(f1_score(y, pred, zero_division=0)),
            "recall_clase0": float(recall_score(y, pred, pos_label=0, zero_division=0)),
            "auc": float(roc_auc_score(y, proba)) if ambas else None,
            "matriz_confusion": [[int(tn), int(fp)], [int(fn), int(tp)]]}


def ajustar_fijos(X_train, y_train):
    f = CONFIG["parametros_fijos"]
    return {
        "base_mayoritaria": DummyClassifier(strategy="most_frequent").fit(X_train, y_train),
        "regresion_logistica": pipeline_logistica(**f["regresion_logistica"]).fit(X_train, y_train),
        "arbol_decision": pipeline_arbol(**f["arbol_decision"]).fit(X_train, y_train),
    }


def buscar(pipeline, rejilla, X_train, y_train):
    """Búsqueda de hiperparámetros con validación cruzada SOLO sobre train."""
    cv = StratifiedKFold(CONFIG["cv_folds"], shuffle=True, random_state=CONFIG["seed"])
    gs = GridSearchCV(pipeline, rejilla, scoring=CONFIG["scoring"], cv=cv, refit=True)
    return gs.fit(X_train, y_train)


# ------------------------------------------------------------------------ diagnóstico
def diagnostico_senal(X, y, X_train, y_train):
    """¿Las variables se relacionan con el objetivo? Descriptivo; no se usa para elegir modelos."""
    univariado = {
        "auc_edad": float(roc_auc_score(y, X["Edad"])),
        "auc_hora": float(roc_auc_score(y, X["Hora_num"])),
        "p_chi2_sexo": float(chi2_contingency(pd.crosstab(X["Sexo"], y))[1]),
        "p_chi2_dia": float(chi2_contingency(pd.crosstab(X["Día"], y))[1]),
        "p_chi2_hora_24_categorias": float(chi2_contingency(pd.crosstab(X["Hora_num"], y))[1]),
    }
    # Control: AUC de validación cruzada cuando las etiquetas de train se barajan al azar.
    cv = StratifiedKFold(CONFIG["cv_folds"], shuffle=True, random_state=CONFIG["seed"])
    rng = np.random.default_rng(CONFIG["seed"])
    azar = []
    for _ in range(CONFIG["permutaciones"]):
        barajado = pd.Series(rng.permutation(y_train.to_numpy()), index=y_train.index)
        azar.append(cross_val_score(pipeline_logistica(), X_train, barajado,
                                    scoring="roc_auc", cv=cv).mean())
    real = cross_val_score(pipeline_logistica(), X_train, y_train, scoring="roc_auc", cv=cv).mean()
    control = {"auc_cv_real_logistica": float(real), "auc_cv_etiquetas_al_azar_media": float(np.mean(azar)),
               "auc_cv_etiquetas_al_azar_sd": float(np.std(azar)),
               "auc_cv_etiquetas_al_azar_max": float(np.max(azar)),
               "n_permutaciones": CONFIG["permutaciones"]}
    return {"univariado_todo_el_csv": univariado, "control_etiquetas_barajadas": control}


def banda_auc_azar(y_test):
    """Rango del AUC en test si el modelo no supiera nada (Hanley y McNeil, 1982).

    Con n1 casos positivos y n0 negativos, el error estándar del AUC bajo AUC = 0,5 es
    sqrt((n1 + n0 + 1) / (12 * n1 * n0)). Un AUC dentro de 0,5 ± 1,96 error estándar no se
    distingue del azar.
    """
    y = np.asarray(y_test)
    n1, n0 = int((y == 1).sum()), int((y == 0).sum())
    se = float(np.sqrt((n1 + n0 + 1) / (12 * n1 * n0)))
    return {"error_estandar": se, "limite_inferior": 0.5 - 1.96 * se, "limite_superior": 0.5 + 1.96 * se}


# --------------------------------------------------------------------------- ejecución
def ejecutar(guardar=True):
    ruta = ruta_fuente()
    datos = cargar(ruta)
    X, y, control = preparar(datos)
    train, test = particion(y)
    assert not set(train) & set(test)
    X_tr, X_te, y_tr, y_te = X.iloc[train], X.iloc[test], y.iloc[train], y.iloc[test]

    # 1) Parámetros fijos (replican la evaluación de Dilan).
    fijos = ajustar_fijos(X_tr, y_tr)
    prob_fijos = {n: probabilidad_clase_1(m, X_te) for n, m in fijos.items()}
    res_fijos = {n: metricas(y_te, p) for n, p in prob_fijos.items()}

    # 2) Hiperparámetros elegidos solo con train.
    gs_log = buscar(pipeline_logistica(), CONFIG["rejilla_logistica"], X_tr, y_tr)
    gs_arb = buscar(pipeline_arbol(), CONFIG["rejilla_arbol"], X_tr, y_tr)
    ajustados = {"regresion_logistica": gs_log, "arbol_decision": gs_arb}
    prob_aj = {n: probabilidad_clase_1(g.best_estimator_, X_te) for n, g in ajustados.items()}
    res_aj = {n: metricas(y_te, p) for n, p in prob_aj.items()}
    busqueda = {n: {"mejores_parametros": {k.replace("clf__", ""): v for k, v in g.best_params_.items()},
                    "auc_validacion_cruzada_train": float(g.best_score_)} for n, g in ajustados.items()}

    diag = diagnostico_senal(X, y, X_tr, y_tr)
    diag["auc_test_si_no_hubiera_relacion"] = banda_auc_azar(y_te)

    informe = {
        "fuente": Path(CONFIG["fuente"]).name,
        "sha256_bytes": hashlib.sha256(ruta.read_bytes()).hexdigest(),
        "sha256_contenido_normalizado": sha256_contenido(ruta),
        "semilla": CONFIG["seed"], "n_train": int(len(train)), "n_test": int(len(test)),
        "sha256_indices_test": hash_indices(test),
        "clase_positiva": "1 = triaje 4 o 5",
        "entradas_del_modelo": ENTRADAS, "umbral": CONFIG["umbral"],
        "datos": control,
        "parametros_fijos": CONFIG["parametros_fijos"],
        "rejillas": {"logistica": CONFIG["rejilla_logistica"], "arbol": CONFIG["rejilla_arbol"],
                     "cv_folds": CONFIG["cv_folds"], "scoring": CONFIG["scoring"]},
        "busqueda_solo_con_train": busqueda,
        "resultados_test_parametros_fijos": res_fijos,
        "resultados_test_hiperparametros_ajustados": res_aj,
        "diagnostico_senal": diag,
        "entorno": {"python": platform.python_version(), "numpy": np.__version__,
                    "pandas": pd.__version__, "scikit_learn": sklearn.__version__},
    }
    predicciones = pd.DataFrame({"fila_original": test, "y_true": y_te.to_numpy(),
                                 "proba_base": prob_fijos["base_mayoritaria"],
                                 "proba_logistica_fija": prob_fijos["regresion_logistica"],
                                 "proba_arbol_fijo": prob_fijos["arbol_decision"],
                                 "proba_logistica_ajustada": prob_aj["regresion_logistica"],
                                 "proba_arbol_ajustado": prob_aj["arbol_decision"]})
    if guardar:
        destino = RAIZ / CONFIG["salida"]
        destino.mkdir(parents=True, exist_ok=True)
        (destino / "metricas.json").write_text(
            json.dumps(informe, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
        predicciones.to_csv(destino / "predicciones_test.csv", index=False)
        filas = []
        for nombre, g in ajustados.items():
            r = pd.DataFrame(g.cv_results_)[["params", "mean_test_score", "std_test_score", "rank_test_score"]]
            r.insert(0, "modelo", nombre)
            r["params"] = r["params"].astype(str)
            filas.append(r)
        pd.concat(filas).to_csv(destino / "busqueda_hiperparametros.csv", index=False)
    return {"informe": informe, "predicciones": predicciones, "modelos_fijos": fijos,
            "modelos_ajustados": {n: g.best_estimator_ for n, g in ajustados.items()},
            "X": X, "y": y, "train": train, "test": test}


def main():
    r = ejecutar()
    i = r["informe"]
    print("Fuente:", i["fuente"], "| filas:", i["datos"]["filas"], "| train/test:", i["n_train"], "/", i["n_test"])
    for titulo, clave in (("Parámetros fijos", "resultados_test_parametros_fijos"),
                          ("Hiperparámetros ajustados con train", "resultados_test_hiperparametros_ajustados")):
        print("\n" + titulo + " (resultados en test)")
        for n, m in i[clave].items():
            print(f"  {n:22s} accuracy={m['accuracy']:.4f}  AUC={m['auc']:.4f}  recall1={m['recall_clase1']:.4f}")
    print("\nArchivos escritos en", CONFIG["salida"])


if __name__ == "__main__":
    main()
