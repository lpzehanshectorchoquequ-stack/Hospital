"""Pruebas de la fase de modelado. Ejecutar desde la raíz:  python -m unittest tests.test_modeling -v"""
import hashlib
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from src import modeling as M

# Valores publicados por Dilan en feat/model-evaluation (reports/evaluation/metrics.json).
INDICES_TEST_DILAN = "c612a2ca2cd240a6"          # primeros 16 caracteres del SHA-256
SHA_CSV_CRLF_DILAN = "7831ba8f696d9fec"          # el CSV con finales de línea de Windows
DILAN = {"regresion_logistica": (0.4933, 0.4973), "arbol_decision": (0.5963, 0.4857),
         "base_mayoritaria": (0.5967, 0.5000)}   # (accuracy, AUC) en test


class PruebasModelado(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.datos = M.cargar()
        cls.X, cls.y, cls.control = M.preparar(cls.datos)
        cls.train, cls.test = M.particion(cls.y)
        cls.res = M.ejecutar(guardar=False)

    def test_fuente_es_el_csv_de_15000_episodios(self):
        self.assertEqual(self.control["filas"], 15000)
        self.assertEqual((self.control["objetivo_1"], self.control["objetivo_0"]), (8949, 6051))
        contenido = M.ruta_fuente().read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        self.assertTrue(hashlib.sha256(contenido).hexdigest().startswith(SHA_CSV_CRLF_DILAN))

    def test_el_triaje_no_es_predictor(self):
        self.assertEqual(list(self.X.columns), M.ENTRADAS)
        self.assertFalse(any("triaje" in c.lower() for c in self.X.columns))

    def test_objetivo_marca_solo_triajes_4_y_5(self):
        esperado = self.datos["Nivel de triaje"].isin([4, 5]).astype(int)
        self.assertTrue(self.y.equals(esperado))

    def test_particion_sin_solape_estratificada_y_igual_a_dilan(self):
        self.assertEqual((len(self.train), len(self.test)), (12000, 3000))
        self.assertEqual(len(set(self.train) & set(self.test)), 0)
        self.assertLess(abs(self.y.iloc[self.train].mean() - self.y.iloc[self.test].mean()), 0.001)
        self.assertTrue(M.hash_indices(self.test).startswith(INDICES_TEST_DILAN))

    def test_todos_los_modelos_se_evaluan_sobre_las_mismas_filas_de_test(self):
        p = self.res["predicciones"]
        self.assertEqual(len(p), 3000)
        self.assertEqual(sorted(p["fila_original"]), sorted(self.test))
        self.assertTrue(np.array_equal(p["y_true"].to_numpy(), self.y.iloc[p["fila_original"]].to_numpy()))

    def test_el_escalado_se_aprende_solo_con_train(self):
        modelo = self.res["modelos_fijos"]["regresion_logistica"]
        escalador = modelo.named_steps["prep"].named_transformers_["numericas"]
        media_train = self.X.iloc[self.train][["Edad", "Hora_num"]].mean().to_numpy()
        media_todo = self.X[["Edad", "Hora_num"]].mean().to_numpy()
        np.testing.assert_allclose(escalador.mean_, media_train)
        self.assertFalse(np.allclose(escalador.mean_, media_todo, atol=1e-12))

    def test_clase_positiva_es_la_columna_de_la_clase_1(self):
        for modelo in self.res["modelos_fijos"].values():
            self.assertEqual(list(modelo.classes_), [0, 1])

    @unittest.skipUnless((M.RAIZ / "data" / "procesado" / "entradas_modelo.csv").exists(),
                         "Se activa cuando la preparación de Kathlen esté en develop.")
    def test_entradas_y_objetivo_coinciden_con_la_preparacion_de_kathlen(self):
        carpeta = M.RAIZ / "data" / "procesado"
        entradas = pd.read_csv(carpeta / "entradas_modelo.csv")
        objetivo = pd.read_csv(carpeta / "y_triaje.csv")["Objetivo_Triaje_45"]
        self.assertEqual(list(entradas.columns), M.ENTRADAS)
        self.assertTrue(entradas.astype(self.X.dtypes.to_dict()).equals(self.X.reset_index(drop=True)))
        self.assertTrue((objetivo.to_numpy() == self.y.to_numpy()).all())

    def test_replica_los_numeros_de_dilan_con_parametros_fijos(self):
        r = self.res["informe"]["resultados_test_parametros_fijos"]
        for nombre, (acc, auc) in DILAN.items():
            self.assertAlmostEqual(r[nombre]["accuracy"], acc, places=4, msg=nombre)
            self.assertAlmostEqual(r[nombre]["auc"], auc, places=4, msg=nombre)

    def test_hiperparametros_elegidos_pertenecen_a_las_rejillas(self):
        b = self.res["informe"]["busqueda_solo_con_train"]
        for modelo, rejilla in (("regresion_logistica", M.CONFIG["rejilla_logistica"]),
                                ("arbol_decision", M.CONFIG["rejilla_arbol"])):
            for clave, valores in rejilla.items():
                self.assertIn(b[modelo]["mejores_parametros"][clave.replace("clf__", "")], valores)

    def test_la_busqueda_no_ve_las_etiquetas_de_test(self):
        """Si se barajan las etiquetas de test, la elección de hiperparámetros no cambia."""
        X_tr, y_tr = self.X.iloc[self.train], self.y.iloc[self.train]
        a = M.buscar(M.pipeline_arbol(), M.CONFIG["rejilla_arbol"], X_tr, y_tr).best_params_
        y_alterada = self.y.copy()
        y_alterada.iloc[self.test] = np.random.default_rng(1).permutation(y_alterada.iloc[self.test].to_numpy())
        b = M.buscar(M.pipeline_arbol(), M.CONFIG["rejilla_arbol"], self.X.iloc[self.train],
                     y_alterada.iloc[self.train]).best_params_
        self.assertEqual(a, b)

    def test_resultados_reproducibles(self):
        otra = M.ejecutar(guardar=False)
        pd.testing.assert_frame_equal(self.res["predicciones"], otra["predicciones"])
        self.assertEqual(self.res["informe"]["busqueda_solo_con_train"],
                         otra["informe"]["busqueda_solo_con_train"])

    def test_metricas_con_casos_conocidos(self):
        m = M.metricas([0, 0, 1, 1], [0.1, 0.9, 0.2, 0.8])
        self.assertEqual(m["matriz_confusion"], [[1, 1], [1, 1]])
        self.assertAlmostEqual(m["auc"], 0.5)  # 2 de 4 pares positivo-negativo bien ordenados
        self.assertEqual(M.metricas([1, 1, 0, 0], [0.9, 0.8, 0.1, 0.2])["auc"], 1.0)

    def test_entradas_invalidas_se_rechazan(self):
        mala = self.datos.copy()
        mala.loc[0, "Nivel de triaje"] = 9
        with self.assertRaises(ValueError):
            M.preparar(mala)
        mala = self.datos.copy()
        mala.loc[0, "Hora"] = "99:99"
        with self.assertRaises(ValueError):
            M.preparar(mala)


if __name__ == "__main__":
    unittest.main()
