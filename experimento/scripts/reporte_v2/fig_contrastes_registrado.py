"""D88: fig_contrastes con el diseño de la v36, pero con los 28 contrastes recalculados desde medidas.csv con las funciones
registradas (d53_analisis_replay, d61_saliencia), escribe solo datos/datos_v2/revision_v36/fig_contrastes.{pdf,png}. Compara cada valor con el que
traía la figura de la v36 (las tuplas de fig_contrastes.py) y con analisis.json. Sin llamadas a modelos."""
import json, sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "experimento" / "scripts" / "reporte_v2"))
import d53_analisis_replay as A53  # noqa: E402
import d61_saliencia as S61        # noqa: E402
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

plt.rcParams.update({"font.family": "serif", "font.serif": ["cmr10"], "mathtext.fontset": "cm", "axes.formatter.use_mathtext": True, "font.size": 8.5,
                     "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0})
MA, SC = "#257de0", "#f47230"
GRAY, TXT2 = "#666666", "#666666"

DD = RAIZ / "datos" / "datos_v2"
filas, _ = A53.completos(A53.leer(DD / "replay_fase3" / "replay" / "medidas.csv"))
REP = A53.primarias(filas)
filas2, _ = A53.completos(A53.leer(DD / "saliencia" / "generacion" / "medidas.csv"), k_min=S61.K)
SAL = S61.principal(filas2)
JREP = json.loads((DD / "replay_fase3" / "replay" / "analisis.json").read_text(encoding="utf-8"))["primarias"]
JSAL = json.loads((DD / "saliencia" / "generacion" / "analisis.json").read_text(encoding="utf-8"))
FUENTE = {  # fila: (fuente A, fuente B, contraste); A = menciona (secundaria), B = juez_contradice (confirmatoria)
 0: (("rep", "b-a|A"), ("rep", "b-a|B")),
 1: (("secundaria_A", "b2-b1"), ("confirmatoria_B", "b2-b1")),
 2: (("secundaria_A", "b3-b1"), ("confirmatoria_B", "b3-b1")),
 3: (("secundaria_A", "b4-b1"), ("confirmatoria_B", "b4-b1")),
 4: (("rep", "c-b|A"), ("rep", "c-b|B")),
 5: (("secundaria2_A", "c1-b1"), ("confirmatoria2_B", "c1-b1")),
 6: (("secundaria2_A", "c1-c2"), ("confirmatoria2_B", "c1-c2")),
}
def contraste(fuente, clave, des, recalculado=True):
    if fuente == "rep":
        d = REP if recalculado else JREP
        v = d[f"{des}|{clave}"]
    else:
        d = SAL if recalculado else JSAL
        v = d[fuente][f"{des}|{clave}"]
    return (v["HL"], v["HL_ic95"][0], v["HL_ic95"][1], int(bool(v["rechaza_holm"])))

rows_v36 = [
 ("Status line, replay (b)$-$(a)",
  {"A": {"MA": (0.009, 0.000, 0.063, 0), "SC": (0.000, -0.035, 0.013, 0)},
   "B": {"MA": (0.010, -0.031, 0.054, 0), "SC": (0.012, -0.026, 0.050, 0)}}),
 ("Status first in system prompt, b2$-$b1",
  {"A": {"MA": (0.000, -0.056, 0.000, 0), "SC": (-0.018, -0.062, 0.000, 0)},
   "B": {"MA": (-0.025, -0.103, 0.053, 0), "SC": (-0.050, -0.075, 0.000, 0)}}),
 ("Status with an instruction, b3$-$b1",
  {"A": {"MA": (-0.111, -0.350, -0.025, 1), "SC": (-0.100, -0.167, 0.000, 1)},
   "B": {"MA": (-0.250, -0.419, -0.062, 0), "SC": (-0.079, -0.170, 0.000, 0)}}),
 ("Status after the action, b4$-$b1",
  {"A": {"MA": (0.000, -0.025, 0.006, 0), "SC": (0.000, -0.062, 0.050, 0)},
   "B": {"MA": (-0.025, -0.125, 0.025, 0), "SC": (-0.056, -0.150, 0.025, 0)}}),
 ("Replaced in presence list, replay (c)$-$(b)",
  {"A": {"MA": (-0.717, -0.842, -0.558, 1), "SC": (-0.093, -0.167, -0.033, 1)},
   "B": {"MA": (-0.639, -0.733, -0.533, 1), "SC": (-0.093, -0.167, -0.026, 1)}}),
 ("Removed from presence list, c1$-$b1",
  {"A": {"MA": (-0.600, -0.750, -0.393, 1), "SC": (-0.083, -0.143, -0.021, 1)},
   "B": {"MA": (-0.504, -0.700, -0.300, 1), "SC": (-0.086, -0.146, -0.003, 0)}}),
 ("Removed vs. replaced, c1$-$c2",
  {"A": {"MA": (0.000, -0.069, 0.071, 0), "SC": (-0.025, -0.062, 0.022, 0)},
   "B": {"MA": (0.006, -0.025, 0.125, 0), "SC": (0.022, -0.031, 0.083, 0)}}),
]

rows, dif, n = [], [], 0
for k, (lab, dv) in enumerate(rows_v36):
    d = {}
    for out, (fu, cl) in zip(("A", "B"), FUENTE[k]):
        d[out] = {}
        for des in ("MA", "SC"):
            r, jv = contraste(fu, cl, des), contraste(fu, cl, des, False)
            assert all(abs(a - b) < 1e-12 for a, b in zip(r, jv)), (lab, out, des)   # recalculado = analisis.json
            d[out][des] = r
            n += 1
            v = dv[out][des]
            red = tuple(round(x, 3) for x in r[:3])
            if any(abs(a - b) > 0.0005 + 1e-9 for a, b in zip(red, v[:3])) or r[3] != v[3]:
                dif.append(f"{lab} | {out} | {des}: v36 {v} -> registrado {red + (r[3],)}")
    rows.append((lab, d))
print(f"{n} contrastes; diferencias con la figura de la v36 (a 3 decimales y en el rechazo de Holm): {len(dif)}")
print("\n".join(dif))
# vertical positions with a gap between the two groups
ys, y = [], 0.0
for i in range(len(rows)):
    if i == 4: y += 0.7
    ys.append(-y); y += 1.0

fig, axes = plt.subplots(1, 2, figsize=(6.6, 3.05), sharey=True,
                         gridspec_kw={"wspace": 0.08})
titles = {"A": "A: names the NPC (deterministic)", "B": "B: judged contradiction (Gemini)"}
for ax, out in zip(axes, ["A", "B"]):
    if out == "B": ax.axvspan(-0.05, 0.05, color="#efefef", zorder=0, lw=0)
    ax.axvline(0, color=GRAY, lw=0.6, zorder=1)
    for (lab, d), yy in zip(rows, ys):
        for des, off, col, mk in (("MA", 0.17, MA, "o"), ("SC", -0.17, SC, "s")):
            hl, lo, hi, rej = d[out][des]
            ax.plot([lo, hi], [yy + off] * 2, color=col, lw=1.6, solid_capstyle="round", zorder=2)
            ax.plot(hl, yy + off, mk, ms=5.2, mec="white", mew=1.0, zorder=3,
                    mfc=col if rej else "white")
            if not rej:
                ax.plot(hl, yy + off, mk, ms=4.0, mfc="white", mec=col, mew=1.3, zorder=4)
    ax.set_xlim(-0.9, 0.2)
    ax.set_xticks([-0.8, -0.6, -0.4, -0.2, 0, 0.2])
    ax.set_xticklabels(["$-0.8$", "$-0.6$", "$-0.4$", "$-0.2$", "0", "0.2"])
    ax.set_title(titles[out], fontsize=8.5, loc="left")
    ax.set_xlabel("Paired HL estimate, 95% CI", color=TXT2)
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.tick_params(axis="x", colors=TXT2, length=2.5)
    ax.grid(axis="x", color="#e6e6e6", lw=0.5, zorder=0)
axes[0].set_yticks(ys)
axes[0].set_yticklabels([r[0] for r in rows])
axes[0].tick_params(axis="y", length=0)
# group labels
axes[0].text(-0.025, 0.75, "Delivering the status", transform=axes[0].get_yaxis_transform(), ha="right", va="center", fontsize=8.5, fontname="cmb10")
axes[0].text(-0.025, ys[4] + 0.75, "Changing the presence list", transform=axes[0].get_yaxis_transform(), ha="right", va="center", fontsize=8.5, fontname="cmb10")
handles = [Line2D([], [], color=MA, marker="o", mfc=MA, mec="white", lw=1.6, ms=5.2, label="Multi-agent (MA)"),
           Line2D([], [], color=SC, marker="s", mfc=SC, mec="white", lw=1.6, ms=5.2, label="Single-call (SC)"),
           Line2D([], [], color=GRAY, marker="o", mfc=GRAY, mec="white", lw=0, ms=5.2, label="rejects after Holm"),
           Line2D([], [], color=GRAY, marker="o", mfc="white", mec=GRAY, mew=1.3, lw=0, ms=4.0, label="does not reject"),
           matplotlib.patches.Patch(color="#efefef", label=r"$\pm5$-point margin (B)")]
fig.legend(handles=handles, loc="lower center", ncol=5, frameon=False, bbox_to_anchor=(0.45, -0.13),
           handlelength=1.6, columnspacing=1.2, fontsize=8)
ax0 = axes[0]; ax0.set_ylim(ys[-1] - 0.6, 1.1)
SAL = RAIZ / "datos" / "datos_v2" / "revision_v36"
SAL.mkdir(parents=True, exist_ok=True)
fig.savefig(SAL / "fig_contrastes.pdf", bbox_inches="tight", pad_inches=0.02)
fig.savefig(SAL / "fig_contrastes.png", dpi=170, bbox_inches="tight", pad_inches=0.02)
