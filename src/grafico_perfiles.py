"""Gráfico simplificado de los seis grupos del K-means (agrupamiento, no clasificación).

Lee results/clustering/perfiles_80000.csv, la tabla de perfiles del experimento comprobado
(entrenamiento con 80.000 filas del Excel español, grupos asignados a 1.048.087 filas válidas).
Genera results/clustering/perfiles_simple.png y perfiles_simple.csv.

Ejecutar desde la raíz del repositorio:  python -m src.grafico_perfiles
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
CARPETA = RAIZ / "results" / "clustering"


def coma(x, dec=1):
    return f"{x:.{dec}f}".replace(".", ",")


def cargar():
    p = pd.read_csv(CARPETA / "perfiles_80000.csv", encoding="utf-8")
    assert p["triaje45_n"].sum() <= p["triaje_valido"].sum()
    return p


def tabla_simple(p):
    t = pd.DataFrame({
        "grupo": "C" + p["cluster"].astype(str),
        "como_se_describe": "Mediana de " + p["edad_mediana"].astype(int).astype(str)
                            + " años; franja más frecuente " + p["horario_predominante"],
        "atenciones": p["n"],
        "pct_de_todas_las_atenciones": p["porcentaje"],
        "atenciones_con_triaje_valido": p["triaje_valido"],
        "con_triaje_4_o_5": p["triaje45_n"],
        "pct_triaje_4_5_en_el_grupo": (100 * p["triaje45_n"] / p["triaje_valido"]).round(2),
    })
    return t.sort_values("pct_triaje_4_5_en_el_grupo", ascending=False).reset_index(drop=True)


def dibujar(p, destino):
    t = tabla_simple(p)
    global_pct = 100 * p["triaje45_n"].sum() / p["triaje_valido"].sum()
    fig, ax = plt.subplots(figsize=(11, 6.2))
    y = list(range(len(t)))[::-1]
    colores = ["#1f6f8b" if v >= global_pct else "#9a8c98" for v in t["pct_triaje_4_5_en_el_grupo"]]
    ax.barh(y, t["pct_triaje_4_5_en_el_grupo"], color=colores, height=0.62)
    ax.axvline(global_pct, color="#333333", linestyle="--", linewidth=1.2)
    ax.text(global_pct + 0.6, len(t) - 0.38, f"Todas las atenciones: {coma(global_pct)} %",
            fontsize=10, color="#333333", va="bottom")
    for yi, (_, f) in zip(y, t.iterrows()):
        ax.text(f["pct_triaje_4_5_en_el_grupo"] + 1, yi,
                f"{coma(f['pct_triaje_4_5_en_el_grupo'])} %", va="center", fontsize=11, fontweight="bold")
    ax.set_yticks(y)
    ax.set_yticklabels([f"{f['grupo']} · {coma(f['pct_de_todas_las_atenciones'])} % de las atenciones\n"
                        f"{f['como_se_describe']}" for _, f in t.iterrows()], fontsize=9.5)
    ax.set_xlim(0, 100)
    ax.set_xlabel("De las atenciones del grupo con triaje conocido, % con triaje 4 o 5")
    ax.set_title("Seis grupos de atenciones y su proporción de triaje 4–5", fontsize=14, loc="left", pad=28)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    nota = ("Cómo leerlo: cada barra es un grupo de atenciones parecidas en edad y horario, formado por el K-means "
            "(agrupamiento; no predice triaje).\nEl porcentaje es la parte de ese grupo con triaje 4 o 5. "
            "La edad es la mediana del grupo: describe al grupo, no sirve para clasificar a un paciente.\n"
            "Datos de hospitales españoles (no del Hospital Obrero). Modelo entrenado con 80.000 filas y aplicado "
            "a 1.048.087 atenciones.")
    fig.text(0.01, 0.01, nota, fontsize=8.5, color="#444444", va="bottom", ha="left")
    fig.tight_layout(rect=(0, 0.13, 1, 1))
    fig.savefig(destino, dpi=150)
    plt.close(fig)
    return t


def main():
    p = cargar()
    t = dibujar(p, CARPETA / "perfiles_simple.png")
    t.to_csv(CARPETA / "perfiles_simple.csv", index=False, encoding="utf-8")
    print(t.to_string(index=False))


if __name__ == "__main__":
    main()
