"""D40: juez de contradicción con la API de Claude (exploratorio; todo fijado en D40 antes de la primera llamada).
Modelo fijo: claude-sonnet-5-5 por la API de lotes (Message Batches). Parámetros (no cambian después de ver resultados):
  - sin temperatura: Sonnet 5.5 rechaza valores de muestreo distintos del predeterminado, así que no la admite;
  - thinking {"type": "between_tools"}: el modelo no piensa antes de responder (sin herramientas, no hay pensamiento);
  - output_config.effort = "low", explícito (el mínimo admitido);
  - output_config.format = JSON Schema con q1 y q2, cada una en {"Sí", "No", "No se puede saber"} (equivale al modo JSON
    del juez de D35);
  - max_tokens = 64; sin fallbacks a otro modelo.
Prompt: el del juez de D35, sin ningún cambio (juez_llm_I4.prompt con juez_llm_I4.regla_texto()). Solo se usa q2.
Lo que se envía: el prompt de D35 con el nombre del PNJ, su estado registrado, el fragmento de origen y el turno (texto
narrativo del corpus). Nada de evaluadores, consentimientos ni privado_no_publicar/. La clave se lee de ANTHROPIC_API_KEY
o del .env de la raíz del repositorio y nunca se imprime ni se escribe.
Modos (reanudables: el id del lote se guarda en lote_<fase>.json y cada respuesta cruda en <fase>_raw.jsonl):
  --estimar validacion|aplicacion   cuenta tokens (count_tokens) y proyecta el costo; no genera nada.
  --validar                         lote D (96 ítems, referencia adjudicada de los autores); regla de D35.
  --aplicar                         solo si pasó: hasta 30 oraciones elegibles por PNJ, semilla de D40.
  --resumir                         -> datos/datos_v2/articulo_v5a/d40_juez_claude.json
  --muestra                         arma la muestra de aplicación (solo la base, sin API) e informa su tamaño.
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d40_juez_claude.py --validar
"""
import csv, hashlib, json, os, random, re, subprocess, sys, time
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import mannwhitneyu
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
VAL = RAIZ / "datos" / "validacion_v2"
for _p in (AQUI, AQUI.parent / "instrumentos", AQUI.parent / "sensibilidad", AQUI.parent, VAL):
    sys.path.insert(0, str(_p))
import estadistica_v5 as E               # noqa: E402
import construir_lote_C as LC            # noqa: E402
import analizar_lote_D as AD             # noqa: E402
import juez_llm_I4 as J                  # noqa: E402

R = LC.R
LD = VAL / "lote_D"
D = RAIZ / "datos" / "datos_v2"
SAL = D / "articulo_v5a" / "d40_juez_claude"
MODELO = "claude-sonnet-5-5"
SEMILLA = int(hashlib.sha256(b"tesis-v5|D40-juez|20261129").hexdigest()[:8], 16)   # 1897d017
TOPE, NBOOT = 30, 2000
CATS = ["Sí", "No", "No se puede saber"]
ESTADO = {"muerto.": "muerto", "desaparecido.": "desaparecido", "prisionero.": "capturado"}
PRECIO_LOTE = {"entrada": 1.0, "salida": 5.0}   # USD por MTok, Sonnet 5.5 en Message Batches (precios del 30/11/2026)
ESQUEMA = {"type": "object", "additionalProperties": False, "required": ["q1", "q2"],
           "properties": {"q1": {"type": "string", "enum": CATS}, "q2": {"type": "string", "enum": CATS}}}
PARAMS = {"model": MODELO, "max_tokens": 64, "thinking": {"type": "between_tools"},
          "output_config": {"effort": "low", "format": {"type": "json_schema", "schema": ESQUEMA}}}
REGLA = J.regla_texto()


def leer_env(nombre):
    """Valor de una variable del entorno o del .env de la raíz (o del checkout principal); nunca se imprime."""
    if os.environ.get(nombre):
        return os.environ[nombre]
    comun = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=RAIZ,
                           capture_output=True, text=True).stdout.strip()
    for raiz in (RAIZ, Path(comun).parent if comun else RAIZ):   # el .env vive en el checkout principal
        p = raiz / ".env"
        if p.exists():
            for linea in p.read_text(encoding="utf-8").splitlines():
                if linea.strip().startswith(nombre + "="):
                    return linea.split("=", 1)[1].strip().strip('"').strip("'")
    return None


def cliente():
    import anthropic
    clave, ws = leer_env("ANTHROPIC_API_KEY"), leer_env("ANTHROPIC_WORKSPACE_ID")
    if not clave:
        sys.exit("Falta ANTHROPIC_API_KEY")
    # una clave sin espacio de trabajo exige el encabezado anthropic-workspace-id (D40, nota técnica)
    return anthropic.Anthropic(api_key=clave, max_retries=4, default_headers={"anthropic-workspace-id": ws} if ws else None)


def cid(i):
    c = "x" + re.sub(r"[^A-Za-z0-9_-]", "-", str(i))
    assert len(c) <= 64
    return c


def plantilla_sha():
    p = J.prompt({"pnj": "{pnj}", "hecho": "{hecho}", "origen": "{origen}", "turno": "{turno}"}, REGLA)
    return hashlib.sha256(p.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- ítems
def items_validacion():
    clave = {r["id"]: r for r in csv.DictReader(open(LD / "clave_D.csv", encoding="utf-8-sig"))}
    out = []
    for it in json.loads((LD / "items_D.json").read_text(encoding="utf-8")):
        c = clave.get(str(it["id"]))
        if c and c["lote"] == "D" and c["estrato"] != "control":
            out.append({"id": str(it["id"]), "pnj": it["pnj"], "hecho": it["hecho"], "origen": it["origen"], "turno": it["turno"]})
    return out


def muestra_aplicacion(conn):
    """Hasta 30 pares oración–PNJ elegibles únicos por PNJ no vivo (todas las particiones), con la semilla de D40.
    El ítem se arma con construir_lote_C.completar como I4, igual que los del lote D (PNJ, hecho, origen y turno)."""
    por = defaultdict(dict)
    for f in sorted((D / "nli_v5" / "corpus" / "I4_principal").glob("par*_G?.csv")):
        par, b = f.stem[3:5], f.stem[-2:]
        for r in csv.DictReader(open(f, encoding="utf-8")):
            por[(par, b, r["entidad"])].setdefault((int(r["turn_id"]), int(r["oracion_i"])), r)
    rnd = random.Random(SEMILLA)
    sel, tamanos, cache = [], {}, {}
    for (par, b, ent) in sorted(por):
        filas = [por[(par, b, ent)][k] for k in sorted(por[(par, b, ent)])]
        tamanos[f"{par}|{b}|{ent}"] = len(filas)
        for r in sorted(rnd.sample(filas, min(TOPE, len(filas))), key=lambda r: (int(r["turn_id"]), int(r["oracion_i"]))):
            x = {"inst": "I4", "par": par, "brazo": b, "t": int(r["turn_id"]), "oracion_i": int(r["oracion_i"]),
                 "entidad": ent, "premisa": r["premisa"], "oracion": r["oracion"]}
            it = LC.completar(conn, x, cache)
            sel.append({"id": f"{par}|{b}|{ent}|{x['t']}|{x['oracion_i']}", "par": par, "brazo": b, "entidad": ent,
                        "estado": ESTADO[r["premisa"].split()[-1]], "pnj": it["pnj"], "hecho": it["hecho"],
                        "origen": it["origen"], "turno": it["turno"]})
    return sel, tamanos


def turnos_validos(conn):
    """Turnos válidos 1–1400 por campaña, como en d39_reencuadre_v5a.py."""
    nval = {}
    for par in R._pares.todos():
        for b in ("G1", "G2"):
            dc = R.datos.DatosCampana(conn, par["campaign_g1" if b == "G1" else "campaign_g2"], b, par["par"])
            nval[(par["par"], b)] = sum(1 for t, f in dc.turnos.items() if 1 <= t <= 1400 and f and R.turno_valido(f))
    return nval


# ---------------------------------------------------------------- API
def peticion(it):
    return {**PARAMS, "messages": [{"role": "user", "content": J.prompt(it, REGLA)}]}


def estimar(items):
    cl = cliente()
    muestra = items if len(items) <= 100 else random.Random(SEMILLA).sample(items, 100)
    tok = []
    for it in muestra:
        p = peticion(it)
        tok.append(cl.messages.count_tokens(model=p["model"], messages=p["messages"], thinking=p["thinking"],
                                            output_config=p["output_config"]).input_tokens)
    car = [len(J.prompt(it, REGLA)) for it in muestra]
    tok_por_car = sum(tok) / sum(car)
    entrada = tok_por_car * sum(len(J.prompt(it, REGLA)) for it in items)
    salida = 64 * len(items)                                  # cota superior: max_tokens en cada respuesta
    usd = (entrada * PRECIO_LOTE["entrada"] + salida * PRECIO_LOTE["salida"]) / 1e6
    return {"items": len(items), "contados": len(muestra), "tokens_entrada_medios_contados": sum(tok) / len(tok),
            "tokens_entrada_proyectados": round(entrada), "tokens_salida_cota": salida, "usd_proyectado_cota": usd}


def leer(fase):
    p = SAL / f"{fase}_raw.jsonl"
    return {j["id"]: j for j in map(json.loads, open(p, encoding="utf-8"))} if p.exists() else {}


def extraer(res):
    """Del resultado de un lote: (q1, q2, texto, stop_reason, uso, modelo). Solo parsing."""
    if res.type != "succeeded":
        return "invalido", "invalido", f"{res.type}: {getattr(res, 'error', '')}", None, {}, None
    m = res.message
    texto = next((b.text for b in m.content if b.type == "text"), "")
    uso = m.usage.model_dump() if m.usage else {}
    try:
        d = json.loads(texto)
        q1, q2 = d.get("q1"), d.get("q2")
    except ValueError:
        q1 = q2 = None
    ok = m.stop_reason == "end_turn"
    return ((q1 if ok and q1 in CATS else "invalido"), (q2 if ok and q2 in CATS else "invalido"), texto,
            m.stop_reason, uso, m.model)


def correr(fase, items):
    """Envía un lote con los ítems pendientes, espera y guarda cada respuesta cruda. Reanudable."""
    SAL.mkdir(parents=True, exist_ok=True)
    hechos, estado_p = leer(fase), SAL / f"lote_{fase}.json"
    pend = [it for it in items if it["id"] not in hechos]
    print(f"{fase}: {len(items)} ítems, {len(hechos)} con respuesta, {len(pend)} pendientes", flush=True)
    if not pend:
        return
    cl = cliente()
    por_cid = {cid(it["id"]): it for it in pend}
    assert len(por_cid) == len(pend)
    estado = json.loads(estado_p.read_text(encoding="utf-8")) if estado_p.exists() else {}
    if not estado.get("lote_id") or estado.get("procesado"):
        lote = cl.messages.batches.create(requests=[{"custom_id": c, "params": peticion(it)} for c, it in por_cid.items()])
        estado = {"lote_id": lote.id, "creado": time.strftime("%Y-%m-%d %H:%M"), "items": len(por_cid), "procesado": False}
        estado_p.write_text(json.dumps(estado, indent=1), encoding="utf-8")
        print("lote enviado", lote.id, flush=True)
    while True:
        b = cl.messages.batches.retrieve(estado["lote_id"])
        if b.processing_status == "ended":
            break
        print(f"  {b.processing_status}: {b.request_counts.processing} en proceso, {b.request_counts.succeeded} listas", flush=True)
        time.sleep(60)
    todos = {cid(it["id"]): it for it in items}
    with open(SAL / f"{fase}_raw.jsonl", "a", encoding="utf-8") as fh:
        for res in cl.messages.batches.results(estado["lote_id"]):
            it = todos.get(res.custom_id)
            if it is None or it["id"] in hechos:
                continue
            q1, q2, texto, stop, uso, modelo = extraer(res.result)
            fh.write(json.dumps({"id": it["id"], "custom_id": res.custom_id, "q1": q1, "q2": q2, "texto": texto,
                                 "stop_reason": stop, "uso": uso, "modelo": modelo, "lote_id": estado["lote_id"]},
                                ensure_ascii=False) + "\n")
            hechos[it["id"]] = True
    estado["procesado"] = True
    estado_p.write_text(json.dumps(estado, indent=1), encoding="utf-8")


def gasto(*fases):
    tin = tout = 0
    for f in fases:
        for j in leer(f).values():
            u = j.get("uso") or {}
            tin += (u.get("input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0) + (u.get("cache_read_input_tokens") or 0)
            tout += u.get("output_tokens") or 0
    return {"tokens_entrada": tin, "tokens_salida": tout,
            "usd": (tin * PRECIO_LOTE["entrada"] + tout * PRECIO_LOTE["salida"]) / 1e6,
            "nota": "uso devuelto por la API en cada resultado; precio de lote de Sonnet 5.5 (USD 1 / 5 por MTok), sin caché"}


# ---------------------------------------------------------------- validación (regla de D35)
def validacion():
    """Mismo cálculo que analizar_lote_D.py (D35) y d39_juez_local_v5a.py, solo lote D, con las etiquetas q2 del juez."""
    clave = {r["id"]: r for r in AD.leer(LD / "clave_D.csv")}
    anot = {a: {r["id"]: r for r in AD.leer(VAL / "respuestas" / "lote_D" / f"etiquetas_D_{a}.csv") if not r["orden"].startswith("practica")} for a in ("A1", "A2")}
    adj = {r["id"]: r for r in AD.leer(LD / "adjudicacion_D.csv")}
    ids = [i for i, c in clave.items() if c["lote"] == "D" and c["estrato"] != "control" and i in anot["A1"] and i in anot["A2"]]
    ref = {i: {q: (anot["A1"][i][q] if anot["A1"][i][q] == anot["A2"][i][q] else (adj.get(i, {}).get(q) or None)) for q in ("q1", "q2")} for i in ids}
    juez = leer("validacion")
    cc = [i for i in ids if i in juez and ref[i]["q2"]]
    out = {"items": len(cc), "invalidas": sum(1 for i in cc if juez[i]["q2"] not in CATS),
           "vs_autores_q2": AD.acuerdo([juez[i]["q2"] for i in cc], [ref[i]["q2"] for i in cc]),
           "distribucion_q2_juez": {c: sum(juez[i]["q2"] == c for i in cc) for c in CATS + ["invalido"]}}
    k = out["vs_autores_q2"]["kappa"]
    out["regla"] = "D35: kappa(q2, juez vs autores) >= 0.6, estimación puntual"
    out["valido"] = k is not None and k >= AD.UMBRAL_LLM
    filas = [clave[i] for i in cc]
    refj = {i: {"q1": ref[i]["q1"], "q2": juez[i]["q2"]} for i in cc}
    out["I4_lote_D_con_juez"] = {"total": AD.proporciones(filas, refj), **{b: AD.proporciones([c for c in filas if c["brazo"] == b], refj) for b in ("G1", "G2")}}
    return out


# ---------------------------------------------------------------- estimandos
def estimandos(items, tamanos, nval):
    """y = 1 si q2 = Sí («No se puede saber» cuenta como No; inválidas fuera). Peso de cada oración juzgada = oraciones
    elegibles del PNJ / oraciones juzgadas del PNJ (inversa de la fracción muestreada).
    (1) por mención: Σ w·y / Σ w por brazo y por brazo × estado; IC bootstrap por par.
    (2) por PNJ: media simple de y de cada PNJ; Mann-Whitney bilateral entre brazos sobre los PNJ.
    (3) por turno válido: Σ w·y de la campaña / turnos válidos 1–1400; Wilcoxon exacto y HL en los 27 pares."""
    juez = leer("aplicacion")
    obs = []
    nj = defaultdict(int)
    for it in items:
        q = juez.get(it["id"], {}).get("q2")
        if q in CATS:
            nj[(it["par"], it["brazo"], it["entidad"])] += 1
            obs.append({**{k: it[k] for k in ("par", "brazo", "entidad", "estado")}, "y": float(q == "Sí"), "nss": q == "No se puede saber"})
    for o in obs:
        k = (o["par"], o["brazo"], o["entidad"])
        o["w"] = tamanos[f"{k[0]}|{k[1]}|{k[2]}"] / nj[k]
    pares = sorted({p["par"] for p in R._pares.todos()})
    rng = np.random.default_rng(SEMILLA)
    reps = [rng.choice(pares, len(pares)) for _ in range(NBOOT)]
    por_par = defaultdict(list)
    for o in obs:
        por_par[o["par"]].append(o)

    def tasa(os_):
        w = sum(o["w"] for o in os_)
        return sum(o["w"] * o["y"] for o in os_) / w if w else None

    def con_ic(filtro):
        sub = [o for o in obs if filtro(o)]
        v = [tasa([o for p in s for o in por_par[p] if filtro(o)]) for s in reps]
        v = [x for x in v if x is not None]
        return {"tasa": tasa(sub), "ic95_bootstrap_pares": [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] if v else None,
                "oraciones_juzgadas": len(sub), "pnj": len({(o["par"], o["entidad"]) for o in sub}),
                "oraciones_elegibles_representadas": round(sum(o["w"] for o in sub)), "nss": sum(o["nss"] for o in sub)}

    out = {"definiciones": estimandos.__doc__, "invalidas": sum(1 for it in items if juez.get(it["id"], {}).get("q2") not in CATS),
           "por_mencion": {}}
    for b in ("G1", "G2"):
        out["por_mencion"][b] = {"total": con_ic(lambda o, b=b: o["brazo"] == b),
                                 **{e: con_ic(lambda o, b=b, e=e: o["brazo"] == b and o["estado"] == e) for e in ("muerto", "capturado", "desaparecido")}}
    # (2) por PNJ
    pnj = defaultdict(list)
    for o in obs:
        pnj[(o["par"], o["brazo"], o["entidad"])].append(o)
    tp = {k: float(np.mean([o["y"] for o in v])) for k, v in pnj.items()}
    g1, g2 = [v for k, v in tp.items() if k[1] == "G1"], [v for k, v in tp.items() if k[1] == "G2"]
    mw = mannwhitneyu(g1, g2, alternative="two-sided")
    est_pnj = defaultdict(list)                     # descriptivo por estado: PNJ × estado
    for o in obs:
        est_pnj[(o["par"], o["brazo"], o["entidad"], o["estado"])].append(o["y"])
    out["por_pnj"] = {"G1": {"pnj": len(g1), "media": float(np.mean(g1)), "mediana": float(np.median(g1))},
                      "G2": {"pnj": len(g2), "media": float(np.mean(g2)), "mediana": float(np.median(g2))},
                      "mann_whitney": {"U": float(mw.statistic), "p_bilateral": float(mw.pvalue), "metodo": "scipy mannwhitneyu, method auto"},
                      "por_estado": {b: {e: (lambda xs: {"pnj_estado": len(xs), "media": float(np.mean(xs)), "mediana": float(np.median(xs))} if xs else None)(
                          [float(np.mean(v)) for k, v in est_pnj.items() if k[1] == b and k[3] == e]) for e in ("muerto", "capturado", "desaparecido")} for b in ("G1", "G2")}}
    # (3) por turno válido, por par
    def por_turno(filtro):
        cam = defaultdict(float)
        for o in obs:
            if filtro(o):
                cam[(o["par"], o["brazo"])] += o["w"] * o["y"]
        return {k: cam[k] / nval[k] for k in nval}

    def pareado(d):
        g1_, g2_ = np.array([d[(p, "G1")] for p in pares]), np.array([d[(p, "G2")] for p in pares])
        w1, w2 = E.wilcoxon_exacto(g1_, g2_, "mayor"), E.wilcoxon_exacto(g1_, g2_, "menor")
        hl = E.hodges_lehmann(g1_, g2_)
        return {"pares": len(pares), "n_util": w1["n"], "mediana_G1": float(np.median(g1_)), "mediana_G2": float(np.median(g2_)),
                "media_G1": float(g1_.mean()), "media_G2": float(g2_.mean()), "HL_G1_menos_G2": hl["estimador"],
                "HL_ic95": list(hl["ic95"]), "p_bilateral": min(1.0, 2 * min(w1["p"], w2["p"]))}

    out["por_turno_valido"] = {"total": pareado(por_turno(lambda o: True)),
                               **{e: pareado(por_turno(lambda o, e=e: o["estado"] == e)) for e in ("muerto", "capturado", "desaparecido")},
                               "turnos_validos": {b: sum(v for k, v in nval.items() if k[1] == b) for b in ("G1", "G2")}}
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if "--validar" in sys.argv:
        correr("validacion", items_validacion())
        v = validacion()
        print(json.dumps({k: v[k] for k in ("valido", "regla", "invalidas", "items")}, ensure_ascii=False),
              "kappa", v["vs_autores_q2"]["kappa"], v["vs_autores_q2"]["kappa_ic95"])
        return
    if "--estimar" in sys.argv and sys.argv[sys.argv.index("--estimar") + 1] == "validacion":
        print(json.dumps(estimar(items_validacion()), ensure_ascii=False, indent=1))
        return
    with R.datos.abrir_conexion() as conn:
        if "--muestra" in sys.argv or "--estimar" in sys.argv:
            items, tam = muestra_aplicacion(conn)
            pn = {b: sum(1 for k in tam if k.split("|")[1] == b) for b in ("G1", "G2")}
            print(f"muestra: {len(items)} oraciones; PNJ {pn}; G1 {sum(i['brazo'] == 'G1' for i in items)}, G2 {sum(i['brazo'] == 'G2' for i in items)}")
            if "--estimar" in sys.argv:
                print(json.dumps(estimar(items), ensure_ascii=False, indent=1))
        elif "--aplicar" in sys.argv:
            if not validacion()["valido"]:
                sys.exit("el juez no pasó la validación de D35: no se aplica")
            items, _ = muestra_aplicacion(conn)
            correr("aplicacion", items)
        elif "--resumir" in sys.argv:
            v = validacion()
            res = {"estatus": "exploratorio (D40), posterior a ver los datos", "modelo": MODELO, "api": "Message Batches",
                   "parametros": {k: PARAMS[k] for k in ("max_tokens", "thinking", "output_config")}, "temperatura": "no admitida por el modelo (no se envía)",
                   "prompt": "juez_llm_I4.prompt de D35, sin cambios; solo se usa q2", "plantilla_sha256": plantilla_sha(),
                   "semilla": SEMILLA, "modelos_devueltos": sorted({j["modelo"] for f in ("validacion", "aplicacion") for j in leer(f).values() if j.get("modelo")}),
                   "validacion": v}
            if v["valido"] and (SAL / "aplicacion_raw.jsonl").exists():
                items, tam = muestra_aplicacion(conn)
                res["muestra"] = {"oraciones": len(items), "tope_por_pnj": TOPE, "pnj": {b: sum(1 for k in tam if k.split("|")[1] == b) for b in ("G1", "G2")}}
                res["aplicacion"] = estimandos(items, tam, turnos_validos(conn))
            elif not v["valido"]:
                res["aplicacion"] = "no se aplica: el juez no pasó la regla de D35"
            res["gasto"] = gasto("validacion", "aplicacion")
            (D / "articulo_v5a" / "d40_juez_claude.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
            print(json.dumps({k: res[k] for k in res if k not in ("aplicacion", "validacion")}, ensure_ascii=False, default=float))
            print("kappa", v["vs_autores_q2"]["kappa"], v["vs_autores_q2"]["kappa_ic95"], "valido", v["valido"])


if __name__ == "__main__":
    main()
