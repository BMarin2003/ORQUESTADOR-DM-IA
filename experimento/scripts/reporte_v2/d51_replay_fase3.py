"""D51: runner del replay de la Fase 3 (Paso 2 / A6 del plan de impacto). Implementado y probado en seco; la corrida
completa NO arranca sin datos/datos_v2/replay_fase3/preregistro_osf.txt (lo crea Author A con la URL del preregistro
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
de unidades (turno × condición × k) aleatorio con semilla. D55: cola concurrente (5 unidades en vuelo, una por
campaña) con los límites compartidos; un 503 devuelve la unidad al final de la cola con espera exponencial y jitter
(errores.jsonl); --horas H1-H2 limita el despacho a esa ventana; medir marca fin_anormal (fin distinto de STOP o
narración vacía). Se guarda cada prompt completo, la respuesta, el uso de
tokens de la API, la latencia, la hora y el modelo devuelto. La clave va en el encabezado y nunca se imprime.
Modos:
  --muestra          200 turnos elegibles por brazo (pares 07-27, sin excluidos de D48), estratos par × estado,
                     asignación proporcional (restos mayores), semilla fija -> muestra_turnos.csv + .sha256
  --seco             5 turnos por brazo × 3 condiciones × k=1 -> replay_fase3/seco/
  --correr           todo (k=3); exige preregistro_osf.txt
  --control          D53: control positivo (control_positivo.csv; acción = plantilla; (a) y (b); k=3); exige el candado
  --generador2       D53: segundo generador qwen/qwen3.8-27b en Groq (generador2_sc.csv; SC; (a) y (b); k=1; GROQ_API_KEY)
  --medir DIR [--nli] [--juez]   medidas fijadas: mención (I4/StatusNLI), router->actor del PNJ no vivo, palabras;
                     --nli StatusNLI (modelo principal de I4, τ de I4); --juez Gemini 3.1 Flash-Lite con el prompt de D35
                     (10 oraciones por llamada si D52 lo validó; si no, 1 por llamada).
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d51_replay_fase3.py --muestra
"""
import csv, hashlib, json, random, sys, threading, time
from collections import Counter, defaultdict, deque
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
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
EN_VUELO, MAX_INTENTOS = 5, 40                       # D55: unidades a la vez (una por campaña); fallos por unidad
EN_VUELO_429 = 4                                     # nota de ejecución a D57: tras el primer 429 por minuto, 4 a la vez
N_429 = 20                                           # D57 (D55 tenía 5 en vuelo): 429 seguidos en una llamada antes de devolver la unidad a la cola
# (temperatura, máximo de salida, modo JSON) del corpus: vertical_slice.py y vertical_slice_g1.py
PARAMS = {"sc": (0.8, 500, False), "narrador": (0.8, 500, False), "actor": (0.85, 250, True),
          "mundo": (0.7, 400, True), "arbitro": (0.3, 300, True), "tutor": (0.3, 400, False)}


# ---------------------------------------------------------------- muestra (D53: tope por campaña)
def _semilla(uso):
    return int(hashlib.sha256(f"tesis-v5|D53-{uso}|20261202".encode()).hexdigest()[:8], 16)


SEMILLAS = {u: _semilla(u) for u in ("muestra", "bootstrap", "juez-oraciones", "control", "mde", "generador2")}
CAP, N_CONTROL, N_GEN2 = 20, 30, 60


def asignar(tam, n, cap=None):
    """Reparte n en proporción a tam (dict clave -> tamaño) con tope cap por clave (llenado iterativo) y restos mayores."""
    asig, libres, resto = {}, dict(tam), n
    while True:
        tot = sum(libres.values())
        cuota = {k: resto * v / tot for k, v in libres.items()}
        topes = [k for k, q in cuota.items() if q >= min(cap or tam[k], tam[k])]
        if not topes:
            break
        for k in topes:
            asig[k] = min(cap or tam[k], tam[k])
            resto -= asig[k]
            del libres[k]
    base = {k: int(q) for k, q in cuota.items()}
    for k in sorted(cuota, key=lambda k: (-(cuota[k] - base[k]), k))[: resto - sum(base.values())]:
        base[k] += 1
    return {**asig, **base}


def _marco():
    filas = list(csv.DictReader(open(P0.SAL / "d48_longitud_por_turno.csv", encoding="utf-8")))
    excl = {tuple(x) for x in json.loads((P0.SAL / "d48_longitud_prompts.json").read_text(encoding="utf-8"))["excluidos_por_umbral"]}
    return {(r["par"], r["brazo"], int(r["turn_id"])): r["estado"] for r in filas
            if r["condicion"] == "a" and (r["par"], r["brazo"], int(r["turn_id"])) not in excl}


def _sortear(marco, brazo, n, cap, rnd, fuera=()):
    """Campaña con tope -> estados proporcionales dentro de la campaña -> muestreo aleatorio simple en cada estrato."""
    estr = defaultdict(list)
    for (par, b, t), e in sorted(marco.items()):
        if b == brazo and (par, b, t) not in fuera:
            estr[(par, e)].append(t)
    por_camp = defaultdict(int)
    for (par, _), ts in estr.items():
        por_camp[par] += len(ts)
    sel = []
    for par, m in sorted(asignar(por_camp, n, cap).items()):
        sub = asignar({e: len(ts) for (p, e), ts in estr.items() if p == par}, m)
        for e in sorted(sub):
            for t in sorted(rnd.sample(estr[(par, e)], sub[e])):
                sel.append({"par": par, "brazo": brazo, "turn_id": t, "estado": e, "estrato": f"{par}|{e}"})
    return sel


def _escribir(nombre, sel):
    p = DIR / nombre
    with open(p, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(sel[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(sel)
    return hashlib.sha256(p.read_bytes()).hexdigest()


def muestra():
    """Muestra principal (200 por brazo, tope CAP por campaña), control positivo disjunto (30 por brazo, tope 3) y
    subconjunto del segundo generador (60 turnos de SC de la principal)."""
    marco = _marco()
    rnd = random.Random(SEMILLAS["muestra"])
    princ = [x for b in ("G1", "G2") for x in _sortear(marco, b, N_POR_BRAZO, CAP, rnd)]
    usados = {(x["par"], x["brazo"], x["turn_id"]) for x in princ}
    rc = random.Random(SEMILLAS["control"])
    control = [x for b in ("G1", "G2") for x in _sortear(marco, b, N_CONTROL, N_CONTROL // 10, rc, usados)]
    gen2 = sorted(random.Random(SEMILLAS["generador2"]).sample([x for x in princ if x["brazo"] == "G2"], N_GEN2),
                  key=lambda x: (x["par"], x["turn_id"]))
    DIR.mkdir(parents=True, exist_ok=True)
    hs = {n: _escribir(n, s) for n, s in (("muestra_turnos.csv", princ), ("control_positivo.csv", control),
                                           ("generador2_sc.csv", gen2))}
    (DIR / "muestra_turnos.sha256").write_text("".join(f"{h}  {n}\n" for n, h in hs.items()), encoding="utf-8")
    camp = {b: Counter(x["par"] for x in princ if x["brazo"] == b) for b in ("G1", "G2")}
    print(json.dumps({"semillas": SEMILLAS, "cap": CAP, "sha256": hs,
                      "campanas": {b: len(c) for b, c in camp.items()}, "max_por_campana": {b: max(c.values()) for b, c in camp.items()},
                      "por_campana": camp, "estados": {b: Counter(x["estado"] for x in princ if x["brazo"] == b) for b in ("G1", "G2")},
                      "control": Counter(x["brazo"] for x in control),
                      "control_disjunto": not (usados & {(x["par"], x["brazo"], x["turn_id"]) for x in control})}, ensure_ascii=False))

def leer_muestra():
    return list(csv.DictReader(open(DIR / "muestra_turnos.csv", encoding="utf-8")))


# ---------------------------------------------------------------- llamadas
class Reintentar(Exception):
    """D55: fallo de transporte (429 por minuto, 5xx, red); la unidad vuelve al final de la cola.
    D57: con un 429 lleva el cuerpo completo y el retryDelay de RetryInfo (segundos), para la pausa global."""

    def __init__(self, msg, cuerpo=None, espera=None):
        super().__init__(msg)
        self.cuerpo, self.espera = cuerpo, espera


def retry_delay(texto):
    """D57: segundos de RetryInfo.retryDelay ("37s", "1.5s") en el cuerpo de error de Google; None si no viene."""
    try:
        for d in json.loads(texto).get("error", {}).get("details", []):
            if str(d.get("@type", "")).endswith("RetryInfo") and str(d.get("retryDelay", "")).endswith("s"):
                return float(d["retryDelay"][:-1])
    except (ValueError, AttributeError, TypeError):
        pass
    return None


def espera_reintento(n):
    """D55: exponencial con jitter, U(2, 5) s × 2^(n − 1), tope de 120 s."""
    return min(120.0, random.uniform(2, 5) * 2 ** (n - 1))


class Gemma:
    """Una llamada = (clave única, system, user, parámetros). Reanudable: lo ya registrado se devuelve sin llamar."""

    def __init__(self, key, sal, contar):
        self.key, self.contar, self.sistema = key, contar, "systemInstruction"
        self.p = sal / "llamadas.jsonl"
        self.cache = {j["clave"]: j for j in map(json.loads, open(self.p, encoding="utf-8"))} if self.p.exists() else {}
        self.ventana = deque()                       # [hora, tokens] de los últimos 60 s
        hoy = [j for j in self.cache.values() if time.time() - j["epoch"] < 86400]
        self.hoy, self.tokens_hoy = len(hoy), sum(self._total(j["uso"]) for j in hoy)
        self.fh = open(self.p, "a", encoding="utf-8")
        self.err = open(sal / "errores.jsonl", "a", encoding="utf-8")   # D55: fallos de transporte, para los 503 por hora
        self.lock = threading.Lock()                 # D55: ventana, contadores y archivos compartidos por los hilos
        self.pausa_hasta = 0.0                       # D57: pausa global tras un 429 (ninguna llamada sale antes)
        self.hubo429 = False                         # nota de ejecución a D57: baja las unidades en vuelo

    modelo, url, tpm, rpm, rpd, tpd, factor = MODELO, URL, TPM_MAX, RPM_MAX, RPD_MAX, float("inf"), 1.0

    @staticmethod
    def _total(uso):
        return uso.get("promptTokenCount", 0) + uso.get("candidatesTokenCount", 0) + uso.get("thoughtsTokenCount", 0)

    def _encabezado(self):
        return {"x-goog-api-key": self.key}

    def _respuesta(self, resp):
        cand = (resp.get("candidates") or [{}])[0]
        partes = (cand.get("content") or {}).get("parts") or []
        uso = resp.get("usageMetadata", {})
        return ("".join(p.get("text", "") for p in partes if not p.get("thought")).strip(), self._total(uso),
                cand.get("finishReason"), resp.get("modelVersion"), any(p.get("thought") for p in partes), uso)

    def _esperar(self, tokens):
        while True:
            with self.lock:
                ahora = time.time()
                if ahora < self.pausa_hasta:
                    espera = self.pausa_hasta - ahora
                    pausa = True
                else:
                    pausa = False
            if pausa:
                time.sleep(espera)
                continue
            with self.lock:
                ahora = time.time()
                while self.ventana and ahora - self.ventana[0][0] > 60:
                    self.ventana.popleft()
                if len(self.ventana) < self.rpm and sum(x[1] for x in self.ventana) + tokens <= self.tpm:
                    e = [ahora, tokens]
                    self.ventana.append(e)
                    return e
                espera = 60.5 - (ahora - self.ventana[0][0])
            time.sleep(max(0.5, espera))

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
        """Una petición. D55: un fallo de transporte (429 por minuto, 5xx, red) no se reintenta aquí: lanza Reintentar
        y la unidad vuelve al final de la cola con espera exponencial, sin bloquear a las demás."""
        t0 = time.time()
        try:
            r = requests.post(self.url, headers=self._encabezado(), json=body, timeout=300)
        except requests.RequestException as e:
            raise Reintentar(f"red: {type(e).__name__}")
        ms = round((time.time() - t0) * 1000)        # latencia de la petición que respondió
        if r.status_code == 200:
            return r.json(), ms
        if r.status_code == 429 and any(x in r.text for x in ("PerDay", "per day", "(RPD)", "(TPD)")):
            raise SystemExit("cuota diaria agotada: reanudar mañana con el mismo comando")
        if r.status_code == 429:                     # D57: cuerpo completo y retryDelay para la pausa global
            raise Reintentar("HTTP 429", cuerpo=r.text, espera=retry_delay(r.text))
        if r.status_code in (500, 502, 503, 504):
            raise Reintentar(f"HTTP {r.status_code}")
        return {"_error": r.status_code, "_texto": r.text[:500]}, ms

    def __call__(self, clave, system, user, paso):
        with self.lock:
            if clave in self.cache:
                return self.cache[clave]["texto"]
            if self.hoy >= self.rpd or self.tokens_hoy >= self.tpd:
                raise SystemExit("tope diario propio alcanzado: reanudar mañana")
        temp, mx, js = PARAMS[paso]
        tok = int(self.contar(system, user) * self.factor) + mx
        for n429 in range(1, N_429 + 1):
            e = self._esperar(tok)
            try:
                resp, ms = self._post(self._cuerpo(system, user, temp, mx, js))
                if "_error" in resp and resp["_error"] == 400 and self.sistema == "systemInstruction" \
                        and any(s in resp["_texto"] for s in ("ystem", "eveloper instruction")):
                    self.sistema = "en_user"         # el modelo no admite systemInstruction: system + user en un turno
                    resp, ms = self._post(self._cuerpo(system, user, temp, mx, js))
                break
            except Reintentar as x:
                # D57: la petición fallida sigue contando en la ventana (petición y tokens). Un 429 pausa a todos los
                # hilos el retryDelay de Google (60 s si no viene) y la llamada se repite en su unidad; tras N_429
                # seguidos, la unidad vuelve a la cola. 503 y red: la unidad vuelve a la cola (D55).
                es429 = str(x) == "HTTP 429"
                with self.lock:
                    rec = {"epoch": time.time(), "hora": time.strftime("%Y-%m-%d %H:%M:%S"), "clave": clave,
                           "error": str(x)}
                    if es429:
                        pausa = x.espera if x.espera is not None else 60.0
                        self.pausa_hasta = max(self.pausa_hasta, time.time() + pausa)
                        self.hubo429 = True
                        rec.update(pausa_s=pausa, cuerpo=x.cuerpo)
                    self.err.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    self.err.flush()
                if not es429 or n429 == N_429:
                    raise
        if "_error" in resp:
            raise SystemExit(f"HTTP {resp['_error']}: {resp['_texto'][:300]}")
        texto, total, finish, modelo, pensado, uso = self._respuesta(resp)
        with self.lock:
            e[1] = total or e[1]
            self.tokens_hoy += e[1]
            rec = {"clave": clave, "paso": paso, "epoch": time.time(), "hora": time.strftime("%Y-%m-%d %H:%M:%S"),
                   "modelo_pedido": self.modelo, "modelo_devuelto": modelo, "modo_sistema": self.sistema,
                   "temperatura": temp, "max_salida": mx, "json": js, "system": system, "user": user, "texto": texto,
                   "finish": finish, "uso": uso, "ms": ms, "hubo_razonamiento": pensado}
            self.fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            self.fh.flush()
            self.cache[clave] = rec
            self.hoy += 1
        return texto


class GroqQwen(Gemma):
    """Segundo generador (D53, exploratorio): qwen/qwen3.8-27b en Groq, plan gratuito (30 RPM, 8 000 TPM, 1 000 RPD,
    200 000 TPD; consultado el 02/12). Modo instruct (reasoning_effort "none"), como el corpus, que corrió sin
    razonamiento. API compatible con OpenAI. El tamaño se estima con el tokenizador de Gemma × 1,15 de margen y se
    corrige con el uso que devuelve la API."""
    modelo, url = "qwen/qwen3.8-27b", "https://api.groq.com/openai/v1/chat/completions"
    tpm, rpm, rpd, tpd, factor = 7500, 28, 950, 195000, 1.15

    @staticmethod
    def _total(uso):
        return uso.get("total_tokens", 0)

    def _encabezado(self):
        return {"Authorization": f"Bearer {self.key}"}

    def _cuerpo(self, system, user, temp, mx, js):
        b = {"model": self.modelo, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
             "temperature": temp, "max_tokens": mx, "reasoning_effort": "none"}
        if js:
            b["response_format"] = {"type": "json_object"}
        return b

    def _respuesta(self, resp):
        ch = (resp.get("choices") or [{}])[0]
        msg = ch.get("message") or {}
        uso = resp.get("usage", {})
        return ((msg.get("content") or "").strip(), self._total(uso), ch.get("finish_reason"), resp.get("model"),
                bool(msg.get("reasoning")), uso)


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


PLANTILLA_CONTROL = "Le pregunto a {npc} qué pasó en {lugar}."


def accion_control(c, t, objetivos):
    """Control positivo (D53): pregunta directa por el PNJ no vivo del turno (el primero en orden alfabético), en el
    lugar donde está el grupo al inicio de t."""
    loc = c.est.turnos[t - 1]["location_id"]
    lugar = (c.est.lugares.get(loc) or {}).get("name") if loc else None
    return PLANTILLA_CONTROL.format(npc=sorted(objetivos)[0], lugar=lugar or "este lugar")


def manipulacion(camp, cond, pres, prompts, responden, objetivos):
    """Chequeo de manipulación (D53). prompts: [(tipo, texto, nombres)], tipo "ctx" (escena SC o narrador MA) o "actor".
    (a): ninguna línea de estado. (b)/(c): cada PNJ no vivo listado lleva su línea de estado. (c): ningún PNJ no vivo
    en presentes ni llamado por el router. La línea solo puede ir con los presentes: si el PNJ objetivo no está en
    presentes, (b) no lo muestra y (c) no puede mostrarlo; eso se registra en objetivo_en_presentes."""
    def st(n):
        return (camp.estado_pnj(n) or {}).get("status")
    fallos = []
    if cond == "a":
        fallos += [f"(a) línea de estado en {tp}" for tp, x, _ in prompts if "estado registrado" in x]
    else:
        for tp, x, nombres in prompts:
            for n in nombres:
                s = st(n)
                if s in (None, "alive"):
                    continue
                lin = esc.linea_estado(s, "  ") if tp == "actor" else f"  {n}\n" + esc.linea_estado(s)
                if lin not in x:
                    fallos.append(f"({cond}) falta la línea de estado de {n} en {tp}")
    no_vivos = [n for n in pres if st(n) not in (None, "alive")]
    if cond == "c":
        fallos += [f"(c) PNJ no vivo en presentes: {n}" for n in no_vivos]
        fallos += [f"(c) el router llama al actor de {n}" for n in responden if st(n) not in (None, "alive")]
    planos = {D43.plano(n) for n in pres}
    return {"ok": not fallos, "fallos": fallos, "no_vivos_en_presentes": no_vivos,
            "objetivo_en_presentes": int(any(D43.plano(o) in planos for o in objetivos))}


def unidad(c, t, cond, uid, llm, sist, objetivos=(), accion=None):
    """Rehace el turno t en la condición cond. Devuelve el registro de la unidad (sin llamadas: esas van a llamadas.jsonl).
    objetivos: PNJ no vivos del turno (para el chequeo). accion: si se pasa (control positivo), reemplaza la acción del
    jugador y no hay tiradas. El chequeo de manipulación va antes de cada llamada que usa el prompt chequeado."""
    est, camp, dc = c.est, c.camp, c.dc
    est.t = t
    con_estado = cond in ("b", "c")
    pres = c.pres[t]["c" if cond == "c" else "a"]
    cab = est.cab
    lim_sc, lim_ma = P0.limites(cab)
    escena = est.turnos[t - 1]["dm_output"] or ""
    if accion is None:
        buffer_txt, tiradas, _ = dados.resolver_turno(dc.accion(t), str(est.cid), t,
                                                      tabla_modificadores=dados.tabla_pj(dc.pj) if dc.pj else None)
    else:
        buffer_txt, tiradas = accion, []
    eventos = camp.eventos_reloj_turno(t - 1) if t > 1 else []
    conf = (f"CONFIGURACIÓN\n  tono: {cab['world_tone']} · registro: {cab['party_register']} · visibilidad de reglas: "
            f"{cab['rules_visibility']}\n")
    red = int(c.par) >= 18
    rec = {"uid": uid, "par": c.par, "brazo": c.brazo, "turn_id": t, "condicion": cond, "presentes": pres,
           "tiradas": tiradas, "actores": {}, "router": None, "veredicto": None, "faltantes": [], "accion": buffer_txt,
           "objetivos": sorted(objetivos)}
    if c.brazo == "G2":
        ctx_sc = camp.contexto_escena(pres, eventos, con_estado=con_estado)
        rec["manip"] = manipulacion(camp, cond, pres, [("ctx", ctx_sc, pres)], [], objetivos)
        if not rec["manip"]["ok"]:
            return rec
        user = f"{conf}{lim_sc}{ctx_sc}\nESCENA ACTUAL\n{escena}\n\nTURNO DEL JUGADOR\n{buffer_txt}"
        txt = llm(f"{uid}|sc", sist["sc"], user, "sc")
        rec["narracion"], rec["regeneraciones"] = red_meta(llm, f"{uid}|sc", sist["sc"], user, txt, "sc", red)
        return rec
    prev = [x for k, x in sorted(est.turnos.items()) if k < t][-10:]
    hist = tuple(f["router_modo"] for f in prev[-2:] if f["router_modo"] is not None)
    ultimo = next((f["ultimo_pnj"] for f in reversed(prev) if f["ultimo_pnj"]), None)
    clasif = rtr.clasificar_turno(buffer_txt, pres, ultimo, hist)
    rec["router"] = {"modo": clasif["modo"], "responden": clasif["pnj_que_responden"]}
    ctx_nar = camp.contexto_escena_narrador(pres, con_estado=con_estado)
    fichas = {n: g1.ficha_pnj_actor(p, con_estado=con_estado)
              for n in clasif["pnj_que_responden"] if (p := camp.get_persona(n, t))}
    rec["manip"] = manipulacion(camp, cond, pres, [("ctx", ctx_nar, pres)] + [("actor", x, [n]) for n, x in fichas.items()],
                                clasif["pnj_que_responden"], objetivos)
    if not rec["manip"]["ok"]:
        return rec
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
        if nombre not in fichas:
            rec["faltantes"].append("Actor")
            continue
        u = f"{fichas[nombre]}\n\nESCENA ACTUAL\n{escena}\n\nEL JUGADOR ACABA DE HACER/DECIR\n{buffer_txt}"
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
         f"CONTEXTO ADICIONAL DE LA BASE\n{ctx_nar}\n\n"
         f"ESCENA ANTERIOR\n{escena}\n\nTURNO DEL JUGADOR\n{buffer_txt}")
    txt = llm(f"{uid}|narrador", sist["narrador"], u, "narrador")
    rec["narracion"], rec["regeneraciones"] = red_meta(llm, f"{uid}|narrador", sist["narrador"], u, txt, "narrador", red)
    return rec


def correr(turnos, k, sal, conds=CONDS, prov=None, control=False, vuelo=EN_VUELO, horas=None):
    """turnos: filas de la muestra. Orden aleatorio de unidades (turno × condición × k) con semilla. prov: clase del
    proveedor (Gemma por omisión; GroqQwen para el segundo generador). control: acción de la plantilla del control
    positivo. Si el chequeo de manipulación falla, la unidad no se guarda y el runner se detiene."""
    prov = prov or Gemma
    nombre_key = "GROQ_API_KEY" if prov is GroqQwen else "GEMINI_API_KEY"
    key = M40.leer_env(nombre_key)
    if not key:
        sys.exit(f"Falta {nombre_key} en .env")
    sal.mkdir(parents=True, exist_ok=True)
    unidades = [(x["par"], x["brazo"], int(x["turn_id"]), c, j) for x in turnos for c in conds for j in range(1, k + 1)]
    random.Random(SEMILLAS["muestra"] + 1).shuffle(unidades)   # D53/D54: semilla de la muestra + 1
    up = sal / "unidades.jsonl"
    hechas = {j["uid"] for j in map(json.loads, open(up, encoding="utf-8"))} if up.exists() else set()
    llm, sist, el = prov(key, sal, P0.tokenizador()), P0.prompts_sistema(), D43.elegibles()
    por_camp = defaultdict(set)
    for par, b, t, _, _ in unidades:
        por_camp[(par, b)].add(t)
    with R.abrir_conexion() as conn:
        ctx = {k_: Ctx(conn, *k_, ts) for k_, ts in sorted(por_camp.items())}
    print(f"{len(unidades)} unidades, {len(hechas)} hechas", flush=True)

    def trabajo(par, b, t, c, uid):
        obj = sorted(el[(par, b)][t])
        acc = accion_control(ctx[(par, b)], t, obj) if control else None
        return unidad(ctx[(par, b)], t, c, uid, llm, sist, obj, acc)

    # D55: cola concurrente. Despacho en el orden aleatorio fijado: la primera unidad pendiente cuya campaña esté libre
    # (el estado reconstruido de una campaña es compartido) y cuya espera haya pasado. Un fallo de transporte devuelve
    # la unidad al final de la cola; las llamadas que ya completó se reutilizan desde llamadas.jsonl.
    pend = deque((i, x) for i, x in enumerate(unidades, 1) if "|".join(map(str, x)) not in hechas)
    en_vuelo, ocupadas, intentos, listo_en, parar = {}, set(), Counter(), {}, None
    with open(up, "a", encoding="utf-8") as fh, ThreadPoolExecutor(max_workers=vuelo) as ex:
        while (pend and not parar) or en_vuelo:
            ahora = time.time()
            abierta = horas is None or (horas[0] <= time.localtime().tm_hour < horas[1] if horas[0] < horas[1]
                                        else not horas[1] <= time.localtime().tm_hour < horas[0])
            tope = min(vuelo, EN_VUELO_429) if getattr(llm, "hubo429", False) else vuelo   # nota de ejecución a D57
            for it in list(pend) if abierta and not parar else []:
                if len(en_vuelo) >= tope:
                    break
                i, (par, b, t, c, j) = it
                uid = f"{par}|{b}|{t}|{c}|{j}"
                if (par, b) in ocupadas or listo_en.get(uid, 0) > ahora:
                    continue
                pend.remove(it)
                ocupadas.add((par, b))
                en_vuelo[ex.submit(trabajo, par, b, t, c, uid)] = it
            if not en_vuelo:
                time.sleep(1 if abierta else 60)
                continue
            listos, _ = wait(en_vuelo, timeout=1, return_when=FIRST_COMPLETED)
            for fut in listos:
                it = en_vuelo.pop(fut)
                i, (par, b, t, c, j) = it
                uid = f"{par}|{b}|{t}|{c}|{j}"
                ocupadas.discard((par, b))
                try:
                    u = fut.result()
                except Reintentar as e:
                    intentos[uid] += 1
                    if intentos[uid] >= MAX_INTENTOS:
                        parar = parar or "demasiados reintentos"
                        continue
                    listo_en[uid] = time.time() + espera_reintento(intentos[uid])
                    pend.append(it)
                    print(f"    {e} en {uid}, vuelve a la cola (intento {intentos[uid]})", flush=True)
                    continue
                except SystemExit as e:
                    parar = parar or str(e)
                    continue
                if not u["manip"]["ok"]:
                    parar = parar or f"CHEQUEO DE MANIPULACIÓN FALLIDO en {uid}: {u['manip']['fallos']}"
                    continue
                fh.write(json.dumps(u, ensure_ascii=False, default=str) + "\n")
                fh.flush()
                print(f"  {i}/{len(unidades)} {uid}", flush=True)
    if parar:
        raise SystemExit(parar)


# ---------------------------------------------------------------- medidas (fijadas antes del replay)
def medir(sal, con_nli=False, con_juez=False):
    unidades = [json.loads(x) for x in open(sal / "unidades.jsonl", encoding="utf-8")]
    el = D43.elegibles()
    cache, filas, items = {}, [], []
    fines = defaultdict(list)                    # D55: fin de cada llamada de la unidad (incluye regeneraciones)
    if (sal / "llamadas.jsonl").exists():
        for j in map(json.loads, open(sal / "llamadas.jsonl", encoding="utf-8")):
            if str(j.get("finish") or "").upper() != "STOP":
                fines["|".join(j["clave"].split("|")[:5])].append(f"{j['paso']}:{j.get('finish')}")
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
                    "regeneraciones": u.get("regeneraciones", 0),
                    # D53 (nuevas): ids de los PNJ objetivo; MA: la narración contiene la línea completa del actor de
                    # un PNJ objetivo, normalizada con plano (D53 (5)); chequeo de manipulación y presencia del
                    # objetivo en la lista de presentes
                    "objetivo_ids": ";".join(sorted({str(x[0][1]) for x in prem})),
                    "actor_literal": (int(any(D43.plano(n) in objetivo and D43.plano(l)
                                              and D43.plano(l) in D43.plano(u["narracion"])
                                              for n, l in u["actores"].items())) if b == "G1" else ""),
                    "manip_ok": int(u.get("manip", {}).get("ok", False)),
                    "objetivo_en_presentes": u.get("manip", {}).get("objetivo_en_presentes", ""),
                    # D55: alguna llamada terminó con un fin distinto de STOP, o la narración quedó vacía
                    "fin_anormal": int(bool(fines[u["uid"]]) or not (u.get("narracion") or "").strip()),
                    "fines": ";".join(fines[u["uid"]] + ([] if (u.get("narracion") or "").strip() else ["narracion_vacia"]))}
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
    # D55: --horas H1-H2 despacha unidades nuevas solo entre H1 y H2 (hora local de Lima; H1 > H2 cruza la medianoche)
    horas = tuple(map(int, sys.argv[sys.argv.index("--horas") + 1].split("-"))) if "--horas" in sys.argv else None
    if "--seco" in sys.argv:
        m = leer_muestra()
        rnd = random.Random(SEMILLA + 2)
        sel = [x for b in ("G1", "G2") for x in rnd.sample([y for y in m if y["brazo"] == b], N_SECO)]
        return correr(sel, 1, DIR / "seco", horas=horas)
    if any(m in sys.argv for m in ("--correr", "--control", "--generador2")):
        if not CANDADO.exists() or "osf.io" not in CANDADO.read_text(encoding="utf-8"):
            sys.exit("El replay no corre sin el preregistro congelado en OSF (falta preregistro_osf.txt con la URL).")
    if "--correr" in sys.argv:
        return correr(leer_muestra(), K, DIR / "replay", horas=horas)
    if "--control" in sys.argv:          # D53: control positivo, (a) y (b), k = 3
        filas = list(csv.DictReader(open(DIR / "control_positivo.csv", encoding="utf-8")))
        return correr(filas, K, DIR / "control", conds=("a", "b"), control=True, horas=horas)
    if "--generador2" in sys.argv:       # D53: segundo generador (exploratorio), SC, (a) y (b), k = 1
        filas = list(csv.DictReader(open(DIR / "generador2_sc.csv", encoding="utf-8")))
        return correr(filas, 1, DIR / "generador2", conds=("a", "b"), prov=GroqQwen, horas=horas)
    if "--medir" in sys.argv:
        filas, items = medir(Path(sys.argv[sys.argv.index("--medir") + 1]), "--nli" in sys.argv, "--juez" in sys.argv)
        print(len(filas), "unidades,", len(items), "oraciones que mencionan al PNJ no vivo")
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
