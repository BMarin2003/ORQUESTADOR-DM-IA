"""Figura central de la v16 (RQ4): diferencia G1 - G2 en unidades absolutas (diferencia de proporción) con IC 95 %.

Lee los JSON ya calculados (articulo_v5a) desde la carpeta que se pasa como argumento; no calcula pruebas.
Cada fila es el estimador de Hodges-Lehmann pareado de la proporción marcada por I4 (G1 - G2) con su IC 95 %;
a la derecha de 0, G1 tiene más contradicciones. Solo entran estimandos que son proporciones; los residuos de
longitud van aparte, en gris, porque son un ajuste no identificado que extrapola.
Uso: python fig_forest.py <carpeta_json> <salida.pdf>
"""
import json, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["pdf.fonttype"] = 42
matplotlib.rcParams["font.size"] = 8
import matplotlib.pyplot as plt

J = Path(sys.argv[1])
L = lambda f: json.loads((J / f).read_text(encoding="utf-8"))  # noqa: E731
d31, d32, rob, mlon = L("d31_i4_estado_presencia.json"), L("d32_revision_v7.json"), L("robustez_articulo.json"), L("multiverso_longitud.json")
dens, sinp, aud = L("d36_i4_densidad.json"), L("d36_i4_sin_presion.json"), L("d39_d41_auditoria.json")["I4"]


def fila(etq, c, conf=False, gris=False):
    lo, hi = c["HL_ic95"]
    return {"etq": etq, "x": c["HL_G1_menos_G2"], "lo": lo, "hi": hi, "conf": conf, "gris": gris}


A = [
    fila("Frozen: share of eligible turns, 10 complete pairs", sinp["condicionado"]["original"], conf=True),
    fila("Share of all valid turns, 27 pairs", d31["I4_incondicional"]["comparacion"]),
    fila("Share of eligible sentences", dens["I4_por_oracion_elegible"]["original"]),
    fila("Without G1's pressure section", sinp["condicionado"]["G1_sin_presion"]),
    fila("Dead NPCs only (6 pairs)", d31["I4_por_tipo"]["dead"]["pareado"]),
    fila("Pairs with >= 30 eligible turns (6 pairs)", d32["I4_ponderado"]["pareado_min30"]),
    fila("First 100 words of each turn", mlon["truncamiento"]["longitudinal"]["instrumentos"]["I4"], conf=True),
    fila("Threshold 0.5", rob["I4"]["I4__mdeberta_t0.5"]),
    fila("Threshold 0.9", rob["I4"]["I4__mdeberta_t0.9"]),
    fila("Second NLI model (XLM-R)", rob["I4"]["I4__xlmr_t0.8"]),
    fila("Audited wrong records excluded (8 pairs)", aud["excluye_P1_no"]["condicional_pares_completos"]),
    fila("Audited wrong records excluded, all valid turns", aud["excluye_P1_no"]["incondicional_27_pares"]),
]
B = [fila("Pooled length residuals (10 pairs)", mlon["residuos_longitud"]["longitudinal"]["instrumentos"]["I4"], conf=True, gris=True)]
fig, axs = plt.subplots(2, 1, figsize=(6.3, 0.19 * (len(A) + len(B) + 2.4) + 0.7), gridspec_kw={"height_ratios": [len(A) + 1, len(B) + 1.4]}, sharex=True)
for ax, (tit, filas) in zip(axs, [("Contradiction measure (I4): G1 minus G2", A), ("Non-identified length adjustment (extrapolates)", B)]):
    for i, f in enumerate(filas):
        y = len(filas) - i
        col = "0.5" if f["gris"] else "black"
        ax.plot([f["lo"], f["hi"]], [y, y], color=col, lw=1)
        ax.plot(f["x"], y, "o", ms=3.5, color=col, mfc=col if f["conf"] else "white")
    ax.axvline(0, color="0.6", lw=0.7, ls="--")
    ax.set_yticks(range(len(filas), 0, -1))
    ax.set_yticklabels([f["etq"] for f in filas])
    ax.set_ylim(0.3, len(filas) + 0.7)
    ax.set_title(tit, loc="left", fontsize=8, fontweight="bold")
    ax.tick_params(axis="y", length=0)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
axs[1].set_xlabel("difference in flagged proportion, G1 - G2 (right of 0: more contradictions in G1)")
fig.tight_layout(h_pad=0.5)
fig.savefig(sys.argv[2])
for f in A + B:
    print(f"{f['etq'][:52]:52s} {f['x']:+.3f} [{f['lo']:+.3f}, {f['hi']:+.3f}]")
