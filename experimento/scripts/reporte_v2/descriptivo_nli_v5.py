"""Descriptivo exploratorio del corpus NLI v5 (no confirmatorio: la precisión real la fija el lote C).
Por instrumento, modelo y τ: % de turnos elegibles con >= 1 oración marcada, por brazo; diferencias por par;
desglose por tipo de premisa; acuerdo entre modelos; volumen de premisas por brazo."""
import csv, json, statistics as st, sys
from collections import defaultdict
from pathlib import Path
RAIZ = Path(r"C:\BMARIN2003\DEV\proyecto")
C = RAIZ / "datos" / "datos_v2" / "nli_v5" / "corpus"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
def cargar(carpeta):
    d = {}
    for f in sorted((C / carpeta).glob("par*_G?.csv")):
        d[(f.stem[3:5], f.stem[-2:])] = list(csv.DictReader(open(f, encoding="utf-8")))
    return d
for inst in ("I4", "I3"):
    datos = {m: cargar(f"{inst}_{m}") for m in ("principal", "secundario")}
    print(f"\n################ {inst}")
    # volumen
    for brazo in ("G1", "G2"):
        filas = [r for (p, b), v in datos["principal"].items() if b == brazo for r in v]
        turnos = {(p, r["turn_id"]) for (p, b), v in datos["principal"].items() if b == brazo for r in v}
        print(f"{brazo}: pares premisa-oración {len(filas)}, turnos elegibles {len(turnos)}, entidades {len({(p, r['entidad']) for (p, b), v in datos['principal'].items() if b == brazo for r in v})}")
    for m in ("principal", "secundario"):
        for tau in (0.5, 0.7, 0.8, 0.9):
            tasas = {}
            for (p, b), v in datos[m].items():
                tt = defaultdict(float)
                for r in v:
                    tt[r["turn_id"]] = max(tt[r["turn_id"]], float(r["p_contradiccion"]))
                tasas[(p, b)] = (sum(x >= tau for x in tt.values()) / len(tt)) if tt else None
            g1 = [tasas[(p, "G1")] for p, b in tasas if b == "G1" and tasas[(p, "G1")] is not None and tasas.get((p, "G2")) is not None]
            g2 = [tasas[(p, "G2")] for p, b in tasas if b == "G1" and tasas[(p, "G1")] is not None and tasas.get((p, "G2")) is not None]
            dif = [a - b for a, b in zip(g1, g2)]
            print(f"  {m:10s} τ={tau}: n_pares={len(dif)}  G1 mediana {st.median(g1):.3f} media {st.mean(g1):.3f} | G2 mediana {st.median(g2):.3f} media {st.mean(g2):.3f} | G1>G2 en {sum(d > 0 for d in dif)}/{len(dif)}, mediana dif {st.median(dif):+.3f}")
    # desglose por tipo (principal y su τ de validación)
    tauv = {"I4": ("principal", 0.8), "I3": ("secundario", 0.5)}[inst]
    m, tau = tauv
    print(f"  Desglose por tipo ({m}, τ={tau}), % de pares marcados:")
    cnt = defaultdict(lambda: [0, 0])
    for (p, b), v in datos[m].items():
        for r in v:
            c = cnt[(r["tipo"], b)]; c[0] += 1; c[1] += float(r["p_contradiccion"]) >= tau
    for k in sorted(cnt):
        print(f"     {k[0]:12s} {k[1]}: {cnt[k][1]}/{cnt[k][0]} = {cnt[k][1] / cnt[k][0]:.3f}")
    # acuerdo entre modelos a nivel de par, τ=0.5
    a = b_ = ab = n = 0
    for k, v in datos["principal"].items():
        w = datos["secundario"][k]
        for r, s in zip(v, w):
            x, y = float(r["p_contradiccion"]) >= .5, float(s["p_contradiccion"]) >= .5
            n += 1; a += x; b_ += y; ab += x and y
    print(f"  Acuerdo entre modelos a τ=0.5: mDeBERTa {a/n:.3f}, XLM-R {b_/n:.3f}, ambos {ab/n:.3f}, Jaccard {ab/(a+b_-ab):.3f}")
