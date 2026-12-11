"""Flujo integrado CRISP-DM. Reutiliza los aportes del equipo sin mezclar fuentes."""
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from src import data_preparation as preparation
from src import data_understanding as eda
from src import modeling
from src.audit_modeling import auditar
from src.run_evaluation import main as evaluate_fixed

ROOT=Path(__file__).resolve().parents[1]
CSV=ROOT/'data/raw/dataset_hospital_obredo_triaje.csv'


def write_json(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')


def run_csv():
    """EDA, preparación, búsqueda solo en train y evaluación independiente."""
    quality,tables=eda.ejecutar(CSV,ROOT/'results/eda')
    data=preparation.cargar(CSV)
    episodes,X,y,control=preparation.preparar(data)
    preparation.comprobar(data,episodes,X,y)
    preparation.guardar(episodes,X,y,control,preparation.SALIDA)
    models=modeling.ejecutar()
    # El pipeline independiente de Dilan vuelve a entrenar los modelos fijos.
    # Se contrasta con Hans; no se retocan resultados al observar la prueba.
    with contextlib.redirect_stdout(io.StringIO()):
        evaluate_fixed()
    fixed=json.loads((ROOT/'results/evaluation/metrics.json').read_text(encoding='utf-8'))
    for name,m in fixed['resultados'].items():
        reference=models['informe']['resultados_test_parametros_fijos'][name]
        assert np.isclose(m['accuracy'],reference['accuracy'],rtol=0,atol=1e-12)
        assert np.isclose(m['auc_roc'],reference['auc'],rtol=0,atol=1e-12)
        assert m['matriz_confusion']==reference['matriz_confusion']
    assert fixed['sha256_indices_test']==models['informe']['sha256_indices_test']
    audit=auditar(models['informe'],models['predicciones'])
    audit['origen_integrado']={'archivo':'src/modeling.py','sha256':hashlib.sha256((ROOT/'src/modeling.py').read_bytes()).hexdigest()}
    write_json(ROOT/'results/evaluation/auditoria_hans.json',audit)
    comparisons=[]
    for name,m in audit['resultados'].items():
        c=m['por_clase']['1']
        comparisons.append({'modelo':name,'accuracy':m['accuracy'],'precision':c['precision'],
                            'recall':c['recall'],'f1':c['f1'],'auc':m['auc_roc'],
                            'recall_clase0':m['por_clase']['0']['recall'],'fp':m['fp'],'fn':m['fn']})
    comparison=pd.DataFrame(comparisons)
    comparison.to_csv(ROOT/'results/evaluation/comparacion_modelos.csv',index=False)
    plot_evaluation(audit,comparison)
    return {'quality':quality,'tables':tables,'preparation':control,
            'models':models,'audit':audit,'comparison':comparison}


def plot_evaluation(audit,comparison):
    """Gráficos agregados; las dos clases y sus errores permanecen visibles."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    names={'base_mayoritaria':'Base mayoritaria','logistica_fija':'Logística fija',
           'arbol_fijo':'Árbol fijo','logistica_ajustada':'Logística ajustada','arbol_ajustado':'Árbol ajustado'}
    fig,axes=plt.subplots(2,3,figsize=(12,7))
    for ax,(name,m) in zip(axes.flat,audit['resultados'].items()):
        matrix=np.array(m['matriz_confusion'])
        ax.imshow(matrix,cmap='Blues',vmin=0,vmax=1800)
        for i in range(2):
            for j in range(2):
                ax.text(j,i,str(matrix[i,j]),ha='center',va='center',color='white' if matrix[i,j]>900 else '#17262e')
        ax.set(title=names[name],xlabel='Clase predicha',ylabel='Clase real',xticks=[0,1],yticks=[0,1])
    axes.flat[-1].axis('off')
    axes.flat[-1].text(0,.6,'Clase 0: triaje 1–3\nClase 1: triaje 4–5\n\nMismas 3.000 filas de prueba.\nUmbral: 0,5.',fontsize=12)
    fig.suptitle('Los aciertos totales ocultan errores en triajes 1–3')
    fig.tight_layout()
    fig.savefig(ROOT/'results/evaluation/matrices_confusion.png',dpi=140)
    plt.close(fig)
    fig,ax=plt.subplots(figsize=(9,4))
    bars=ax.barh([names[n] for n in comparison.modelo],comparison.auc,color=['#858d93']+['#176478']*4)
    ax.axvline(.5,color='#b04d30',linestyle='--',label='Referencia de ordenamiento aleatorio: 0,5')
    ax.bar_label(bars,fmt='%.4f',padding=4)
    ax.set(xlim=(0,1),xlabel='AUC-ROC (probabilidad de clase 1)',title='Los clasificadores muestran poca capacidad de discriminación')
    ax.legend(loc='lower right',fontsize=8)
    fig.tight_layout()
    fig.savefig(ROOT/'results/evaluation/comparacion_auc.png',dpi=140)
    plt.close(fig)


def run_clustering(excel=None):
    """Agrupamiento independiente del CSV; requiere el Excel español original."""
    from src.cluster_urgencias import run
    from src.grafico_perfiles import main as plot_profiles
    path=Path(excel or os.environ.get('URGENCIAS_XLSX',ROOT/'data/raw/urgencias-hospitalarias-atendidas-20252026.xlsx'))
    result=run(path,ROOT/'results/clustering')
    result['profiles'].to_csv(ROOT/'results/clustering/perfiles_80000.csv',index=False)
    plot_profiles()
    return result


def reconcile(csv_result,clustering_result):
    """Comprobar las cifras de la entrega, no solo la ejecución de las celdas."""
    q=csv_result['quality']
    assert q['filas']==15000 and q['episodios_triaje_4_5']==8949
    assert np.isclose(q['porcentaje_triaje_4_5'],59.66)
    assert csv_result['models']['informe']['n_test']==3000
    assert csv_result['audit']['metricas_coinciden_con_hans']
    assert len(clustering_result['train_indices'])==80000
    assert clustering_result['k']==6
    assert len(clustering_result['labels'])==1048087
    assert np.isclose(clustering_result['silhouette'],.32171422243118286,atol=1e-12,rtol=0)
    assert int(clustering_result['profiles'].n.sum())==1048087
    report={'fuentes_separadas':True,'csv_episodios':15000,'csv_triaje45':8949,
            'test_comun':3000,'clasificacion_auditada':True,
            'excel_episodios_validos':1048087,'cluster_train_n':80000,
            'k':6,'silhouette':clustering_result['silhouette'],
            'fuente_excel_sha256':clustering_result['signature']['sha256'],
            'decision':'Ningun clasificador adecuado para derivacion individual; analisis descriptivo y perfiles exploratorios para planificacion.',
            'beneficios_de_espera_medidos':False}
    write_json(ROOT/'results/verification/conciliacion_final.json',report)
    return report
