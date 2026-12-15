"""D83–D84 (sim. review de la v35, segunda ronda, 13/12/2026): EXPLORATORIOS, posteriores a los resultados, sin llamadas.
D83 (R1b): menciones de MA en (a) y (b) según la cita del actor, el router y la atribución de habla.
D84 (R3b): reponderación por estado con un esquema único (corpus o menciones de la celda), IC de Jeffreys, R6 reponderado.
Uso: py -X utf8 d83_revision_v35_b.py  ->  datos/datos_v2/revision_v35/R1b_*.csv, R3b_*.csv, R6b_*.csv
"""
import json, re, unicodedata
from collections import Counter, defaultdict

import numpy as np

import d74_revision_v35 as M

D, PV, D43, LC = M.D, M.PV, M.D43, M.LC
VERBOS = re.compile(r"\b(dice|dijo|diciendo|responde|respondi[oó]|contesta|contest[oó]|murmura|murmur[oó]|susurra|susurr[oó]|"
                    r"añade|añadi[oó]|replica|replic[oó]|comenta|coment[oó]|pregunta|pregunt[oó]|exclama|exclam[oó]|grita|grit[oó]|"
                    r"gruñe|gruñ[oó]|masculla|espeta|sentencia|declara|afirma|explica|insiste|interrumpe|ordena|advierte|anuncia|"
                    r"musita|balbucea|concluye|habla|habl[oó]|voz|palabras)\b", re.I)
COMILLAS = set('"“”«»')
NSIM = 20000


def tramos(texto, rx):
    out, ini = [], 0
    for m in rx.finditer(texto):
        out.append((ini, m.start()))
        ini = m.end()
    return out + [(ini, len(texto))]


def donde(tr, pos):
    return next(t for t in tr if t[0] <= pos <= t[1])


# ---------------------------------------------------------------- D83 (R1b)
def r1b():
    el, cache, gens, menc_tab = D43.elegibles(), {}, [], Counter()
    med = {f["uid"]: f for f in M.leer_csv(M.REP / "medidas.csv")}
    pares = {f"{int(x['par']):02d}": x for x in M.R51.R.cargar_pares()}
    with M.R51.R.abrir_conexion() as conn:
        for u in map(json.loads, open(M.REP / "unidades.jsonl", encoding="utf-8")):
            if u["brazo"] != "G1":
                continue
            par, t, c = u["par"], int(u["turn_id"]), u["condicion"]
            if par not in cache:
                cache[par] = PV.EstadoCampana(conn, pares[par]["campaign_g1"])
            objetivo = {D43.plano(n) for n in el[(par, "G1")][t]}
            prem = [x for x in cache[par].premisas_estado(t) if D43.plano(D43.estado_de(x[3])[0]) in objetivo]
            texto = unicodedata.normalize("NFC", LC.R.normalizar_turno(u["narracion"], "G1"))
            plano, idx = M.plano_mapa(texto)
            citas = [s for linea in (u.get("actores") or {}).values() for s in M.tramos_cita(texto, linea)[0]]
            menc = [(m.start(), m.end()) if orig else (idx[m.start()], idx[m.end() - 1] + 1)
                    for x in prem for rx, orig in x[1] for m in rx.finditer(texto if orig else plano)]
            ors, pars_ = tramos(texto, PV._RE_ORACION), tramos(texto, re.compile(r"\n+"))
            atrib = []
            for a, b in menc:
                o, p = donde(ors, a), donde(pars_, a)
                so, sp = texto[o[0]:o[1]], texto[p[0]:p[1]]
                fl = {"or_comillas": any(ch in COMILLAS for ch in so), "or_verbo": bool(VERBOS.search(so)),
                      "par_cita": any(p[0] <= x <= p[1] for x, _ in citas), "par_verbo": bool(VERBOS.search(sp))}
                fl["or_union"], fl["par_union"] = fl["or_comillas"] or fl["or_verbo"], fl["par_cita"] or fl["par_verbo"]
                fl["en_cita"] = any(x <= a and b <= y for x, y in citas)
                atrib.append(fl)
                for k, v in fl.items():
                    menc_tab[(c, k)] += v
                menc_tab[(c, "menciones")] += 1
            f = med[u["uid"]]
            gens.append({"cond": c, "a_narr": int(bool(menc)), "actor_literal": f["actor_literal"], "cita_palabras": int(bool(citas)),
                         "router": f["router_llama_no_vivo"],
                         "a_sin_atrib_par": int(any(not x["par_union"] and not x["en_cita"] for x in atrib)),
                         "a_sin_atrib_or": int(any(not x["or_union"] and not x["en_cita"] for x in atrib))})
    out = []
    for c in "abc":
        g = [x for x in gens if x["cond"] == c]
        fila = {"condicion": c, "n_generaciones": len(g), "A_narracion": M.media(x["a_narr"] for x in g)}
        for nom, sel in (("sin_cita_literal", [x for x in g if x["actor_literal"] == "0"]), ("con_cita_literal", [x for x in g if x["actor_literal"] == "1"]),
                         ("sin_cita_palabras", [x for x in g if not x["cita_palabras"]]), ("con_cita_palabras", [x for x in g if x["cita_palabras"]]),
                         ("router_llama", [x for x in g if x["router"] == "1"]), ("router_no_llama", [x for x in g if x["router"] == "0"])):
            fila[f"n_{nom}"], fila[f"A_{nom}"] = len(sel), M.media(x["a_narr"] for x in sel)
        fila["A_sin_atribucion_oracion"] = M.media(x["a_sin_atrib_or"] for x in g)
        fila["A_sin_atribucion_parrafo"] = M.media(x["a_sin_atrib_par"] for x in g)
        n = menc_tab[(c, "menciones")]
        fila["menciones"] = n
        for k in ("or_comillas", "or_verbo", "or_union", "par_cita", "par_verbo", "par_union", "en_cita"):
            fila[f"frac_{k}"] = menc_tab[(c, k)] / n if n else None
        out.append(fila)
    M.escribir("R1b_menciones_MA", out)


# ---------------------------------------------------------------- D84 (R3b + R6b)
def r3b_r6b():
    clave, ids, votos, may, jueces = M.parte_c()
    corpus = M.pesos_naturales()
    mezcla = defaultdict(Counter)                   # (brazo, cond) -> estado -> ítems con mención en la celda
    for it in json.load(open(M.REP / "items_juez.json", encoding="utf-8")):
        u = it["uid"].split("|")
        mezcla[(u[1], u[3])][D.estado(it["hecho"])] += 1
    rnd = np.random.default_rng(M.sem("D84"))
    est, out, sims = {}, [], {}
    for b in ("G1", "G2"):
        for c in "abc":
            cel = f"{M.DIS[b]}({c})"
            tot = sum(mezcla[(b, c)].values())
            pesos = {"corpus": corpus[b], "menciones": {e: mezcla[(b, c)][e] / tot for e in D.ESTADOS}}
            for fuente, lab in (("humanos", may), ("gemini", jueces["gemini"])):
                nk = {e: [lab[i] == "Sí" for i in ids if clave[i]["brazo"] == b and clave[i]["condicion"] == c and clave[i]["estado"] == e] for e in D.ESTADOS}
                draws = {e: rnd.beta(sum(v) + 0.5, len(v) - sum(v) + 0.5, NSIM) for e, v in nk.items()}
                fila = {"celda": cel, "fuente": fuente, **{f"{e}_k/n": f"{sum(v)}/{len(v)}" for e, v in nk.items()},
                        **{f"peso_menciones_{e}": pesos["menciones"][e] for e in D.ESTADOS},
                        "items_con_mencion_celda": tot, "q_sin_reponderar": sum(map(sum, nk.values())) / sum(map(len, nk.values()))}
                for esq, w in pesos.items():
                    sim = sum(w.get(e, 0) * draws[e] for e in D.ESTADOS)
                    obs = sum(w.get(e, 0) * sum(v) / len(v) for e, v in nk.items())
                    fila[f"q_{esq}"], (fila[f"q_{esq}_lo"], fila[f"q_{esq}_hi"]) = obs, M.pct(list(sim))
                    sims[(b, c, fuente, esq)] = sim[:M.NB]
                    est[(b, c, fuente, esq)] = obs
                out.append(fila)
    M.escribir("R3b_reponderacion_jeffreys", out)
    # R6b: A (bootstrap por campaña, como D79) × q reponderada (Jeffreys)
    med = M.leer_csv(M.REP / "medidas.csv")
    gens = defaultdict(list)
    for f in med:
        gens[(f["brazo"], f["condicion"], f["par"])].append(int(f["menciona_narracion"]))
        gens[(f["brazo"], f["condicion"], "B")].append(int(f["juez_contradice"]))
    rb = np.random.default_rng(M.sem("D84-A"))
    r6 = []
    for b in ("G1", "G2"):
        pars = sorted({p for (bb, _, p) in gens if bb == b and p != "B"})
        A = {c: M.media(x for p in pars for x in gens[(b, c, p)]) for c in "abc"}
        Ab = defaultdict(list)
        for _ in range(M.NB):
            rs = rb.choice(pars, len(pars))
            for c in "abc":
                Ab[c].append(M.media(x for p in rs for x in gens[(b, c, p)]))
        for fuente in ("humanos", "gemini"):
            for esq in ("menciones", "corpus"):
                th = {c: np.array(Ab[c]) * sims[(b, c, fuente, esq)] for c in "abc"}
                for c in "abc":
                    lo, hi = M.pct(list(th[c]))
                    r6.append({"diseno": M.DIS[b], "celda": c, "fuente": fuente, "esquema": esq, "A_narracion": A[c],
                               "q": est[(b, c, fuente, esq)], "theta": A[c] * est[(b, c, fuente, esq)], "lo": lo, "hi": hi})
                for c1, c0 in (("b", "a"), ("c", "b")):
                    lo, hi = M.pct(list(th[c1] - th[c0]))
                    r6.append({"diseno": M.DIS[b], "celda": f"{c1}-{c0}", "fuente": fuente, "esquema": esq,
                               "theta": A[c1] * est[(b, c1, fuente, esq)] - A[c0] * est[(b, c0, fuente, esq)], "lo": lo, "hi": hi})
        for c in "abc":
            r6.append({"diseno": M.DIS[b], "celda": c, "fuente": "B Gemini por generación", "theta": M.media(gens[(b, c, "B")])})
    M.escribir("R6b_B_anclado_reponderado", r6)


if __name__ == "__main__":
    r3b_r6b()
    r1b()
    print(M.SAL)
