"""Ejecutar el notebook completo desde un kernel nuevo y registrar verificaciones.

Requiere nbformat, nbclient e ipykernel en el entorno seleccionado. El Excel se
indica mediante URGENCIAS_XLSX. No se consideran válidas salidas preexistentes.
"""
import argparse
import json
from pathlib import Path

import nbformat
from nbclient import NotebookClient


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--kernel',default='python3')
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    path=root/'Clusterizacion_Urgencias_Hospitalarias.ipynb'
    notebook=nbformat.read(path,as_version=4)
    for cell in notebook.cells:
        if cell.cell_type=='code':
            cell.outputs=[]
            cell.execution_count=None
    # Detenerse al primer error: no ocultar fallos para entregar un notebook.
    client=NotebookClient(notebook,timeout=1800,kernel_name=args.kernel,
                          allow_errors=False,resources={'metadata':{'path':str(root)}})
    client.execute()
    nbformat.validate(notebook)
    nbformat.write(notebook,path)
    summary=json.loads((root/'reports/clustering/Resultados.json').read_text(encoding='utf-8'))
    report={'notebook':path.name,'ejecutado_desde_kernel_nuevo':True,
            'sin_cache':True,'celdas_codigo':sum(c.cell_type=='code' for c in notebook.cells),
            'errores':0,'fuente_sha256':summary['signature']['sha256'],
            'train_n':summary['train_n'],'k':summary['k'],
            'comprobaciones':summary['comprobaciones']}
    (root/'reports/clustering/verificacion_notebook.json').write_text(
        json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False),flush=True)


if __name__=='__main__':
    main()
