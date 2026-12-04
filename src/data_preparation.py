"""Preparación de los episodios de triaje del Hospital Obrero N.º 1.

Fase CRISP-DM: Data Preparation.
Responsable: Kathlen.
Rama: feat/data-preparation.
"""

from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ENTRADA = RAIZ / "data" / "dataset_hospital_obredo_triaje.csv"
SALIDA = RAIZ / "data" / "procesado"

COLUMNAS = ["Nivel de triaje", "Edad", "Sexo", "Hora", "Día"]
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]


def cargar(ruta):
    if not ruta.exists():
        raise FileNotFoundError("No está el archivo " + str(ruta))
    datos = pd.read_csv(ruta, encoding="utf-8")
    faltan = [columna for columna in COLUMNAS if columna not in datos.columns]
    if faltan:
        raise ValueError("Faltan columnas: " + ", ".join(faltan))
    return datos


def validar(datos):
    nulos = int(datos[COLUMNAS].isna().sum().sum())
    if nulos:
        raise ValueError("Hay " + str(nulos) + " valores vacíos.")

    triaje = pd.to_numeric(datos["Nivel de triaje"], errors="coerce")
    edad = pd.to_numeric(datos["Edad"], errors="coerce")
    if triaje.isna().any() or not triaje.isin([1, 2, 3, 4, 5]).all():
        raise ValueError("Nivel de triaje tiene valores fuera de 1 a 5.")
    if edad.isna().any() or (edad < 0).any() or (edad > 120).any():
        raise ValueError("Edad tiene valores vacíos o fuera de 0 a 120.")

    hora = pd.to_datetime(datos["Hora"], format="%H:%M", errors="coerce")
    if hora.isna().any():
        raise ValueError("Hora tiene valores que no están en formato HH:MM.")

    if not set(datos["Sexo"].unique()) <= {"Mujer", "Hombre"}:
        raise ValueError("Sexo tiene una categoría distinta de Mujer y Hombre.")
    if not set(datos["Día"].unique()) <= set(DIAS):
        raise ValueError("Día tiene una categoría fuera de lunes a domingo.")

    return {
        "filas": int(len(datos)),
        "nulos": nulos,
        "edad_min": int(edad.min()),
        "edad_max": int(edad.max()),
        "repetidas": int(datos.duplicated(keep="first").sum()),
    }


def preparar(datos):
    control = validar(datos)
    trabajo = datos.copy()
    trabajo["Hora_num"] = pd.to_datetime(trabajo["Hora"], format="%H:%M").dt.hour.astype(int)
    trabajo["Objetivo_Triaje_45"] = trabajo["Nivel de triaje"].isin([4, 5]).astype(int)

    trabajo["Sexo"] = pd.Categorical(trabajo["Sexo"], categories=["Mujer", "Hombre"])
    trabajo["Día"] = pd.Categorical(trabajo["Día"], categories=DIAS)
    indicadores = pd.get_dummies(trabajo[["Sexo", "Día"]], drop_first=True, dtype=int)
    indicadores.columns = [
        columna.replace("Día_", "Dia_")
        .replace("á", "a")
        .replace("é", "e")
        .replace("í", "i")
        .replace("ó", "o")
        .replace("ú", "u")
        for columna in indicadores.columns
    ]

    variables = pd.concat(
        [trabajo[["Edad", "Hora_num"]].reset_index(drop=True), indicadores.reset_index(drop=True)],
        axis=1,
    )
    objetivo = trabajo["Objetivo_Triaje_45"].reset_index(drop=True)
    episodios = pd.concat(
        [
            trabajo[COLUMNAS].reset_index(drop=True),
            trabajo[["Hora_num", "Objetivo_Triaje_45"]].reset_index(drop=True),
        ],
        axis=1,
    )

    control["objetivo_1"] = int(objetivo.sum())
    control["objetivo_0"] = int(len(objetivo) - objetivo.sum())
    control["columnas_X"] = list(variables.columns)
    return episodios, variables, objetivo, control


def guardar(episodios, variables, objetivo, control, carpeta):
    carpeta.mkdir(parents=True, exist_ok=True)
    episodios.to_csv(carpeta / "episodios_preparados.csv", index=False, encoding="utf-8")
    variables.to_csv(carpeta / "X_triaje.csv", index=False, encoding="utf-8")
    objetivo.to_frame(name="Objetivo_Triaje_45").to_csv(
        carpeta / "y_triaje.csv", index=False, encoding="utf-8"
    )

    porcentaje = 100 * control["objetivo_1"] / control["filas"]
    texto = "\n".join(
        [
            "Preparación de datos — Hospital Obrero N.º 1",
            "Filas: " + str(control["filas"]),
            "Valores vacíos: " + str(control["nulos"]),
            "Edad: " + str(control["edad_min"]) + " a " + str(control["edad_max"]) + " años",
            "Filas repetidas exactas, conservadas: " + str(control["repetidas"]),
            "Objetivo 1 (triaje 4 o 5): "
            + str(control["objetivo_1"])
            + " ("
            + "{:.2f}".format(porcentaje)
            + "%)",
            "Objetivo 0 (triaje 1, 2 o 3): " + str(control["objetivo_0"]),
            "Referencia de las variables indicadoras: Sexo = Mujer, Día = Lunes",
            "Columnas de X: " + ", ".join(control["columnas_X"]),
            "El nivel de triaje queda fuera de X. Solo se usa para armar el objetivo.",
            "Edad y Hora_num quedan sin escalar. El escalado va dentro del entrenamiento.",
        ]
    )
    (carpeta / "reporte_preparacion.txt").write_text(texto + "\n", encoding="utf-8")
    return texto


def main():
    episodios, variables, objetivo, control = preparar(cargar(ENTRADA))
    print(guardar(episodios, variables, objetivo, control, SALIDA))


if __name__ == "__main__":
    main()
