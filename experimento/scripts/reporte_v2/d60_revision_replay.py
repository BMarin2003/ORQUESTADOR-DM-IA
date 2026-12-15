"""D60: cálculos exploratorios sobre el replay terminado (registrado después de ver los resultados; solo lectura).
  1. B|A (contradicción entre las generaciones que nombran al PNJ): (b)−(a) y (c)−(b) por campaña, HL, IC exacto 95 %,
     Wilcoxon exacto bilateral. Condiciona en una variable post-tratamiento: no es un efecto causal.
  2. IC exacto del 90 % de HL para (b)−(a) en B (dualidad con el TOST de d53) y concordancia con p_TOST_5pp.
  3. Fin anormal por diseño y condición (n y proporción) en replay/, control/ y generador2/.
  4. Leave-one-NPC-out de (c)−(b) en MA: PNJ objetivo por campaña; si hay más de uno, se quita cada uno.
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d60_revision_replay.py
"""
import json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import d53_analisis_replay as D  # noqa: E402

DIR = D.RAIZ / "datos" / "datos_v2" / "replay_fase3"


def hl_ic_nivel(d, cola):
    """Como D.hl_ic, con la cola elegida (0,025 -> IC 95 %; 0,05 -> IC 90 %)."""
    d = np.asarray(d, float)
    n = len(d)
    w = np.sort([(d[i] + d[j]) / 2 for i in range(n) for j in range(i, n)])
    cdf = np.cumsum(D.nula(n))
    c = int(np.searchsorted(cdf, cola, side="right"))
    lo, hi = (w[c - 1], w[len(w) - c]) if 0 < c <= len(w) / 2 else (float("nan"), float("nan"))
    return float(np.median(w)), [float(lo), float(hi)]


def b_dado_a(filas):
    """{(brazo, par, turno): {cond: B medio entre generaciones con A = 1}} (sin entrada si ninguna nombra)."""
    acc = defaultdict(lambda: defaultdict(list))
    for f in filas:
        if str(f["menciona"]) == "1":
            acc[(f["brazo"], f["par"], int(f["turn_id"]))][f["condicion"]].append(float(f["juez_contradice"]))
    return {k: {c: float(np.mean(v)) for c, v in cs.items()} for k, cs in acc.items()}


def contraste(pt, b, c1, c0, filtro=lambda k: True):
    d = defaultdict(list)
    for k, cs in pt.items():
        if k[0] == b and c1 in cs and c0 in cs and filtro(k):
            d[k[1]].append(cs[c1] - cs[c0])
    v = [float(np.mean(x)) for x in d.values()]
    out = {"n_campanas": len(v), "n_turnos": sum(len(x) for x in d.values())}
    if len(v) >= 2:
        hl, ic = D.hl_ic(v)
        out.update(media=float(np.mean(v)), HL=hl, HL_ic95=ic, p_bilateral=D.p_wilcoxon(v, "two-sided"))
    return out


def tasas_condicion(pt):
    out = {}
    for b, nom in D.BRAZOS.items():
        for c in "abc":
            v = [cs[c] for k, cs in pt.items() if k[0] == b and c in cs]
            if v:
                out[f"{nom}|{c}"] = {"n_turnos": len(v), "media_por_turno": float(np.mean(v))}
    return out


def fin_anormal(filas):
    out = {}
    for b, nom in D.BRAZOS.items():
        for c in "abc":
            v = [int(f["fin_anormal"]) for f in filas if f["brazo"] == b and f["condicion"] == c]
            if v:
                out[f"{nom}|{c}"] = {"n": len(v), "anormales": sum(v), "proporcion": sum(v) / len(v)}
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    todas = D.leer(DIR / "replay" / "medidas.csv")
    filas, _ = D.completos(todas)
    res = {"estatus": "exploratorio, D60 (registrado después de ver los resultados del replay)"}

    # 1. B|A
    pt = b_dado_a(filas)
    res["B_dado_A"] = {"etiqueta": "exploratorio; condiciona en A, variable post-tratamiento",
                       "tasas": tasas_condicion(pt),
                       "contrastes": {f"{nom}|{c1}-{c0}": contraste(pt, b, c1, c0)
                                      for b, nom in D.BRAZOS.items() for c1, c0 in D.CONTRASTES}}

    # 2. IC 90 % de (b)−(a) en B y concordancia con el TOST de d53
    ptB = D.por_turno(filas, D.MEDIDAS["B"])
    an = json.loads((DIR / "replay" / "analisis.json").read_text(encoding="utf-8"))
    ic90 = {}
    for b, nom in D.BRAZOS.items():
        v = list(D.por_campana(ptB, b, "b", "a").values())
        hl, ic = hl_ic_nivel(v, 0.05)
        dentro = -D.MARGEN < ic[0] and ic[1] < D.MARGEN
        tost = an["primarias"][f"{nom}|b-a|B"]["p_TOST_5pp"]
        ic90[f"{nom}|b-a|B"] = {"n_campanas": len(v), "HL": hl, "HL_ic90": ic, "ic90_dentro_de_5pp": dentro,
                                "p_TOST_5pp_d53": tost, "tost_equivalente_d53": tost < D.ALFA,
                                "concuerdan": dentro == (tost < D.ALFA)}
    res["ic90_b_menos_a_B"] = ic90

    # 3. Fin anormal
    res["fin_anormal"] = {"replay": fin_anormal(todas), "control": fin_anormal(D.leer(DIR / "control" / "medidas.csv")),
                          "generador2": fin_anormal(D.leer(DIR / "generador2" / "medidas.csv"))}

    # 4. PNJ objetivo por campaña de MA y leave-one-NPC-out de (c)−(b)
    pnj = defaultdict(lambda: defaultdict(set))
    for f in todas:
        if f["brazo"] == "G1" and f.get("objetivo_ids"):
            pnj[f["par"]][int(f["turn_id"])].update(f["objetivo_ids"].split(";"))
    por_camp = {p: sorted({i for s in ts.values() for i in s}) for p, ts in sorted(pnj.items())}
    lono = {}
    turno_pnj = {(p, t): s for p, ts in pnj.items() for t, s in ts.items()}
    todos = sorted({(p, i) for p, ids in por_camp.items() for i in ids})
    for m, col in D.MEDIDAS.items():
        ptm = D.por_turno(filas, col)
        hls, ps = [], []
        for p, i in todos:
            dc = D.por_campana(ptm, "G1", "c", "b", lambda k, p=p, i=i: not (k[1] == p and i in turno_pnj.get((k[1], k[2]), ())))
            r = D.prueba(dc)
            hls.append(r["HL"])
            ps.append(r["p_unilateral"])
        lono[f"MA|c-b|{m}"] = {"n_pnj": len(todos), "HL_min": min(hls), "HL_max": max(hls), "p_max": max(ps)}
    res["pnj_objetivo_MA"] = {"por_campana": por_camp, "n_campanas": len(por_camp),
                              "campanas_con_mas_de_un_pnj": [p for p, v in por_camp.items() if len(v) > 1],
                              "leave_one_npc_out": lono}

    sal = DIR / "d60_revision.json"
    sal.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("->", sal)


if __name__ == "__main__":
    main()
