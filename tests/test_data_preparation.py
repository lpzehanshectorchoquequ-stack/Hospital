"""Comprueba la preparación del CSV de 15.000 episodios y los rechazos básicos."""

import sys
import unittest
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from data_preparation import (  # noqa: E402
    COLUMNAS,
    COLUMNAS_X,
    comprobar,
    cargar,
    preparar,
    validar,
)

ENTRADA = RAIZ / "data" / "raw" / "dataset_hospital_obredo_triaje.csv"


def fila(triaje=4, edad=30, sexo="Mujer", hora="08:15", dia="Lunes"):
    return {
        "Nivel de triaje": triaje,
        "Edad": edad,
        "Sexo": sexo,
        "Hora": hora,
        "Día": dia,
    }


def tabla(filas):
    return pd.DataFrame(filas, columns=COLUMNAS)


class PreparacionSintetica(unittest.TestCase):
    def test_conserva_filas_y_deja_la_referencia_en_cero(self):
        datos = tabla(
            [
                fila(),
                fila(triaje=2, sexo="Hombre", dia="Martes", hora="15:40"),
                fila(),
            ]
        )
        episodios, variables, objetivo, control = preparar(datos)
        comprobar(datos, episodios, variables, objetivo)
        self.assertEqual(len(episodios), 3)
        self.assertEqual(control["repetidas"], 1)
        self.assertEqual(list(variables.columns), COLUMNAS_X)
        self.assertEqual(int(variables.loc[0, "Sexo_Hombre"]), 0)
        self.assertEqual(int(variables.loc[0, "Dia_Martes"]), 0)
        self.assertEqual(int(variables.loc[1, "Sexo_Hombre"]), 1)
        self.assertEqual(int(variables.loc[1, "Dia_Martes"]), 1)
        self.assertListEqual(objetivo.tolist(), [1, 0, 1])
        self.assertListEqual(variables["Edad"].tolist(), [30, 30, 30])

    def test_rechaza_vacio_triaje_edad_hora_y_categoria(self):
        with self.assertRaises(ValueError):
            validar(tabla([fila(edad=None)]))
        with self.assertRaises(ValueError):
            validar(tabla([fila(triaje=6)]))
        with self.assertRaises(ValueError):
            validar(tabla([fila(edad=121)]))
        with self.assertRaises(ValueError):
            validar(tabla([fila(hora="25:00")]))
        with self.assertRaises(ValueError):
            validar(tabla([fila(sexo="Otro")]))
        with self.assertRaises(ValueError):
            validar(tabla([fila(dia="Feriado")]))


class PreparacionReal(unittest.TestCase):
    def test_csv_de_trabajo(self):
        datos = cargar(ENTRADA)
        episodios, variables, objetivo, control = preparar(datos)
        comprobar(datos, episodios, variables, objetivo)
        self.assertEqual(control["filas"], 15000)
        self.assertEqual(control["nulos"], 0)
        self.assertEqual(control["edad_min"], 0)
        self.assertEqual(control["edad_max"], 89)
        self.assertEqual(control["repetidas"], 23)
        self.assertEqual(control["objetivo_1"], 8949)
        self.assertEqual(control["objetivo_0"], 6051)
        self.assertNotIn("Nivel de triaje", variables.columns)
        self.assertGreater(abs(float(variables["Edad"].mean())), 1)


if __name__ == "__main__":
    unittest.main()
