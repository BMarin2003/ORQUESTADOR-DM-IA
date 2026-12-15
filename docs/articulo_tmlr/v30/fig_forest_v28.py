"""Figura forest (Apéndice H) desde los valores ya calculados en forest_valores.txt, con los nombres MA/SC."""
import re, sys
import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["pdf.fonttype"] = 42
matplotlib.rcParams["font.size"] = 8
import matplotlib.pyplot as plt
filas = []
for l in open(sys.argv[1], encoding="utf-8"):
    m = re.match(r"(.+?)\s+([+-]\d\.\d+) \[([+-]\d\.\d+), ([+-]\d\.\d+)\]", l.rstrip())
    if m: filas.append([m.group(1).strip(), float(m.group(2)), float(m.group(3)), float(m.group(4))])
assert len(filas) == 13
for f in filas: f[0] = f[0].replace("G1's", "MA's")
conf = {"Frozen: share of eligible turns, 10 complete pairs", "First 100 words of each turn", "Pooled length residuals (10 pairs)"}
A, B = filas[:12], filas[12:]
fig, axs = plt.subplots(2, 1, figsize=(6.3, 0.19 * (len(A) + len(B) + 2.4) + 0.7), gridspec_kw={"height_ratios": [len(A) + 1, len(B) + 1.4]}, sharex=True)
for ax, (tit, fs, gris) in zip(axs, [("Contradiction measure (StatusNLI): MA minus SC", A, False), ("Non-identified length adjustment (extrapolates)", B, True)]):
    for i, (etq, x, lo, hi) in enumerate(fs):
        y = len(fs) - i; col = "0.5" if gris else "black"
        ax.plot([lo, hi], [y, y], color=col, lw=1)
        ax.plot(x, y, "o", ms=3.5, color=col, mfc=col if etq in conf else "white")
    ax.axvline(0, color="0.6", lw=0.7, ls="--")
    ax.set_yticks(range(len(fs), 0, -1)); ax.set_yticklabels([f[0] for f in fs]); ax.set_ylim(0.3, len(fs) + 0.7)
    ax.set_title(tit, loc="left", fontsize=8, fontweight="bold"); ax.tick_params(axis="y", length=0)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
axs[1].set_xlabel("difference in flagged proportion, MA − SC\n(right of 0: more contradictions in MA)")
fig.tight_layout(h_pad=0.5); fig.savefig(sys.argv[2])
