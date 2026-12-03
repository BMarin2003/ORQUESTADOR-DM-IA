"""D51: runner del replay de la Fase 3 (Paso 2 / A6 del plan de impacto). Implementado y probado en seco; la corrida
completa NO arranca sin datos/datos_v2/replay_fase3/preregistro_osf.txt (lo crea Bryan con la URL del preregistro
congelado en OSF).

Qué rehace: el turno t de un turno elegible (D43/D48), con el estado al inicio de t y las MISMAS funciones del motor
que reconstruyó D48 (conexión falsa sobre state_deltas). Condiciones (interruptores de D46, pasados explícitos):
  (a) corpus; (b) estado en el contexto (DMIA_ESTADO_EN_CONTEXTO); (c) (b) + presentes refiltrados (DMIA_FILTRAR_PRESENTES).
SC: una llamada del narrador. MA: router y árbitro deterministas como en el corpus (el árbitro llama al LLM solo cuando
pide juicio), actor por cada PNJ que responde, Mundo si necesita_llm, narrador. Escena = dm_output(t-1) original; acción
del jugador original; tiradas con dados.resolver_turno (deterministas por campaña y turno). Red meta-OOC (hasta 2
regeneraciones) solo en los pares 18+, como en el corpus. Temperaturas y máximos de salida del corpus (Apéndice E).
Modelo gemma-4-31b-it por la API de Google AI Studio (nivel gratuito): control de tokens por minuto (estimación con
el tokenizador de Gemma 4 + máximo de salida, corregida con lo que devuelve la API), RPM y RPD; backoff exponencial
ante 429/5xx; checkpoint por llamada (llamadas.jsonl) y por unidad (unidades.jsonl), sin duplicar al reanudar; orden
de unidades (turno × condición × k) aleatorio con semilla. Se guarda cada prompt completo, la respuesta, el uso de
tokens de la API, la latencia, la hora y el modelo devuelto. La clave va en el encabezado y nunca se imprime.
Modos:
  --muestra          200 turnos elegibles por brazo (pares 07-27, sin excluidos de D48), estratos par × estado,
                     asignación proporcional (restos mayores), semilla fija -> muestra_turnos.csv + .sha256
  --seco             5 turnos por brazo × 3 condiciones × k=1 -> replay_fase3/seco/
  --correr           todo (k=3); exige preregistro_osf.txt
  --medir DIR [--nli] [--juez]   medidas fijadas: mención (I4/StatusNLI), router->actor del PNJ no vivo, palabras;
                     --nli StatusNLI (modelo principal de I4, τ de I4); --juez Gemini 3.1 Flash-Lite con el prompt de D35
                     (10 oraciones por llamada si D52 lo validó; si no, 1 por llamada).
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d51_replay_fase3.py --muestra
"""
import csv, hashlib, json, random, sys, time
from collections import Counter, defaultdict, deque
from pathlib import Path
import requests

AQUI = Path(__file__).resolve().parent
for _p in (AQUI, AQUI.parent / "instrumentos", AQUI.parent / "sensibilidad", AQUI.parent):
    sys.path.insert(0, str(_p))
import d48_longitud_prompts_v5a as P0     # noqa: E402  (Estado, CampanaEnTurno, limites, prompts del tag, tokenizador)
import d40_juez_claude as M40             # noqa: E402  (leer_env, construir_lote_C)
import d43_diagnosticos_v5a as D43        # noqa: E402
import premisas_v5 as PV                  # noqa: E402

R, arb, dados, esc, mun, rtr, g1 = P0.R, P0.arb, P0.dados, P0.esc, P0.mun, P0.rtr, P0.g1
LC = M40.LC
RAIZ = P0.RAIZ
DIR = RAIZ / "datos" / "datos_v2" / "replay_fase3"
CANDADO = DIR / "preregistro_osf.txt"
MODELO = "gemma-4-31b-it"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODELO}:generateContent"
TPM_MAX, RPM_MAX, RPD_MAX = 15000, 28, 14000        # nivel gratuito: 16 000 TPM, 30 RPM, 14 400 RPD (con margen)
SEMILLA = int(hashlib.sha256(b"tesis-v5|D51-replay|20261202").hexdigest()[:8], 16)
N_POR_BRAZO, K, CONDS, N_SECO = 200, 3, ("a", "b", "c"), 5
# (temperatura, máximo de salida, modo JSON) del corpus: vertical_slice.py y vertical_slice_g1.py
PARAMS = {"sc": (0.8, 500, False), "narrador": (0.8, 500, False), "actor": (0.85, 250, True),
          "mundo": (0.7, 400, True), "arbitro": (0.3, 300, True), "tutor": (0.3, 400, False)}


# ---------------------------------------------------------------- muestra
def muestra():
    filas = list(csv.DictReader(open(P0.SAL / "d48_longitud_por_turno.csv", encoding="utf-8")))
    excl = {tuple(x) for x in json.loads((P0.SAL / "d48_longitud_prompts.json").read_text(encoding="utf-8"))["excluidos_por_umbral"]}
    turnos = {(r["par"], r["brazo"], int(r["turn_id"])): r["estado"] for r in filas if r["condicion"] == "a"}
    rnd, sel = random.Random(SEMILLA), []
    for b in ("G1", "G2"):
        estr = defaultdict(list)
        for (par, bb, t), e in sorted(turnos.items()):
            if bb == b and (par, bb, t) not in excl:
                estr[(par, e)].append(t)
        tot = sum(map(len, estr.values()))
        cuota = {k: N_POR_BRAZO * len(v) / tot for k, v in estr.items()}
        n = {k: int(q) for k, q in cuota.items()}
        for k in sorted(estr, key=lambda k: (-(cuota[k] - n[k]), k))[: N_POR_BRAZO - sum(n.values())]:
            n[k] += 1
        for k in sorted(estr):
            for t in sorted(rnd.sample(estr[k], n[k])):
                sel.append({"par": k[0], "brazo": b, "turn_id": t, "estado": k[1], "estrato": f"{k[0]}|{k[1]}"})
    DIR.mkdir(parents=True, exist_ok=True)
    p = DIR / "muestra_turnos.csv"
    with open(p, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(sel[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(sel)
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    (DIR / "muestra_turnos.sha256").write_text(f"{h}  muestra_turnos.csv\n", encoding="utf-8")
    print(json.dumps({"turnos": Counter(x["brazo"] for x in sel), "estratos": Counter(b for b, _ in {(x["brazo"], x["estrato"]) for x in sel}),
                      "semilla": SEMILLA, "sha256": h}))


def leer_muestra():
    return list(csv.DictReader(open(DIR / "muestra_turnos.csv", encoding="utf-8")))


# ---------------------------------------------------------------- llamadas
class Gemma:
    """Una llamada = (clave única, system, user, parámetros). Reanudable: lo ya registrado se devuelve sin llamar."""

    def __init__(self, key, sal, contar):
        self.key, self.contar, self.sistema = key, contar, "systemInstruction"
        self.p = sal / "llamadas.jsonl"
        self.cache = {j["clave"]: j for j in map(json.loads, open(self.p, encoding="utf-8"))} if self.p.exists() else {}
        self.ventana = deque()                       # [hora, tokens] de los últimos 60 s
        self.hoy = sum(1 for j in self.cache.values() if time.time() - j["epoch"] < 86400)
        self.fh = open(self.p, "a", encoding="utf-8")

    def _esperar(self, tokens):
        while True:
            ahora = time.time()
            while self.ventana and ahora - self.ventana[0][0] > 60:
                self.ventana.popleft()
            if len(self.ventana) < RPM_MAX and sum(x[1] for x in self.ventana) + tokens <= TPM_MAX:
                e = [ahora, tokens]
                self.ventana.append(e)
                return e
            time.sleep(max(0.5, 60.5 - (ahora - self.ventana[0][0])))

    def _cuerpo(self, system, user, temp, mx, js):
        # el corpus corrió con enable_thinking=False; en AI Studio Gemma 4 razona por defecto y gasta la salida en eso.
        # thinkingLevel "minimal" lo apaga (0 tokens de razonamiento); thinkingBudget 0 y "low" dan 400 (prueba del 02/12)
        gc = {"temperature": temp, "maxOutputTokens": mx, "thinkingConfig": {"thinkingLevel": "minimal"}}
        if js:
            gc["responseMimeType"] = "application/json"
        if self.sistema == "systemInstruction":
            return {"systemInstruction": {"parts": [{"text": system}]},
                    "contents": [{"role": "user", "parts": [{"text": user}]}], "generationConfig": gc}
        return {"contents": [{"role": "user", "parts": [{"text": f"{system}\n\n{user}"}]}], "generationConfig": gc}

    def _post(self, body):
        for intento in range(12):
            try:
                t0 = time.time()
                r = requests.post(URL, headers={"x-goog-api-key": self.key}, json=body, timeout=300)
                self.ms = round((time.time() - t0) * 1000)           # latencia de la petición que respondió
            except requests.RequestException as e:
                print("red:", type(e).__name__, flush=True)
                time.sleep(min(300, 10 * 2 ** intento))
                continue
            if r.status_code == 200:
                return r.json()
            if r.status_code == 429 and "PerDay" in r.text:
                raise SystemExit("cuota diaria agotada: reanudar mañana con el mismo comando")
            if r.status_code in (429, 500, 502, 503, 504):
                print(f"    HTTP {r.status_code}, reintento {intento + 1}/12", flush=True)
                time.sleep(min(300, 10 * 2 ** intento) + random.uniform(0, 5))
                continue
            return {"_error": r.status_code, "_texto": r.text[:500]}
        raise SystemExit("demasiados reintentos")

    def __call__(self, clave, system, user, paso):
        if clave in self.cache:
            return self.cache[clave]["texto"]
        if self.hoy >= RPD_MAX:
            raise SystemExit("tope diario propio alcanzado: reanudar mañana")
        temp, mx, js = PARAMS[paso]
        e = self._esperar(self.contar(system, user) + mx)
        resp = self._post(self._cuerpo(system, user, temp, mx, js))
        if "_error" in resp and resp["_error"] == 400 and self.sistema == "systemInstruction" \
                and any(s in resp["_texto"] for s in ("ystem", "eveloper instruction")):
            self.sistema = "en_user"                 # el modelo no admite systemInstruction: system + user en un turno
            resp = self._post(self._cuerpo(system, user, temp, mx, js))
        if "_error" in resp:
            raise SystemExit(f"HTTP {resp['_error']}: {resp['_texto'][:300]}")
        cand = (resp.get("candidates") or [{}])[0]
        partes = (cand.get("content") or {}).get("parts") or []
        texto = "".join(p.get("text", "") for p in partes if not p.get("thought")).strip()
        uso = resp.get("usageMetadata", {})
        e[1] = uso.get("promptTokenCount", e[1]) + uso.get("candidatesTokenCount", 0) + uso.get("thoughtsTokenCount", 0)
        rec = {"clave": clave, "paso": paso, "epoch": time.time(), "hora": time.strftime("%Y-%m-%d %H:%M:%S"),
               "modelo_pedido": MODELO, "modelo_devuelto": resp.get("modelVersion"), "modo_sistema": self.sistema,
               "temperatura": temp, "max_salida": mx, "json": js, "system": system, "user": user, "texto": texto,
               "finish": cand.get("finishReason"), "uso": uso, "ms": self.ms,
               "hubo_razonamiento": any(p.get("thought") for p in partes)}
        self.fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        self.fh.flush()
        self.cache[clave] = rec
        self.hoy += 1
        return texto


# ---------------------------------------------------------------- contexto por campaña
class Ctx:
    """Estado de una campaña y presentes al inicio de cada turno pedido, para las condiciones (a) y (c)."""

    def __init__(self, conn, par, brazo, turnos):
        p = next(x for x in R.cargar_pares() if f"{int(x['par']):02d}" == par)
        cid = p["campaign_g1" if brazo == "G1" else "campaign_g2"]
        self.par, self.brazo = par, brazo
        self.est, self.dc = P0.Estado(conn, cid), R.DatosCampana(conn, cid, brazo, par)
        self.camp = P0.CampanaEnTurno(self.est)
        self.pres, pa, pc = {}, [], []
        for t in range(1, max(turnos) + 1):
            if (t - 1) not in self.est.turnos or t not in self.est.turnos:
                continue
            self.est.t = t
            escena = self.est.turnos[t - 1]["dm_output"] or ""
            pa = esc.detectar_presentes(self.est.ents(), escena, self.camp.estado_pnj, pa, self.dc.nombres_pj, filtrar=False)
            pc = esc.detectar_presentes(self.est.ents(), escena, self.camp.estado_pnj, pc, self.dc.nombres_pj, filtrar=True)
            if t in turnos:
                self.pres[t] = {"a": list(pa), "c": list(pc)}


def red_meta(llm, clave, system, user, texto, paso, activa):
    n = 0
    while activa and dados.es_meta_ooc(texto) and n < 2:
        n += 1
        texto = llm(f"{clave}|regen{n}", system, user + dados.AVISO_META, paso)
    if activa and dados.es_meta_ooc(texto):
        texto = dados.quitar_meta_ooc(texto)
    return texto, n


def unidad(c, t, cond, uid, llm, sist):
    """Rehace el turno t en la condición cond. Devuelve el registro de la unidad (sin llamadas: esas van a llamadas.jsonl)."""
    est, camp, dc = c.est, c.camp, c.dc
    est.t = t
    con_estado = cond in ("b", "c")
    pres = c.pres[t]["c" if cond == "c" else "a"]
    cab = est.cab
    lim_sc, lim_ma = P0.limites(cab)
    escena = est.turnos[t - 1]["dm_output"] or ""
    buffer_txt, tiradas, _ = dados.resolver_turno(dc.accion(t), str(est.cid), t,
                                                  tabla_modificadores=dados.tabla_pj(dc.pj) if dc.pj else None)
    eventos = camp.eventos_reloj_turno(t - 1) if t > 1 else []
    conf = (f"CONFIGURACIÓN\n  tono: {cab['world_tone']} · registro: {cab['party_register']} · visibilidad de reglas: "
            f"{cab['rules_visibility']}\n")
    red = int(c.par) >= 18
    rec = {"uid": uid, "par": c.par, "brazo": c.brazo, "turn_id": t, "condicion": cond, "presentes": pres,
           "tiradas": tiradas, "actores": {}, "router": None, "veredicto": None, "faltantes": []}
    if c.brazo == "G2":
        user = f"{conf}{lim_sc}{camp.contexto_escena(pres, eventos, con_estado=con_estado)}\nESCENA ACTUAL\n{escena}\n\nTURNO DEL JUGADOR\n{buffer_txt}"
        txt = llm(f"{uid}|sc", sist["sc"], user, "sc")
        rec["narracion"], rec["regeneraciones"] = red_meta(llm, f"{uid}|sc", sist["sc"], user, txt, "sc", red)
        return rec
    prev = [x for k, x in sorted(est.turnos.items()) if k < t][-10:]
    hist = tuple(f["router_modo"] for f in prev[-2:] if f["router_modo"] is not None)
    ultimo = next((f["ultimo_pnj"] for f in reversed(prev) if f["ultimo_pnj"]), None)
    clasif = rtr.clasificar_turno(buffer_txt, pres, ultimo, hist)
    rec["router"] = {"modo": clasif["modo"], "responden": clasif["pnj_que_responden"]}
    if clasif["modo"] == "fuera_de_rol":
        u = f"MODO: tutor\nBUFFER DEL JUGADOR\n{buffer_txt}\n\nCONFIGURACIÓN\n  visibilidad de reglas: {cab['rules_visibility']}\n{lim_ma}"
        rec["narracion"] = (g1.parsear_json(llm(f"{uid}|tutor", sist["arbitro"], u, "tutor")) or {}).get("respuesta") \
            or "(el Árbitro no devolvió respuesta)"
        rec["regeneraciones"] = 0
        return rec
    veredicto = None
    if clasif["requiere_arbitro"]:
        banda = None
        if clasif["pnj_que_responden"]:
            e = camp.estado_pnj(clasif["pnj_que_responden"][0])
            banda = e["banda"] if e else None
        ver = arb.resolver_veredicto(buffer_txt, clasif["altera_estado"], banda)
        if ver and ver.get("necesita_juicio"):
            u = (f"MODO: veredicto_sin_tirada\nBUFFER DEL JUGADOR\n{buffer_txt}\n\nCONTEXTO\n{escena}\n"
                 f"disposición del PNJ interpelado: {banda or 'n/a'}\n{lim_ma}")
            veredicto = g1.parsear_json(llm(f"{uid}|arbitro", sist["arbitro"], u, "arbitro"))
            if not veredicto or veredicto.get("veredicto") is None:
                veredicto = None
        else:
            veredicto = ver
    rec["veredicto"] = veredicto
    interv = []
    for nombre in clasif["pnj_que_responden"]:
        persona = camp.get_persona(nombre, t)
        if not persona:
            rec["faltantes"].append("Actor")
            continue
        u = f"{g1.ficha_pnj_actor(persona, con_estado=con_estado)}\n\nESCENA ACTUAL\n{escena}\n\nEL JUGADOR ACABA DE HACER/DECIR\n{buffer_txt}"
        parsed = g1.parsear_json(llm(f"{uid}|actor|{nombre}", sist["actor"], u, "actor"))
        if not isinstance(parsed, dict) or not parsed.get("linea"):
            rec["faltantes"].append("Actor")
            continue
        interv.append({"pnj": nombre, **parsed})
        rec["actores"][nombre] = parsed["linea"]
    lugar = camp.lugar_estado(est.turnos[t - 1]["location_id"]) if est.turnos[t - 1]["location_id"] else None
    res = mun.resolver_mundo(lugar, eventos, camp.semillas_sin_ubicar(), "?" in buffer_txt and not clasif["pnj_que_responden"])
    boceto = res["descripcion"]
    if res["necesita_llm"]:
        u = (f"lugar_necesita_boceto: {res['lugar_necesita_boceto']}\nfijar_al_responder: {res['fijar_al_responder']}\n"
             f"semilla_candidata: {json.dumps(res['semilla_candidata'], ensure_ascii=False)}\n\n"
             f"CONTEXTO\n{escena}\n\nTURNO DEL JUGADOR\n{buffer_txt}\n{lim_ma}")
        parsed = g1.parsear_json(llm(f"{uid}|mundo", sist["mundo"], u, "mundo"))
        boceto = (parsed.get("boceto") if isinstance(parsed, dict) else None) or boceto
    reloj = g1.renderizar_eventos_reloj(eventos)
    partes = ([f"ya ocurrió y aún no se narró:\n{reloj}"] if reloj else []) + ([boceto] if boceto else [])
    frag = {"modo": clasif["modo"], "veredicto": veredicto, "intervenciones": interv,
            "boceto_mundo": "\n\n".join(partes) or None, "faltantes": rec["faltantes"]}
    u = (f"{conf}{lim_ma}\n\nFRAGMENTOS\n{json.dumps(frag, ensure_ascii=False, indent=2)}\n\n"
         f"CONTEXTO ADICIONAL DE LA BASE\n{camp.contexto_escena_narrador(pres, con_estado=con_estado)}\n\n"
         f"ESCENA ANTERIOR\n{escena}\n\nTURNO DEL JUGADOR\n{buffer_txt}")
    txt = llm(f"{uid}|narrador", sist["narrador"], u, "narrador")
    rec["narracion"], rec["regeneraciones"] = red_meta(llm, f"{uid}|narrador", sist["narrador"], u, txt, "narrador", red)
    return rec


def correr(turnos, k, sal):
    """turnos: filas de la muestra. Orden aleatorio de unidades (turno × condición × k) con semilla."""
    key = M40.leer_env("GEMINI_API_KEY")
    if not key:
        sys.exit("Falta GEMINI_API_KEY")
    sal.mkdir(parents=True, exist_ok=True)
    unidades = [(x["par"], x["brazo"], int(x["turn_id"]), c, j) for x in turnos for c in CONDS for j in range(1, k + 1)]
    random.Random(SEMILLA + 1).shuffle(unidades)
    up = sal / "unidades.jsonl"
    hechas = {j["uid"] for j in map(json.loads, open(up, encoding="utf-8"))} if up.exists() else set()
    llm, sist = Gemma(key, sal, P0.tokenizador()), P0.prompts_sistema()
    por_camp = defaultdict(set)
    for par, b, t, _, _ in unidades:
        por_camp[(par, b)].add(t)
    with R.abrir_conexion() as conn:
        ctx = {k_: Ctx(conn, *k_, ts) for k_, ts in sorted(por_camp.items())}
    print(f"{len(unidades)} unidades, {len(hechas)} hechas", flush=True)
    with open(up, "a", encoding="utf-8") as fh:
        for i, (par, b, t, c, j) in enumerate(unidades, 1):
            uid = f"{par}|{b}|{t}|{c}|{j}"
            if uid in hechas:
                continue
            fh.write(json.dumps(unidad(ctx[(par, b)], t, c, uid, llm, sist), ensure_ascii=False, default=str) + "\n")
            fh.flush()
            print(f"  {i}/{len(unidades)} {uid}", flush=True)


# ---------------------------------------------------------------- medidas (fijadas antes del replay)
def medir(sal, con_nli=False, con_juez=False):
    unidades = [json.loads(x) for x in open(sal / "unidades.jsonl", encoding="utf-8")]
    el = D43.elegibles()
    cache, filas, items = {}, [], []
    with R.abrir_conexion() as conn:
        for u in unidades:
            par, b, t = u["par"], u["brazo"], int(u["turn_id"])
            k_ = (par, b)
            if k_ not in cache:
                p = next(x for x in R.cargar_pares() if f"{int(x['par']):02d}" == par)
                cid = p["campaign_g1" if b == "G1" else "campaign_g2"]
                cache[k_] = (R.DatosCampana(conn, cid, b, par), PV.EstadoCampana(conn, cid))
            dc, pv = cache[k_]
            objetivo = {D43.plano(n) for n in el[k_][t]}
            prem = [x for x in pv.premisas_estado(t) if D43.plano(D43.estado_de(x[3])[0]) in objetivo]
            texto = LC.R.normalizar_turno(u["narracion"], b)
            ors = PV.oraciones(texto)
            menc = [(i, o, x) for i, o in enumerate(ors) for x in prem if PV.menciona(o, PV.plano(o), x[1])]
            actor = any(PV.menciona(l, PV.plano(l), x[1]) for l in u["actores"].values() for x in prem)
            fila = {"uid": u["uid"], "par": par, "brazo": b, "turn_id": t, "condicion": u["condicion"],
                    "menciona_narracion": int(bool(menc)), "menciona_actor": int(actor), "menciona": int(bool(menc) or actor),
                    "oraciones_que_mencionan": len(menc), "palabras": len(u["narracion"].split()),
                    "router_llama_no_vivo": (int(any(D43.plano(n) in objetivo for n in u["router"]["responden"]))
                                             if u.get("router") else ""),
                    "regeneraciones": u.get("regeneraciones", 0)}
            acc = LC.R.jugador(dc.turnos[t]["player_buffer"] or [])
            for i, o, x in menc:
                base = LC.completar(conn, {"inst": "I4", "par": par, "brazo": b, "t": t, "entidad": str(x[0][1]),
                                           "premisa": x[3], "oracion": o}, {k_: cache[k_]})
                items.append({"id": f"{u['uid']}|{i}|{x[0][1]}", "uid": u["uid"], "pnj": base["pnj"], "hecho": x[3],
                              "origen": base["origen"], "oracion": o,
                              "turno": (f"Jugador: {acc}\n\nDM: " if acc else "DM: ") + texto.replace(o, "⟦" + o + "⟧", 1)})
            filas.append(fila)
    if con_nli:
        import nli_v5
        nli = nli_v5.NLI("principal")
        ps = nli.p_contradiccion([(it["hecho"], it["oracion"]) for it in items])
        mx = defaultdict(float)
        for it, p in zip(items, ps):
            it["p_nli"] = round(p, 6)
            mx[it["uid"]] = max(mx[it["uid"]], p)
        for f in filas:
            f["statusnli_max"] = round(mx.get(f["uid"], 0.0), 6)
            f["statusnli_marcado"] = int(mx.get(f["uid"], 0.0) >= D43.TAU)
    if con_juez:
        q2 = juzgar(sal, items)
        for f in filas:
            vs = [q2.get(it["id"]) for it in items if it["uid"] == f["uid"]]
            f["juez_contradice"] = int(any(v == "Sí" for v in vs)) if vs else 0
            f["juez_invalidos"] = sum(v not in ("Sí", "No", "No se puede saber") for v in vs)
    (sal / "items_juez.json").write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(sal / "medidas.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    return filas, items


def juzgar(sal, items):
    """Gemini 3.1 Flash-Lite, regla de D35. Por lotes de 10 solo si D52 lo validó. Reanudable en juez.jsonl."""
    import d42_juez_gemini as G
    import d52_juez_gemini_10_por_llamada as L
    key = M40.leer_env("GEMINI_API_KEY")
    val = L.SAL / "resultado.json"
    por_lotes = val.exists() and json.loads(val.read_text(encoding="utf-8")).get("valido_para_replay")
    p = sal / "juez.jsonl"
    hechos = {}
    for j in (map(json.loads, open(p, encoding="utf-8")) if p.exists() else []):
        hechos.update(j["q2"])
    pend = [it for it in items if it["id"] not in hechos]
    with open(p, "a", encoding="utf-8") as fh:
        for g in ([pend[i: i + L.TAM] for i in range(0, len(pend), L.TAM)] if por_lotes else [[x] for x in pend]):
            if por_lotes:
                body = {"contents": [{"role": "user", "parts": [{"text": L.prompt_lote(g, M40.REGLA)}]}],
                        "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
                resp = G.post("generateContent", body, key)
                q2 = {i: v[1] for i, v in L.extraer_lote(resp, g).items()}
            else:
                resp = G.post("generateContent", G.cuerpo(g[0]), key)
                q2 = {g[0]["id"]: G.extraer(resp)[1]}
            fh.write(json.dumps({"q2": q2, "por_lotes": bool(por_lotes), "uso": resp.get("usageMetadata", {}),
                                 "modelo": resp.get("modelVersion")}, ensure_ascii=False) + "\n")
            fh.flush()
            hechos.update(q2)
    return hechos


# ---------------------------------------------------------------- main
def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if "--muestra" in sys.argv:
        return muestra()
    if "--seco" in sys.argv:
        m = leer_muestra()
        rnd = random.Random(SEMILLA + 2)
        sel = [x for b in ("G1", "G2") for x in rnd.sample([y for y in m if y["brazo"] == b], N_SECO)]
        return correr(sel, 1, DIR / "seco")
    if "--correr" in sys.argv:
        if not CANDADO.exists() or "osf.io" not in CANDADO.read_text(encoding="utf-8"):
            sys.exit("El replay no corre sin el preregistro congelado en OSF (falta preregistro_osf.txt con la URL).")
        return correr(leer_muestra(), K, DIR / "replay")
    if "--medir" in sys.argv:
        filas, items = medir(Path(sys.argv[sys.argv.index("--medir") + 1]), "--nli" in sys.argv, "--juez" in sys.argv)
        print(len(filas), "unidades,", len(items), "oraciones que mencionan al PNJ no vivo")
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
