"""D43: cuatro diagnósticos exploratorios por preguntas directas de la revisión simulada de la v18 (fijados en D43).
Solo lee datos ya guardados (valores v5, corpus de I4, lote D, bitácoras completas de los pares 07-27); sin API ni base.
  (1) C5.1  I4 por campaña: cociente agregado (congelado) frente a media de los cocientes por bloque, 10 pares.
  (2) C3    G1: ¿el router manda a responder al PNJ no vivo?, ¿su línea del actor aparece citada?; G2: PNJ no vivo
            como primer presente; funcionamiento de G1 (faltantes, salidas inválidas, árbitro, deltas del mundo).
  (3) C4    regeneraciones del output check (pares 18-27) por brazo.
  (4) C1/F4 lote D: precisión y falsa omisión de I4 sin ponderar y ponderadas por celda, por estado; composición de
            los turnos elegibles por estado; I4 solo con PNJ muertos.
-> datos/datos_v2/articulo_v5a/d43_diagnosticos.json
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d43_diagnosticos_v5a.py
"""
import ast, csv, json, re, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import d39_d41_auditoria_v5a as A          # noqa: E402
import premisas_v5 as PV                   # noqa: E402  (ruta añadida por A)

AC, AD = A.AC, A.AD
D, VAL, LD, RAIZ = A.D, A.VAL, A.LD, A.RAIZ
SAL = D / "articulo_v5a" / "d43_diagnosticos.json"
SEMILLA_BOOT = 20261124
TAU = json.loads((D / "nli_v5" / "validacion" / "resultados.json").read_text(encoding="utf-8"))["I4|principal"]["tau"]
SUFIJOS = ((" ha muerto.", "muerto"), (" ha desaparecido.", "desaparecido"), (" está capturado o prisionero.", "capturado"))
RX_TURNO = re.compile(r"^## Turno (\d+)\b")
RX_SECCION = re.compile(r"^### \[(\w+)\] (.+)$")
RX_MS = re.compile(r"(\d+) ms\b")
RX_ACTOR = re.compile(r"^  (.+?) \(\d+ ms\): «(.*)»\s*$")
RX_PRES = re.compile(r"^\s+(.+?): (alive|dead|missing|captured)\b")
RX_REGEN = re.compile(r"fuera de personaje: regenerando \((\d)/2\)")
FALTANTE = {"arbitro_no_respondio": "✗ el Árbitro (veredicto sin tirada) no respondió", "pnj_sin_ficha": "✗ PNJ sin ficha en la base",
            "actor_no_respondio": re.compile(r"✗ el Actor de .+ no respondió"), "actor_linea_invalida": "no devolvió una línea válida",
            "mundo_no_respondio": "✗ el Mundo no respondió"}
MUNDO_RECHAZO = {"malformado": "✗ (Mundo) delta malformado", "entity_type_no_reconocido": "✗ (Mundo) entity_type no reconocido",
                 "entidad_inexistente": "✗ (Mundo) entidad inexistente", "rechazado_por_la_base": "✗ (Mundo) delta rechazado por la base",
                 "salida_no_objeto": "✗ (Mundo) salida no es un objeto", "propagacion_malformada": "✗ (Mundo) propagación sugerida malformada"}
RX_MUNDO_OK = re.compile(r"→ delta \(Mundo\) \S+: (\w+)\.(\w+)")
RX_MUNDO_BASE = re.compile(r"rechazado por la base \((\w+)\.(\w+)\)")


def plano(s):
    return re.sub(r"\s+", " ", PV.plano(s)).strip()


def estado_de(premisa):
    return next((n, e) for s, e in SUFIJOS if premisa.endswith(s) for n in [premisa[: -len(s)]])


def cmp(d, mejor="menor"):
    c = A.bilateral(AC.comparar(d, mejor))
    return {k: c[k] for k in ("n_pares", "mediana_G1", "mediana_G2", "HL_G1_menos_G2", "HL_ic95", "p_bilateral")}


def resumen(xs):
    xs = list(xs)
    return {"n": len(xs), "media": float(np.mean(xs)) if xs else None, "mediana": float(np.median(xs)) if xs else None}


# ---------------------------------------------------------------- (1)
def agregacion_I4():
    filas = list(csv.DictReader(open(D / "v5_valores" / "I4.csv", encoding="utf-8")))
    agr, blo = defaultdict(dict), defaultdict(list)
    for r in filas:
        if r["valor"] == "":
            continue
        k = (r["par"], r["brazo"])
        if r["unidad"] == "campana":
            agr[k]["campana"] = float(r["valor"])
        else:
            blo[k].append(float(r["valor"]))
    mb = {k: {"campana": float(np.mean(v))} for k, v in blo.items() if v}
    return {"codigo": {"valor_campana": "experimento/scripts/reporte_v2/preparar_valores_v5.py, líneas 9 y 45-48: «campana» = turnos elegibles "
                                        "marcados / turnos elegibles de toda la campaña (cociente agregado, filtro lambda t: True)",
                       "lectura": "experimento/scripts/reporte_v2/analisis_confirmatorio_v5.py, líneas 44-51: el contraste usa la fila «campana»",
                       "I5_I7": "preparar_valores_v5.py, línea 11: para I5 e I7 la campaña sí es la media de los 7 bloques (D9)"},
            "cociente_agregado_congelado": cmp(agr), "media_de_bloques": cmp(mb),
            "bloques_con_elegibles_por_campana": {f"{p}|{b}": len(v) for (p, b), v in sorted(blo.items())
                                                  if (p, "G1") in agr and (p, "G2") in agr}}


# ---------------------------------------------------------------- bitácoras
def leer_bitacora(ruta):
    """{turno: {router:[...], arbitro_llm:bool, sin_veredicto:bool, actores:{nombre:linea}, falt:Counter, mundo_ok:[..],
    mundo_rech:Counter, mundo_base:[..], narr:str, presente0:(nombre,estado)|None, regen:int}}; primera aparición <= 1400."""
    turnos, t, sec = {}, None, None
    for linea in open(ruta, encoding="utf-8", errors="replace"):
        m = RX_TURNO.match(linea)
        if m:
            n = int(m.group(1))
            t = None if (n > 1400 or n in turnos) else turnos.setdefault(n, {
                "router": [], "arbitro_llm": False, "sin_veredicto": False, "actores": {}, "falt": Counter(), "mundo_ok": [],
                "mundo_rech": Counter(), "mundo_base": [], "narr": [], "presente0": None, "regen": 0})
            sec = None
            continue
        if t is None:
            continue
        s = RX_SECCION.match(linea)
        if s:
            sec = s.group(2).upper()
            continue
        sec = sec or ""
        if sec.startswith("ESTADO") and t["presente0"] is None:
            q = RX_PRES.match(linea)
            if q:
                t["presente0"] = (q.group(1), q.group(2))
        if "pnj_que_responden=" in linea:
            t["router"] = ast.literal_eval(linea.split("pnj_que_responden=")[1].split(" · ")[0].strip())
        if "RBITRO" in sec and RX_MS.search(linea):
            t["arbitro_llm"] = True
            t["sin_veredicto"] |= "veredicto=None" in linea
        if sec.startswith("ACTOR"):
            q = RX_ACTOR.match(linea)
            if q:
                t["actores"][q.group(1)] = q.group(2)
        for k, pat in FALTANTE.items():
            if (pat.search(linea) if hasattr(pat, "search") else pat in linea):
                t["falt"][k] += 1
        for k, pat in MUNDO_RECHAZO.items():
            if pat in linea:
                t["mundo_rech"][k] += 1
                q = RX_MUNDO_BASE.search(linea)
                if q:
                    t["mundo_base"].append(f"{q.group(1)}.{q.group(2)}")
        q = RX_MUNDO_OK.search(linea)
        if q:
            t["mundo_ok"].append(f"{q.group(1)}.{q.group(2)}")
        q = RX_REGEN.search(linea)
        if q:
            t["regen"] = max(t["regen"], int(q.group(1)))
        if (sec.startswith("NARRADOR") or sec == "DM") and linea.startswith("> "):
            t["narr"].append(linea[2:].rstrip("\n"))
    for v in turnos.values():
        v["narr"] = " ".join(v["narr"])
    return turnos


def bitacoras():
    out = {}
    for ruta in sorted((RAIZ / "datos" / "logs").rglob("*_bitacora_completa.md")):
        m = re.match(r"par(\d+)_(g[12])_", ruta.name)
        if m:
            out[(m.group(1), m.group(2).upper())] = leer_bitacora(ruta)
    return out


def elegibles():
    """{(par, brazo): {turno: {nombre_pnj: (estado, max p)}}} del corpus de I4 (todas las particiones)."""
    el = defaultdict(lambda: defaultdict(dict))
    for f in sorted(A.CORPUS.glob("par*_G?.csv")):
        k = (f.stem[3:5], f.stem[-2:])
        for r in csv.DictReader(open(f, encoding="utf-8")):
            nom, est = estado_de(r["premisa"])
            t, p = int(r["turn_id"]), float(r["p_contradiccion"])
            prev = el[k][t].get(nom, (est, 0.0))
            el[k][t][nom] = (est, max(prev[1], p))
    return el


# ---------------------------------------------------------------- (2)
def actor_g1(bit, el):
    cnt = {s: Counter() for s in ("elegibles", "marcados")}
    g2 = {s: Counter() for s in ("elegibles", "marcados")}
    for (par, b), tur in el.items():
        if (par, b) not in bit:
            continue
        log = bit[(par, b)]
        for t, noms in tur.items():
            if t not in log:
                continue
            L = log[t]
            marcado = max(p for _, p in noms.values()) >= TAU
            router = {plano(x) for x in L["router"]}
            narr = plano(L["narr"])
            a = any(plano(n) in router for n in noms)
            bb = any(plano(n) == plano(an) and len(plano(lin)) >= 15 and plano(lin)[:60] in narr
                     for n in noms for an, lin in L["actores"].items())
            p0 = L["presente0"] is not None and any(plano(L["presente0"][0]) == plano(n) for n in noms)
            p0_no_vivo = p0 and L["presente0"][1] != "alive"
            for s in ("elegibles",) + (("marcados",) if marcado else ()):
                dst = cnt if b == "G1" else g2
                dst[s]["turnos"] += 1
                dst[s]["primer_presente_es_el_pnj_no_vivo"] += p0
                dst[s]["primer_presente_no_vivo_en_bd"] += p0_no_vivo
                if b == "G1":
                    dst[s]["a_router_lo_manda_a_responder"] += a
                    dst[s]["b_linea_del_actor_citada"] += bb
    prop = lambda c: {s: {**dict(v), **{f"prop_{k}": v[k] / v["turnos"] for k in v if k != "turnos"}} for s, v in c.items()}  # noqa: E731
    return {"G1": prop(cnt), "G2": prop(g2)}


def funcionamiento_g1(bit):
    por_camp = {}
    ok_tipos, rech_tipos, base_campos = Counter(), Counter(), Counter()
    for (par, b), log in bit.items():
        if b != "G1" or not ("07" <= par <= "27"):
            continue
        ts = list(log.values())
        n = len(ts)
        por_camp[par] = {
            "turnos": n,
            "modo_degradado": sum(bool(x["falt"]) for x in ts) / n,
            **{f"falt_{k}": sum(x["falt"][k] for x in ts) / n for k in FALTANTE},
            "arbitro_llamada_modelo": sum(x["arbitro_llm"] for x in ts) / n,
            "arbitro_sin_veredicto_tras_llamada": sum(x["sin_veredicto"] for x in ts) / n,
            "mundo_aceptados_por_turno": sum(len(x["mundo_ok"]) for x in ts) / n,
            "mundo_rechazados_por_turno": sum(sum(x["mundo_rech"].values()) for x in ts) / n}
        for x in ts:
            ok_tipos.update(x["mundo_ok"])
            rech_tipos.update(x["mundo_rech"])
            base_campos.update(x["mundo_base"])
    claves = list(next(iter(por_camp.values())).keys())
    return {"campanas": len(por_camp), "por_campana": por_camp,
            "resumen_entre_campanas": {k: resumen(v[k] for v in por_camp.values()) for k in claves if k != "turnos"},
            "mundo_totales": {"aceptados_por_tipo_campo": dict(ok_tipos.most_common()), "rechazados_por_motivo": dict(rech_tipos),
                              "rechazados_por_la_base_por_tipo_campo": dict(base_campos.most_common(15)),
                              "aceptados_status": sum(v for k, v in ok_tipos.items() if k.endswith(".status"))},
            "salidas_invalidas_notas": {"actor": "falt_actor_linea_invalida (JSON sin «linea»)",
                                        "mundo": "rechazados salida_no_objeto, malformado y propagacion_malformada",
                                        "arbitro": "arbitro_sin_veredicto_tras_llamada: JSON inválido o petición de tirada (el log no los separa)",
                                        "narrador": "sin JSON (prosa)"}}


# ---------------------------------------------------------------- (3)
def regeneraciones(bit):
    out = {}
    for b in ("G1", "G2"):
        camp = {par: log for (par, bb), log in bit.items() if bb == b and "18" <= par <= "27"}
        ts = [x for log in camp.values() for x in log.values()]
        por = [sum(x["regen"] for x in log.values()) / len(log) for log in camp.values()]
        out[b] = {"campanas": len(camp), "turnos": len(ts), "regeneraciones": sum(x["regen"] for x in ts),
                  "turnos_con_regeneracion": sum(x["regen"] > 0 for x in ts), "turnos_con_los_dos_intentos": sum(x["regen"] == 2 for x in ts),
                  "regeneraciones_por_turno_entre_campanas": resumen(por)}
    out["motivo"] = ("un solo detector: dados.META_OOC = corchetes de 20 caracteres o más (motor/jugador/dados.py:170; bucle en "
                     "vertical_slice_g1.py:818-828 y vertical_slice.py:606-616). Hablar de reglas o narrar una pifia como éxito son "
                     "banderas de la verificación posterior (vertical_slice_g1.py:847 y ss.), sin regeneración.")
    out["cuenta_en_llamadas_6_3"] = ("no: costo_arquitectura.py cuenta cada «N ms» de la bitácora y el bucle solo imprime el ms de la "
                                     "versión final del narrador (vertical_slice_g1.py:829; G2 igual); las regeneraciones no se cuentan")
    return out


# ---------------------------------------------------------------- (4)
def lote_D_ponderado():
    pob = defaultdict(int)
    for f in sorted(A.CORPUS.glob("par*_G?.csv")):
        b = f.stem[-2:]
        for r in csv.DictReader(open(f, encoding="utf-8")):
            if r["particion"] == "prueba":
                pob[(b, estado_de(r["premisa"])[1], float(r["p_contradiccion"]) >= TAU)] += 1
    clave = {r["id"]: r for r in AD.leer(LD / "clave_D.csv")}
    anot = {a: {r["id"]: r for r in AD.leer(VAL / "respuestas" / "lote_D" / f"etiquetas_D_{a}.csv") if not r["orden"].startswith("practica")}
            for a in ("A1", "A2")}
    adj = {r["id"]: r for r in AD.leer(LD / "adjudicacion_D.csv")}
    ids = [i for i, c in clave.items() if c["lote"] == "D" and c["estrato"] != "control" and i in anot["A1"] and i in anot["A2"]]
    ref = {i: {q: (anot["A1"][i][q] if anot["A1"][i][q] == anot["A2"][i][q] else adj[i][q]) for q in ("q1", "q2")} for i in ids}
    cel = defaultdict(list)  # (brazo, estado, marcado) -> [(correcto, contradice)]
    for i in ids:
        c, r = clave[i], ref[i]
        cel[(c["brazo"], c["estado"], c["marcado"] == "True")].append((r["q1"] == "Sí" and r["q2"] in ("Sí", "No"), r["q1"] == "Sí" and r["q2"] == "Sí"))
    grupos = {"total": lambda k: True, "G1": lambda k: k[0] == "G1", "G2": lambda k: k[0] == "G2",
              "muerto": lambda k: k[1] == "muerto", "desaparecido_o_capturado": lambda k: k[1] != "muerto"}

    def est(cs, filtro, marca, pesar):
        num = den = 0.0
        for k, v in cs.items():
            if k[2] != marca or not filtro(k) or not v:
                continue
            w = pob[k] / len(v) if pesar else 1.0
            num += w * sum(x[1] for x in v)
            den += w * sum(x[0] for x in v)
        return num / den if den else None

    def cuenta(filtro, marca):
        v = [x for k, xs in cel.items() if k[2] == marca and filtro(k) for x in xs]
        return {"contradice": sum(x[1] for x in v), "estado_correcto": sum(x[0] for x in v)}

    out = {"tau": TAU, "referencia": "adjudicacion_D.csv (original)",
           "definicion": "entre ítems con q1 = Sí y q2 ∈ {Sí, No}: precisión = P(q2 = Sí | marcado), falsa omisión = P(q2 = Sí | no marcado)",
           "ponderacion": "cada celda brazo × estado × marca pesa su tamaño en oraciones de la partición de prueba (como D37/D42); "
                          "IC: bootstrap de ítems dentro de cada celda, 2000 réplicas, semilla 20261124",
           "celdas": {f"{k[0]}|{k[1]}|{'marcado' if k[2] else 'no_marcado'}": {"items": len(v), "poblacion_prueba": pob[k]} for k, v in sorted(cel.items())}}
    rng = np.random.default_rng(SEMILLA_BOOT)
    bs = [{k: [v[j] for j in rng.integers(0, len(v), len(v))] for k, v in cel.items()} for _ in range(2000)]
    for g, f in grupos.items():
        o = {}
        for nom, marca in (("precision", True), ("falsa_omision", False)):
            for modo, pesar in (("sin_ponderar", False), ("ponderada", True)):
                vals = [x for x in (est(b, f, marca, pesar) for b in bs) if x is not None]
                o[f"{nom}_{modo}"] = {"p": est(cel, f, marca, pesar),
                                      "ic95": [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))] if vals else None}
            o[f"{nom}_conteo"] = cuenta(f, marca)
        out[g] = o
    return out


def composicion_y_muertos(el):
    comp = {}
    for b in ("G1", "G2"):
        c = Counter()
        for (par, bb), tur in el.items():
            if bb != b:
                continue
            for t, noms in tur.items():
                for e in {e for e, _ in noms.values()}:
                    c[e] += 1
        tot = sum(c.values())
        comp[b] = {**dict(c), "total_turno_estado": tot, "prop_desaparecido_o_capturado": (c["desaparecido"] + c["capturado"]) / tot}
    _, mtd = A.turnos_max(set())
    muertos = {k: {"campana": sum(v >= TAU for v in ts.values()) / len(ts)} for k, ts in mtd.items() if ts}
    d31 = json.loads((D / "articulo_v5a" / "d31_i4_estado_presencia.json").read_text(encoding="utf-8"))["I4_por_tipo"]["dead"]["pareado"]
    return {"composicion_turnos_elegibles": comp,
            "nota": "un turno con PNJ no vivos de dos estados cuenta en ambos (se cuenta turno × estado)",
            "I4_solo_muertos": cmp(muertos),
            "fila_figura2_d31": {k: d31[k] for k in ("n_pares", "HL_G1_menos_G2", "HL_ic95") if k in d31}}


def main():
    bit, el = bitacoras(), elegibles()
    res = {"D43": "exploratorio; después de ver los resultados principales", "tau": TAU,
           "1_agregacion_I4": agregacion_I4(),
           "2_actor_pnj_no_vivo": actor_g1(bit, el), "2_funcionamiento_G1_pares_07_27": funcionamiento_g1(bit),
           "3_regeneraciones_pares_18_27": regeneraciones(bit),
           "4_lote_D_ponderado": lote_D_ponderado(), "4_estado": composicion_y_muertos(el),
           "bitacoras": sorted(f"{p}|{b}" for p, b in bit)}
    SAL.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k not in ("2_funcionamiento_G1_pares_07_27", "bitacoras")}, ensure_ascii=False, indent=1, default=float)[:6000])


if __name__ == "__main__":
    main()
