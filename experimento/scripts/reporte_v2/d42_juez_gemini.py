"""D42 (1): juez Gemini de D35 sobre la muestra de aplicación de D40 (exploratorio; fijado en D42 antes de correrlo).
Modelo gemini-3.1-flash-lite, prompt de D35 sin cambios (juez_llm_I4.prompt), cuerpo de la petición igual al de D35
(temperature 0, responseMimeType application/json, sin thinkingConfig: razonamiento por defecto del modelo). La clave
va en el encabezado x-goog-api-key, nunca en la URL, y no se imprime. Solo se usa q2.
Modos (reanudables; cada respuesta cruda en d42_juez_gemini/aplicacion_raw.jsonl):
  --estimar   countTokens de 100 prompts + las primeras 20 respuestas reales; proyecta el costo (tope USD 2).
  --aplicar   el resto de la muestra (1 365 oraciones de D40).
  --resumir   -> datos/datos_v2/articulo_v5a/d42_juez_gemini.json (estimandos de D40 y acuerdo con Claude).
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d42_juez_gemini.py --estimar
"""
import json, random, sys, threading, time
from collections import Counter
from pathlib import Path
import requests
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import d40_juez_claude as M               # noqa: E402  (muestra, contexto y estimandos de D40)

J, AD, R = M.J, M.AD, M.R
MODELO = "gemini-3.1-flash-lite"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODELO}"
GSAL = M.D / "articulo_v5a" / "d42_juez_gemini"
RAW = GSAL / "aplicacion_raw.jsonl"
PRECIO = {"entrada": 0.25, "salida": 1.50}   # USD por MTok, nivel pagado; la salida incluye el razonamiento
TOPE_USD, PAUSA_S, PILOTO = 2.0, 5.0, 20
RPM_MAX = 14                                     # límite del nivel gratuito: 15 RPM (02/12 marcó 25/15 con --paralelo)
_ritmo = {"proxima": 0.0, "candado": threading.Lock()}


def esperar_turno():
    """Espacia el inicio de TODAS las peticiones (todos los hilos, reintentos incluidos) a 60/RPM_MAX s.
    ponytail: un candado global; con un solo proceso alcanza, dos procesos a la vez sí pasarían el límite."""
    with _ritmo["candado"]:
        ahora = time.monotonic()
        espera = _ritmo["proxima"] - ahora
        _ritmo["proxima"] = max(ahora, _ritmo["proxima"]) + 60.0 / RPM_MAX
    if espera > 0:
        time.sleep(espera)


def cuerpo(it):
    return {"contents": [{"role": "user", "parts": [{"text": J.prompt(it, M.REGLA)}]}],
            "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}


def post(ruta, body, key):
    for intento in range(120):
        esperar_turno()                          # 503 «alta demanda» del servicio (01/12): reintentos largos, solo transporte
        try:
            r = requests.post(f"{URL}:{ruta}", headers={"x-goog-api-key": key}, json=body, timeout=180)
        except requests.RequestException as e:
            print("red:", type(e).__name__, flush=True)
            time.sleep(min(300, 30 * (intento + 1)))
            continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429 and "per day" in r.text:
            # nivel gratuito: 500 peticiones por día; se reanuda al día siguiente (se reinicia ~03:00 Lima)
            raise SystemExit("cuota diaria del nivel gratuito agotada: reanudar mañana")
        if r.status_code in (429, 500, 503):
            time.sleep(10 if r.status_code == 503 else 60)   # 503 intermitente: reintento corto
            continue
        sys.exit(f"Error HTTP {r.status_code}: {r.text[:300]}")
    sys.exit("Demasiados reintentos")


def extraer(resp):
    """Solo parsing: la primera parte de texto que no sea razonamiento."""
    try:
        partes = resp["candidates"][0]["content"]["parts"]
        txt = next(p["text"] for p in partes if "text" in p and not p.get("thought"))
        d = json.loads(txt)
        q1, q2 = d.get("q1"), d.get("q2")
        return (q1 if q1 in M.CATS else "invalido"), (q2 if q2 in M.CATS else "invalido"), txt
    except Exception as e:                      # noqa: BLE001
        return "invalido", "invalido", f"ERROR {type(e).__name__}"


def leer():
    return {j["id"]: j for j in map(json.loads, open(RAW, encoding="utf-8"))} if RAW.exists() else {}


def correr(items, key, n=None):
    GSAL.mkdir(parents=True, exist_ok=True)
    hechos = leer()
    pend = [it for it in items if it["id"] not in hechos][:n]
    print(f"{len(items)} ítems, {len(hechos)} hechos, {len(pend)} a correr", flush=True)
    t0 = time.time()
    with open(RAW, "a", encoding="utf-8") as fh:
        for k, it in enumerate(pend, 1):
            resp = post("generateContent", cuerpo(it), key)
            q1, q2, txt = extraer(resp)
            fh.write(json.dumps({"id": it["id"], "q1": q1, "q2": q2, "texto": txt, "uso": resp.get("usageMetadata", {}),
                                 "modelo": resp.get("modelVersion", MODELO)}, ensure_ascii=False) + "\n")
            fh.flush()
            if k % 50 == 0:
                print(f"  {k}/{len(pend)}  {(time.time() - t0) / k:.1f} s/ítem", flush=True)
            time.sleep(PAUSA_S)


def correr_paralelo(items, key, hilos=4):
    """Como correr(), con varios hilos (01/12: el servicio devolvía 503 en 2 de cada 3 llamadas). Mismo cuerpo de D35;
    cada ítem se pide una sola vez y se escribe bajo un candado."""
    import threading
    from concurrent.futures import ThreadPoolExecutor
    GSAL.mkdir(parents=True, exist_ok=True)
    hechos = leer()
    pend = [it for it in items if it["id"] not in hechos]
    print(f"{len(items)} ítems, {len(hechos)} hechos, {len(pend)} a correr con {hilos} hilos", flush=True)
    candado, n = threading.Lock(), [0]
    fh = open(RAW, "a", encoding="utf-8")

    def uno(it):
        resp = post("generateContent", cuerpo(it), key)
        q1, q2, txt = extraer(resp)
        with candado:
            fh.write(json.dumps({"id": it["id"], "q1": q1, "q2": q2, "texto": txt, "uso": resp.get("usageMetadata", {}),
                                 "modelo": resp.get("modelVersion", MODELO)}, ensure_ascii=False) + "\n")
            fh.flush()
            n[0] += 1
            if n[0] % 50 == 0:
                print(f"  {n[0]}/{len(pend)}", flush=True)
        time.sleep(PAUSA_S)

    with ThreadPoolExecutor(hilos) as ex:
        list(ex.map(uno, pend))
    fh.close()


def lote(items, key):
    """Pendientes por el modo por lotes de Google (01/12: el modo sincrónico devolvía 503 «alta demanda»).
    Solo cambia el transporte: cada petición lleva el mismo cuerpo de D35. Reanudable con lote_aplicacion.json."""
    GSAL.mkdir(parents=True, exist_ok=True)
    est_p, hechos = GSAL / "lote_aplicacion.json", leer()
    pend = {it["id"]: it for it in items if it["id"] not in hechos}
    print(f"{len(pend)} pendientes para el lote", flush=True)
    if not pend:
        return
    est = json.loads(est_p.read_text(encoding="utf-8")) if est_p.exists() else {}
    if not est.get("nombre"):
        reqs = [{"request": cuerpo(it), "metadata": {"key": i}} for i, it in pend.items()]
        r = post("batchGenerateContent", {"batch": {"display_name": "d42-juez-gemini", "input_config": {"requests": {"requests": reqs}}}}, key)
        est = {"nombre": r["name"], "creado": time.strftime("%Y-%m-%d %H:%M"), "items": len(reqs)}
        est_p.write_text(json.dumps(est, indent=1), encoding="utf-8")
        print("lote creado", est["nombre"], flush=True)
    while True:
        r = requests.get(f"https://generativelanguage.googleapis.com/v1beta/{est['nombre']}", headers={"x-goog-api-key": key}, timeout=120)
        if r.status_code != 200:
            print("http", r.status_code, flush=True)
            time.sleep(120)
            continue
        o = r.json()
        estado = (o.get("metadata") or {}).get("state") or o.get("state")
        print("estado", estado, flush=True)
        if estado in ("JOB_STATE_SUCCEEDED", "BATCH_STATE_SUCCEEDED"):
            break
        if estado and any(x in estado for x in ("FAILED", "CANCELLED", "EXPIRED")):
            sys.exit(f"lote terminado sin éxito: {estado}")
        time.sleep(120)
    res = (o.get("response") or {}).get("inlinedResponses") or (o.get("dest") or {}).get("inlinedResponses") \
        or ((o.get("metadata") or {}).get("output") or {}).get("inlinedResponses") or []
    if isinstance(res, dict):
        res = res.get("inlinedResponses", [])
    with open(RAW, "a", encoding="utf-8") as fh:
        for x in res:
            i = (x.get("metadata") or {}).get("key")
            if i not in pend or i in hechos:
                continue
            resp = x.get("response") or {}
            q1, q2, txt = extraer(resp) if resp else ("invalido", "invalido", f"ERROR {x.get('error')}")
            fh.write(json.dumps({"id": i, "q1": q1, "q2": q2, "texto": txt, "uso": resp.get("usageMetadata", {}),
                                 "modelo": resp.get("modelVersion", MODELO), "lote": est["nombre"]}, ensure_ascii=False) + "\n")
            hechos[i] = True
    print("respuestas del lote:", len(res), flush=True)


def gasto(js):
    tin = sum(j["uso"].get("promptTokenCount", 0) for j in js)
    tout = sum(j["uso"].get("candidatesTokenCount", 0) + j["uso"].get("thoughtsTokenCount", 0) for j in js)
    return {"respuestas": len(js), "tokens_entrada": tin, "tokens_salida_con_razonamiento": tout,
            "tokens_razonamiento": sum(j["uso"].get("thoughtsTokenCount", 0) for j in js),
            "usd_nivel_pagado": (tin * PRECIO["entrada"] + tout * PRECIO["salida"]) / 1e6}


def estimar(items, key):
    muestra = random.Random(M.SEMILLA).sample(items, 100)
    tok = [post("countTokens", {"contents": cuerpo(it)["contents"]}, key)["totalTokens"] for it in muestra]
    tok_car = sum(tok) / sum(len(J.prompt(it, M.REGLA)) for it in muestra)
    correr(items, key, PILOTO)
    js = list(leer().values())
    salida_media = sum(j["uso"].get("candidatesTokenCount", 0) + j["uso"].get("thoughtsTokenCount", 0) for j in js) / len(js)
    entrada = tok_car * sum(len(J.prompt(it, M.REGLA)) for it in items)
    usd = (entrada * PRECIO["entrada"] + salida_media * len(items) * PRECIO["salida"]) / 1e6
    out = {"items": len(items), "entrada_media_contada": sum(tok) / len(tok), "entrada_proyectada": round(entrada),
           "salida_media_medida_con_razonamiento": salida_media, "razonamiento_medio": sum(j["uso"].get("thoughtsTokenCount", 0) for j in js) / len(js),
           "usd_proyectado_nivel_pagado": usd, "tope": TOPE_USD, "piloto": gasto(js)}
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return usd


def acuerdo_con_claude(items):
    g, c = leer(), M.leer("aplicacion")
    ids = [it["id"] for it in items if g.get(it["id"], {}).get("q2") in M.CATS and c.get(it["id"], {}).get("q2") in M.CATS]
    a, b = [g[i]["q2"] for i in ids], [c[i]["q2"] for i in ids]
    a2 = ["Sí" if x == "Sí" else "No" for x in a]
    b2 = ["Sí" if x == "Sí" else "No" for x in b]
    return {"n": len(ids), "tres_categorias": AD.acuerdo(a, b),
            "nss_como_no": {"kappa": AD.kappa(a2, b2, ["Sí", "No"]), "kappa_ic95": AD.boot(AD.kappa, a2, b2, ["Sí", "No"]),
                            "acuerdo_observado": sum(x == y for x, y in zip(a2, b2)) / len(ids)},
            "tabla_gemini_filas_claude_columnas": {x: dict(Counter(y for xx, y in zip(a, b) if xx == x)) for x in M.CATS},
            "metodo_ic": "bootstrap por ítem, 2000 réplicas, semilla 20261124 (analizar_lote_D.boot)"}


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    with R.datos.abrir_conexion() as conn:
        items, tam = M.muestra_aplicacion(conn)
        if "--estimar" in sys.argv or "--aplicar" in sys.argv or "--lote" in sys.argv or "--paralelo" in sys.argv:
            key = M.leer_env("GEMINI_API_KEY")
            if not key:
                sys.exit("Falta GEMINI_API_KEY")
            if "--estimar" in sys.argv:
                if estimar(items, key) > TOPE_USD:
                    sys.exit("La proyección supera el tope de USD 2: se detiene")
            elif "--paralelo" in sys.argv:
                correr_paralelo(items, key, int(sys.argv[sys.argv.index("--paralelo") + 1]) if len(sys.argv) > sys.argv.index("--paralelo") + 1 else 4)
            elif "--lote" in sys.argv:
                lote(items, key)
            else:
                correr(items, key)
        elif "--resumir" in sys.argv:
            js = leer()
            M.SAL = GSAL                         # ponytail: reutiliza los estimandos de D40 leyendo las respuestas de Gemini
            res = {"estatus": "exploratorio (D42)", "modelo": MODELO, "modelos_devueltos": sorted({j["modelo"] for j in js.values()}),
                   "parametros": {"temperature": 0, "responseMimeType": "application/json", "thinkingConfig": "no se envía (razonamiento por defecto del modelo, como en D35)"},
                   "prompt": "juez_llm_I4.prompt de D35, sin cambios; solo se usa q2", "plantilla_sha256": M.plantilla_sha(),
                   "muestra": {"oraciones": len(items), "pnj": {b: sum(1 for k in tam if k.split("|")[1] == b) for b in ("G1", "G2")}},
                   "invalidas": sum(1 for j in js.values() if j["q2"] not in M.CATS), "gasto": gasto(list(js.values())),
                   "aplicacion": M.estimandos(items, tam, M.turnos_validos(conn))}
            M.SAL = M.D / "articulo_v5a" / "d40_juez_claude"
            res["acuerdo_con_claude"] = acuerdo_con_claude(items)
            (M.D / "articulo_v5a" / "d42_juez_gemini.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
            print(json.dumps({k: res[k] for k in ("modelos_devueltos", "invalidas", "gasto")}, ensure_ascii=False, default=float))


if __name__ == "__main__":
    main()
