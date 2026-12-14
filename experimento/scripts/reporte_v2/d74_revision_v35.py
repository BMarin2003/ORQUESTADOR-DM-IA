"""D74–D81 (sim. review de la v35, 13/12/2026): reanálisis EXPLORATORIOS, posteriores a los resultados, sin llamadas.
Solo lee datos existentes (replay, segundo estudio, Parte C, lote D; la base local para los patrones de mención de R1).
Uso: py -X utf8 d74_revision_v35.py  ->  datos/datos_v2/revision_v35/R*.csv y resumen.json
"""
import csv, hashlib, json, math, re, unicodedata
from collections import Counter, defaultdict

import numpy as np
from scipy import stats

import d51_replay_fase3 as R51
import d53_analisis_replay as A53
import d61_saliencia as S
import d62_juez_tercera_familia as J
import d65_anotacion_ciega as D

D43, PV, LC = R51.D43, R51.PV, R51.LC
SAL = R51.RAIZ / "datos" / "datos_v2" / "revision_v35"
VD = R51.RAIZ / "datos" / "validacion_v2"
REP, EST2 = R51.DIR / "replay", S.DIR / "generacion"
CATS = ("Sí", "No", "No se puede saber")
NB, Z = 2000, 1.959963984540054
DIS = {"G1": "MA", "G2": "SC"}
RES = {}


def sem(nombre):
    return int(hashlib.sha256(f"tesis-v5|{nombre}|20261213".encode()).hexdigest()[:8], 16)


def escribir(nombre, filas):
    SAL.mkdir(parents=True, exist_ok=True)
    campos = list(dict.fromkeys(k for f in filas for k in f))
    with open(SAL / f"{nombre}.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=campos)
        w.writeheader()
        w.writerows([{k: (round(v, 4) if isinstance(v, float) else v) for k, v in f.items()} for f in filas])


def leer_csv(p):
    return list(csv.DictReader(open(p, encoding="utf-8-sig")))


def media(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else None


def wilson(k, n):
    if not n:
        return (None, None, None)
    p = k / n
    c = (p + Z * Z / (2 * n)) / (1 + Z * Z / n)
    h = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / (1 + Z * Z / n)
    return p, c - h, c + h


def newcombe(k1, n1, k2, n2):
    """Diferencia p1 − p2 con el IC híbrido de Newcombe (1998, método 10)."""
    p1, l1, u1 = wilson(k1, n1)
    p2, l2, u2 = wilson(k2, n2)
    d = p1 - p2
    return d, d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2), d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)


def pct(xs):
    xs = [x for x in xs if x is not None and not math.isnan(x)]
    return (float(np.percentile(xs, 2.5)), float(np.percentile(xs, 97.5))) if xs else (None, None)


def contraste(filas, col, brazo, c1, c0):
    pt = A53.por_turno(filas, col)
    return A53.prueba(A53.por_campana(pt, brazo, c1, c0))


# ---------------------------------------------------------------- R1 (D74): A en MA sin las líneas citadas del actor
def tramos_cita(texto, linea):
    linea = (linea or "").strip()
    if not linea:
        return [], "vacia"
    out, i = [], texto.find(linea)
    while i >= 0:
        out.append((i, i + len(linea)))
        i = texto.find(linea, i + len(linea))
    if out:
        return out, "exacta"
    toks = re.findall(r"\w+", linea)                # nota a D74: por palabras, sin mayúsculas ni puntuación
    if not toks:
        return [], "sin_palabras"
    rx = re.compile(r"\W+".join(map(re.escape, toks)), re.I)
    out = [(m.start(), m.end()) for m in rx.finditer(texto)]
    return out, ("normalizada" if out else "no_encontrada")


def plano_mapa(texto):
    """PV.plano carácter por carácter, con el índice original de cada carácter plano (plano no conserva el largo)."""
    out, idx = [], []
    for k, ch in enumerate(texto):
        p = PV.plano(ch)
        out.append(p)
        idx += [k] * len(p)
    return "".join(out), idx


def r1_unidades(sal):
    """Una fila por generación de MA con A registrada, A en la narración (recalculada) y A sin las citas del actor."""
    el, cache, filas, lineas = D43.elegibles(), {}, [], Counter()
    med = {f["uid"]: f for f in leer_csv(sal / "medidas.csv")}
    pares = {f"{int(x['par']):02d}": x for x in R51.R.cargar_pares()}
    with R51.R.abrir_conexion() as conn:
        for u in map(json.loads, open(sal / "unidades.jsonl", encoding="utf-8")):
            if u["brazo"] != "G1":
                continue
            par, t = u["par"], int(u["turn_id"])
            if par not in cache:
                cache[par] = PV.EstadoCampana(conn, pares[par]["campaign_g1"])
            objetivo = {D43.plano(n) for n in el[(par, "G1")][t]}
            prem = [x for x in cache[par].premisas_estado(t) if D43.plano(D43.estado_de(x[3])[0]) in objetivo]
            texto = unicodedata.normalize("NFC", LC.R.normalizar_turno(u["narracion"], "G1"))
            plano, idx = plano_mapa(texto)
            citas = []
            for linea in (u.get("actores") or {}).values():
                tr, modo = tramos_cita(texto, linea)
                lineas[modo] += 1
                citas += tr
            menc = [(m.start(), m.end()) if orig else (idx[m.start()], idx[m.end() - 1] + 1)
                    for x in prem for rx, orig in x[1] for m in rx.finditer(texto if orig else plano)]
            dentro = [m for m in menc if any(a <= m[0] and m[1] <= b for a, b in citas)]
            f = med[u["uid"]]
            filas.append({"uid": u["uid"], "par": par, "brazo": "G1", "turn_id": t, "condicion": u["condicion"],
                          "a_registrada": int(f["menciona"]), "a_narracion": int(f["menciona_narracion"]),
                          "a_narracion_recalc": int(bool(menc)), "a_sin_cita": int(len(menc) > len(dentro)),
                          "menciones": len(menc), "menciones_en_cita": len(dentro), "lineas_actor": len(u.get("actores") or {})})
    return filas, dict(lineas)


def r1():
    out, res = [], {}
    for estudio, sal, conds, cons in (("replay", REP, "abc", (("b", "a"), ("c", "b"))),
                                      ("estudio2", EST2, S.CONDS, (("c1", "b1"), ("c2", "b1"), ("c1", "c2")))):
        filas, lineas = r1_unidades(sal)
        coincide = sum(f["a_narracion"] == f["a_narracion_recalc"] for f in filas)
        res[estudio] = {"lineas_actor": lineas, "generaciones": len(filas), "a_narracion_recalc_coincide": coincide}
        for c in conds:
            fs = [f for f in filas if f["condicion"] == c]
            con = [f for f in fs if f["a_narracion_recalc"]]
            m, d = sum(f["menciones"] for f in fs), sum(f["menciones_en_cita"] for f in fs)
            out.append({"estudio": estudio, "diseno": "MA", "condicion": c, "n_generaciones": len(fs),
                        "A_registrada": media(f["a_registrada"] for f in fs), "A_narracion": media(f["a_narracion"] for f in fs),
                        "A_sin_cita": media(f["a_sin_cita"] for f in fs),
                        "gen_con_mencion_toda_en_cita": media(not f["a_sin_cita"] for f in con),
                        "menciones": m, "menciones_en_cita": d, "fraccion_menciones_en_cita": d / m if m else None,
                        "lineas_actor": sum(f["lineas_actor"] for f in fs)})
        for col in ("a_registrada", "a_narracion", "a_sin_cita"):
            for c1, c0 in cons:
                p = contraste(filas, col, "G1", c1, c0)
                out.append({"estudio": estudio, "diseno": "MA", "contraste": f"{c1}-{c0}", "medida": col,
                            "HL": p["HL"], "IC95_lo": p["HL_ic95"][0], "IC95_hi": p["HL_ic95"][1],
                            "p_unilateral": p["p_unilateral"], "p_bilateral": p["p_bilateral"], "n_campanas": p["n_campanas"]})
    escribir("R1_A_sin_cita_actor", out)
    RES["R1"] = res


# ---------------------------------------------------------------- Parte C (R2–R6)
def parte_c():
    clave = {r["id"]: r for r in leer_csv(D.DIR / "clave_E.csv")}
    resp = D.leer_respuestas()
    ids = sorted(i for i, k in clave.items() if k["tipo"] == "muestra")
    votos = {i: [resp[c][i]["q2"] for c in D.CODIGOS] for i in ids}
    may = {i: D.mayoria(votos[i]) for i in ids}
    assert all(may.values())
    gem = J.leer_q2(J.GEMINI["replay"], "q2")
    g3 = J.leer_q2(J.DIR / "replay_groq" / "juez3.jsonl", "etiquetas")
    jueces = {"gemini": {i: gem[clave[i]["item_juez"]] for i in ids}, "gpt-oss-120b": {i: g3[clave[i]["item_juez"]] for i in ids}}
    return clave, ids, votos, may, jueces


def r2(clave, ids, may):
    out, k = [], {}
    for b in ("G1", "G2"):
        for c in "abc":
            sel = [i for i in ids if clave[i]["brazo"] == b and clave[i]["condicion"] == c]
            k[(b, c)] = (sum(may[i] == "Sí" for i in sel), len(sel))
            p, lo, hi = wilson(*k[(b, c)])
            out.append({"celda": f"{DIS[b]}({c})", "contradicen": k[(b, c)][0], "n": k[(b, c)][1], "tasa": p, "wilson_lo": lo, "wilson_hi": hi})
    for b in ("G1", "G2"):
        for c1, c0 in (("a", "b"), ("b", "c")):
            d, lo, hi = newcombe(*k[(b, c1)], *k[(b, c0)])
            out.append({"celda": f"{DIS[b]}({c1})-{DIS[b]}({c0})", "tasa": d, "newcombe_lo": lo, "newcombe_hi": hi})
    escribir("R2_wilson_newcombe", out)


def pesos_naturales():
    w = {b: Counter() for b in ("G1", "G2")}
    for (par, b), turnos in D43.elegibles().items():
        for noms in turnos.values():
            for est, _ in noms.values():
                w[b][est] += 1 / len(noms)
    return {b: {e: v / sum(c.values()) for e, v in c.items()} for b, c in w.items()}


def r3(clave, ids, may):
    w, out = pesos_naturales(), []
    rnd = np.random.default_rng(sem("D76"))
    for b in ("G1", "G2"):
        for c in "abc":
            est = {e: [int(may[i] == "Sí") for i in ids if clave[i]["brazo"] == b and clave[i]["condicion"] == c
                       and clave[i]["estado"] == e] for e in D.ESTADOS}
            for e, v in est.items():
                p, lo, hi = wilson(sum(v), len(v))
                out.append({"celda": f"{DIS[b]}({c})", "estado": e, "contradicen": sum(v), "n": len(v), "tasa": p,
                            "wilson_lo": lo, "wilson_hi": hi, "peso_natural": w[b].get(e, 0.0)})
            if all(est.values()):
                rw = lambda m: sum(w[b].get(e, 0) * m[e] for e in est)  # noqa: E731
                obs = rw({e: media(v) for e, v in est.items()})
                boot = [rw({e: rnd.choice(v, len(v)).mean() for e, v in est.items()}) for _ in range(NB)]
                lo, hi = pct(boot)
                n = sum(map(len, est.values()))
                out.append({"celda": f"{DIS[b]}({c})", "estado": "reponderada", "contradicen": sum(map(sum, est.values())), "n": n,
                            "tasa": obs, "wilson_lo": None, "wilson_hi": None, "boot_lo": lo, "boot_hi": hi,
                            "tasa_sin_reponderar": sum(map(sum, est.values())) / n})
    escribir("R3_tasa_por_estado", out)
    RES["R3_pesos_naturales"] = {DIS[b]: v for b, v in w.items()}


def kappa(a, b):
    return J.kappa(a, b, CATS)


def ac1(a, b, cats=CATS):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pi = {c: (a.count(c) + b.count(c)) / (2 * n) for c in cats}
    pe = sum(p * (1 - p) for p in pi.values()) / (len(cats) - 1)
    return (po - pe) / (1 - pe)


def binar(xs):
    return ["Sí" if x == "Sí" else "No" for x in xs]


def metricas(nombre, x, y, comp, ambito):
    ids = sorted(i for i in x if i in y and x[i] in CATS and y[i] in CATS)
    a, b = [x[i] for i in ids], [y[i] for i in ids]
    rnd = np.random.default_rng(sem(f"D77|{ambito}|{comp}|{nombre}"))
    f = {"bruto": lambda a, b: sum(p == q for p, q in zip(a, b)) / len(a), "kappa": kappa, "ac1_3cat": ac1,
         "ac1_binario": lambda a, b: ac1(binar(a), binar(b), ("Sí", "No")), "kappa_binario": lambda a, b: J.kappa(binar(a), binar(b), ("Sí", "No"))}
    fila = {"ambito": ambito, "juez": nombre, "frente_a": comp, "n": len(ids)}
    idx = [rnd.integers(0, len(ids), len(ids)) for _ in range(NB)]
    for k, fn in f.items():
        fila[k] = fn(a, b)
        fila[f"{k}_lo"], fila[f"{k}_hi"] = pct([fn([a[j] for j in s], [b[j] for j in s]) for s in idx])
    return fila


def jueces_lote_d():
    clave = {r["id"]: r for r in leer_csv(VD / "lote_D" / "clave_D.csv")}
    validos = {i for i, c in clave.items() if c["lote"] == "D" and c["estrato"] != "control"}
    aut = {a: {r["id"]: r["q2"] for r in leer_csv(VD / "respuestas" / "lote_D" / f"etiquetas_D_{a}.csv")
               if not r["orden"].startswith("practica") and r["id"] in validos} for a in ("A1", "A2")}
    g10 = {}
    for j in map(json.loads, open(R51.RAIZ / "datos" / "datos_v2" / "articulo_v5a" / "d52_juez_10_por_llamada" / "respuestas_lote_D.jsonl", encoding="utf-8")):
        g10.update({i: q[1] for i, q in j["etiquetas"].items()})
    g1 = {r["id"]: r["q2"] for r in leer_csv(VD / "lote_D" / "llm" / "etiquetas_D_LLM.csv")}
    g3 = J.leer_q2(J.DIR / "validacion_groq" / "juez3.jsonl", "etiquetas")
    cl = {r["id"]: r["q2"] for r in map(json.loads, open(R51.RAIZ / "datos" / "datos_v2" / "articulo_v5a" / "d40_juez_claude" / "validacion_raw.jsonl", encoding="utf-8"))}
    jz = {"gemini (10 por llamada, replay)": g10, "gemini (1 por llamada)": g1, "gpt-oss-120b": g3, "claude-sonnet-5-5": cl}
    return aut, {n: {i: v for i, v in e.items() if i in validos} for n, e in jz.items()}


def r4(ids, votos, may, jueces):
    out = []
    aut, jd = jueces_lote_d()
    out.append(metricas("A2", aut["A2"], aut["A1"], "A1", "lote D"))
    for n, e in jd.items():
        for a in ("A1", "A2"):
            out.append(metricas(n, e, aut[a], a, "lote D"))
    for n, e in jueces.items():
        out.append(metricas(n, e, may, "mayoría", "Parte C (144)"))
        for k, c in enumerate(D.CODIGOS):
            out.append(metricas(n, e, {i: votos[i][k] for i in ids}, c, "Parte C (144)"))
    escribir("R4_kappa_ac1_por_autor", out)


# ---------------------------------------------------------------- R5 (D78): alt-test de Calderon, Reichart y Dror (2025)
def by(ps, q=0.05):
    """Benjamini–Yekutieli (Algoritmo 1 del artículo): rechaza p(1..i) con el mayor i tal que p(i) <= i/m · q/c_m."""
    m = len(ps)
    cm = sum(1 / j for j in range(1, m + 1))
    orden = sorted(range(m), key=lambda j: ps[j])
    k = max([r for r in range(1, m + 1) if ps[orden[r - 1]] <= r / m * q / cm], default=0)
    return [j in set(orden[:k]) for j in range(m)]


def alt_test(ids, votos, f, eps, binario=False):
    tr = (lambda x: "Sí" if x == "Sí" else "No") if binario else (lambda x: x)
    filas, ps = [], []
    for j, c in enumerate(D.CODIGOS):
        d, rf, rh = [], [], []
        for i in ids:
            otros = [tr(v) for k, v in enumerate(votos[i]) if k != j]
            sf = sum(o == tr(f[i]) for o in otros) / len(otros)
            sh = sum(o == tr(votos[i][j]) for o in otros) / len(otros)
            wf, wh = int(sf >= sh), int(sh >= sf)
            rf.append(wf), rh.append(wh), d.append(wh - wf)
        d = np.array(d, float)
        if d.std(ddof=1) == 0:
            p = 0.0 if d.mean() < eps else 1.0
        else:
            p = float(stats.ttest_1samp(d, eps, alternative="less").pvalue)
        ps.append(p)
        filas.append({"evaluador": c, "rho_f": media(rf), "rho_h": media(rh), "d_media": float(d.mean()), "p": p})
    rech = by(ps)
    for fl, r in zip(filas, rech):
        fl["rechaza_BY"] = r
    return filas, sum(rech) / len(rech), media(fl["rho_f"] for fl in filas)


def r5(ids, votos, jueces):
    out, res = [], {}
    for n, e in jueces.items():
        for binario in (False, True):
            for eps in (0.15, 0.10, 0.20):
                filas, w, rho = alt_test(ids, votos, e, eps, binario)
                esc = "binario" if binario else "3 categorías"
                res[f"{n}|{esc}|eps={eps}"] = {"omega": w, "pasa": w >= 0.5, "rho": rho}
                out += [{"juez": n, "escala": esc, "epsilon": eps, **fl, "omega": w, "pasa": w >= 0.5, "rho_promedio": rho} for fl in filas]
    escribir("R5_alt_test", out)
    RES["R5"] = res


# ---------------------------------------------------------------- R6 (D79): B anclado en humanos
def r6(clave, ids, may, jueces):
    med = [f for f in leer_csv(REP / "medidas.csv")]
    items = json.load(open(REP / "items_juez.json", encoding="utf-8"))
    gem = J.leer_q2(J.GEMINI["replay"], "q2")
    doc = []
    for b in ("G1", "G2"):
        for c in "abc":
            sel = [i for i in ids if clave[i]["brazo"] == b and clave[i]["condicion"] == c]
            gen = Counter(clave[i]["uid"] for i in sel)
            tur = Counter("|".join(clave[i]["uid"].split("|")[:3]) for i in sel)
            doc.append({"celda": f"{DIS[b]}({c})", "oraciones": len(sel), "generaciones_distintas": len(gen),
                        "max_oraciones_por_generacion": max(gen.values()), "turnos_distintos": len(tur),
                        "max_oraciones_por_turno": max(tur.values()), "campanas_distintas": len({clave[i]["par"] for i in sel})})
    RES["R6_muestreo"] = doc
    gens = defaultdict(list)                         # (brazo, cond, par) -> [(a_reg, a_narr, B)]
    for f in med:
        gens[(f["brazo"], f["condicion"], f["par"])].append((int(f["menciona"]), int(f["menciona_narracion"]), int(f["juez_contradice"])))
    ors = defaultdict(list)                          # (brazo, cond, par) -> [(humano Sí, gemini Sí)]
    for i in ids:
        k = clave[i]
        ors[(k["brazo"], k["condicion"], k["par"])].append((int(may[i] == "Sí"), int(jueces["gemini"][i] == "Sí")))
    pob = defaultdict(list)                          # todas las oraciones juzgadas de la celda (Gemini)
    for it in items:
        u = it["uid"].split("|")
        if gem.get(it["id"]) in CATS:
            pob[(u[1], u[3], u[0])].append(int(gem[it["id"]] == "Sí"))

    def celda(b, c, pars):
        g = [x for p in pars for x in gens[(b, c, p)]]
        o = [x for p in pars for x in ors[(b, c, p)]]
        if not o:
            return None
        a_reg, a_nar, bg = (media(x[k] for x in g) for k in range(3))
        qh, qg = media(x[0] for x in o), media(x[1] for x in o)
        qp = media(x for p in pars for x in pob[(b, c, p)])
        return {"A_registrada": a_reg, "A_narracion": a_nar, "q_humanos": qh, "q_gemini_mismas": qg, "q_gemini_todas": qp,
                "theta_humanos": a_nar * qh, "theta_humanos_A_registrada": a_reg * qh, "theta_gemini_mismas": a_nar * qg,
                "theta_gemini_todas": a_nar * qp, "B_gemini_por_generacion": bg}

    out = []
    rnd = np.random.default_rng(sem("D79"))
    for b in ("G1", "G2"):
        pars = sorted({p for (bb, _, p) in gens if bb == b})
        obs = {c: celda(b, c, pars) for c in "abc"}
        boot = defaultdict(list)
        for _ in range(NB):
            rs = list(rnd.choice(pars, len(pars)))
            r = {c: celda(b, c, rs) for c in "abc"}
            for c in "abc":
                for k, v in (r[c] or {}).items():
                    boot[(c, k)].append(v)
            for c1, c0 in (("b", "a"), ("c", "b")):
                if r[c1] and r[c0]:
                    for k in ("theta_humanos", "theta_gemini_mismas", "B_gemini_por_generacion"):
                        boot[(f"{c1}-{c0}", k)].append(r[c1][k] - r[c0][k])
        for c in "abc":
            for k, v in obs[c].items():
                lo, hi = pct(boot[(c, k)])
                out.append({"diseno": DIS[b], "celda": c, "medida": k, "valor": v, "boot_lo": lo, "boot_hi": hi})
        for c1, c0 in (("b", "a"), ("c", "b")):
            for k in ("theta_humanos", "theta_gemini_mismas", "B_gemini_por_generacion"):
                lo, hi = pct(boot[(f"{c1}-{c0}", k)])
                out.append({"diseno": DIS[b], "celda": f"{c1}-{c0}", "medida": k, "valor": obs[c1][k] - obs[c0][k], "boot_lo": lo, "boot_hi": hi})
    escribir("R6_B_anclado_humanos", out)
    escribir("R6_muestreo_parte_c", doc)


# ---------------------------------------------------------------- R7 (D80): longitud y B por mención
def r7():
    out = []
    for estudio, sal, conds in (("replay", REP, "abc"), ("estudio2", EST2, S.CONDS)):
        med = leer_csv(sal / "medidas.csv")
        gem = J.leer_q2(sal / "juez.jsonl", "q2")
        items = json.load(open(sal / "items_juez.json", encoding="utf-8"))
        por = defaultdict(list)
        for it in items:
            u = it["uid"].split("|")
            if gem.get(it["id"]) in CATS:
                por[(u[1], u[3])].append(int(gem[it["id"]] == "Sí"))
        for b in ("G1", "G2"):
            for c in conds:
                fs = [f for f in med if f["brazo"] == b and f["condicion"] == c]
                pal = [int(f["palabras"]) for f in fs]
                con = [f for f in fs if f["menciona_narracion"] == "1"]
                out.append({"estudio": estudio, "diseno": DIS[b], "condicion": c, "n": len(fs), "palabras_media": media(pal),
                            "palabras_mediana": float(np.median(pal)), "oraciones_con_mencion_media": media(int(f["oraciones_que_mencionan"]) for f in fs),
                            "oraciones_con_mencion_media_si_nombra": media(int(f["oraciones_que_mencionan"]) for f in con),
                            "B": media(int(f["juez_contradice"]) for f in fs), "A_narracion": len(con) / len(fs),
                            "B_si_nombra": media(int(f["juez_contradice"]) for f in con),
                            "menciones_juzgadas": len(por[(b, c)]), "tasa_por_mencion_gemini": media(por[(b, c)])})
    escribir("R7_longitud_B_por_mencion", out)


# ---------------------------------------------------------------- R8 (D81): finales anormales en SC
def r8():
    out = []
    for estudio, sal, conds, kmin, cons in (
            ("replay", REP, "abc", A53.K_MIN, (("b", "a", "less"), ("c", "b", "less"))),
            ("estudio2", EST2, S.CONDS, S.K, tuple((x, y, "less") for x, y in S.CONTRASTES) + S.CONTRASTES_2)):
        todas = leer_csv(sal / "medidas.csv")
        cod = {"registrada (juzgada como salió)": todas,
               "como_contradiccion": [dict(f, juez_contradice="1") if f["fin_anormal"] == "1" else f for f in todas],
               "como_no_contradiccion": [dict(f, juez_contradice="0") if f["fin_anormal"] == "1" else f for f in todas],
               "excluidos": [f for f in todas if f["fin_anormal"] != "1"]}
        for nom, fs in cod.items():
            fs, elim = A53.completos(fs, k_min=kmin)
            for c in conds:
                sel = [f for f in fs if f["brazo"] == "G2" and f["condicion"] == c]
                out.append({"estudio": estudio, "diseno": "SC", "codificacion": nom, "celda": c, "n_generaciones": len(sel),
                            "fin_anormal": media(f["fin_anormal"] == "1" for f in todas if f["brazo"] == "G2" and f["condicion"] == c),
                            "B": media(int(f["juez_contradice"]) for f in sel), "turnos_eliminados_SC": elim["por_brazo"]["SC"]})
            for c1, c0, alt in cons:
                p = contraste(fs, "juez_contradice", "G2", c1, c0)
                out.append({"estudio": estudio, "diseno": "SC", "codificacion": nom, "celda": f"{c1}-{c0}", "alternativa": alt,
                            "HL": p["HL"], "IC95_lo": p["HL_ic95"][0], "IC95_hi": p["HL_ic95"][1],
                            "p": p["p_unilateral"] if alt == "less" else p["p_bilateral"], "n_campanas": p["n_campanas"]})
    escribir("R8_finales_anormales_SC", out)


def main():
    clave, ids, votos, may, jueces = parte_c()
    r2(clave, ids, may)
    r3(clave, ids, may)
    r4(ids, votos, may, jueces)
    r5(ids, votos, jueces)
    r6(clave, ids, may, jueces)
    r7()
    r8()
    r1()
    (SAL / "resumen.json").write_text(json.dumps(RES, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    print(SAL)


if __name__ == "__main__":
    main()
