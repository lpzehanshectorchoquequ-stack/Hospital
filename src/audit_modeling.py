"""Verificación independiente de las predicciones publicadas por Hans.

No ajusta hiperparámetros ni cambia etiquetas o probabilidades de prueba.
Uso: python -m src.audit_modeling --report informe.json --predictions predicciones.csv
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from src.model_evaluation import evaluar

ROOT = Path(__file__).resolve().parents[1]
MODELING_COMMIT = '78c1bec22abff0d4263d2338e691ac6cdb048a4f'


def auditar(informe, predicciones):
    datos = pd.read_csv(ROOT / 'data/raw/dataset_hospital_obredo_triaje.csv')
    y = datos['Nivel de triaje'].isin([4, 5]).astype(int)
    train, test = train_test_split(np.arange(len(y)), test_size=.2, stratify=y, random_state=42)
    if not np.array_equal(predicciones['fila_original'].to_numpy(), test):
        raise ValueError('Las filas de prueba o su orden no coinciden')
    if not np.array_equal(predicciones['y_true'].to_numpy(), y.iloc[test].to_numpy()):
        raise ValueError('Las etiquetas no coinciden con el CSV')
    huella = hashlib.sha256(np.asarray(test, dtype='<i8').tobytes()).hexdigest()
    if huella != informe['sha256_indices_test']:
        raise ValueError('Huella de prueba distinta')
    mapa = {
        'base_mayoritaria': ('proba_base', 'resultados_test_parametros_fijos', 'base_mayoritaria'),
        'logistica_fija': ('proba_logistica_fija', 'resultados_test_parametros_fijos', 'regresion_logistica'),
        'arbol_fijo': ('proba_arbol_fijo', 'resultados_test_parametros_fijos', 'arbol_decision'),
        'logistica_ajustada': ('proba_logistica_ajustada', 'resultados_test_hiperparametros_ajustados', 'regresion_logistica'),
        'arbol_ajustado': ('proba_arbol_ajustado', 'resultados_test_hiperparametros_ajustados', 'arbol_decision'),
    }
    resultados = {}
    for nombre, (columna, bloque, modelo) in mapa.items():
        m = evaluar(y.iloc[test], predicciones[columna])
        referencia = informe[bloque][modelo]
        for clave, origen in [('accuracy', 'accuracy'), ('auc_roc', 'auc'), ('balanced_accuracy', 'balanced_accuracy')]:
            if not np.isclose(m[clave], referencia[origen], atol=1e-12, rtol=0):
                raise ValueError(f'{nombre}: no coincide {clave}')
        for clave in ['precision', 'recall', 'f1']:
            if not np.isclose(m['por_clase']['1'][clave], referencia[clave + '_clase1'], atol=1e-12, rtol=0):
                raise ValueError(f'{nombre}: no coincide {clave}')
        if m['matriz_confusion'] != referencia['matriz_confusion']:
            raise ValueError(f'{nombre}: matriz distinta')
        resultados[nombre] = m
    return {'autor': 'Dilan Jose Paco Garcia', 'modeling_commit': MODELING_COMMIT,
            'n_train': len(train), 'n_test': len(test), 'sha256_indices_test': huella,
            'filas_y_etiquetas_verificadas': True, 'metricas_coinciden_con_hans': True,
            'alcance': 'Recalculo de predicciones publicadas; no vuelve a ejecutar la busqueda CV de Hans.',
            'decision': 'Ningun clasificador adecuado para derivacion individual; usar analisis descriptivo para planificacion exploratoria.',
            'resultados': resultados}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--report', required=True)
    parser.add_argument('--predictions', required=True)
    args = parser.parse_args()
    informe = json.loads(Path(args.report).read_text(encoding='utf-8-sig'))
    predicciones = pd.read_csv(args.predictions, encoding='utf-8-sig')
    resultado = auditar(informe, predicciones)
    destino = ROOT / 'results/evaluation/auditoria_hans.json'
    destino.write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('Verificados: mismas 3000 filas, etiquetas y metricas de cinco modelos.')


if __name__ == '__main__':
    main()
