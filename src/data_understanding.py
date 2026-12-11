"""EDA de episodios de triaje, fase 2 CRISP-DM.

Retoma los conteos y las franjas de los cuadernos 01/02 y de
CalculoTriaje.py, HorarioDeIda.py y HorarioDeIda2.py del repositorio
MarcariusHD/HOSPITAL-HOBRERO-Miner0S (f7be40c). No modifica el dataset.
"""

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

COLUMNAS = ["Nivel de triaje", "Edad", "Sexo", "Hora", "Día"]
FRANJAS = ["00:00–06:00", "06:00–12:00", "12:00–18:00", "18:00–24:00"]
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
GRUPOS_EDAD = ["0–17", "18–29", "30–44", "45–59", "60–74", "75–120"]
TURNOS = ["Día [06:00,18:00)", "Noche [18:00,06:00)"]


def frecuencias(serie, categorias, nombre):
    """Incluye categorías ausentes; una base vacía tiene porcentaje indefinido."""
    conteo = serie.value_counts().reindex(categorias, fill_value=0)
    tabla = conteo.rename("episodios").to_frame()
    tabla.index.name = nombre
    total = int(conteo.sum())
    tabla["porcentaje"] = conteo / total * 100 if total else float("nan")
    return tabla


def analizar(datos):
    faltan = sorted(set(COLUMNAS) - set(datos.columns))
    if faltan:
        raise ValueError("Faltan columnas: " + ", ".join(faltan))
    # Las máscaras son vistas analíticas: no se imputan ni eliminan episodios.
    base = datos[COLUMNAS].copy().reset_index(drop=True)
    nivel = pd.to_numeric(base["Nivel de triaje"], errors="coerce")
    edad = pd.to_numeric(base["Edad"], errors="coerce")
    valido_t = nivel.isin([1, 2, 3, 4, 5])
    valido_e = edad.between(0, 120)
    texto_hora = base["Hora"].astype("string")
    formato = texto_hora.str.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", na=False)
    hora = pd.to_datetime(texto_hora.where(formato), format="%H:%M", errors="coerce")
    valido_h = hora.notna()
    franja = pd.cut(hora.dt.hour, [-1, 5, 11, 17, 23], labels=FRANJAS)
    grupo = pd.cut(edad.where(valido_e), [0, 18, 30, 45, 60, 75, 121],
                   labels=GRUPOS_EDAD, right=False)
    sexo = base["Sexo"].where(base["Sexo"].isin(["Mujer", "Hombre"]), "Sin categoría válida")
    dia = base["Día"].where(base["Día"].isin(DIAS), "Sin categoría válida")
    n_t = int(valido_t.sum())
    n_45 = int(nivel[valido_t].isin([4, 5]).sum())
    calidad = {
        "filas": len(base),
        "nulos_por_columna": {k: int(v) for k, v in base.isna().sum().items()},
        "triaje_no_valido_incluye_nulos": int((~valido_t).sum()),
        "edad_no_valida_incluye_nulos": int((~valido_e).sum()),
        "hora_no_valida_incluye_nulos": int((~valido_h).sum()),
        "sexo_no_valido_incluye_nulos": int((~base["Sexo"].isin(["Mujer", "Hombre"])).sum()),
        "dia_no_valido_incluye_nulos": int((~base["Día"].isin(DIAS)).sum()),
        "combinaciones_repetidas_despues_de_primera": int(base.duplicated().sum()),
        "episodios_triaje_valido": n_t,
        "episodios_hora_valida": int(valido_h.sum()),
        "episodios_triaje_y_hora_validos": int((valido_t & valido_h).sum()),
        "episodios_triaje_4_5": n_45,
        "porcentaje_triaje_4_5": n_45 / n_t * 100 if n_t else None,
    }
    cruce = pd.crosstab(franja[valido_t & valido_h], nivel[valido_t & valido_h])
    cruce = cruce.reindex(index=FRANJAS, columns=[1, 2, 3, 4, 5], fill_value=0)
    cruce.index.name = "franja"
    cruce.columns.name = "nivel"
    porcentajes = cruce.div(cruce.sum(axis=1).replace(0, float("nan")), axis=0) * 100
    # Ventanas de igual duración (12 h); no son tasas por día observado.
    turno = pd.Series(TURNOS[1], index=base.index).where(
        ~hora.dt.hour.between(6, 17), TURNOS[0])
    dia_noche = frecuencias(turno[valido_h], TURNOS, "turno")
    validos_turno = turno[valido_h & valido_t].value_counts().reindex(TURNOS, fill_value=0)
    leves_turno = turno[valido_h & valido_t & nivel.isin([4, 5])].value_counts().reindex(TURNOS, fill_value=0)
    dia_noche["triaje_valido"] = validos_turno
    dia_noche["triaje_4_5"] = leves_turno
    dia_noche["porcentaje_4_5_dentro_turno"] = leves_turno / validos_turno.replace(0, float("nan")) * 100
    edad_sexo = pd.crosstab(grupo, sexo).reindex(
        index=GRUPOS_EDAD, columns=["Mujer", "Hombre", "Sin categoría válida"], fill_value=0
    )
    edad_sexo.index.name = "grupo_edad"
    validas = edad[valido_e]
    estadisticas = validas.describe().rename("valor").to_frame()
    estadisticas.index.name = "estadistico"
    tablas = {
        "triaje": frecuencias(nivel[valido_t], [1, 2, 3, 4, 5], "nivel"),
        "sexo": frecuencias(sexo, ["Mujer", "Hombre", "Sin categoría válida"], "sexo"),
        "edad": frecuencias(grupo, GRUPOS_EDAD, "grupo_edad"),
        "edad_estadisticas": estadisticas,
        "edad_sexo": edad_sexo,
        # Demanda por hora: todos los episodios con hora válida, incluso si falta triaje.
        "hora": frecuencias(hora.dt.hour[valido_h], list(range(24)), "hora"),
        "franja": frecuencias(franja[valido_h], FRANJAS, "franja"),
        "dia": frecuencias(dia, DIAS + ["Sin categoría válida"], "dia"),
        "dia_noche": dia_noche,
        "franja_triaje": cruce,
        "franja_triaje_porcentajes": porcentajes,
    }
    return calidad, tablas


def graficar(tablas, carpeta):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    especificaciones = [
        ("triaje", "Episodios por nivel de triaje", "Nivel de triaje"),
        ("sexo", "Episodios por sexo registrado", "Sexo"),
        ("edad", "Episodios por grupo de edad", "Edad (años)"),
        ("hora", "Demanda por hora: episodios con hora válida", "Hora del día"),
        ("franja", "Demanda por franja: episodios con hora válida", "Franja [inicio, fin)"),
        ("dia_noche", "Episodios por turno de 12 horas", "Turno [inicio, fin)"),
    ]
    for nombre, titulo, etiqueta in especificaciones:
        fig, ax = plt.subplots(figsize=(9, 4.8))
        tabla = tablas[nombre]
        barras = ax.bar([str(x) for x in tabla.index], tabla["episodios"], color="#2563eb")
        if nombre in ("triaje", "franja", "dia_noche"):
            etiquetas = [f"{int(n):,}\n({p:.2f}%)" if pd.notna(p) else "0\n(sin base)"
                         for n, p in zip(tabla["episodios"], tabla["porcentaje"])]
            ax.bar_label(barras, labels=etiquetas, padding=3, fontsize=9)
            ax.margins(y=.22)
        ax.text(0, -.23, f"Base del porcentaje: {int(tabla['episodios'].sum()):,} episodios; fuente: CSV seleccionado.",
                transform=ax.transAxes, fontsize=9)
        ax.set(title=titulo, xlabel=etiqueta, ylabel="Episodios (conteo)")
        ax.grid(axis="y", alpha=.2)
        fig.tight_layout()
        fig.savefig(carpeta / (nombre + ".png"), dpi=140)
        plt.close(fig)
    fig, ax = plt.subplots(figsize=(9, 5))
    porcentajes = tablas["franja_triaje_porcentajes"]
    # El cero se usa sólo para dibujar: el CSV conserva NaN en franjas sin observaciones.
    porcentajes.fillna(0).plot.bar(stacked=True, ax=ax, rot=0,
                                  color=["#dc2626", "#ea580c", "#d4a017", "#16a34a", "#2563eb"])
    vacias = porcentajes.isna().all(axis=1)
    for i, vacia in enumerate(vacias):
        if vacia:
            ax.text(i, 3, "Sin datos", ha="center")
    ax.set(title="Triaje dentro de cada franja: hora y triaje válidos",
           xlabel="Franja [inicio, fin)", ylabel="Porcentaje dentro de la franja", ylim=(0, 105))
    ax.legend(title="Triaje", loc="upper left", bbox_to_anchor=(1.01, 1.0))
    fig.tight_layout()
    fig.savefig(carpeta / "franja_triaje_porcentajes.png", dpi=140)
    plt.close(fig)


def ejecutar(entrada, salida):
    entrada, salida = Path(entrada), Path(salida)
    datos = pd.read_csv(entrada, encoding="utf-8-sig", usecols=COLUMNAS)
    calidad, tablas = analizar(datos)
    salida.mkdir(parents=True, exist_ok=True)
    calidad["sha256_entrada"] = hashlib.sha256(entrada.read_bytes()).hexdigest()
    calidad["version_pandas"] = pd.__version__
    (salida / "calidad.json").write_text(
        json.dumps(calidad, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    for nombre, tabla in tablas.items():
        tabla.to_csv(salida / (nombre + ".csv"), encoding="utf-8", float_format="%.6f")
    graficar(tablas, salida)
    return calidad, tablas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="CSV con las cinco columnas verificadas")
    parser.add_argument("--output", type=Path, default=Path("results/eda"))
    args = parser.parse_args()
    calidad, _ = ejecutar(args.input, args.output)
    print(json.dumps(calidad, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
