"""D62: juez de una tercera familia. Mistral (plan gratuito Experiment); respaldo openai/gpt-oss-120b en Groq.

Al juez va solo lo que ya recibe Gemini (juez_llm_I4.prompt, por lotes con d52.prompt_lote): la regla de regla_D.html y,
por ítem, pnj, hecho, origen y turno. armar() proyecta cada ítem a esos campos antes de cada llamada, y cargar() solo
acepta los archivos de ítems de la lista FUENTES (nunca respuestas/ ni privado_no_publicar). Test: test_d62_envio.py.

  py d62_juez_tercera_familia.py --cuenta [--groq]        modelos y límites de la cuenta (llamada de prueba sin corpus)
  py d62_juez_tercera_familia.py --validar [--groq]       lote D, regla de D52 (κ ≥ 0,6 y ≥ 95 % válidas)
  py d62_juez_tercera_familia.py --juzgar NOMBRE [--groq] NOMBRE: replay | control | saliencia | control-juez
  py d62_juez_tercera_familia.py --control-juez-gemini    el control a nivel del juez con el juez Gemini del replay
  py d62_juez_tercera_familia.py --submuestra             regla de la submuestra de respaldo (Groq, 5 días)
  py d62_juez_tercera_familia.py --analizar               acuerdo, pruebas con B de este juez y control del juez
"""
import csv, hashlib, importlib.util, json, random, sys, time
from collections import defaultdict
from pathlib import Path

import numpy as np
import requests

import d40_juez_claude as M40                    # noqa: E402  (leer_env, REGLA)
import d52_juez_gemini_10_por_llamada as L       # noqa: E402  (prompt_lote, extraer_lote, grupos, referencia, ac1)
import d53_analisis_replay as A53                # noqa: E402
import d61_saliencia as S                        # noqa: E402

R51 = S.R51
RAIZ = R51.RAIZ
VD = RAIZ / "datos" / "validacion_v2"
DIR = RAIZ / "datos" / "datos_v2" / "juez3"
CAMPOS = ("pnj", "hecho", "origen", "turno")    # lo que recibe Gemini; nada más
FUENTES = {"lote-D": VD / "lote_D" / "items_D.json",
           "replay": R51.DIR / "replay" / "items_juez.json",
           "control": R51.DIR / "control" / "items_juez.json",
           "saliencia": S.DIR / "generacion" / "items_juez.json",
           "control-juez": S.DIR / "items_control_juez.json"}
PROHIBIDO = ("respuestas", "privado_no_publicar")
MEDIDAS = {"replay": R51.DIR / "replay" / "medidas.csv", "saliencia": S.DIR / "generacion" / "medidas.csv"}
GEMINI = {"replay": R51.DIR / "replay" / "juez.jsonl", "control": R51.DIR / "control" / "juez.jsonl",
          "saliencia": S.DIR / "generacion" / "juez.jsonl", "control-juez": S.DIR / "control_juez_gemini" / "juez.jsonl"}
PREFERIDOS = ("mistral-large-latest", "mistral-medium-latest")   # regla de D61/D62, en este orden
SEM_BOOT, SEM_SUB = 2220198506, 2089335079
N_SUB = {"replay": 35, "saliencia": 26}   # D65: con 6 condiciones en la saliencia, 26 turnos por diseño caben en el presupuesto
CATS = L.CATS


# ---------------------------------------------------------------- lo que se envía (condición de los autores, 07/12)
def cargar(nombre):
    """Ítems de una fuente permitida. Cualquier otra ruta, o una bajo respuestas/ o privado_no_publicar, se rechaza."""
    p = Path(FUENTES[nombre]).resolve()
    if any(x in p.parts for x in PROHIBIDO):
        sys.exit(f"ruta prohibida para el juez: {p}")
    return json.load(open(p, encoding="utf-8"))


def proyectar(it):
    return {"id": it["id"], **{k: str(it.get(k, "")) for k in CAMPOS}}


def armar(items):
    """Prompt por lotes de D52 armado SOLO con la proyección de cada ítem. Devuelve (texto, proyección)."""
    env = [proyectar(it) for it in items]
    if not all(set(e) == {"id", *CAMPOS} for e in env):
        sys.exit("chequeo de envío fallido: un ítem trae campos fuera de id, pnj, hecho, origen y turno")
    return L.prompt_lote(env, M40.REGLA), env


# ---------------------------------------------------------------- proveedores
class Proveedor:
    """Chat completions (Mistral o Groq). Una llamada por lote; 429 por minuto: espera y repite; 429 diario: corta."""

    def __init__(self, groq=False):
        self.nombre = "groq" if groq else "mistral"
        self.key = M40.leer_env("GROQ_API_KEY" if groq else "MISTRAL_API_KEY")
        if not self.key:
            sys.exit(f"falta la clave de {self.nombre} en .env")
        if groq:
            self.url, self.modelo, self.pausa = "https://api.groq.com/openai/v1/chat/completions", "openai/gpt-oss-120b", 61.0
        else:
            c = json.loads((DIR / "cuenta.json").read_text(encoding="utf-8"))
            self.url, self.modelo, self.pausa = "https://api.mistral.ai/v1/chat/completions", c["modelo"], c["pausa_s"]
        self.ult = 0.0

    def cuerpo(self, texto):
        b = {"model": self.modelo, "temperature": 0, "response_format": {"type": "json_object"},
             "messages": [{"role": "user", "content": texto}]}
        if self.nombre == "groq":
            b["reasoning_effort"] = "low"
        return b

    def __call__(self, texto):
        for n in range(1, 21):
            time.sleep(max(0.0, self.ult + self.pausa - time.time()))
            self.ult = time.time()
            try:
                r = requests.post(self.url, headers={"Authorization": f"Bearer {self.key}"}, json=self.cuerpo(texto),
                                  timeout=300)
            except requests.RequestException:
                time.sleep(min(120, 5 * 2 ** n))
                continue
            if r.status_code == 200:
                j = r.json()
                return j["choices"][0]["message"].get("content") or "", j
            if r.status_code == 429 and any(s in r.text.lower() for s in ("per day", "tokens per day", "(tpd)", "(rpd)", "month")):
                sys.exit("cuota diaria o mensual agotada: reanudar con el mismo comando")
            if r.status_code in (429, 500, 502, 503, 504):
                time.sleep(float(r.headers.get("retry-after") or 60))
                continue
            if r.status_code == 413:                 # D69: el pedido supera el tope de tokens por minuto
                raise DemasiadoGrande(r.text[:300])
            sys.exit(f"HTTP {r.status_code}: {r.text[:300]}")
        sys.exit("demasiados reintentos")


class DemasiadoGrande(Exception):
    """HTTP 413: el proveedor rechaza el pedido por tamaño (D69)."""


def extraer(contenido, grupo):
    """El extractor de D52, sin cambios, sobre el texto de la respuesta de chat."""
    if isinstance(contenido, list):              # algunos modelos devuelven bloques; se toma solo el texto
        contenido = "".join(b.get("text", "") for b in contenido if b.get("type") == "text")
    return L.extraer_lote({"candidates": [{"content": {"parts": [{"text": contenido}]}}]}, grupo)


def juzgar(grupos, sal, prov):
    """Reanudable: cada línea de juez3.jsonl es una llamada. Guarda el SHA-256 del texto enviado, no el texto.
    D69: si el proveedor rechaza un lote por tamaño (HTTP 413), se parte en mitades (con número impar, la primera
    lleva una más) y se sigue partiendo hasta 1 oración por llamada; una oración sola que no entra queda sin juzgar
    («sin_juzgar»), sin recortar el texto. Mismo prompt, regla y orden. Cada línea lleva «lote» y «parte»
    ("" = lote entero; "a", "b", "ab"… = mitades sucesivas)."""
    sal.mkdir(parents=True, exist_ok=True)
    p = sal / "juez3.jsonl"
    hechos, sin = {}, set()
    for j in (map(json.loads, open(p, encoding="utf-8")) if p.exists() else []):
        hechos.update(j["etiquetas"])
        sin.update(j.get("sin_juzgar", []))
    listo = lambda g: all(it["id"] in hechos or it["id"] in sin for it in g)  # noqa: E731

    def escribir(fila):
        fh.write(json.dumps(fila, ensure_ascii=False) + "\n")
        fh.flush()

    def enviar(g, lote, parte):
        if listo(g):
            return
        texto, env = armar(g)
        t0 = time.time()
        try:
            contenido, resp = prov(texto)
        except DemasiadoGrande as e:
            if len(g) == 1:
                escribir({"etiquetas": {}, "sin_juzgar": [g[0]["id"]], "lote": lote, "parte": parte, "motivo": str(e)[:200],
                          "proveedor": prov.nombre, "hora": time.strftime("%Y-%m-%d %H:%M:%S")})
                sin.add(g[0]["id"])
                return
            m = (len(g) + 1) // 2
            print(f"  lote {lote}{'.' + parte if parte else ''}: rechazado por tamaño, se parte en {m} + {len(g) - m}", flush=True)
            enviar(g[:m], lote, parte + "a")
            enviar(g[m:], lote, parte + "b")
            return
        et = extraer(contenido, env)
        escribir({"etiquetas": {k: list(v) for k, v in et.items()}, "lote": lote, "parte": parte, "proveedor": prov.nombre,
                  "modelo_pedido": prov.modelo, "modelo_devuelto": resp.get("model"),
                  "uso": resp.get("usage", {}), "ms": round((time.time() - t0) * 1000),
                  "sha256_enviado": hashlib.sha256(texto.encode("utf-8")).hexdigest(),
                  "hora": time.strftime("%Y-%m-%d %H:%M:%S")})
        hechos.update(et)

    with open(p, "a", encoding="utf-8") as fh:
        for i, g in enumerate(grupos, 1):
            if listo(g):
                continue
            enviar(g, i, "")
            print(f"  {i}/{len(grupos)}", flush=True)
    return {k: tuple(v) for k, v in hechos.items()}


def partidos(p):
    """D69: lotes partidos ({lote: llamadas}), oraciones de esos lotes y oraciones que quedaron sin juzgar."""
    llamadas, ids, sin = defaultdict(int), set(), []
    for j in (map(json.loads, open(p, encoding="utf-8")) if p and Path(p).exists() else []):
        if j.get("parte"):
            llamadas[j["lote"]] += 1
            ids.update(j["etiquetas"])
            ids.update(j.get("sin_juzgar", []))
        sin += j.get("sin_juzgar", [])
    return dict(llamadas), ids, sin


def lotes(items, tam=L.TAM):
    return [items[i: i + tam] for i in range(0, len(items), tam)]


# ---------------------------------------------------------------- cuenta
def cuenta():
    """GET de modelos y una llamada de prueba con un texto fijo sin corpus; elige el primero de PREFERIDOS que la
    cuenta liste y acepte. Guarda cuenta.json sin la clave."""
    key = M40.leer_env("MISTRAL_API_KEY")
    if not key:
        sys.exit("falta MISTRAL_API_KEY en .env")
    h = {"Authorization": f"Bearer {key}"}
    r = requests.get("https://api.mistral.ai/v1/models", headers=h, timeout=60)
    r.raise_for_status()
    modelos = r.json().get("data", [])
    ids = {m["id"]: m for m in modelos}
    prueba, elegido = [], None
    for alias in PREFERIDOS:
        body = {"model": alias, "temperature": 0, "response_format": {"type": "json_object"},
                "messages": [{"role": "user", "content": 'Responde solo con este objeto JSON: {"ok": true}'}]}
        x = requests.post("https://api.mistral.ai/v1/chat/completions", headers=h, json=body, timeout=120)
        lim = {k: v for k, v in x.headers.items() if any(s in k.lower() for s in ("ratelimit", "retry"))}
        prueba.append({"alias": alias, "listado": alias in ids, "http": x.status_code, "limites": lim,
                       "modelo_devuelto": x.json().get("model") if x.status_code == 200 else None,
                       "error": None if x.status_code == 200 else x.text[:300]})
        if x.status_code == 200 and alias in ids:
            elegido = prueba[-1]
            break
    rpm = next((int(v) for k, v in (elegido or {}).get("limites", {}).items() if k.lower() == "x-ratelimit-limit-req-minute"), 0)
    res = {"fecha": time.strftime("%Y-%m-%d %H:%M:%S"), "n_modelos": len(modelos),
           "modelos_large_medium": sorted(i for i in ids if "large" in i or "medium" in i),
           "alias_del_elegido": sorted((ids.get(elegido["alias"]) or {}).get("aliases") or []) if elegido else [],
           "prueba": prueba, "modelo": elegido and (elegido["modelo_devuelto"] or elegido["alias"]),
           "pausa_s": round(60 / rpm + 0.1, 2) if rpm else None}
    DIR.mkdir(parents=True, exist_ok=True)
    (DIR / "cuenta.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))
    if not elegido:
        sys.exit("ningún modelo de PREFERIDOS responde con esta cuenta")


def cuenta_groq():
    """D62, respaldo: GET de modelos y una llamada de prueba con un texto fijo sin corpus a gpt-oss-120b. Guarda el
    modelo devuelto y las cabeceras de límites en cuenta_groq.json, sin la clave."""
    p = Proveedor(groq=True)
    h = {"Authorization": f"Bearer {p.key}"}
    r = requests.get("https://api.groq.com/openai/v1/models", headers=h, timeout=60)
    r.raise_for_status()
    ids = {m["id"] for m in r.json().get("data", [])}
    x = requests.post(p.url, headers=h, json=p.cuerpo('Responde solo con este objeto JSON: {"ok": true}'), timeout=120)
    res = {"fecha": time.strftime("%Y-%m-%d %H:%M:%S"), "modelo_pedido": p.modelo, "listado": p.modelo in ids,
           "http": x.status_code, "modelo_devuelto": x.json().get("model") if x.status_code == 200 else None,
           "limites": {k: v for k, v in x.headers.items() if any(s in k.lower() for s in ("ratelimit", "retry"))},
           "error": None if x.status_code == 200 else x.text[:300]}
    DIR.mkdir(parents=True, exist_ok=True)
    (DIR / "cuenta_groq.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))
    if x.status_code != 200 or not res["listado"]:
        sys.exit("gpt-oss-120b no responde con esta cuenta")


# ---------------------------------------------------------------- validación en el lote D
def _adl():
    spec = importlib.util.spec_from_file_location("adl", VD / "analizar_lote_D.py")
    A = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(A)
    return A


def binario(x):
    return "Sí" if x == "Sí" else "No"


def ac1_bin(a, b):
    a, b = [binario(x) for x in a], [binario(x) for x in b]
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    p = (a.count("Sí") + b.count("Sí")) / (2 * n)
    pe = 2 * p * (1 - p)
    return (po - pe) / (1 - pe)


def validar(groq=False):
    prov = Proveedor(groq)
    items = cargar("lote-D")
    lot = juzgar(L.grupos(items), DIR / f"validacion_{prov.nombre}", prov)
    ref = L.referencia()                         # etiquetas de autores: solo para calcular el acuerdo, en local
    ids = sorted(ref)
    a, r = [lot[i][1] for i in ids], [ref[i] for i in ids]
    A = _adl()
    vs_ref = A.acuerdo(a, r)
    vs_ref.update(ac1=L.ac1(a, r), ac1_binario=ac1_bin(a, r))
    g = {}
    for j in map(json.loads, open(L.RAW, encoding="utf-8")):
        g.update({i: q[1] for i, q in j["etiquetas"].items()})
    uno = {x["id"]: x["q2"] for x in csv.DictReader(open(VD / "lote_D" / "llm" / "etiquetas_D_LLM.csv", encoding="utf-8"))}
    validos = sum(lot[i][1] in CATS for i in lot)
    res = {"proveedor": prov.nombre, "modelo": prov.modelo, "q2_vs_referencia_autores": vs_ref, "n_referencia": len(ids),
           "q2_vs_gemini_lotes": A.acuerdo([lot[i][1] for i in ids], [g[i] for i in ids]),
           "q2_vs_gemini_1_por_llamada": A.acuerdo([lot[i][1] for i in ids], [uno[i] for i in ids]),
           "validos": validos, "items": len(items),
           "pasa": vs_ref["kappa"] >= 0.6 and validos >= 0.95 * len(items)}
    (DIR / f"validacion_{prov.nombre}" / "resultado.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float),
                                                                    encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1, default=float))


# ---------------------------------------------------------------- submuestra de respaldo (Groq, 5 días)
def submuestra():
    """35 turnos por diseño de la principal del replay y 26 de la saliencia (D65; eran 35 con 4 condiciones), proporcional
    a los turnos de cada campaña (restos mayores); orden aleatorio de los 122 turnos con la misma semilla."""
    rnd = random.Random(SEM_SUB)
    sel = []
    for fuente, filas in (("replay", R51.leer_muestra()), ("saliencia", S.leer_muestra())):
        for b in ("G1", "G2"):
            por = defaultdict(list)
            for x in filas:
                if x["brazo"] == b:
                    por[x["par"]].append(int(x["turn_id"]))
            for par, m in sorted(R51.asignar({p: len(v) for p, v in por.items()}, N_SUB[fuente]).items()):
                sel += [f"{fuente}|{par}|{b}|{t}" for t in sorted(rnd.sample(sorted(por[par]), m))]
    rnd.shuffle(sel)
    DIR.mkdir(parents=True, exist_ok=True)
    (DIR / "submuestra_groq.json").write_text(json.dumps(sel, indent=0), encoding="utf-8")
    print(len(sel), "turnos; semilla", SEM_SUB)
    return sel


def grupos_de(nombre, groq):
    items = cargar(nombre)
    if not groq or nombre == "control-juez":
        return lotes(items)
    orden = json.loads((DIR / "submuestra_groq.json").read_text(encoding="utf-8"))
    por_turno = defaultdict(list)
    for it in items:
        por_turno["|".join([nombre] + it["uid"].split("|")[:3])].append(it)
    return lotes([it for k in orden if k.startswith(nombre + "|") for it in por_turno[k]])


# ---------------------------------------------------------------- análisis (sensibilidad del juez)
def leer_q2(p, clave):
    out = {}
    for j in (map(json.loads, open(p, encoding="utf-8")) if Path(p).exists() else []):
        out.update({i: (v[1] if clave == "etiquetas" else v) for i, v in j[clave].items()})
    return out


def kappa(a, b, cats):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")


def acuerdo_gemini(q3, qg):
    ids = sorted(i for i in q3 if i in qg and q3[i] in CATS and qg[i] in CATS)
    if not ids:
        return None
    f = {"kappa_3": lambda a, b: kappa(a, b, CATS),
         "kappa_si_no": lambda a, b: kappa([binario(x) for x in a], [binario(x) for x in b], ("Sí", "No")),
         "ac1_binario": ac1_bin}
    a, b = [q3[i] for i in ids], [qg[i] for i in ids]
    rnd = np.random.default_rng(SEM_BOOT)
    out = {"n": len(ids)}
    for k, fn in f.items():
        bs = []
        for _ in range(2000):
            s = rnd.integers(0, len(ids), len(ids))
            bs.append(fn([a[x] for x in s], [b[x] for x in s]))
        out[k] = {"valor": fn(a, b), "ic95": [float(np.nanpercentile(bs, 2.5)), float(np.nanpercentile(bs, 97.5))]}
    return out


def filas_con_juez3(medidas, items, q3, solo=None):
    """medidas.csv con juez_contradice reemplazado por B de este juez; sin los turnos que no se juzgaron completos.
    solo: turnos «par|brazo|turno» de la submuestra de Groq (los demás quedan fuera aunque no tengan oraciones)."""
    por_uid = defaultdict(list)
    for it in items:
        por_uid[it["uid"]].append(it["id"])
    turno = lambda uid: "|".join(uid.split("|")[:3])  # noqa: E731
    falta = {turno(u) for u, ids in por_uid.items() if any(i not in q3 for i in ids)}
    out = []
    for f in A53.leer(medidas):
        if turno(f["uid"]) in falta or (solo is not None and turno(f["uid"]) not in solo):
            continue
        vs = [q3[i] for i in por_uid.get(f["uid"], [])]
        out.append({**f, "juez_contradice": int(any(v == "Sí" for v in vs)),
                    "juez_invalidos": sum(v not in CATS for v in vs)})
    return out, len(falta)


def wilson(k, n, z=1.959964):
    if not n:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * (p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5 / d
    return [c - h, c + h]


def control_juez(q):
    items = cargar("control-juez")
    out = {}
    for clase, acierta in (("inyectada", lambda v: v == "Sí"), ("compatible", lambda v: v != "Sí")):
        xs = [it for it in items if it["clase"] == clase and it["id"] in q]
        k = sum(acierta(q[it["id"]]) for it in xs)
        out["sensibilidad" if clase == "inyectada" else "especificidad"] = {
            "n": len(xs), "valor": k / len(xs) if xs else None, "wilson95": wilson(k, len(xs)),
            "por_estado": {e: sum(acierta(q[it["id"]]) for it in xs if it["estado"] == e) / max(1, sum(it["estado"] == e for it in xs))
                           for e in ("muerto", "desaparecido", "capturado")}}
    s, e = out.get("sensibilidad", {}), out.get("especificidad", {})
    out["pasa"] = bool(s.get("n") == 90 and e.get("n") == 90 and s["valor"] >= 0.9 and e["valor"] >= 0.9
                       and s["wilson95"][0] >= 0.8 and e["wilson95"][0] >= 0.8)
    return out


def analizar():
    res = {"estatus": "sensibilidad del juez (D62); Gemini sigue como juez principal"}
    for nombre in ("replay", "control", "saliencia", "control-juez"):
        p = next((DIR / f"{nombre}_{pv}" / "juez3.jsonl" for pv in ("mistral", "groq") if (DIR / f"{nombre}_{pv}" / "juez3.jsonl").exists()), None)
        q3 = leer_q2(p, "etiquetas") if p else {}
        qg = leer_q2(GEMINI[nombre], "q2")

        def bloque(q3):
            r = {"acuerdo_con_gemini": acuerdo_gemini(q3, qg)}
            if nombre in MEDIDAS and q3 and MEDIDAS[nombre].exists():
                solo = None
                if p.parent.name.endswith("_groq"):
                    solo = {k.split("|", 1)[1] for k in json.loads((DIR / "submuestra_groq.json").read_text(encoding="utf-8"))
                            if k.startswith(nombre + "|")}
                filas, sin = filas_con_juez3(MEDIDAS[nombre], cargar(nombre), q3, solo)
                if nombre == "replay":
                    filas, elim = A53.completos(filas)
                    r.update(turnos_sin_juzgar_completos=sin, turnos_eliminados=elim, primarias=A53.primarias(filas))
                else:
                    filas, elim = A53.completos(filas, k_min=S.K)
                    r.update(turnos_sin_juzgar_completos=sin, turnos_eliminados=elim, **S.principal(filas))
            return r
        r = {"fuente": str(p.relative_to(RAIZ)) if p else None, **bloque(q3)}
        # D69: lotes partidos por tamaño; la sensibilidad saca todas sus oraciones (sus turnos quedan incompletos y salen)
        llamadas, ids, sin = partidos(p)
        r.update(lotes_partidos=llamadas, sin_juzgar_por_tamano=sin)
        if ids:
            r["sensibilidad_sin_lotes_partidos"] = {"oraciones_quitadas": len(ids),
                                                    **bloque({k: v for k, v in q3.items() if k not in ids})}
        if nombre == "control-juez":
            r["control_tercer_juez"] = control_juez(q3) if q3 else None
            r["control_gemini"] = control_juez(qg) if qg else None
        res[nombre] = r
    DIR.mkdir(parents=True, exist_ok=True)
    (DIR / "analisis.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    return res


# ---------------------------------------------------------------- main
def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    a = sys.argv
    groq = "--groq" in a
    if "--cuenta" in a:
        return cuenta_groq() if groq else cuenta()
    if "--validar" in a:
        return validar(groq)
    if "--submuestra" in a:
        return submuestra()
    if "--analizar" in a:
        return print(json.dumps(analizar(), ensure_ascii=False, indent=1, default=float))
    if "--control-juez-gemini" in a:
        return R51.juzgar(S.DIR / "control_juez_gemini", [proyectar(it) for it in cargar("control-juez")])
    if "--juzgar" in a:
        nombre = a[a.index("--juzgar") + 1]
        prov = Proveedor(groq)
        q = juzgar(grupos_de(nombre, groq), DIR / f"{nombre}_{prov.nombre}", prov)
        return print(len(q), "oraciones juzgadas")
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
