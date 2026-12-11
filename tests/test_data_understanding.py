"""Casos límite que los cuadernos originales no cubrían."""
import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from data_understanding import analizar, COLUMNAS, FRANJAS


class TestEDA(unittest.TestCase):
    def test_limites_y_denominadores_independientes(self):
        d = pd.DataFrame({
            "Nivel de triaje": [1, 2, 3, 4, 5, 9, None],
            "Edad": [0, 17, 18, 75, 120, -1, None],
            "Sexo": ["Mujer"] * 7,
            "Hora": ["00:00", "05:59", "06:00", "12:00", "18:00", "23:59", "12:99"],
            "Día": ["Lunes"] * 7,
        })
        antes = d.copy(deep=True)
        calidad, t = analizar(d)
        self.assertEqual(calidad["episodios_triaje_valido"], 5)
        self.assertEqual(calidad["porcentaje_triaje_4_5"], 40)
        self.assertEqual(calidad["episodios_hora_valida"], 6)
        self.assertEqual(calidad["episodios_triaje_y_hora_validos"], 5)
        self.assertEqual(t["franja"]["episodios"].tolist(), [2, 1, 1, 2])
        self.assertEqual(t["dia_noche"]["episodios"].tolist(), [2, 4])
        self.assertEqual(t["dia_noche"]["triaje_valido"].tolist(), [2, 3])
        self.assertEqual(t["dia_noche"]["triaje_4_5"].tolist(), [1, 1])
        self.assertAlmostEqual(t["dia_noche"].iloc[1]["porcentaje_4_5_dentro_turno"], 100/3)
        self.assertEqual(t["edad"]["episodios"].tolist(), [2, 1, 0, 0, 0, 2])
        self.assertEqual(t["franja_triaje"].to_numpy().sum(), 5)
        self.assertEqual(calidad["edad_no_valida_incluye_nulos"], 2)
        pd.testing.assert_frame_equal(d, antes)

    def test_vacio_sin_division_por_cero(self):
        calidad, t = analizar(pd.DataFrame(columns=COLUMNAS))
        self.assertIsNone(calidad["porcentaje_triaje_4_5"])
        self.assertEqual(list(t["franja_triaje"].index), FRANJAS)
        self.assertEqual(list(t["franja_triaje"].columns), [1, 2, 3, 4, 5])
        self.assertTrue(t["franja_triaje_porcentajes"].isna().all().all())
        self.assertTrue(t["dia_noche"]["porcentaje_4_5_dentro_turno"].isna().all())

    def test_horas_invalidas_y_categorias_ausentes(self):
        d = pd.DataFrame({"Nivel de triaje": ["4", "4", "x"], "Edad": [30, 30, 30],
                          "Sexo": ["Mujer", "Mujer", None],
                          "Hora": ["06:00", "06:00", "24:00"], "Día": ["Lunes"] * 3})
        calidad, t = analizar(d)
        self.assertEqual(calidad["combinaciones_repetidas_despues_de_primera"], 1)
        self.assertEqual(calidad["hora_no_valida_incluye_nulos"], 1)
        self.assertEqual(calidad["sexo_no_valido_incluye_nulos"], 1)
        self.assertEqual(t["triaje"]["episodios"].tolist(), [0, 0, 0, 2, 0])
        self.assertTrue(t["franja_triaje_porcentajes"].loc[FRANJAS[0]].isna().all())
        self.assertEqual(t["franja_triaje_porcentajes"].loc[FRANJAS[1], 4], 100)

    def test_esquema_incompleto(self):
        with self.assertRaisesRegex(ValueError, "Edad"):
            analizar(pd.DataFrame({"Nivel de triaje": [1]}))


if __name__ == "__main__":
    unittest.main()
