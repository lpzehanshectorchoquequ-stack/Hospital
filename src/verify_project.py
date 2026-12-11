"""Ejecutar notebooks vigentes desde kernels limpios; detenerse ante un error."""
import argparse
import json
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT=Path(__file__).resolve().parents[1]


def execute(path,kernel):
    notebook=nbformat.read(path,as_version=4)
    for cell in notebook.cells:
        if cell.cell_type=='code':
            cell.outputs=[]
            cell.execution_count=None
    started=time.monotonic()
    print('Ejecutando:',path.name,flush=True)
    NotebookClient(notebook,timeout=1800,kernel_name=kernel,allow_errors=False,
                   resources={'metadata':{'path':str(path.parent)}}).execute()
    nbformat.validate(notebook)
    codes=[c for c in notebook.cells if c.cell_type=='code']
    assert all(c.execution_count is not None for c in codes)
    assert not any(o.output_type=='error' for c in codes for o in c.outputs)
    nbformat.write(notebook,path)
    report={'notebook':str(path.relative_to(ROOT)).replace('\\','/'),
            'kernel_nuevo':True,'celdas_codigo':len(codes),'errores':0,
            'duracion_segundos':round(time.monotonic()-started,2)}
    print(json.dumps(report,ensure_ascii=False),flush=True)
    return report


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--kernel',default='python3')
    parser.add_argument('--all',action='store_true',help='Verificar también todos los notebooks individuales')
    parser.add_argument('--notebook',help='Ruta relativa de un notebook concreto')
    args=parser.parse_args()
    if args.notebook:
        paths=[(ROOT/args.notebook).resolve()]
    elif args.all:
        paths=sorted((ROOT/'notebooks').glob('*.ipynb'))
    else:
        paths=[ROOT/'notebooks/00_Proyecto_Final.ipynb']
    if not all(p.is_relative_to(ROOT) and p.suffix=='.ipynb' for p in paths):
        raise ValueError('La entrada debe ser un notebook del repositorio')
    destination=ROOT/'results/verification'
    destination.mkdir(parents=True,exist_ok=True)
    reports=[]
    for path in paths:
        reports.append(execute(path,args.kernel))
        (destination/'notebooks.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
