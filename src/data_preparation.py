"""Preparación de los episodios de triaje del Hospital Obrero N.º 1.

Fase CRISP-DM: Data Preparation.
Responsable: Kathlen.
Rama: feat/data-preparation.
"""

from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ENTRADA = RAIZ / "data" / "raw" / "dataset_hospital_obredo_triaje.csv"
SALIDA = RAIZ / "data" / "processed"

COLUMNAS = ["Nivel de triaje", "Edad", "Sexo", "Hora", "Día"]
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
# Entradas que ve el modelo, todavía sin escalar y sin codificar.
COLUMNAS_ENTRADA = ["Edad", "Hora_num", "Sexo", "Día"]
# Matriz explícita. Mujer y lunes son la referencia y no tienen columna.
COLUMNAS_X = [
    "Edad",
    "Hora_num",
    "Sexo_Hombre",
    "Dia_Martes",
    "Dia_Miercoles",
    "Dia_Jueves",
    "Dia_Viernes",
    "Dia_Sabado",
    "Dia_Domingo",
]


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


def comprobar(datos, episodios, variables, objetivo):
    """Revisa que la preparación no borre filas, no cuele el triaje ni escale."""
    errores = []
    if len(episodios) != len(datos) or len(variables) != len(datos) or len(objetivo) != len(datos):
        errores.append("La salida no tiene las mismas filas que la entrada.")
    if list(variables.columns) != COLUMNAS_X:
        errores.append("Las columnas de X cambiaron: " + ", ".join(map(str, variables.columns)))
    if any("triaje" in columna.lower() or "objetivo" in columna.lower() for columna in variables.columns):
        errores.append("X incluye el triaje o el objetivo.")

    edad = datos["Edad"].reset_index(drop=True)
    hora = pd.to_datetime(datos["Hora"], format="%H:%M").dt.hour.astype(int).reset_index(drop=True)
    if not variables["Edad"].reset_index(drop=True).equals(edad):
        errores.append("La edad de X no es la edad original.")
    if not variables["Hora_num"].reset_index(drop=True).equals(hora):
        errores.append("Hora_num no es la hora entera.")
    esperado = datos["Nivel de triaje"].isin([4, 5]).astype(int).reset_index(drop=True)
    if not objetivo.reset_index(drop=True).astype(int).equals(esperado):
        errores.append("El objetivo no marca solo los triajes 4 y 5.")

    referencia = datos["Sexo"].reset_index(drop=True).eq("Mujer") & datos["Día"].reset_index(drop=True).eq("Lunes")
    indicadoras = [columna for columna in COLUMNAS_X if columna not in ("Edad", "Hora_num")]
    if referencia.any() and int(variables.loc[referencia.to_numpy(), indicadoras].to_numpy().sum()) != 0:
        errores.append("Mujer y lunes no quedan en cero.")
    if len(variables) > 2 and abs(float(variables["Edad"].mean())) < 1 and abs(float(variables["Edad"].std()) - 1) < 0.05:
        errores.append("La edad parece estandarizada. Esta fase no escala.")
    if errores:
        raise ValueError(" ".join(errores))


def guardar(episodios, variables, objetivo, control, carpeta):
    carpeta.mkdir(parents=True, exist_ok=True)
    episodios.to_csv(carpeta / "episodios_preparados.csv", index=False, encoding="utf-8")
    episodios[COLUMNAS_ENTRADA].to_csv(carpeta / "entradas_modelo.csv", index=False, encoding="utf-8")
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
            "Entradas sin codificar: " + ", ".join(COLUMNAS_ENTRADA),
            "El nivel de triaje queda fuera de X. Solo se usa para armar el objetivo.",
            "Edad y Hora_num quedan sin escalar. El escalado va dentro del entrenamiento.",
            "Referencia fija de X_triaje.csv: Mujer y lunes. No usar esta matriz mezclada con el Excel español.",
        ]
    )
    (carpeta / "reporte_preparacion.txt").write_text(texto + "\n", encoding="utf-8")
    return texto


def main():
    datos = cargar(ENTRADA)
    episodios, variables, objetivo, control = preparar(datos)
    comprobar(datos, episodios, variables, objetivo)
    print(guardar(episodios, variables, objetivo, control, SALIDA))


if __name__ == "__main__":
    main()
