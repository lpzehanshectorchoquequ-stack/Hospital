"""Controles de integridad y de no uso del triaje en los agrupamientos."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from src import cluster_urgencias as clustering


class ClusteringTest(unittest.TestCase):
    def test_archivo_ausente(self):
        with self.assertRaises(FileNotFoundError):
            clustering.run('excel_que_no_existe.xlsx')

    def test_esquema_invalido(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'fuente.xlsx'
            pd.DataFrame({'incorrecta':[1]}).to_excel(p,index=False)
            with self.assertRaisesRegex(ValueError,'once columnas'):
                clustering.run(p,Path(tmp)/'salida')

    def test_triaje_no_define_grupos_y_denominadores(self):
        # Fuente sintética de prueba: no se utiliza como evidencia del hospital.
        rng=np.random.default_rng(19)
        n=600
        df=pd.DataFrame({'Fecha de atención':['2025-01-01']*n,
            'Día de la semana':['miércoles']*n,
            'Hora':[f'{h:02}:00' for h in rng.integers(0,24,n)],
            'Nivel de triaje':rng.integers(1,6,n),
            'Zona Básica de Salud':['Z']*n,'Ámbito de procedencia':['A']*n,
            'Hospital':['H']*n,'Área':['A']*n,'Provincia':['P']*n,
            'Edad':rng.integers(0,100,n),'Sexo':rng.choice(['Mujer','Hombre'],n)})
        with tempfile.TemporaryDirectory() as tmp, patch.dict(clustering.CONFIG,{'k':[2,3],'train_n':400,'silhouette_n':120}), patch.object(clustering,'plot'):
            p=Path(tmp)/'fuente.xlsx'
            df.to_excel(p,index=False)
            first=clustering.run(p,Path(tmp)/'a')
            # Mismas entradas, distinto triaje: las etiquetas deben ser idénticas.
            df['Nivel de triaje']=4
            df.to_excel(p,index=False)
            second=clustering.run(p,Path(tmp)/'b')
            np.testing.assert_array_equal(first['labels']['cluster'],second['labels']['cluster'])
            self.assertEqual(first['k'],second['k'])
            self.assertEqual(int(first['profiles'].n.sum()),n)
            self.assertAlmostEqual(first['profiles'].porcentaje.sum(),100)
            self.assertTrue((second['profiles'].triaje45_pct==100).all())
            self.assertEqual(len(np.unique(first['train_indices'])),400)


if __name__=='__main__':
    unittest.main()
