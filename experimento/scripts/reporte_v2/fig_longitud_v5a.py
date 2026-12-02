"""Figura de longitud (Apéndice H del artículo TMLR) en vector, con las etiquetas del texto: SC (single call) = G2 y MA (multi-agent) = G1.
Mismos datos y mismo trazado que docs/articulo_jair/jair_v13/fig_len.py; solo cambian las etiquetas y las rutas.
Uso: python experimento/scripts/reporte_v2/fig_longitud_v5a.py [salida.pdf]
"""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RAIZ = Path(__file__).resolve().parents[3]
SAL = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "docs" / "articulo_tmlr" / "v31_insumos" / "fig_longitud.pdf"
plt.rcParams.update({"font.family": "serif", "font.size": 9, "pdf.fonttype": 42})
d = np.load(RAIZ / "datos" / "datos_v2" / "articulo_v5a" / "longitudes_por_turno.npz")
fig, (a, b) = plt.subplots(1, 2, figsize=(7.4, 2.7), gridspec_kw={"width_ratios": [1.5, 1]})
bins = np.arange(0, 320, 5)
a.hist(d["G2"], bins=bins, density=True, color="0.65", label="SC (single call)")
a.hist(d["G1"], bins=bins, density=True, histtype="step", color="k", lw=1.2, label="MA (multi-agent)")
a.set_xlabel("words per turn (normalized narration)"); a.set_ylabel("density"); a.set_title("(a) Turns, all 54 campaigns", fontsize=9)
a.legend(frameon=False, fontsize=8)
rng = np.random.default_rng(1)
b.plot(d["camp_G1"], 1 + rng.uniform(-.12, .12, len(d["camp_G1"])), "o", c="k", ms=3.5)
b.plot(d["camp_G2"], 0 + rng.uniform(-.12, .12, len(d["camp_G2"])), "o", mfc="white", c="k", ms=3.5)
b.set_yticks([0, 1]); b.set_yticklabels(["SC", "MA"]); b.set_ylim(-.6, 1.6)
b.set_xlabel("mean words per turn (campaign)"); b.set_title("(b) Campaign means", fontsize=9)
fig.tight_layout()
SAL.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(SAL)
print(SAL, len(d["G1"]), len(d["G2"]), float(d["camp_G1"].min()), float(d["camp_G2"].max()))
