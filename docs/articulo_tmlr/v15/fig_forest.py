"""Figura central de v15 (RQ4; v14 + M2: residuos aparte, confirmatorio relleno y exploratorio hueco): direccion e IC 95% de la diferencia G1-G2 por instrumento y estimando.

Lee los JSON ya calculados (articulo_v5a y D36) desde la carpeta que se pasa como argumento; no calcula pruebas.
Cada fila es el estimador de Hodges-Lehmann pareado (G1 - G2) con su IC 95%, expresado como porcentaje de la mediana
de G2 de la misma medida (para los residuos de longitud se usa la mediana de G2 de la medida sin residualizar).
Orientacion: en las medidas donde menos es mejor (contradicciones, costo) se invierte el signo, asi que a la derecha
de 0 siempre «favorece a G1». Las razones de odds van en su propio panel, en escala logaritmica y orientadas igual.
Uso: python fig_forest.py <carpeta_json> <salida.pdf>
"""
import json, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["pdf.fonttype"] = 42
matplotlib.rcParams["ps.fonttype"] = 42
matplotlib.rcParams["font.size"] = 8
import matplotlib.pyplot as plt
import matplotlib.ticker

J = Path(sys.argv[1])
L = lambda f: json.loads((J / f).read_text(encoding="utf-8"))  # noqa: E731
res, d31, d32, rob, mlon = L("resultados_articulo_v5a.json"), L("d31_i4_estado_presencia.json"), L("d32_revision_v7.json"), L("robustez_articulo.json"), L("multiverso_longitud.json")
dens, sinp, ead, epo = L("d36_i4_densidad.json"), L("d36_i4_sin_presion.json"), L("d36_ead.json"), L("d36_epocas_bootstrap.json")

prim = sinp["condicionado"]["original"]
G2_PRIM = prim["mediana_G2"]


def fila(etq, c, menos_es_mejor, base=None, nota="", orientar=True, conf=False):
    b = base if base is not None else c["mediana_G2"]
    hl, (lo, hi) = c["HL_G1_menos_G2"], c["HL_ic95"]
    s = -1 if (menos_es_mejor and orientar) else 1
    v = sorted([s * 100 * lo / b, s * 100 * hi / b])
    return {"etq": etq, "x": s * 100 * hl / b, "lo": v[0], "hi": v[1], "nota": nota, "orientada": orientar, "conf": conf}


I4 = [
    fila("Frozen primary: conditional rate, 10 pairs", prim, True, conf=True),
    fila("Unconditional rate, 27 pairs (exploratory)", d31["I4_incondicional"]["comparacion"], True),
    fila("Per eligible sentence", dens["I4_por_oracion_elegible"]["original"], True),
    fila("Per 10,000 words", dens["I4_por_10000_palabras"]["original"], True),
    fila("Without G1's pressure section", sinp["condicionado"]["G1_sin_presion"], True),
    fila("Dead NPCs only (6 pairs)", d31["I4_por_tipo"]["dead"]["pareado"], True),
    fila("Pairs with >= 30 eligible turns (6 pairs)", d32["I4_ponderado"]["pareado_min30"], True),
    fila("First 100 words of each turn", mlon["truncamiento"]["longitudinal"]["instrumentos"]["I4"], True, conf=True),
    fila("Threshold 0.5", rob["I4"]["I4__mdeberta_t0.5"], True),
    fila("Threshold 0.9", rob["I4"]["I4__mdeberta_t0.9"], True),
    fila("Second NLI model (XLM-R), threshold 0.8", rob["I4"]["I4__xlmr_t0.8"], True),
]
LEX = [
    fila("distinct-2, first 100 words (frozen)", d32["familia_lexica"]["principal_instrumentos"]["I7"], False, conf=True),
    fila("MTLD (frozen)", d32["familia_lexica"]["principal_instrumentos"]["I5"], False, conf=True),
    fila("MATTR, window 50", rob["I6b"], False),
    fila("EAD-2 per turn, full text", ead["original"]["EAD2_por_turno"], False),
    fila("EAD-2 per turn, G1 without pressure", ead["G1_sin_presion"]["EAD2_por_turno"], False),
    fila("EAD-2 per campaign", ead["original"]["EAD2_por_campana"], False),
]
c = res["costo"]
COSTO = [
    fila("GM-side model calls per turn (21 pairs)", {"HL_G1_menos_G2": c["llamadas_ladodm"]["HL"], "HL_ic95": c["llamadas_ladodm"]["HL_ic95"], "mediana_G2": c["llamadas_ladodm"]["mediana_G2"]}, True),
    fila("GM-side seconds per turn (21 pairs)", {"HL_G1_menos_G2": c["seg_dm"]["HL"], "HL_ic95": c["seg_dm"]["HL_ic95"], "mediana_G2": c["seg_dm"]["mediana_G2"]}, True),
    fila("Words per turn (not oriented)", dens["longitud"]["contraste_total"], False, orientar=False),
    fila("Words per turn, G1 without pressure (not oriented)", dens["longitud"]["contraste_G1_sin_presion"], False, orientar=False),
]
pc = epo["pares_completos"]
gee = d31["I4_GEE_pares_completos"]["bias_reduced"]
mh = epo["pares_completos_MH"]
OR = [("Summed counts (not stratified), pair bootstrap", pc["OR_combinada"], pc["bootstrap_ic95_OR"]),
      ("Mantel-Haenszel by pair, pair bootstrap", mh["OR_MH"], mh["bootstrap_ic95_OR_MH"]),
      ("GEE odds ratio, small-sample correction", gee["OR_G1"], gee["OR_G1_ic95"])]

RES = [fila("I4, pooled length residuals (10 pairs)", mlon["residuos_longitud"]["longitudinal"]["instrumentos"]["I4"], True, base=G2_PRIM, conf=True)]
paneles = [("World-state contradictions (I4)", I4), ("Non-identified adjustment (extrapolation)", RES), ("Lexical diversity", LEX), ("Cost and length", COSTO)]
alturas = [len(p) + 1.2 for _, p in paneles] + [len(OR) + 1.2]
fig, axs = plt.subplots(5, 1, figsize=(6.3, 0.2 * sum(alturas) + 0.9), gridspec_kw={"height_ratios": alturas})
for ax, (tit, filas) in zip(axs, paneles):
    for i, f in enumerate(filas):
        y = len(filas) - i
        col = "black" if f["orientada"] else "0.45"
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
axs[0].set_xscale("symlog", linthresh=100)
axs[0].set_xticks([-800, -200, -50, 0, 50, 100])
axs[0].get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
axs[3].set_xlim(-200, 50)
axo = axs[4]
for i, (etq, o, (lo, hi)) in enumerate(OR):
    y = len(OR) - i
    axo.plot([1 / hi, 1 / lo], [y, y], color="black", lw=1)
    axo.plot(1 / o, y, "o", ms=3.5, color="black", mfc="white")
axo.set_xscale("log")
axo.set_xticks([0.25, 0.5, 1, 2])
axo.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
axo.get_xaxis().set_minor_formatter(matplotlib.ticker.NullFormatter())
axo.set_xlabel("odds ratio G2/G1 (right of 1 favors G1)")
axo.axvline(1, color="0.6", lw=0.7, ls="--")
axo.set_yticks(range(len(OR), 0, -1))
axo.set_yticklabels([e for e, _, _ in OR])
axo.set_ylim(0.3, len(OR) + 0.7)
axo.set_title("I4, 10 complete pairs: odds ratio G2/G1", loc="left", fontsize=8, fontweight="bold")
axo.tick_params(axis="y", length=0)
for s in ("top", "right"):
    axo.spines[s].set_visible(False)
for ax in axs[:4]:
    ax.set_xlabel("% of G2's median (right of 0 favors G1)")
fig.tight_layout(h_pad=0.6)
fig.savefig(sys.argv[2])
for tit, filas in paneles:
    for f in filas:
        print(f"{tit[:12]:12s} {f['etq'][:48]:48s} {f['x']:8.1f} [{f['lo']:8.1f}, {f['hi']:8.1f}]")
for e, o, (lo, hi) in OR:
    print(f"OR {e[:48]:48s} G2/G1 = {1/o:.2f} [{1/hi:.2f}, {1/lo:.2f}]")
