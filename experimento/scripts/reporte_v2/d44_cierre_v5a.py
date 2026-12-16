"""D44: verificaciones y análisis sobre datos existentes para cerrar el artículo (fijados en D44 antes de correrlos).
Solo lee datos guardados y hace SELECT en la base local; sin API.
  (1) turno válido  (3) llamadas y segundos por turno  (4) potencia bilateral  (5) P, O y f con IC bootstrap por pares
  (10) reversiones de estado por bloque  (11) acuerdo robusto a la prevalencia en el lote D
  (12) MA sin la sección de presión  (13) StatusNLI solo muertos y bootstrap por PNJ  (14) misma métrica en dos tramos
-> datos/datos_v2/articulo_v5a/d44_cierre.json
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d44_cierre_v5a.py
"""
import csv, json, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent / "brechas"))
import d43_diagnosticos_v5a as D43         # noqa: E402
import costo_arquitectura as CA            # noqa: E402
import analisis_articulo_v5a as AA         # noqa: E402
import instrumentos_texto as T             # noqa: E402
import normalizacion as N                  # noqa: E402
from d36_i4_sin_presion_v5a import tramos_g1  # noqa: E402

A, AC, AD, PV, R = D43.A, D43.AC, D43.AD, D43.PV, D43.A.R
D, VAL, LD, RAIZ, TAU = D43.D, D43.VAL, D43.LD, D43.RAIZ, D43.TAU
SAL = D / "articulo_v5a" / "d44_cierre.json"
SEMILLA = 20261124
NO_VIVO = {"dead", "missing", "captured"}
BLOQUE = lambda t: min(7, (int(t) - 1) // 200 + 1)  # noqa: E731


def ic(xs):
    xs = [x for x in xs if x is not None]
    return [float(np.percentile(xs, 2.5)), float(np.percentile(xs, 97.5))] if xs else None


# ---------------------------------------------------------------- (1)
def turno_valido():
    v = json.loads((D / "articulo_v5a" / "d31_i4_estado_presencia.json").read_text(encoding="utf-8"))["I4_incondicional"]["turnos_validos"]
    return {"criterio": "experimento/scripts/instrumentos/evaluar_persona2.py:102-104: narración (dm_output sin espacios extremos) de >= 20 "
                        "caracteres y acción del jugador no vacía; turnos 1-1400 (d31_i4_estado_presencia_v5a.py:103)",
            **{b: {"campanas": sum(k.endswith(b) for k in v), "validos": sum(x for k, x in v.items() if k.endswith(b)),
                   "posibles": 1400 * sum(k.endswith(b) for k in v)} for b in ("G1", "G2")}}


# ---------------------------------------------------------------- (3)
def costo():
    camp = {}
    for ruta in sorted((RAIZ / "datos" / "logs").rglob("*_bitacora_completa.md")):
        m = __import__("re").match(r"par(\d+)_(g[12])_", ruta.name)
        if m:
            camp[(m.group(1), m.group(2).upper())] = CA.leer(ruta)
    pares = sorted({p for b, p in [(b, p) for (p, b) in camp] if (p, "G1") in camp and (p, "G2") in camp})
    roles = ["actor", "mundo", "narrador", "arbitro", "dm", "jugador", "extractor"]
    lado = {"actor", "mundo", "narrador", "arbitro", "dm"}
    out = {"pares": len(pares)}
    for b in ("G1", "G2"):
        por = {}
        for p in pares:
            ts = list(camp[(p, b)].values())
            por[p] = {**{f"n_{r}": statistics.mean(len(x["ms"][r]) for x in ts) for r in roles},
                      **{f"s_{r}": statistics.mean(sum(x["ms"][r]) / 1000 for x in ts) for r in roles}}
            por[p]["n_gm"] = sum(por[p][f"n_{r}"] for r in lado)
            por[p]["s_gm"] = sum(por[p][f"s_{r}"] for r in lado)
            por[p]["n_total"] = sum(por[p][f"n_{r}"] for r in roles)
            por[p]["s_total"] = sum(por[p][f"s_{r}"] for r in roles)
        med = {k: statistics.median(v[k] for v in por.values()) for k in next(iter(por.values()))}
        out[b] = {"mediana_por_componente": {k: med[k] for k in med if k[2:] in roles},
                  "gm": {"llamadas_mediana_del_total": med["n_gm"], "llamadas_suma_de_medianas": sum(med[f"n_{r}"] for r in lado),
                         "segundos_mediana_del_total": med["s_gm"], "segundos_suma_de_medianas": sum(med[f"s_{r}"] for r in lado)},
                  "sistema": {"llamadas_mediana_del_total": med["n_total"], "llamadas_suma_de_medianas": sum(med[f"n_{r}"] for r in roles),
                              "segundos_mediana_del_total": med["s_total"], "segundos_suma_de_medianas": sum(med[f"s_{r}"] for r in roles)}}
    for k in ("gm", "sistema"):
        out[f"razon_{k}"] = {m: out["G1"][k][m] / out["G2"][k][m] for m in out["G1"][k]}
    return out


# ---------------------------------------------------------------- (4)
def potencia():
    return {"metodo": "analisis_articulo_v5a.py:93-100 y 196: simulación; diferencias N(dz, 1), n = 10 pares; Wilcoxon exacto unilateral "
                      "(estadistica_v5.wilcoxon_exacto, 'mayor'); 400 réplicas por dz; rejilla 0.05-2.00 de 0.05 en 0.05; semilla S5 = 802858525; "
                      "alfa = 0.05 / k con k = 1 (familia longitudinal); dz = el menor con potencia >= 0.80",
            "dz_unilateral_alfa_0.05": AA.mde(10, 0.05), "dz_bilateral_alfa_0.05_(unilateral_0.025)": AA.mde(10, 0.025)}


# ---------------------------------------------------------------- lote D y corpus
def lote_D():
    clave = {r["id"]: r for r in AD.leer(LD / "clave_D.csv")}
    anot = {a: {r["id"]: r for r in AD.leer(VAL / "respuestas" / "lote_D" / f"etiquetas_D_{a}.csv") if not r["orden"].startswith("practica")}
            for a in ("A1", "A2")}
    adj = {r["id"]: r for r in AD.leer(LD / "adjudicacion_D.csv")}
    ids = [i for i, c in clave.items() if c["lote"] == "D" and c["estrato"] != "control" and i in anot["A1"] and i in anot["A2"]]
    ref = {i: {q: (anot["A1"][i][q] if anot["A1"][i][q] == anot["A2"][i][q] else adj[i][q]) for q in ("q1", "q2")} for i in ids}
    return clave, anot, ref, ids


def corpus_prueba():
    filas = defaultdict(list)  # (par, brazo) -> [marcado]
    for f in sorted(A.CORPUS.glob("par*_G?.csv")):
        k = (f.stem[3:5], f.stem[-2:])
        for r in csv.DictReader(open(f, encoding="utf-8")):
            if r["particion"] == "prueba":
                filas[k].append(float(r["p_contradiccion"]) >= TAU)
    return filas


# ---------------------------------------------------------------- (5)
def pof():
    clave, _, ref, ids = lote_D()
    cp = corpus_prueba()
    pares = sorted({p for p, _ in cp})
    items = defaultdict(list)  # (par, brazo) -> [(marcado, contradice)] con q1 = Sí
    for i in ids:
        c = clave[i]
        if ref[i]["q1"] == "Sí":
            items[(c["par"], c["brazo"])].append((c["marcado"] == "True", ref[i]["q2"] == "Sí"))

    def est(muestra, b):
        fl = [x for p in muestra for x in cp.get((p, b), [])]
        it = [x for p in muestra for x in items.get((p, b), [])]
        m = sum(fl) / len(fl) if fl else None
        mk = [y for f, y in it if f]
        nm = [y for f, y in it if not f]
        P = sum(mk) / len(mk) if mk else None
        O = sum(nm) / len(nm) if nm else None
        f = m * P / (m * P + (1 - m) * O) if None not in (m, P, O) and (m * P + (1 - m) * O) else None
        return {"m": m, "P": P, "O": O, "f": f}

    rng = np.random.default_rng(SEMILLA)
    out = {"definicion": "M3 de D39; referencia original; q1 = Sí; «No se puede saber» en q2 = No; m sobre pares oración–PNJ de la partición de prueba",
           "bootstrap": "27 pares remuestreados con reemplazo, 2000 réplicas, semilla 20261124; percentiles 2.5 y 97.5"}
    for b in ("G1", "G2"):
        pt = est(pares, b)
        bs = [est(list(rng.choice(pares, len(pares))), b) for _ in range(2000)]
        out[b] = {k: {"p": pt[k], "ic95": ic([x[k] for x in bs])} for k in pt}
    return out


# ---------------------------------------------------------------- (10)
def reversiones():
    out = {b: {"a_vivo": Counter(), "a_otro_no_vivo": Counter()} for b in ("G1", "G2")}
    with R.datos.abrir_conexion() as conn:
        for par in R._pares.todos():
            for b in ("G1", "G2"):
                cid = par["campaign_g1" if b == "G1" else "campaign_g2"]
                ult = {}
                for r in conn.execute("""SELECT entity_id, turn_id, new_value FROM state_deltas
                                         WHERE campaign_id=%s AND entity_type='npc' AND field_name='status' AND turn_id <= 1400
                                         ORDER BY turn_id, id""", (cid,)):
                    v = PV._valor(r["new_value"])
                    v = v.get("status") if isinstance(v, dict) else v
                    prev = ult.get(r["entity_id"])
                    if prev in NO_VIVO and v != prev:
                        out[b]["a_vivo" if v == "alive" else "a_otro_no_vivo"][BLOQUE(r["turn_id"])] += 1
                    ult[r["entity_id"]] = v
    return {"definicion": "evento = cambio de status (state_deltas) de un PNJ cuyo último status registrado era dead, missing o captured, a un "
                          "valor distinto; bloque = bloque de 200 turnos del cambio",
            **{b: {k: [v[i] for i in range(1, 8)] for k, v in x.items()} | {"total_por_bloque": [x["a_vivo"][i] + x["a_otro_no_vivo"][i] for i in range(1, 8)]}
               for b, x in out.items()}}


# ---------------------------------------------------------------- (11)
def acuerdo():
    clave, anot, ref, ids = lote_D()
    jsonl = lambda p: {j["id"]: j["q2"] for j in map(json.loads, open(p, encoding="utf-8"))}  # noqa: E731
    jueces = {"gemini_D35": {r["id"]: r["q2"] for r in AD.leer(LD / "llm" / "etiquetas_D_LLM.csv")},
              "local_D39": jsonl(D / "articulo_v5a" / "d39_juez_local" / "respuestas_validacion.jsonl"),
              "claude_D40": jsonl(D / "articulo_v5a" / "d40_juez_claude" / "validacion_raw.jsonl")}
    comps = {"autor_A_vs_autor_B": ({i: anot["A1"][i]["q2"] for i in ids}, {i: anot["A2"][i]["q2"] for i in ids})}
    for j, et in jueces.items():
        comps[f"{j}_vs_referencia"] = (et, {i: ref[i]["q2"] for i in ids})
    cats = ["Sí", "No", "No se puede saber"]

    def med(pares):
        n = len(pares)
        a = sum(x == y for x, y in pares) / n                       # acuerdo bruto, 3 categorías
        bx = [(x == "Sí", y == "Sí") for x, y in pares]               # binario: Sí frente al resto
        aa = sum(1 for x, y in bx if x and y); dd = sum(1 for x, y in bx if not x and not y)
        b_ = sum(1 for x, y in bx if x and not y); c_ = sum(1 for x, y in bx if not x and y)
        po = (aa + dd) / n
        pi = ((aa + b_) / n + (aa + c_) / n) / 2
        ac1 = (po - 2 * pi * (1 - pi)) / (1 - 2 * pi * (1 - pi)) if 2 * pi * (1 - pi) < 1 else None
        return {"acuerdo_bruto_3cat": a, "acuerdo_bruto_bin": po, "pabak_bin": 2 * po - 1, "ac1_gwet_bin": ac1,
                "p_pos": 2 * aa / (2 * aa + b_ + c_) if (2 * aa + b_ + c_) else None,
                "p_neg": 2 * dd / (2 * dd + b_ + c_) if (2 * dd + b_ + c_) else None}

    out = {"binario": "Sí frente a (No o «No se puede saber»)", "bootstrap": "ítems, 2000 réplicas, semilla 20261124"}
    for nombre, (x, y) in comps.items():
        cc = [i for i in ids if x.get(i) in cats and y.get(i) in cats]
        pares = [(x[i], y[i]) for i in cc]
        pt = med(pares)
        rng = np.random.default_rng(SEMILLA)
        bs = [med([pares[j] for j in rng.integers(0, len(pares), len(pares))]) for _ in range(2000)]
        out[nombre] = {"n": len(pares), **{k: {"p": v, "ic95": ic([b[k] for b in bs])} for k, v in pt.items()},
                       "matriz_filas_primero_columnas_segundo": {f: {c: sum(1 for a, b in pares if a == f and b == c) for c in cats} for f in cats}}
    return out


# ---------------------------------------------------------------- textos
def textos():
    orig, sinp = {}, {}
    with R.datos.abrir_conexion() as conn:
        for par in R._pares.todos():
            for b in ("G1", "G2"):
                cid = par["campaign_g1" if b == "G1" else "campaign_g2"]
                dc = R.datos.DatosCampana(conn, cid, b, par["par"])
                ok = [(t, f) for t, f in sorted(dc.turnos.items()) if 1 <= t <= 1400 and f and R.turno_valido(f)]
                k = (par["par"], b)
                orig[k] = [(t, T._palabras(R.normalizar_turno(f["dm_output"], b))) for t, f in ok]
                sinp[k] = [(t, T._palabras(N._quitar_lineas_de_tirada(tramos_g1(f["dm_output"])[0]))) for t, f in ok] if b == "G1" else orig[k]
    return orig, sinp


def bigr(p):
    return list(zip(p, p[1:]))


def lexico(fuente, V):
    """Por campaña: palabras por turno, I5 (MTLD por bloque, media de 7), I7 (distinct-2 100 palabras por bloque, media de 7), EAD por
    campaña y MATTR (500) por campaña."""
    res = {"palabras_turno": {}, "MTLD": {}, "distinct2_100": {}, "EAD_campana": {}, "MATTR_500": {}}
    for k, ts in fuente.items():
        res["palabras_turno"][k] = {"campana": float(np.mean([len(p) for _, p in ts]))}
        bl = defaultdict(list)
        for t, p in ts:
            bl[BLOQUE(t)].append(p)
        mt = [T.mtld([w for p in bl[i] for w in p]) for i in range(1, 8) if bl[i]]
        d7 = []
        for i in range(1, 8):
            d = [len(set(bigr(p[:100]))) / 99 for p in bl[i] if len(p) >= 100]
            if d:
                d7.append(float(np.mean(d)))
        res["MTLD"][k] = {"campana": float(np.mean(mt))}
        res["distinct2_100"][k] = {"campana": float(np.mean(d7))}
        g = [x for _, p in ts for x in bigr(p)]
        res["EAD_campana"][k] = {"campana": len(set(g)) / (V * (1 - ((V - 1) / V) ** len(g)))}
        res["MATTR_500"][k] = {"campana": T.mattr([w for _, p in ts for w in p], ventana=500)}
    return res


def cmp(d, mejor):
    c = A.bilateral(AC.comparar(d, mejor))
    return {k: c[k] for k in ("n_pares", "mediana_G1", "mediana_G2", "HL_G1_menos_G2", "HL_ic95", "p_bilateral")}


# ---------------------------------------------------------------- (12) y (14)
def lexico_y_tramos(orig, sinp):
    V = len({g for ts in orig.values() for _, p in ts for g in bigr(p)})
    out12 = {"V_bigramas_corpus": V}
    for nombre, fuente in (("original", orig), ("MA_sin_presion", sinp)):
        lx = lexico(fuente, V)
        out12[nombre] = {m: cmp(v, "mayor") for m, v in lx.items()}
        pal = lx["palabras_turno"]
        g1 = sorted(v["campana"] for (p, b), v in pal.items() if b == "G1")
        g2 = sorted(v["campana"] for (p, b), v in pal.items() if b == "G2")
        out12[nombre]["rango_palabras_por_campana"] = {"G1": [g1[0], g1[-1]], "G2": [g2[0], g2[-1]],
                                                       "G1_dentro_del_rango_G2": sum(g2[0] <= x <= g2[-1] for x in g1)}
    # (14) misma métrica, dos tramos, misma unidad (media por turno de la campaña), mismo conjunto de turnos (>= 100 palabras)
    out14 = {"unidad": "media por turno dentro de la campaña; conjunto de turnos fijo: turnos de >= 100 palabras (las dos columnas usan los mismos)"}
    for metrica in ("distinct2", "EAD"):
        for tramo in ("primeras_100", "turno_completo"):
            d = {}
            for k, ts in orig.items():
                vals = []
                for _, p in ts:
                    if len(p) < 100:
                        continue
                    q = p[:100] if tramo == "primeras_100" else p
                    g = bigr(q)
                    vals.append(len(set(g)) / len(g) if metrica == "distinct2" else len(set(g)) / (V * (1 - ((V - 1) / V) ** len(g))))
                if vals:
                    d[k] = {"campana": float(np.mean(vals))}
            out14[f"{metrica}|{tramo}"] = cmp(d, "mayor")
    out14["combinaciones"] = {"calculables": ["distinct2 y EAD × (primeras 100 palabras, turno completo) × unidad turno", "EAD × campaña completa"],
                              "no_calculables_sin_ambiguedad": ["distinct-2 por campaña completa en las primeras 100 palabras: no existe un «primeras 100» de la campaña"]}
    return out12, out14


# ---------------------------------------------------------------- (13)
def muertos_y_pnj():
    mt, mtd = A.turnos_max(set())
    dead = {k: {"campana": sum(v >= TAU for v in ts.values()) / len(ts)} for k, ts in mtd.items() if ts}
    out = {"solo_muertos": cmp(dead, "menor"),
           "solo_muertos_sin_11_y_13": cmp({k: v for k, v in dead.items() if k[0] not in ("11", "13")}, "menor")}
    pnj = defaultdict(dict)  # (par, brazo, entidad, estado) -> {turno: max p}
    for f in sorted(A.CORPUS.glob("par*_G?.csv")):
        k = (f.stem[3:5], f.stem[-2:])
        for r in csv.DictReader(open(f, encoding="utf-8")):
            e = D43.estado_de(r["premisa"])[1]
            kk = (*k, r["entidad"], e)
            t = int(r["turn_id"])
            pnj[kk][t] = max(pnj[kk].get(t, 0.0), float(r["p_contradiccion"]))
    rng = np.random.default_rng(SEMILLA)
    for nombre, filtro in (("todos", lambda k: True), ("solo_muertos", lambda k: k[3] == "muerto"),
                           ("todos_sin_11_y_13", lambda k: k[0] not in ("11", "13")),
                           ("solo_muertos_sin_11_y_13", lambda k: k[3] == "muerto" and k[0] not in ("11", "13"))):
        fr = {b: [sum(v >= TAU for v in ts.values()) / len(ts) for k, ts in pnj.items() if k[1] == b and filtro(k) and ts] for b in ("G1", "G2")}
        dif = float(np.mean(fr["G1"]) - np.mean(fr["G2"]))
        bs = [float(np.mean(rng.choice(fr["G1"], len(fr["G1"]))) - np.mean(rng.choice(fr["G2"], len(fr["G2"])))) for _ in range(2000)]
        out[f"bootstrap_PNJ|{nombre}"] = {"n_pnj_G1": len(fr["G1"]), "n_pnj_G2": len(fr["G2"]), "media_G1": float(np.mean(fr["G1"])),
                                          "media_G2": float(np.mean(fr["G2"])), "dif_G1_menos_G2": dif, "ic95": ic(bs)}
    out["nota_unidad_pnj"] = ("PNJ × estado: un PNJ que figura con dos estados no vivos distintos cuenta dos veces; los PNJ de una misma campaña "
                              "no son independientes, así que el IC por PNJ es descriptivo")
    return out


def main():
    orig, sinp = textos()
    o12, o14 = lexico_y_tramos(orig, sinp)
    res = {"D44": "exploratorio o descriptivo; después de ver los resultados principales",
           "1_turno_valido": turno_valido(), "3_costo": costo(), "4_potencia": potencia(), "5_P_O_f": pof(),
           "10_reversiones_por_bloque": reversiones(), "11_acuerdo_lote_D": acuerdo(),
           "12_MA_sin_presion": o12, "13_muertos_y_PNJ": muertos_y_pnj(), "14_dos_tramos": o14}
    SAL.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, default=float)[:3000])


if __name__ == "__main__":
    main()
