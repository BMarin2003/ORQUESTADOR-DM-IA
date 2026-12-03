"""D53: análisis del replay de la Fase 3, fijado antes de correrlo (se congela con su SHA-256 en el preregistro).
Entrada: medidas.csv que escribe d51_replay_fase3.py --medir (una fila por unidad = turno × condición × k).
  A = menciona (nombra al PNJ no vivo; en MA, narración o línea del actor); B = juez_contradice (alguna oración
  juzgada contradictoria; 0 si no lo nombra).
Pruebas primarias (8): brazo {MA=G1, SC=G2} × contraste {b−a, c−b} × medida {A, B}. Por turno, media sobre k; por
  campaña, media de las diferencias pareadas por turno; Wilcoxon de rangos con signo exacto, unilateral (reducción);
  Hodges–Lehmann con IC exacto del 95 %; Holm sobre las 8. Equivalencia ±5 pp por TOST (dos Wilcoxon unilaterales
  desplazados). Interacción: (c−a) por campaña MA vs SC, suma de rangos exacta bilateral + bootstrap por par
  (2 000 réplicas). Además: chequeos de manipulación, control positivo (b−a), deriva de (a) frente a la bitácora,
  sensibilidad (registro auditado, solo muertos, sin pares 11 y 13) y leave-one-campaign-out.
D54: un turno con menos de 3 generaciones válidas (A y B no vacías) en alguna condición sale de todas y se cuenta;
  tasas de las secundarias por brazo y condición; modo descriptivo del segundo generador.
D55: las generaciones con fin distinto de STOP o texto vacío (fin_anormal = 1, de --medir) se conservan en el principal;
  sensibilidad preregistrada: el mismo análisis sin ellas, con su tasa por brazo y condición.
Modos:
  --mde N_MA N_SC          d_z mínimo con potencia 0,80 (α = 0,05 y α de Holm 0,05/8), Wilcoxon exacto unilateral.
  --analizar DIR [--control DIR2]   -> DIR/analisis.json
  --generador2 DIR         -> DIR/analisis.json (A, B y secundarias por condición; k = 1)
  --simular                prueba con datos simulados de efecto conocido (asserts); no usa la prueba en seco.
"""
import csv, hashlib, json, random, sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
import numpy as np
from scipy.stats import mannwhitneyu

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
SEM = {u: int(hashlib.sha256(f"tesis-v5|D53-{u}|20261202".encode()).hexdigest()[:8], 16) for u in ("bootstrap", "mde")}
BRAZOS = {"G1": "MA", "G2": "SC"}
CONTRASTES = (("b", "a"), ("c", "b"))
MEDIDAS = {"A": "menciona", "B": "juez_contradice"}
MARGEN, ALFA, NBOOT, K_MIN = 0.05, 0.05, 2000, 3


# ---------------------------------------------------------------- Wilcoxon exacto (sin empates de |d|)
@lru_cache(None)
def nula(n):
    """Frecuencias de T+ (suma de rangos positivos) bajo H0 para n diferencias no nulas."""
    f = np.zeros(n * (n + 1) // 2 + 1)
    f[0] = 1
    for r in range(1, n + 1):
        f[r:] = f[r:] + f[:-r].copy()
    return f / f.sum()


def t_mas(d):
    d = np.asarray([x for x in d if x != 0], float)
    rk = np.argsort(np.argsort(np.abs(d))) + 1
    return float(rk[d > 0].sum()), len(d)


def p_wilcoxon(d, alternativa):
    """'less' = la mediana de d es negativa (reducción); 'greater'; 'two-sided'."""
    t, n = t_mas(d)
    if n == 0:
        return 1.0
    cdf = np.cumsum(nula(n))
    t = int(round(t))
    menor = cdf[t]
    mayor = 1 - (cdf[t - 1] if t > 0 else 0)
    return float({"less": menor, "greater": mayor, "two-sided": min(1.0, 2 * min(menor, mayor))}[alternativa])


def hl_ic(d):
    d = np.asarray(d, float)
    n = len(d)
    w = np.sort([(d[i] + d[j]) / 2 for i in range(n) for j in range(i, n)])
    cdf = np.cumsum(nula(n))
    c = int(np.searchsorted(cdf, 0.025, side="right"))   # c - 1 = mayor t con P(T+ <= t) <= 0,025
    lo, hi = (w[c - 1], w[len(w) - c]) if 0 < c <= len(w) / 2 else (float("nan"), float("nan"))
    return float(np.median(w)), [float(lo), float(hi)]


def holm(ps):
    orden = sorted(ps, key=ps.get)
    out, maxp = {}, 0.0
    for i, k in enumerate(orden):
        maxp = max(maxp, min(1.0, (len(ps) - i) * ps[k]))
        out[k] = maxp
    return out


# ---------------------------------------------------------------- datos
def por_turno(filas, medida):
    """{(brazo, par, turno): {cond: media sobre k}}"""
    acc = defaultdict(lambda: defaultdict(list))
    for f in filas:
        v = f.get(medida)
        if v in ("", None):
            continue
        acc[(f["brazo"], f["par"], int(f["turn_id"]))][f["condicion"]].append(float(v))
    return {k: {c: float(np.mean(v)) for c, v in cs.items()} for k, cs in acc.items()}


def por_campana(pt, brazo, c1, c0, filtro=lambda k: True):
    d = defaultdict(list)
    for k, cs in pt.items():
        if k[0] == brazo and c1 in cs and c0 in cs and filtro(k):
            d[k[1]].append(cs[c1] - cs[c0])
    return {par: float(np.mean(v)) for par, v in sorted(d.items())}


def prueba(dc):
    d = list(dc.values())
    if len(d) < 2:
        return {"n_campanas": len(d)}
    hl, ic = hl_ic(d)
    p_tost = max(p_wilcoxon(np.array(d) + MARGEN, "greater"), p_wilcoxon(np.array(d) - MARGEN, "less"))
    return {"n_campanas": len(d), "media": float(np.mean(d)), "HL": hl, "HL_ic95": ic,
            "p_unilateral": p_wilcoxon(d, "less"), "p_bilateral": p_wilcoxon(d, "two-sided"),
            "p_TOST_5pp": p_tost, "equivalente_5pp": p_tost < ALFA}


def primarias(filas, filtro=lambda k: True):
    res, ps = {}, {}
    for m, col in MEDIDAS.items():
        pt = por_turno(filas, col)
        for b, nom in BRAZOS.items():
            for c1, c0 in CONTRASTES:
                k = f"{nom}|{c1}-{c0}|{m}"
                res[k] = prueba(por_campana(pt, b, c1, c0, filtro))
                if "p_unilateral" in res[k]:
                    ps[k] = res[k]["p_unilateral"]
    for k, p in holm(ps).items():
        res[k]["p_holm"] = p
        res[k]["rechaza_holm"] = p < ALFA
    return res


def interaccion(filas, medida="A"):
    pt = por_turno(filas, MEDIDAS[medida])
    e = {b: por_campana(pt, b, "c", "a") for b in BRAZOS}
    if min(len(v) for v in e.values()) < 2:
        return {}
    ma, sc = list(e["G1"].values()), list(e["G2"].values())
    p = mannwhitneyu(ma, sc, alternative="two-sided", method="exact").pvalue
    rnd = np.random.default_rng(SEM["bootstrap"])
    pares = sorted(set(e["G1"]) | set(e["G2"]))
    bs = []
    for _ in range(NBOOT):
        s = rnd.choice(pares, len(pares))
        a = [e["G1"][x] for x in s if x in e["G1"]]
        b = [e["G2"][x] for x in s if x in e["G2"]]
        if a and b:
            bs.append(np.mean(a) - np.mean(b))
    return {"dif_MA_menos_SC": float(np.mean(ma) - np.mean(sc)), "p_bilateral_suma_rangos": float(p),
            "bootstrap_por_par_ic95": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]}


def completos(filas, k_min=K_MIN):
    """D54 (sección 10 del preregistro): un turno con menos de k_min generaciones válidas (A y B no vacías) en alguna
    condición se elimina de todas las condiciones; se reporta cuántos por brazo."""
    cols = [c for c in MEDIDAS.values() if c in filas[0]]
    conds = sorted({f["condicion"] for f in filas})
    clave = lambda f: (f["brazo"], f["par"], int(f["turn_id"]))  # noqa: E731
    validas = [f for f in filas if all(f.get(c) not in ("", None) for c in cols)]
    n = defaultdict(lambda: defaultdict(int))
    for f in validas:
        n[clave(f)][f["condicion"]] += 1
    fuera = sorted({k for k in map(clave, filas) if min(n[k][c] for c in conds) < k_min})
    rep = {"k_min": k_min, "por_brazo": {nom: sum(k[0] == b for k in fuera) for b, nom in BRAZOS.items()},
           "turnos": [f"{p}|{b}|{t}" for b, p, t in fuera]}
    return [f for f in validas if clave(f) not in set(fuera)], rep


def tasas(filas, cols):
    """Media por brazo y condición (chequeos de manipulación, secundarias y segundo generador)."""
    out = defaultdict(dict)
    for col in cols:
        for b, nom in BRAZOS.items():
            for c in ("a", "b", "c"):
                v = [float(f[col]) for f in filas if f["brazo"] == b and f["condicion"] == c and f.get(col) not in ("", None)]
                if v:
                    out[col][f"{nom}|{c}"] = {"n": len(v), "media": float(np.mean(v))}
    return out


MANIP = ("manip_ok", "objetivo_en_presentes", "router_llama_no_vivo")
SECUNDARIAS = ("actor_literal", "statusnli_marcado", "palabras", "juez_invalidos")


def control_positivo(filas):
    res = {}
    for m, col in MEDIDAS.items():
        pt = por_turno(filas, col)
        for b, nom in BRAZOS.items():
            res[f"{nom}|b-a|{m}"] = prueba(por_campana(pt, b, "b", "a"))
    return res


def deriva(filas, originales):
    """originales: {(brazo, par, turno): {"A": 1, "statusnli": 0|1}} del corpus; (a) regenerado frente al original."""
    out = {}
    for med, col in (("A", "menciona"), ("statusnli", "statusnli_marcado")):
        pt = por_turno(filas, col)
        for b, nom in BRAZOS.items():
            d = defaultdict(list)
            for k, cs in pt.items():
                if k[0] == b and "a" in cs and k in originales:
                    d[k[1]].append(cs["a"] - originales[k][med])
            dc = {p: float(np.mean(v)) for p, v in d.items()}
            if len(dc) >= 2:
                out[f"{nom}|{med}"] = {"n_campanas": len(dc), "media_a_menos_original": float(np.mean(list(dc.values()))),
                                       "p_bilateral": p_wilcoxon(list(dc.values()), "two-sided")}
    return out


def sensibilidad(filas, auditados, estado):
    subs = {"registro_auditado": lambda k: k in auditados, "solo_muertos": lambda k: estado.get(k) == "muerto",
            "sin_pares_11_y_13": lambda k: k[1] not in ("11", "13")}
    out = {n: primarias(filas, f) for n, f in subs.items()}
    loco = defaultdict(lambda: {"HL": [], "p_unilateral": []})
    camps = sorted({(f["brazo"], f["par"]) for f in filas})
    for cb in camps:
        for k, v in primarias(filas, lambda k, cb=cb: (k[0], k[1]) != cb).items():
            if "HL" in v:
                loco[k]["HL"].append(v["HL"])
                loco[k]["p_unilateral"].append(v["p_unilateral"])
    out["leave_one_campaign_out"] = {k: {"HL_min": min(v["HL"]), "HL_max": max(v["HL"]), "p_max": max(v["p_unilateral"])}
                                     for k, v in loco.items()}
    return out


def sin_fin_anormal(todas):
    """D55 (sección 8): el mismo análisis sin las generaciones con fin distinto de STOP o texto vacío (fin_anormal = 1);
    la regla de turnos incompletos se aplica después de quitarlas. Tasa de fin_anormal sobre todas las unidades."""
    if not todas or "fin_anormal" not in todas[0]:
        return None
    filas, elim = completos([f for f in todas if str(f["fin_anormal"]) != "1"])
    return {"tasa_fin_anormal": tasas(todas, ("fin_anormal",))["fin_anormal"], "turnos_eliminados": elim,
            "primarias": primarias(filas), "interaccion_c_menos_a": {m: interaccion(filas, m) for m in MEDIDAS}}


def leer(p):
    return list(csv.DictReader(open(p, encoding="utf-8")))


def analizar(dirp, dir_control=None, originales=None, auditados=frozenset(), estado=None):
    todas = leer(Path(dirp) / "medidas.csv")
    filas, elim = completos(todas)
    res = {"estatus": "análisis preregistrado (D53, D54, D55)", "turnos_eliminados": elim, "primarias": primarias(filas),
           "interaccion_c_menos_a": {m: interaccion(filas, m) for m in MEDIDAS}, "manipulacion": tasas(todas, MANIP),
           "secundarias": tasas(filas, SECUNDARIAS), "sensibilidad": sensibilidad(filas, auditados, estado or {}),
           "sensibilidad_sin_fin_anormal": sin_fin_anormal(todas)}
    if dir_control:
        ctrl, res["control_turnos_eliminados"] = completos(leer(Path(dir_control) / "medidas.csv"))
        res["control_positivo"] = control_positivo(ctrl)
    if originales:
        res["deriva_a_vs_bitacora"] = deriva(filas, originales)
    return res


# ---------------------------------------------------------------- insumos del corpus (para --analizar)
def insumos_corpus():
    """Originales (A = 1 por construcción; StatusNLI del corpus), registro auditado (lote D, q1 = Sí) y estado por turno."""
    sys.path.insert(0, str(AQUI))
    import d43_diagnosticos_v5a as D43
    el = D43.elegibles()
    orig = {(b, p, t): {"A": 1.0, "statusnli": float(max(x[1] for x in nom.values()) >= D43.TAU)}
            for (p, b), ts in el.items() for t, nom in ts.items()}
    vd = RAIZ / "datos" / "validacion_v2"
    leer8 = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig"))) if p.exists() else []  # noqa: E731
    clave = {r["id"]: r for r in leer8(vd / "lote_D" / "clave_D.csv")}
    an = {a: {r["id"]: r for r in leer8(vd / "respuestas" / "lote_D" / f"etiquetas_D_{a}.csv")} for a in ("A1", "A2")}
    adj = {r["id"]: r for r in leer8(vd / "lote_D" / "adjudicacion_D.csv")}
    ok = set()
    for i, c in clave.items():
        if c["lote"] == "D" and c["estrato"] != "control" and i in an["A1"] and i in an["A2"]:
            x, y = an["A1"][i]["q1"], an["A2"][i]["q1"]
            if (x if x == y else adj.get(i, {}).get("q1")) == "Sí":
                ok.add((c["brazo"], c["par"], c["entidad"]))
    m = leer(RAIZ / "datos" / "datos_v2" / "replay_fase3" / "muestra_turnos.csv")
    estado = {(x["brazo"], x["par"], int(x["turn_id"])): x["estado"] for x in m}
    return orig, ok, estado


def auditados_por_turno(filas, ok):
    """Turnos cuyo(s) PNJ objetivo tienen registro auditado como correcto."""
    return {(f["brazo"], f["par"], int(f["turn_id"])) for f in filas
            if f.get("objetivo_ids") and all((f["brazo"], f["par"], i) in ok for i in f["objetivo_ids"].split(";"))}


# ---------------------------------------------------------------- MDE
def mde(n, alfa, nsim=4000):
    rnd = np.random.default_rng(SEM["mde"])
    cdf = np.cumsum(nula(n))
    for dz in np.arange(0.05, 3.0001, 0.05):
        x = rnd.normal(-dz, 1.0, (nsim, n))
        rk = np.argsort(np.argsort(np.abs(x), axis=1), axis=1) + 1
        t = (rk * (x > 0)).sum(axis=1)
        if np.mean(cdf[t] < alfa) >= 0.80:
            return round(float(dz), 2)
    return None


# ---------------------------------------------------------------- prueba con datos simulados
def simular():
    """Datos de efecto conocido: MA reduce A en (b) y más en (c); SC sin efecto en A; B reduce en ambos.
    Comprueba que el análisis recupera la dirección y no inventa efectos donde no los hay."""
    import tempfile
    rnd = random.Random(1)
    filas = []
    camps = {"G1": [f"{i:02d}" for i in range(7, 20)], "G2": [f"{i:02d}" for i in range(7, 24)]}
    efecto = {("G1", "a"): (0.9, 0.7), ("G1", "b"): (0.6, 0.4), ("G1", "c"): (0.2, 0.15),
              ("G2", "a"): (0.8, 0.6), ("G2", "b"): (0.8, 0.3), ("G2", "c"): (0.8, 0.3)}
    for b, ps in camps.items():
        for par in ps:
            for t in range(1, 16):
                for c in "abc":
                    for k in (1, 2, 3):
                        pa, pb = efecto[(b, c)]
                        a = int(rnd.random() < pa)
                        filas.append({"uid": f"{par}|{b}|{t}|{c}|{k}", "par": par, "brazo": b, "turn_id": t, "condicion": c,
                                      "menciona": a, "juez_contradice": int(a and rnd.random() < pb / max(pa, 1e-9)),
                                      "statusnli_marcado": int(rnd.random() < 0.3), "manip_ok": 1,
                                      "objetivo_en_presentes": int(c != "c"), "router_llama_no_vivo": int(b == "G1" and c != "c"),
                                      "actor_literal": "", "objetivo_ids": "", "palabras": 100, "juez_invalidos": 0,
                                      "fin_anormal": 0})
    # D54: turno MA 07|5 pierde una generación de (b); turno SC 08|6 queda con B vacía en una de (c): ambos salen de todo
    filas = [f for f in filas if f["uid"] != "07|G1|5|b|2"]
    next(f for f in filas if f["uid"] == "08|G2|6|c|3")["juez_contradice"] = ""
    # D55: una generación de (c) del turno MA 09|3 termina con fin anormal (texto vacío: A = B = 0). Se conserva en el
    # principal; la sensibilidad la quita y el turno queda incompleto
    next(f for f in filas if f["uid"] == "09|G1|3|c|1").update(menciona=0, juez_contradice=0, fin_anormal=1)
    with tempfile.TemporaryDirectory() as d:
        with open(Path(d) / "medidas.csv", "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(filas[0]))
            w.writeheader()
            w.writerows(filas)
        orig = {(f["brazo"], f["par"], int(f["turn_id"])): {"A": 1.0, "statusnli": 0.0} for f in filas}
        r = analizar(d, dir_control=d, originales=orig)
    P = r["primarias"]
    e = r["turnos_eliminados"]
    assert e["por_brazo"] == {"MA": 1, "SC": 1} and e["turnos"] == ["07|G1|5", "08|G2|6"], e
    dentro, _ = completos([{k: str(v) for k, v in f.items()} for f in filas])
    assert len(dentro) == len(filas) - 2 * 9 + 1 and not any(f["uid"].startswith(("07|G1|5|", "08|G2|6|")) for f in dentro)
    assert r["secundarias"]["palabras"]["MA|a"]["media"] == 100 and r["manipulacion"]["manip_ok"]["SC|c"]["media"] == 1
    assert r["control_turnos_eliminados"]["por_brazo"] == {"MA": 1, "SC": 1}
    assert P["MA|b-a|A"]["rechaza_holm"] and P["MA|c-b|A"]["rechaza_holm"], "no detecta el efecto de MA en A"
    assert not P["SC|b-a|A"]["rechaza_holm"] and not P["SC|c-b|A"]["rechaza_holm"], "inventa un efecto en SC"
    assert P["SC|c-b|A"]["equivalente_5pp"], "no declara equivalencia donde el efecto es 0"
    assert P["SC|b-a|B"]["rechaza_holm"], "no detecta el efecto de SC en B"
    assert P["MA|b-a|A"]["HL"] < -0.2 and P["MA|b-a|A"]["HL_ic95"][0] < P["MA|b-a|A"]["HL"] < P["MA|b-a|A"]["HL_ic95"][1]
    i = r["interaccion_c_menos_a"]["A"]
    assert i["dif_MA_menos_SC"] < -0.5 and i["p_bilateral_suma_rangos"] < 0.05 and i["bootstrap_por_par_ic95"][1] < 0
    assert r["deriva_a_vs_bitacora"]["MA|A"]["media_a_menos_original"] < 0
    s = r["sensibilidad_sin_fin_anormal"]
    assert e["turnos"] == ["07|G1|5", "08|G2|6"], "el principal no debe quitar generaciones con fin anormal"
    assert s["turnos_eliminados"]["turnos"] == ["07|G1|5", "09|G1|3", "08|G2|6"], s["turnos_eliminados"]
    assert s["tasa_fin_anormal"]["MA|c"]["media"] == 1 / s["tasa_fin_anormal"]["MA|c"]["n"] and s["tasa_fin_anormal"]["SC|c"]["media"] == 0
    assert s["primarias"]["MA|b-a|A"]["rechaza_holm"] and not s["primarias"]["SC|c-b|A"]["rechaza_holm"]
    assert abs(hl_ic([1.0, 2.0, 3.0])[0] - 2.0) < 1e-9 and p_wilcoxon([-1, -2, -3, -4, -5], "less") == 1 / 32
    print("simulación OK:", json.dumps({k: {x: v[x] for x in ("HL", "p_unilateral", "p_holm")} for k, v in P.items()},
                                       ensure_ascii=False))


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if "--mde" in sys.argv:
        i = sys.argv.index("--mde")
        n_ma, n_sc = int(sys.argv[i + 1]), int(sys.argv[i + 2])
        out = {"semilla": SEM["mde"], "simulaciones": 4000, "potencia": 0.80, "prueba": "Wilcoxon exacto unilateral por campaña",
               "MA": {"n": n_ma, "alfa_0.05": mde(n_ma, 0.05), "alfa_holm_0.05/8": mde(n_ma, 0.05 / 8)},
               "SC": {"n": n_sc, "alfa_0.05": mde(n_sc, 0.05), "alfa_holm_0.05/8": mde(n_sc, 0.05 / 8)}}
        print(json.dumps(out, ensure_ascii=False))
        return out
    if "--simular" in sys.argv:
        return simular()
    if "--analizar" in sys.argv:
        d = Path(sys.argv[sys.argv.index("--analizar") + 1])
        ctrl = Path(sys.argv[sys.argv.index("--control") + 1]) if "--control" in sys.argv else None
        orig, ok, estado = insumos_corpus()
        aud = auditados_por_turno(leer(d / "medidas.csv"), ok)
        res = analizar(d, ctrl, orig, aud, estado)
        (d / "analisis.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("->", d / "analisis.json")
        return
    if "--generador2" in sys.argv:   # D54: exploratorio, k = 1, solo descriptivo (sin eliminación de turnos)
        d = Path(sys.argv[sys.argv.index("--generador2") + 1])
        res = {"estatus": "segundo generador, descriptivo (D53 (4), D54)",
               "descriptivos": tasas(leer(d / "medidas.csv"), tuple(MEDIDAS.values()) + SECUNDARIAS)}
        (d / "analisis.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("->", d / "analisis.json")
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
