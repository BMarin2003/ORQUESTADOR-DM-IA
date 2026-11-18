"""
Figura del artículo y de la tesis: evolución por bloque (b1..b7) de los instrumentos confirmatorios longitudinal (I4) y
de calidad (I5), G1 frente a G2: mediana entre campañas y rango intercuartílico. Es descriptiva: no calcula pruebas.
Mismo candado que analisis_confirmatorio_v5.py: no corre mientras quede un instrumento «pendiente» (salvo --parcial,
que marca la figura como NO CONFIRMATORIA y sirve solo para probar el flujo con datos simulados).
Uso: PYTHONUTF8=1 <venv>/python experimento/scripts/reporte_v2/figuras_v5.py [--parcial] [--valores <dir>] [--salida <dir>]
Salida: datos/datos_v2/v5_resultados/fig_bloques_v5.pdf y .png
"""
import csv, json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
ESTATUS = RAIZ / "datos" / "validacion_v2" / "estatus_instrumentos_v5.json"
PANELES = [("I4", "I4.csv", "I4: share of eligible turns contradicting a non-living NPC (lower is better)"),
           ("I5", "I5.csv", "I5: MTLD (higher is better)")]
COLOR = {"G1": "#2a6f97", "G2": "#c8553d"}
NOMBRE = {"G1": "G1 multi-agent", "G2": "G2 monolithic"}


def arg(nombre, defecto):
    return Path(sys.argv[sys.argv.index(nombre) + 1]) if nombre in sys.argv else defecto


def main():
    valores = arg("--valores", RAIZ / "datos" / "datos_v2" / "v5_valores")
    salida = arg("--salida", RAIZ / "datos" / "datos_v2" / "v5_resultados")
    est = json.loads(Path(arg("--estatus", ESTATUS)).read_text(encoding="utf-8"))
    pend = [k for k, v in est.items() if not k.startswith("_") and v["estatus"] == "pendiente"]
    if pend and "--parcial" not in sys.argv:
        sys.exit(f"Instrumentos pendientes de validación: {pend}. No se genera la figura (use --parcial para probar el flujo).")
    fig, axs = plt.subplots(1, len(PANELES), figsize=(10, 3.6), constrained_layout=True)
    x = np.arange(1, 8)
    for ax, (cod, f, titulo) in zip(axs, PANELES):
        d = defaultdict(lambda: defaultdict(dict))
        for r in csv.DictReader(open(valores / f, encoding="utf-8")):
            if r["valor"] != "" and r["unidad"] in {str(k) for k in range(1, 8)}:
                d[r["brazo"]][r["par"]][int(r["unidad"])] = float(r["valor"])
        for b in ("G1", "G2"):
            filas = [[v.get(k, np.nan) for k in range(1, 8)] for v in d[b].values()]
            if not filas:
                continue
            m = np.array(filas, dtype=float)
            med = np.nanmedian(m, axis=0)
            q1, q3 = np.nanpercentile(m, 25, axis=0), np.nanpercentile(m, 75, axis=0)
            ax.plot(x, med, marker="o", color=COLOR[b], label=f"{NOMBRE[b]} (n = {len(filas)})", lw=1.8)
            ax.fill_between(x, q1, q3, color=COLOR[b], alpha=0.15, lw=0)
        ax.set_title(titulo, fontsize=9)
        ax.set_xticks(x, [f"b{k}" for k in x])
        ax.set_xlabel("Block of 200 turns")
        ax.grid(alpha=0.25)
        ax.legend(fontsize=8, frameon=False)
    if pend:
        fig.suptitle("NOT CONFIRMATORY (--parcial): flow test only", color="red", fontsize=10)
    salida.mkdir(parents=True, exist_ok=True)
    fig.savefig(salida / "fig_bloques_v5.pdf")
    fig.savefig(salida / "fig_bloques_v5.png", dpi=200)
    print("figura:", salida / "fig_bloques_v5.pdf")


if __name__ == "__main__":
    main()
