import unittest
from src.model_evaluation import evaluar


class EvaluacionTest(unittest.TestCase):
    def test_conteos_manuales(self):
        r = evaluar([0, 0, 0, 1, 1], [0.1, 0.2, 0.8, 0.3, 0.9])
        self.assertEqual(r['matriz_confusion'], [[2, 1], [1, 1]])
        self.assertAlmostEqual(r['accuracy'], 3 / 5)
        self.assertAlmostEqual(r['por_clase']['1']['precision'], 1 / 2)
        self.assertAlmostEqual(r['por_clase']['0']['recall'], 2 / 3)
        self.assertAlmostEqual(r['auc_roc'], 5 / 6)

    def test_perfecto_e_invertido(self):
        self.assertEqual(evaluar([0, 1], [0, 1])['auc_roc'], 1)
        self.assertEqual(evaluar([0, 1], [1, 0])['accuracy'], 0)

    def test_base_constante(self):
        r = evaluar([0, 0, 1, 1], [1, 1, 1, 1])
        self.assertEqual(r['auc_roc'], 0.5)
        self.assertEqual(r['por_clase']['0']['precision'], 0)
        self.assertEqual(r['matriz_confusion'], [[0, 2], [0, 2]])

    def test_una_clase(self):
        r = evaluar([1, 1], [0.8, 0.9])
        self.assertIsNone(r['auc_roc'])
        self.assertIsNone(r['tasa_fp'])
        self.assertEqual(r['matriz_confusion'], [[0, 0], [0, 2]])

    def test_entradas_invalidas(self):
        for y, p in [([], []), ([0], [0, 1]), ([2], [0.5]),
                     ([0], [float('nan')]), ([1], [1.1]), ([[0]], [0.1])]:
            with self.subTest(y=y, p=p), self.assertRaises(ValueError):
                evaluar(y, p)
        with self.assertRaises(ValueError):
            evaluar([0, 1], [0, 1], umbral=-1)


if __name__ == '__main__':
    unittest.main()
