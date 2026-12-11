"""Clusterización original recuperada de la entrega del equipo (noviembre de 2026).

Ejecutar: python -m src.cluster_urgencias --data RUTA_EXCEL --out results/clustering
Se conserva el experimento de 80.000 filas. El triaje solo describe grupos después
de entrenar; no define las distancias ni selecciona k. No se cargan cachés joblib.
"""
import os
os.environ.setdefault('OMP_NUM_THREADS','2')
import argparse, hashlib, json, platform, time
from pathlib import Path
import numpy as np
import pandas as pd
import sklearn
import joblib
import openpyxl
from sklearn.cluster import MiniBatchKMeans
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.metrics import silhouette_score, adjusted_rand_score
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

CONFIG = dict(version='3.0', seed=42, train_n=80000, silhouette_n=2500,
              k=list(range(2,7)), age_range=[0,120], sex_weight=0.5)
COLORS=['#176478','#56B6D0','#D49D52','#657DB3','#65A18C','#9F779B']

def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''): h.update(b)
    return h.hexdigest()

def run(data, out=None):
    """Lee el Excel completo y vuelve a entrenar, sin reutilizar resultados previos."""
    data=Path(data); out=Path(out or Path(__file__).resolve().parents[1]/'results/clustering')
    if not data.is_file():
        raise FileNotFoundError('Falta el Excel español. Indica --data o URGENCIAS_XLSX en el notebook; consulta docs/CLUSTERIZACION_REPRODUCIBLE.md.')
    out.mkdir(exist_ok=True,parents=True)
    signature=dict(sha256=sha(data),codigo_sha256=sha(__file__),config=dict(CONFIG),sklearn=sklearn.__version__,pandas=pd.__version__,numpy=np.__version__,
                   python=platform.python_version(),openpyxl=openpyxl.__version__,joblib=joblib.__version__,matplotlib=matplotlib.__version__)
    print('Leyendo todas las filas del Excel (sin caché)...',flush=True)
    w=openpyxl.load_workbook(data,read_only=True,data_only=True)
    try:
        it=w.active.values; headers=next(it)
        raw=pd.DataFrame(it,columns=headers)
    finally:
        w.close()
    print('Lectura completa',raw.shape,flush=True)
    if raw.shape[1]!=11:
        raise ValueError('Revisar estructura: se requieren las once columnas originales')
    expected=['Fecha de atención','Día de la semana','Hora','Nivel de triaje','Zona Básica de Salud','Ámbito de procedencia','Hospital','Área','Provincia','Edad','Sexo']
    if [str(c).strip() for c in raw.columns] != expected:
        raise ValueError('Los encabezados o su orden cambiaron. Revisar antes de modelar.')
    audit={'filas_originales':len(raw),'columnas':[str(c) for c in raw.columns],
           'tipos':{str(c):str(t) for c,t in raw.dtypes.items()},'nulos_por_columna':{str(c):int(v) for c,v in raw.isna().sum().items()},
           'duplicados_exactos':int(raw.duplicated().sum()),'filas_vacias':int(raw.isna().all(axis=1).sum())}
    # Sin identificador de episodio, coincidencias no prueban duplicación de pacientes.
    age=pd.to_numeric(raw.iloc[:,9],errors='coerce')
    times=raw.iloc[:,2].astype(str).str.extract(r'^(\d{1,2}):(\d{2})(?::\d{2})?$').astype(float)
    hour=times[0]+times[1]/60
    hour=hour.where(times[0].between(0,23)&times[1].between(0,59))
    date=pd.to_datetime(raw.iloc[:,0],errors='coerce')
    sex=raw.iloc[:,10].fillna('Desconocido').astype(str).str.strip().replace({'':'Desconocido'})
    tri=pd.to_numeric(raw.iloc[:,3],errors='coerce'); tri=tri.where(tri.isin([1,2,3,4,5]))
    valid=age.between(0,120)&hour.notna()&date.notna()&~raw.isna().all(axis=1)
    audit.update(edades_invalidas=int((~age.between(0,120)).sum()),edades_mayores_100_validas=int(age.between(101,120).sum()),
                 horas_invalidas=int(hour.isna().sum()),fechas_invalidas=int(date.isna().sum()),triajes_invalidos=int(tri.isna().sum()),
                 fechas_min=str(date.min()),fechas_max=str(date.max()),excluidos=int((~valid).sum()),sexo=sex.value_counts().to_dict())
    df=pd.DataFrame(dict(fila_excel=np.arange(len(raw))+2,edad=age,hora=hour,sexo=sex,triaje=tri,fecha=date))[valid].reset_index(drop=True)
    del raw
    audit['edad_cuantiles']=df.edad.quantile([0,.01,.25,.5,.75,.99,1]).to_dict()
    if len(df) < max(CONFIG['k']) + 1:
        raise ValueError('No hay suficientes filas válidas para evaluar todos los k configurados')
    rng=np.random.default_rng(CONFIG['seed']); train=rng.choice(len(df),min(CONFIG['train_n'],len(df)),replace=False)
    ev=rng.choice(len(train),min(CONFIG['silhouette_n'],len(train)),replace=False)
    # Muestra aleatoria simple: equiprobable; se informa desviación de proporciones.
    audit['muestreo']={'metodo':'Aleatorio simple sin reemplazo; todas las filas válidas tienen igual probabilidad',
       'n_entrenamiento':len(train),'desviacion_sexo_pp':((df.iloc[train].sexo.value_counts(normalize=True)-df.sexo.value_counts(normalize=True))*100).fillna(0).to_dict(),
       'desviacion_triaje_pp':((df.iloc[train].triaje.value_counts(normalize=True)-df.triaje.value_counts(normalize=True))*100).fillna(0).to_dict()}
    enc=OneHotEncoder(handle_unknown='ignore',sparse_output=False).fit(df.iloc[train][['sexo']])
    sexarr=enc.transform(df[['sexo']]).astype('float32')*CONFIG['sex_weight']
    candidates=[]; fitted={}
    for rep in ['lineal','ciclica']:
        a=df.edad.to_numpy(); h=df.hora.to_numpy()
        numeric=np.c_[a,h] if rep=='lineal' else np.c_[a,np.sin(2*np.pi*h/24),np.cos(2*np.pi*h/24)]
        scaler=StandardScaler().fit(numeric[train]); x=np.c_[scaler.transform(numeric),sexarr].astype('float32')
        for k in CONFIG['k']:
            m=MiniBatchKMeans(n_clusters=k,random_state=CONFIG['seed'],n_init=10,batch_size=4096,max_iter=150).fit(x[train])
            labels=m.predict(x[train])
            # Silhouette usa distancias entre observaciones: se calcula siempre
            # en la misma muestra para comparar k dentro de cada representación.
            sampled_labels=labels[ev]
            score=float(silhouette_score(x[train][ev],sampled_labels)) if 1<len(np.unique(sampled_labels))<len(ev) else np.nan
            sizes=np.bincount(labels,minlength=k)/len(train)
            candidates.append(dict(representacion=rep,k=k,silhouette=score,min_grupo_pct=float(sizes.min()*100),inercia=float(m.inertia_)))
            fitted[rep,k]=(m,scaler)
            print(rep,k,round(score,4),flush=True)
    metrics=pd.DataFrame(candidates)
    # Escoger representación cíclica por continuidad 23:59-00:00; no comparar
    # Silhouette entre espacios distintos como si fueran la misma distancia.
    eligible=metrics[(metrics.representacion=='ciclica')&(metrics.min_grupo_pct>=5)&metrics.silhouette.notna()]
    if eligible.empty:
        raise ValueError('Ningún candidato cíclico cumple el mínimo de grupo del 5 % y Silhouette definido')
    best=eligible.loc[eligible.silhouette.idxmax()]; k=int(best.k)
    model,scaler=fitted['ciclica',k]
    numeric=np.c_[df.edad,np.sin(2*np.pi*df.hora/24),np.cos(2*np.pi*df.hora/24)]
    x=np.c_[scaler.transform(numeric),sexarr].astype('float32'); df['cluster']=model.predict(x)
    # Sensibilidad de inicialización y de inclusión de sexo, sin cambiar el resultado elegido.
    other=MiniBatchKMeans(n_clusters=k,random_state=73,n_init=10,batch_size=4096).fit(x[train])
    stability=float(adjusted_rand_score(df.cluster.iloc[train],other.predict(x[train])))
    nose=MiniBatchKMeans(n_clusters=k,random_state=42,n_init=10,batch_size=4096).fit(x[train,:3])
    sex_sensitivity=float(adjusted_rand_score(df.cluster.iloc[train],nose.predict(x[train,:3])))
    profiles=[]
    for c,g in df.groupby('cluster'):
        bins=pd.cut(g.hora,[0,6,12,18,24],right=False,labels=['00–06 h','06–12 h','12–18 h','18–24 h'])
        predominant=str(bins.value_counts().idxmax())
        name=f"C{c}: mediana {g.edad.median():.0f} años · {predominant}"
        row=dict(cluster=int(c),nombre=name,n=len(g),porcentaje=100*len(g)/len(df),edad_media=g.edad.mean(),edad_p25=g.edad.quantile(.25),edad_mediana=g.edad.median(),edad_p75=g.edad.quantile(.75),horario_predominante=predominant,horario_predominante_pct=100*bins.value_counts(normalize=True).max(),triaje_valido=int(g.triaje.notna().sum()),triaje45_n=int(g.triaje.isin([4,5]).sum()),triaje45_pct=100*g.triaje.isin([4,5]).sum()/g.triaje.notna().sum())
        for s,p in g.sexo.value_counts(normalize=True).items(): row['sexo_'+s+'_pct']=p*100
        for t in range(1,6): row[f'triaje{t}_pct']=100*(g.triaje==t).sum()/g.triaje.notna().sum()
        profiles.append(row)
    profiles=pd.DataFrame(profiles); high=profiles.loc[profiles.triaje45_pct.idxmax()]; low=profiles.loc[profiles.triaje45_pct.idxmin()]
    finding=f"{high['nombre']}: {high.triaje45_pct:.1f}% de triajes 4–5, frente a {low.triaje45_pct:.1f}% en C{int(low.cluster)}; diferencia de {high.triaje45_pct-low.triaje45_pct:.1f} puntos porcentuales."
    result=dict(signature=signature,model=model,scaler=scaler,encoder=enc,feature_names=['edad_z','hora_sin_z','hora_cos_z']+enc.get_feature_names_out().tolist(),
       audit=audit,metrics=metrics,profiles=profiles,labels=df[['fila_excel','cluster']],data=df,train_indices=train,k=k,silhouette=float(best.silhouette),stability_ari=stability,sex_sensitivity_ari=sex_sensitivity,finding=finding,
       selection='Representación cíclica: respeta continuidad del reloj. Mayor Silhouette entre k=2–6 con grupos >=5%; sin usar triaje.',versions=dict(python=platform.python_version(),sklearn=sklearn.__version__,pandas=pd.__version__))
    # Guardar solo el modelo y sus transformaciones: el artefacto no incluye
    # registros clínicos ni etiquetas por fila. No se carga para validar esta corrida.
    joblib.dump({key:result[key] for key in ['signature','model','scaler','encoder','feature_names','k']},out/'Modelo_Clusterizacion.joblib',compress=3)
    profiles.to_csv(out/'Perfiles_Clusters.csv',index=False,encoding='utf-8-sig')
    metrics.to_csv(out/'Seleccion_Clusters.csv',index=False)
    # Las asignaciones permanecen en memoria para verificar conteos; se publican
    # perfiles agregados, sin referencias a episodios individuales del Excel.
    (out/'Auditoria.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2,default=str),encoding='utf8')
    summary={a:result[a] for a in ['k','silhouette','stability_ari','sex_sensitivity_ari','finding','selection']}
    summary.update(n=len(df),train_n=len(train),profiles=profiles.to_dict('records'))
    summary['signature']=signature
    summary['sha256_indices_entrenamiento']=hashlib.sha256(np.asarray(train,dtype='<i8').tobytes()).hexdigest()
    summary['sha256_etiquetas']=hashlib.sha256(np.asarray(df.cluster,dtype='<i8').tobytes()).hexdigest()
    summary['comprobaciones']={'suma_perfiles':int(profiles.n.sum())==len(df),
       'porcentajes_suman_100':bool(np.isclose(profiles.porcentaje.sum(),100)),
       'triaje45_no_supera_validos':bool((profiles.triaje45_n<=profiles.triaje_valido).all())}
    if not all(summary['comprobaciones'].values()):
        raise ValueError('Los perfiles no concilian con las asignaciones')
    (out/'Resultados.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
    plot(result,out)
    return result

def plot(r,out):
    d=r['data']; p=r['profiles']; dest=Path(out)/'graficos'; dest.mkdir(exist_ok=True)
    plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white'})
    sample=d.sample(min(16000,len(d)),random_state=42)
    fig,ax=plt.subplots(figsize=(11,6))
    for c in range(r['k']):
        g=sample[sample.cluster==c]; ax.scatter(g.hora,g.edad,s=4,alpha=.2,color=COLORS[c],label=f'C{c}')
    ax.set(xlabel='Hora de atención registrada (no necesariamente llegada)',ylabel='Edad (años)',title='La edad y el horario distinguen los perfiles de atención',xlim=(0,24)); ax.legend(markerscale=4)
    fig.tight_layout(); fig.savefig(dest/'01_grupos.png',dpi=240); plt.close(fig)
    for col,title,ylabel,name in [('n','Los perfiles tienen distintos volúmenes de atención','Registros','02_tamanos.png'),('triaje45_pct','La proporción de triajes 4–5\nvaría entre perfiles','Triajes 4–5 entre triajes válidos (%)','03_triaje45.png')]:
        fig,ax=plt.subplots(figsize=(10,5)); bars=ax.bar([f'C{c}' for c in p.cluster],p[col],color=COLORS[:r['k']])
        for b,(_,row) in zip(bars,p.iterrows()):
            label=f"{row.n:,.0f}\n({row.porcentaje:.1f}%)" if col=='n' else f'{row[col]:.1f}%'
            ax.text(b.get_x()+b.get_width()/2,b.get_height(),label,ha='center',va='bottom')
        ax.set(title=title,ylabel=ylabel); ax.set_ylim(0,p[col].max()*1.23); fig.tight_layout(); fig.savefig(dest/name,dpi=240); plt.close(fig)

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--data',required=True); ap.add_argument('--out'); args=ap.parse_args(); run(args.data,args.out)

