import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "serif", "font.size": 9, "pdf.fonttype": 42, "ps.fonttype": 42})
fig, (a, b) = plt.subplots(1, 2, figsize=(7.4, 3.0), gridspec_kw={"width_ratios": [1, 1.15]})
lab = ["Calls (GM side)", "Calls (whole system)", "Seconds (GM side)", "Seconds (whole system)", "Words per turn"]
val = [2.86, 1.62, 2.64, 1.82, 1.34]
col = ["#3a3a3a", "#a8a8a8", "#3a3a3a", "#a8a8a8", "#707070"]
y = range(len(lab))[::-1]
a.barh(list(y), val, color=col, height=0.55)
for yy, v in zip(y, val):
    a.text(v + 0.05, yy, f"{v:.2f}×", va="center")
a.axvline(1, ls="--", c="k", lw=1)
a.set_yticks(list(y)); a.set_yticklabels(lab); a.set_xlim(0, 3.4)
a.set_xlabel("G1 / G2 (median per turn, pairs 7–27)"); a.set_title("(a) Cost", loc="left", fontsize=9)
inst = ["I4 contradictions", "I5 MTLD", "I7 distinct-2", "MATTR, $W$=50", "I9 contradictions*"]
yy = [4, 3, 2, 1, 0]
main = [-0.42, 0.04, 0.84, -0.67, 0.68]
ci = [(-0.93, 0.13), (-0.34, 0.39), (0.63, 0.98), None, None]
trunc = {0: -0.82, 1: -0.07, 2: 0.85}
resid = {0: 0.35, 1: -0.20, 2: -0.09, 4: 0.40}
b.axvspan(-0.2, 0.2, color="0.88", zorder=0); b.axvline(0, c="k", lw=0.8)
for i, (y_, m) in enumerate(zip(yy, main)):
    if ci[i]:
        b.plot(ci[i], [y_ + 0.12] * 2, c="k", lw=1)
    b.plot(m, y_ + 0.12, "o", c="k", ms=5, label="main (90% CI)" if i == 0 else None)
for i, v in trunc.items():
    b.plot(v, yy[i] - 0.05, "s", c="k", ms=5, label="truncated" if i == 0 else None)
for i, v in resid.items():
    b.plot(v, yy[i] - 0.2, "^", mfc="white", c="k", ms=5, label="pooled length residuals" if i == 0 else None)
b.set_yticks(yy); b.set_yticklabels(inst); b.set_xlim(-1.05, 1.05); b.set_ylim(-0.6, 4.6)
b.set_xlabel("rank-biserial $r$ (positive favors G1)"); b.set_title("(b) Paired effects", loc="left", fontsize=9)
fig.tight_layout()
leg = fig.legend(loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.72, -0.07), fontsize=8)
fig.savefig("fig_costo_coherencia.pdf", bbox_inches="tight"); fig.savefig("/tmp/ed/fig_new.png", dpi=110, bbox_inches="tight")
