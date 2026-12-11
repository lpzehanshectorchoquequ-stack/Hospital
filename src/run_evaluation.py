"""Experimento reproducible sobre el CSV original; ejecutar desde la raíz."""
import hashlib
import json
import platform
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

from src.model_evaluation import evaluar

ROOT = Path(__file__).resolve().parents[1]


def main():
    archivo = ROOT / 'data/raw/dataset_hospital_obredo_triaje.csv'
    df = pd.read_csv(archivo)
    requeridas = ['Nivel de triaje', 'Edad', 'Sexo', 'Hora', 'Día']
    if df[requeridas].isna().any().any():
        raise ValueError('El CSV contiene valores ausentes')
    if not df['Nivel de triaje'].isin([1, 2, 3, 4, 5]).all():
        raise ValueError('Triaje fuera de rango')
    X = df[['Edad', 'Sexo', 'Día']].copy()
    X['Hora_num'] = pd.to_datetime(df['Hora'], format='%H:%M', errors='raise').dt.hour
    if not pd.to_numeric(X['Edad'], errors='raise').between(0, 120).all():
        raise ValueError('Edad fuera de rango')
    y = df['Nivel de triaje'].isin([4, 5]).astype(int)
    train, test = train_test_split(np.arange(len(df)), test_size=0.2,
                                   stratify=y, random_state=42)
    assert not set(train) & set(test)

    def prep():
        return ColumnTransformer([
            ('numericas', StandardScaler(), ['Edad', 'Hora_num']),
            ('categoricas', OneHotEncoder(handle_unknown='ignore', drop='first'), ['Sexo', 'Día'])])

    # Parámetros fijados antes de observar test; no se optimizan con sus etiquetas.
    modelos = {
        'base_mayoritaria': DummyClassifier(strategy='most_frequent'),
        'regresion_logistica': make_pipeline(prep(), LogisticRegression(
            max_iter=1000, class_weight='balanced', random_state=42)),
        'arbol_decision': make_pipeline(prep(), DecisionTreeClassifier(
            max_depth=3, min_samples_leaf=20, random_state=42)),
    }
    resultados = {}
    for nombre, modelo in modelos.items():
        modelo.fit(X.iloc[train], y.iloc[train])
        columna = list(modelo.classes_).index(1)
        p = modelo.predict_proba(X.iloc[test])[:, columna]
        resultados[nombre] = evaluar(y.iloc[test].to_numpy(), p)
    informe = {
        'fuente': 'dataset_hospital_obredo_triaje.csv',
        'sha256': hashlib.sha256(archivo.read_bytes()).hexdigest(),
        'seed': 42, 'n_train': len(train), 'n_test': len(test),
        'sha256_indices_test': hashlib.sha256(np.asarray(test, dtype='<i8').tobytes()).hexdigest(),
        'parametros': {'logistica': {'class_weight': 'balanced', 'max_iter': 1000},
                       'arbol': {'max_depth': 3, 'min_samples_leaf': 20}},
        'entorno': {'python': platform.python_version(), 'numpy': np.__version__,
                    'pandas': pd.__version__, 'scikit_learn': sklearn.__version__},
        'resultados': resultados,
    }
    destino = ROOT / 'results/evaluation'
    destino.mkdir(parents=True, exist_ok=True)
    (destino / 'metrics.json').write_text(json.dumps(informe, indent=2, ensure_ascii=False,
                                                   allow_nan=False) + '\n', encoding='utf-8')
    print(json.dumps(resultados, indent=2))


if __name__ == '__main__':
    main()
