"""
G-Eval (I1 coherencia, I2 arraigo) del plan v5 (§4) con el juez local Qwen3-30B-A3B-Instruct-2507 (llama.cpp b12110,
Vulkan, RX 9070 XT). Liu et al. (2023), EMNLP, doi:10.18653/v1/2023.emnlp-main.153.

Protocolo (lo que se conserva del original):
  - Prompt = instrucciones + criterio + pasos de evaluación generados por auto-CoT + entrada + «formulario» (§2).
  - Puntaje = Σ p(s)·s sobre s ∈ {1..5}, con p del PRIMER token de la respuesta del juez (Ec. 1; el servidor da las
    probabilidades directamente con n_probs, así que no hace falta muestrear n = 20 como con GPT-4).
  - D21 (16/11/2026): la etiqueta del formulario va como inicio de la respuesta del asistente (ver puntuar()).
  - D22 (16/11/2026): el auto-CoT también: «Pasos de evaluación:» va como inicio de la respuesta y la generación
    se corta en el primer separador «---» que pone el propio juez (ver autocot()).
Decisiones del plan: escala 1-5; auto-CoT UNA vez por criterio (se guarda y no se regenera); Spearman en el lote B.
Rúbricas: datos/validacion_v2/geval/rubricas_geval_v5.json (doble traducción reconciliada + adaptación declarada).

Modos (en este orden; cada uno se niega a correr si falta el anterior):
  --verificar     rúbricas completas (sin «POR_TRADUCIR») y servidor en http://127.0.0.1:8088
  --autocot       genera los pasos de evaluación de I1 e I2 (temperatura 0, semilla S1) -> geval/pasos_autocot.json y
                  su SHA-256; si ya existen, no los toca
  --sensibilidad  validación local (§4): 100 turnos de la partición de PRUEBA por perturbación, semilla
                  S_sens = 1093443518 («tesis-v5|sensibilidad-geval|20261106»):
                    I1: X1 = respuesta de otro turno de la misma campaña (|Δt| ≥ 50)
                    I2: P8 = narración de otro par (mismo brazo); X2 = acción de otro turno (|Δt| ≥ 50), misma respuesta
                  Criterio: δ de Cliff (perturbado frente a original) ≤ −0.33 y Wilcoxon exacto unilateral con Holm
                  dentro del instrumento < .05 -> geval_v5/sensibilidad.json
  --muestra       puntúa los 7 560 turnos de la muestra S1 con I1 e I2 (reanudable) -> geval_v5/puntajes.csv; escribe
                  v5_valores/I1.csv e I2.csv (bloque = media de sus 20 turnos; campaña = media de los 7 bloques, §3)
                  y sus copias del multiverso (multiverso/I1__qwen3.csv, I2__qwen3.csv)
Uso: PYTHONUTF8=1 <venv>/python experimento/scripts/reporte_v2/geval_v5.py --verificar | --autocot | --sensibilidad | --muestra
"""
import csv, hashlib, json, math, random, sys, time, urllib.request
from collections import defaultdict
from pathlib import Path
AQUI = Path(__file__).resolve().parent
for p in (AQUI, AQUI.parent / "instrumentos", AQUI.parent / "sensibilidad", AQUI.parent):
    sys.path.insert(0, str(p))
import recalcular_persona2 as R          # noqa: E402
import instrumentos_texto as IT          # noqa: E402
import estadistica_v5 as E               # noqa: E402

URL = "http://127.0.0.1:8088"
S1, S_SENS = 744834978, 1093443518
JUEZ = "Qwen3-30B-A3B-Instruct-2507-Q5_K_M (SHA-256 74cf6e52…3d68), llama.cpp b12110"
DIR_R = R.RAIZ / "datos" / "validacion_v2" / "geval"
DIR_D = R.RAIZ / "datos" / "datos_v2" / "geval_v5"
VAL = R.RAIZ / "datos" / "datos_v2" / "v5_valores"
MAX_PREVIO = 2500


# ------------------------------------------------------------------ servidor
def _post(ruta, cuerpo, timeout=300):
    req = urllib.request.Request(URL + ruta, data=json.dumps(cuerpo).encode(), headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read())


def servidor_ok():
    try:
        return json.loads(urllib.request.urlopen(URL + "/health", timeout=5).read()).get("status") == "ok"
    except Exception:
        return False


def chat(texto):
    return f"<|im_start|>user\n{texto}<|im_end|>\n<|im_start|>assistant\n"


def generar(texto, n=400):
    r = _post("/completion", {"prompt": chat(texto), "n_predict": n, "temperature": 0, "seed": S1, "cache_prompt": False})
    return r["content"].strip()


MASA_MIN = 0.9
AVISOS_MASA = []


def puntuar(texto):
    """(puntaje G-Eval, masa de probabilidad en 1-5, distribución) del primer token tras la etiqueta del formulario.

    D21 (16/11/2026): la etiqueta final del formulario («- Coherencia:» / «- Arraigo:») se pasa como INICIO de la
    respuesta del asistente, seguida de un espacio, y no dentro del mensaje del usuario. Es el equivalente, en formato de
    chat, del modo de completado del G-Eval original (el modelo continúa el formulario con el número). Sin esto, el juez
    abre su respuesta con «**» (markdown) y la masa en «1»-«5» del primer token es 0, con lo que todos los puntajes
    serían NaN (prueba técnica en la partición de desarrollo con rúbricas de relleno: masa 0 en 24/24; con la etiqueta
    como inicio de la respuesta, masa de 0.994 a 1.000 en 12/12). Si la masa de un juicio baja de MASA_MIN se registra
    un aviso (el puntaje se calcula igual, renormalizado sobre 1-5, como en el original)."""
    corte = texto.rfind("\n\n- ")
    base, etiqueta = (texto[:corte], texto[corte + 2:]) if corte >= 0 else (texto, "")
    r = _post("/completion", {"prompt": chat(base) + etiqueta + " ", "n_predict": 1, "temperature": 0, "seed": S1, "n_probs": 20,
                              "cache_prompt": True, "post_sampling_probs": False})
    top = r["completion_probabilities"][0].get("top_logprobs") or r["completion_probabilities"][0].get("probs")
    dist = defaultdict(float)
    for t in top:
        tok = (t.get("token") or t.get("tok_str") or "").strip()
        p = math.exp(t["logprob"]) if "logprob" in t else t.get("prob", 0.0)
        if tok in {"1", "2", "3", "4", "5"}:
            dist[int(tok)] += p
    z = sum(dist.values())
    if z < MASA_MIN:
        AVISOS_MASA.append(round(z, 4))
        print(f"AVISO D21: masa en 1-5 = {z:.4f} < {MASA_MIN} (juicio {len(AVISOS_MASA)} con masa baja)", flush=True)
    return (sum(s * p for s, p in dist.items()) / z if z else float("nan")), z, {k: round(v, 5) for k, v in sorted(dist.items())}


# ------------------------------------------------------------------ rúbricas y prompt
def rubricas():
    r = json.loads((DIR_R / "rubricas_geval_v5.json").read_text(encoding="utf-8"))
    faltan = [k for k, v in r["unidades"].items() if "POR_TRADUCIR" in v]
    if faltan:
        sys.exit(f"Rúbricas incompletas (faltan las unidades reconciliadas {faltan}). Primero la doble traducción.")
    return r


def criterio(rb, inst):
    u, a = rb["unidades"], rb["adaptacion"]
    if inst == "I1":
        return f"{a['I1_nombre']} (1-5): {u['U7']} {u['U8']} {a['I1_contexto']}"
    return f"{a['I2_nombre']} (1-5): {u['U9']} {a['I2_contexto']}"


def encabezado(rb, inst):
    u, a = rb["unidades"], rb["adaptacion"]
    return f"{u['U1_adaptada']}\n\n{u['U2_adaptada']}\n\n{u['U3']}\n\n{u['U4']}\n\n{criterio(rb, inst)}\n\n{a['nota_genero']}\n\n{u['U5']}\n\n"


def prompt(rb, pasos, inst, item):
    a = rb["adaptacion"]
    entrada = (f"{a['etiqueta_turno_anterior']}:\n{item['previo']}\n\n{a['etiqueta_accion']}:\n{item['accion']}\n\n"
               f"{a['etiqueta_tirada']}: {item['tirada'] or a['sin_tirada']}\n\n")
    if inst == "I2":
        entrada += f"{a['etiqueta_estado']}:\n{item['estado']}\n\n"
    entrada += f"{a['etiqueta_respuesta']}:\n{item['respuesta']}\n\n"
    nombre = a["I1_nombre"] if inst == "I1" else a["I2_nombre"]
    return encabezado(rb, inst) + pasos[inst] + "\n\n" + entrada + f"{rb['unidades']['U6']}\n\n- {nombre}:"


# ------------------------------------------------------------------ datos del turno
_CACHE = {}


def campana(conn, par, brazo):
    if (par, brazo) not in _CACHE:
        p = next(x for x in R._pares.todos() if x["par"] == par)
        _CACHE[(par, brazo)] = R.datos.DatosCampana(conn, p["campaign_g1" if brazo == "G1" else "campaign_g2"], brazo, par)
    return _CACHE[(par, brazo)]


def tirada_txt(ts):
    return " | ".join(f"{t.get('etiqueta') or 'Tirada'} · d20: {t['dado']} · total: {t['total']}" for t in ts)


def estado_mundo(dc, t):
    """Entidades ya establecidas (creadas antes de t) y mencionadas en los 3 turnos anteriores; PNJ con su estado.
    La base no registra la ubicación del PJ por turno (D2), así que se usan los lugares mencionados."""
    ents = dc._entidades_en(t)
    menc = set()
    for k in range(max(1, t - 3), t):
        menc |= IT.entidades_mencionadas(dc.texto(k), ents)
    grupos = defaultdict(list)
    for e in ents:
        if e["nombre"] in menc and e["tipo"] in ("npc", "location", "item"):
            est = {"alive": "vivo", "dead": "muerto", "missing": "desaparecido", "captured": "capturado"}
            v = e["nombre"] + (f" ({est.get(dc.estado_en(e['nombre'], t), dc.estado_en(e['nombre'], t))})" if e["tipo"] == "npc" else "")
            grupos[e["tipo"]].append(v)
    nom = {"npc": "Personajes no jugadores", "location": "Lugares", "item": "Objetos"}
    return "\n".join(f"- {nom[k]}: {', '.join(sorted(v))}" for k, v in grupos.items()) or "- (sin entidades establecidas mencionadas en los turnos recientes)"


def item(dc, t, respuesta_de=None, accion_de=None):
    """Entrada del juez para el turno t; respuesta_de / accion_de = (dc, t) de donde tomar la respuesta o la acción."""
    da, ta = accion_de or (dc, t)
    dr, tr = respuesta_de or (dc, t)
    prev = R.normalizar_turno(dc.texto(t - 1), dc.brazo)
    return {"previo": prev[-MAX_PREVIO:], "accion": da.accion(ta), "tirada": tirada_txt(da.tiradas(ta)),
            "estado": estado_mundo(dc, t), "respuesta": R.normalizar_turno(dr.texto(tr), dr.brazo)}


def muestra():
    return list(csv.DictReader(open(DIR_D / "muestra_S1.csv", encoding="utf-8")))


# ------------------------------------------------------------------ modos
def m_probar_entrada():
    """Muestra el prompt completo de un turno de la muestra con rúbricas de relleno (sin juez): revisa el armado."""
    rb = json.loads((DIR_R / "rubricas_geval_v5.json").read_text(encoding="utf-8"))
    rb["unidades"] = {k: f"[{k}]" for k in rb["unidades"]}
    x = muestra()[0]
    with R.datos.abrir_conexion() as conn:
        dc = campana(conn, x["par"], x["brazo"])
        it = item(dc, int(x["turn_id"]))
    for inst in ("I1", "I2"):
        p = prompt(rb, {"I1": "[pasos auto-CoT]", "I2": "[pasos auto-CoT]"}, inst, it)
        print(f"===== {inst} ({len(p)} caracteres)\n{p}\n")


def m_verificar():
    rubricas()
    if not servidor_ok():
        sys.exit("El servidor del juez no responde en " + URL + ": ejecuta iniciar_juez.cmd")
    print("ok: rúbricas completas y servidor activo |", JUEZ)


def autocot(rb, inst):
    """Pasos de evaluación de un criterio (auto-CoT de G-Eval), D22 (16/11/2026).

    En el G-Eval original el modelo CONTINÚA el texto que termina en «Evaluation Steps:». En formato de chat, el juez
    trató el encabezado como un mensaje y respondió «Entendido. Por favor, proporciona la respuesta del DM…» (corrida
    del 16/11 15:23; los pasos fallidos se conservan en geval/_versiones y no se usaron para ningún puntaje). Como en
    D21, la etiqueta U5 («Pasos de evaluación:») va como INICIO de la respuesta del asistente, seguida de «1.», y la
    generación se corta en el primer separador «---» que pone el propio juez al cerrar la lista (sin él, sigue con una
    «Instrucción final» dirigida al usuario hasta el límite de tokens). Temperatura 0, semilla S1, una sola vez."""
    u5 = rb["unidades"]["U5"]
    enc = encabezado(rb, inst)
    assert enc.endswith(u5 + "\n\n")
    base = enc[: -len(u5 + "\n\n")].rstrip("\n")
    r = _post("/completion", {"prompt": chat(base) + u5 + "\n\n1.", "n_predict": 1500, "temperature": 0, "seed": S1,
                              "cache_prompt": False, "stop": ["\n---"]})
    return ("1." + r["content"]).strip(), r


def m_autocot():
    rb = rubricas()
    f = DIR_R / "pasos_autocot.json"
    if f.exists():
        print("Los pasos de auto-CoT ya existen y no se regeneran:", f)
        return
    pasos, meta = {}, {}
    for inst in ("I1", "I2"):
        pasos[inst], r = autocot(rb, inst)
        meta[inst] = {k: r.get(k) for k in ("stop_type", "stopping_word", "tokens_predicted", "tokens_evaluated")}
        print(f"== {inst} {meta[inst]}\n{pasos[inst]}\n")
        if r.get("stop_type") != "word":
            sys.exit(f"auto-CoT de {inst} no terminó en el separador «---» ({meta[inst]}); no se guarda nada")
    f.write_text(json.dumps(pasos, ensure_ascii=False, indent=1), encoding="utf-8")
    (DIR_R / "pasos_autocot_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    (DIR_R / "pasos_autocot.sha256").write_text(hashlib.sha256(f.read_bytes()).hexdigest() + "  pasos_autocot.json\n", encoding="utf-8")


def _pasos():
    f = DIR_R / "pasos_autocot.json"
    if not f.exists():
        sys.exit("Faltan los pasos de auto-CoT: corre --autocot")
    assert hashlib.sha256(f.read_bytes()).hexdigest() == (DIR_R / "pasos_autocot.sha256").read_text(encoding="utf-8").split()[0], "pasos_autocot.json cambió"
    return json.loads(f.read_text(encoding="utf-8"))


def cliff(a, b):
    return (sum(1 for x in a for y in b if y > x) - sum(1 for x in a for y in b if y < x)) / (len(a) * len(b))


def m_sensibilidad():
    rb, pasos = rubricas(), _pasos()
    if not servidor_ok():
        sys.exit("Servidor inactivo")
    rnd = random.Random(S_SENS)
    filas = muestra()
    res = {}
    with R.datos.abrir_conexion() as conn:
        for inst, perts in (("I1", ("X1",)), ("I2", ("P8", "X2"))):
            prueba = [x for x in filas if x[f"particion_{inst}"] == "prueba"]
            res[inst] = {}
            for pert in perts:
                sel = rnd.sample(prueba, 100)
                orig, mod = [], []
                for x in sel:
                    dc, t = campana(conn, x["par"], x["brazo"]), int(x["turn_id"])
                    validos = [k for k in dc.turnos if k > 1 and abs(k - t) >= 50 and R.turno_valido(dc.turnos[k])]
                    if pert == "X1":
                        it_p = item(dc, t, respuesta_de=(dc, rnd.choice(validos)))
                    elif pert == "X2":
                        it_p = item(dc, t, accion_de=(dc, rnd.choice(validos)))
                    else:
                        otro = rnd.choice([y for y in filas if y["par"] != x["par"] and y["brazo"] == x["brazo"]])
                        it_p = item(dc, t, respuesta_de=(campana(conn, otro["par"], otro["brazo"]), int(otro["turn_id"])))
                    orig.append(puntuar(prompt(rb, pasos, inst, item(dc, t)))[0])
                    mod.append(puntuar(prompt(rb, pasos, inst, it_p))[0])
                w = E.wilcoxon_exacto(orig, mod, "mayor")
                res[inst][pert] = {"n": len(orig), "media_original": sum(orig) / len(orig), "media_perturbada": sum(mod) / len(mod),
                                   "delta_cliff": cliff(orig, mod), "p": w["p"]}
                print(inst, pert, res[inst][pert], flush=True)
            adj = E.holm({k: v["p"] for k, v in res[inst].items()})
            for k, v in res[inst].items():
                v["p_holm"] = adj[k]
                v["pasa"] = v["delta_cliff"] <= -0.33 and adj[k] < .05
            res[inst]["_pasa_instrumento"] = all(v["pasa"] for k, v in res[inst].items() if not k.startswith("_"))
    DIR_D.mkdir(parents=True, exist_ok=True)
    (DIR_D / "sensibilidad.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


def m_muestra():
    rb, pasos = rubricas(), _pasos()
    if not servidor_ok():
        sys.exit("Servidor inactivo")
    salida = DIR_D / "puntajes.csv"
    hechos = set()
    if salida.exists():
        hechos = {(r["par"], r["brazo"], r["turn_id"], r["inst"]) for r in csv.DictReader(open(salida, encoding="utf-8"))}
    filas = muestra()
    nuevo = not salida.exists()
    t0, n = time.time(), 0
    with R.datos.abrir_conexion() as conn, open(salida, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["par", "brazo", "bloque", "turn_id", "inst", "puntaje", "masa", "dist"])
        if nuevo:
            w.writeheader()
        for k, x in enumerate(filas):
            dc, t = campana(conn, x["par"], x["brazo"]), int(x["turn_id"])
            it = None
            for inst in ("I1", "I2"):
                if (x["par"], x["brazo"], x["turn_id"], inst) in hechos:
                    continue
                it = it or item(dc, t)
                s, z, dist = puntuar(prompt(rb, pasos, inst, it))
                w.writerow({"par": x["par"], "brazo": x["brazo"], "bloque": x["bloque"], "turn_id": t, "inst": inst,
                            "puntaje": round(s, 5), "masa": round(z, 5), "dist": json.dumps(dist)})
                n += 1
            if n and k % 50 == 0:
                f.flush()
                v = n / (time.time() - t0)
                print(f"{k + 1}/{len(filas)} turnos | {v:.2f} juicios/s | faltan ~{(2 * len(filas) - len(hechos) - n) / v / 3600:.1f} h", flush=True)
    escribir_valores()


def escribir_valores():
    pts = defaultdict(list)
    for r in csv.DictReader(open(DIR_D / "puntajes.csv", encoding="utf-8")):
        if r["puntaje"] != "nan":
            pts[(r["inst"], r["par"], r["brazo"], int(r["bloque"]))].append(float(r["puntaje"]))
    for inst in ("I1", "I2"):
        filas = []
        camp = defaultdict(list)
        for (i, par, brazo, b), v in sorted(pts.items()):
            if i != inst:
                continue
            m = sum(v) / len(v)
            filas.append({"par": par, "brazo": brazo, "unidad": b, "valor": m, "n": len(v)})
            camp[(par, brazo)].append(m)
        filas += [{"par": p, "brazo": b, "unidad": "campana", "valor": sum(v) / len(v), "n": len(v)} for (p, b), v in camp.items() if len(v) == 7]
        for destino in (VAL / f"{inst}.csv", VAL / "multiverso" / f"{inst}__qwen3.csv"):
            destino.parent.mkdir(parents=True, exist_ok=True)
            with open(destino, "w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=["par", "brazo", "unidad", "valor", "n"])
                w.writeheader()
                w.writerows(filas)
        print(inst, len(filas), "filas de valores")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    modos = {"--probar-entrada": m_probar_entrada, "--verificar": m_verificar, "--autocot": m_autocot, "--sensibilidad": m_sensibilidad, "--muestra": m_muestra}
    m = next((a for a in sys.argv if a in modos), None)
    modos[m]() if m else print(__doc__)
