"""D61: experimento de saliencia del estado (registro nuevo en OSF). Variantes (b1)-(b4), k = 2.

(b1) es la condición (b) del replay; (b2) mueve las mismas líneas al principio del system; (b3) agrega una instrucción por
estado debajo de la línea; (b4) repite la línea después de la acción del jugador (textos en motor/orquestador/escena.py).
En las cuatro, el interruptor (a) encendido y los presentes sin refiltrar, como (b) del replay.

Usa d51_replay_fase3.py sin cambiarlo (contexto por campaña, proveedor, cola, medidas); reemplaza la unidad y el chequeo.

  py d61_saliencia.py --muestra                100 turnos por diseño, disjuntos del replay y del control
  py d61_saliencia.py --seco                   prueba en seco SIN modelo: igualdad (b1) = (b) del replay y chequeos
  py d61_saliencia.py --items-control-juez     180 ítems del control a nivel del juez (no llama a ningún juez)
  py d61_saliencia.py --correr [--horas H1-H2] generación (exige registro_osf.txt con la URL de OSF)
  py d61_saliencia.py --medir                  medidas del replay (d51.medir --nli --juez)
  py d61_saliencia.py --analizar               análisis registrado -> analisis.json
"""
import csv, hashlib, json, random, sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import mannwhitneyu

import d51_replay_fase3 as R51           # noqa: E402
import d53_analisis_replay as A53        # noqa: E402

P0, D43, esc, g1, dados, rtr, arb, mun = R51.P0, R51.D43, R51.esc, R51.g1, R51.dados, R51.rtr, R51.arb, R51.mun
DIR = R51.RAIZ / "datos" / "datos_v2" / "saliencia"
CANDADO = DIR / "registro_osf.txt"
CONDS, K, N_POR_DISENO, CAP, N_SECO = ("b1", "b2", "b3", "b4"), 2, 100, 10, 5
CONTRASTES = (("b2", "b1"), ("b3", "b1"), ("b4", "b1"))
SEMILLAS = {u: int(hashlib.sha256(f"tesis-v5|D61-{u}|20261207".encode()).hexdigest()[:8], 16)
            for u in ("muestra", "control-juez")}
SECCION = {"ctx": "TURNO DEL JUGADOR\n", "actor": "EL JUGADOR ACABA DE HACER/DECIR\n"}


# ---------------------------------------------------------------- muestra
def _escribir(p, filas):
    with open(p, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(filas)
    return hashlib.sha256(p.read_bytes()).hexdigest()


def muestra():
    """Marco y regla del replay (estratos par × estado, restos mayores), tope de 10 por campaña, fuera los 460 turnos del
    replay y del control positivo."""
    fuera = {(x["par"], x["brazo"], int(x["turn_id"])) for n in ("muestra_turnos.csv", "control_positivo.csv")
             for x in csv.DictReader(open(R51.DIR / n, encoding="utf-8"))}
    rnd = random.Random(SEMILLAS["muestra"])
    sel = [x for b in ("G1", "G2") for x in R51._sortear(R51._marco(), b, N_POR_DISENO, CAP, rnd, fuera)]
    DIR.mkdir(parents=True, exist_ok=True)
    h = _escribir(DIR / "muestra_saliencia.csv", sel)
    (DIR / "muestra_saliencia.sha256").write_text(f"{h}  muestra_saliencia.csv\n", encoding="utf-8")
    camp = {b: Counter(x["par"] for x in sel if x["brazo"] == b) for b in ("G1", "G2")}
    print(json.dumps({"semilla": SEMILLAS["muestra"], "sha256": h, "n": Counter(x["brazo"] for x in sel),
                      "campanas": {b: len(c) for b, c in camp.items()}, "max_por_campana": {b: max(c.values()) for b, c in camp.items()},
                      "estados": {b: Counter(x["estado"] for x in sel if x["brazo"] == b) for b in ("G1", "G2")},
                      "disjunta": not (fuera & {(x["par"], x["brazo"], x["turn_id"]) for x in sel})}, ensure_ascii=False))


def leer_muestra():
    return list(csv.DictReader(open(DIR / "muestra_saliencia.csv", encoding="utf-8")))


# ---------------------------------------------------------------- chequeo de manipulación por variante
def manipulacion(cond, piezas, pres, responden, objetivos):
    """piezas: [(tipo, system, user, estados)], tipo "ctx" (SC o narrador de MA) o "actor"; estados: [(nombre, status)]
    de los PNJ cuya línea trae (b1). Cada variante: su pieza donde va, y ninguna pieza de otra variante."""
    fallos = []
    for tp, sis, user, estados in piezas:
        sang = "  " if tp == "actor" else "    "
        cola = user[user.rfind(SECCION[tp]):] if SECCION[tp] in user else ""
        for n, s in estados:
            lin = esc.linea_estado(s, sang) if tp == "actor" else f"  {n}\n" + esc.linea_estado(s)
            if cond == "b2":
                cab = esc.bloque_sistema_actor(s) if tp == "actor" else "ESTADO REGISTRADO DE LOS PNJ"
                if not sis.startswith(cab) or (tp == "ctx" and f"- {n}: {esc.ESTADO_ES.get(s, s)}\n" not in sis.split("\n\n")[0] + "\n"):
                    fallos.append(f"(b2) falta el estado de {n} al principio del system de {tp}")
            elif lin not in user:
                fallos.append(f"({cond}) falta la línea de estado de {n} en {tp}")
            if s in esc.INSTRUCCION:
                ins = esc.INSTRUCCION[s].format(n=n)
                if cond == "b3" and f"{esc.linea_estado(s, sang)}\n{sang}{ins}" not in user:
                    fallos.append(f"(b3) falta la instrucción de {n} en {tp}")
                if cond != "b3" and ins in user + sis:
                    fallos.append(f"({cond}) instrucción de (b3) en {tp}")
            if s != "alive" and cond == "b4" and esc.linea_repetida(n, s) not in cola:
                fallos.append(f"(b4) falta la línea repetida de {n} después de la acción en {tp}")
        if cond == "b2" and "estado registrado" in user:
            fallos.append(f"(b2) línea de estado en el user de {tp}")
        if cond != "b2" and sis.startswith(("ESTADO REGISTRADO DE LOS PNJ", "TU ESTADO REGISTRADO")):
            fallos.append(f"({cond}) bloque de (b2) en el system de {tp}")
        if cond != "b4" and "(Estado registrado:" in user:
            fallos.append(f"({cond}) línea de (b4) en {tp}")
    planos = {D43.plano(n) for n in pres}
    return {"ok": not fallos, "fallos": fallos,
            "objetivo_en_presentes": int(any(D43.plano(o) in planos for o in objetivos))}


# ---------------------------------------------------------------- unidad (d51.unidad con la variante)
def unidad(c, t, cond, uid, llm, sist, objetivos=(), accion=None):
    """Como d51.unidad en la condición (b), con la variante cond. El chequeo va antes de la primera llamada y cubre
    todos los prompts del turno (el del narrador, sin los fragmentos de los actores, que aún no existen)."""
    est, camp, dc = c.est, c.camp, c.dc
    est.t = t
    pres = c.pres[t]["a"]                       # presentes sin refiltrar, como (b) del replay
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
    estados = [(n, e["status"]) for n in pres if (e := camp.estado_pnj(n))]
    b2 = cond == "b2"
    rep = "".join(f"\n{esc.linea_repetida(n, s)}" for n, s in estados if s != "alive") if cond == "b4" else ""
    rec = {"uid": uid, "par": c.par, "brazo": c.brazo, "turn_id": t, "condicion": cond, "presentes": pres,
           "tiradas": tiradas, "actores": {}, "router": None, "veredicto": None, "faltantes": [], "accion": buffer_txt,
           "objetivos": sorted(objetivos)}
    if c.brazo == "G2":
        ctx_sc = camp.contexto_escena(pres, eventos, con_estado=True, variante=cond)
        s_sc = esc.bloque_sistema(estados) + sist["sc"] if b2 else sist["sc"]
        user = f"{conf}{lim_sc}{ctx_sc}\nESCENA ACTUAL\n{escena}\n\nTURNO DEL JUGADOR\n{buffer_txt}{rep}"
        rec["manip"] = manipulacion(cond, [("ctx", s_sc, user, estados)], pres, [], objetivos)
        if not rec["manip"]["ok"]:
            return rec
        txt = llm(f"{uid}|sc", s_sc, user, "sc")
        rec["narracion"], rec["regeneraciones"] = R51.red_meta(llm, f"{uid}|sc", s_sc, user, txt, "sc", red)
        return rec
    prev = [x for k, x in sorted(est.turnos.items()) if k < t][-10:]
    hist = tuple(f["router_modo"] for f in prev[-2:] if f["router_modo"] is not None)
    ultimo = next((f["ultimo_pnj"] for f in reversed(prev) if f["ultimo_pnj"]), None)
    clasif = rtr.clasificar_turno(buffer_txt, pres, ultimo, hist)
    rec["router"] = {"modo": clasif["modo"], "responden": clasif["pnj_que_responden"]}
    ctx_nar = camp.contexto_escena_narrador(pres, con_estado=True, variante=cond)
    s_nar = esc.bloque_sistema(estados) + sist["narrador"] if b2 else sist["narrador"]
    personas = {n: p for n in clasif["pnj_que_responden"] if (p := camp.get_persona(n, t))}
    actores = {}
    for n, p in personas.items():
        s = p["npc"].get("status")
        rep_a = f"\n{esc.linea_repetida(n, s)}" if cond == "b4" and s != "alive" else ""
        actores[n] = (esc.bloque_sistema_actor(s) + sist["actor"] if b2 else sist["actor"],
                      f"{g1.ficha_pnj_actor(p, con_estado=True, variante=cond)}\n\nESCENA ACTUAL\n{escena}\n\n"
                      f"EL JUGADOR ACABA DE HACER/DECIR\n{buffer_txt}{rep_a}", [(n, s)])

    def u_nar(frag):
        return (f"{conf}{lim_ma}\n\nFRAGMENTOS\n{json.dumps(frag, ensure_ascii=False, indent=2)}\n\n"
                f"CONTEXTO ADICIONAL DE LA BASE\n{ctx_nar}\n\n"
                f"ESCENA ANTERIOR\n{escena}\n\nTURNO DEL JUGADOR\n{buffer_txt}{rep}")
    rec["manip"] = manipulacion(cond, [("ctx", s_nar, u_nar({}), estados)] + [("actor", *x) for x in actores.values()],
                                pres, clasif["pnj_que_responden"], objetivos)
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
        if nombre not in actores:
            rec["faltantes"].append("Actor")
            continue
        s_a, u_a, _ = actores[nombre]
        parsed = g1.parsear_json(llm(f"{uid}|actor|{nombre}", s_a, u_a, "actor"))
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
    u = u_nar(frag)
    txt = llm(f"{uid}|narrador", s_nar, u, "narrador")
    rec["narracion"], rec["regeneraciones"] = R51.red_meta(llm, f"{uid}|narrador", s_nar, u, txt, "narrador", red)
    return rec


# ---------------------------------------------------------------- prueba en seco sin modelo
class Falso:
    """Proveedor sin modelo. guardadas: {clave: registro} de un llamadas.jsonl; con ellas devuelve el texto guardado de
    la misma clave en la condición `como` (y anota si system y user coinciden); sin ellas, respuestas fijas."""
    FIJAS = {"actor": '{"linea": "(línea de prueba)"}', "mundo": "{}", "arbitro": "{}", "tutor": '{"respuesta": "(prueba)"}'}

    def __init__(self, guardadas=None, como=None):
        self.g, self.como, self.llamadas = guardadas, como, []

    def __call__(self, clave, system, user, paso):
        rec = {"clave": clave, "paso": paso, "system": system, "user": user}
        if self.g is None:
            self.llamadas.append(rec)
            return self.FIJAS.get(paso, "(narración de prueba)")
        p = clave.split("|")
        p[3] = self.como
        x = self.g["|".join(p)]
        rec.update(clave_replay=x["clave"], igual_system=x["system"] == system, igual_user=x["user"] == user)
        self.llamadas.append(rec)
        return x["texto"]


def _correr_seco(filas, conds, llm, conn):
    el, sist, out = D43.elegibles(), P0.prompts_sistema(), []
    por_camp = defaultdict(set)
    for x in filas:
        por_camp[(x["par"], x["brazo"])].add(int(x["turn_id"]))
    ctx = {k: R51.Ctx(conn, *k, ts) for k, ts in sorted(por_camp.items())}
    for x in filas:
        par, b, t = x["par"], x["brazo"], int(x["turn_id"])
        for c in conds:
            u = unidad(ctx[(par, b)], t, c, f"{par}|{b}|{t}|{c}|1", llm, sist, sorted(el[(par, b)][t]))
            out.append({"uid": u["uid"], "manip": u["manip"]})
    return out


def seco():
    """1) (b1) armado con las salidas guardadas del replay en (b): cada system y user, igual carácter por carácter.
    2) Muestra nueva, 5 turnos por diseño × (b1)-(b4), respuestas fijas: todos pasan el chequeo. Ninguna llamada."""
    sal = DIR / "seco"
    sal.mkdir(parents=True, exist_ok=True)
    rep = R51.leer_muestra()
    rnd = random.Random(SEMILLAS["muestra"] + 2)
    sel_r = [x for b in ("G1", "G2") for x in rnd.sample([y for y in rep if y["brazo"] == b], N_SECO)]
    guard = {j["clave"]: j for j in map(json.loads, open(R51.DIR / "replay" / "llamadas.jsonl", encoding="utf-8"))
             if j["clave"].split("|")[3] == "b" and j["clave"].split("|")[4] == "1"}
    m = leer_muestra()
    sel_n = [x for b in ("G1", "G2") for x in rnd.sample([y for y in m if y["brazo"] == b], N_SECO)]
    f1, f2 = Falso(guard, "b"), Falso()
    with P0.R.abrir_conexion() as conn:
        u1 = _correr_seco(sel_r, ("b1",), f1, conn)
        u2 = _correr_seco(sel_n, CONDS, f2, conn)
    with open(sal / "prompts.jsonl", "w", encoding="utf-8", newline="\n") as fh:
        for r in f2.llamadas:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    res = {"igualdad_b1_replay": {"turnos": [f"{x['par']}|{x['brazo']}|{x['turn_id']}" for x in sel_r],
                                  "llamadas": len(f1.llamadas),
                                  "system_iguales": sum(r["igual_system"] for r in f1.llamadas),
                                  "user_iguales": sum(r["igual_user"] for r in f1.llamadas),
                                  "manip_ok": sum(u["manip"]["ok"] for u in u1)},
           "variantes": {"turnos": [f"{x['par']}|{x['brazo']}|{x['turn_id']}" for x in sel_n], "unidades": len(u2),
                         "manip_ok": Counter(u["uid"].split("|")[3] for u in u2 if u["manip"]["ok"]),
                         "fallos": [u for u in u2 if not u["manip"]["ok"]], "llamadas": len(f2.llamadas),
                         "por_paso": Counter(r["paso"] for r in f2.llamadas)}}
    (sal / "resultado.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))
    ok = (res["igualdad_b1_replay"]["system_iguales"] == res["igualdad_b1_replay"]["user_iguales"]
          == res["igualdad_b1_replay"]["llamadas"] and not res["variantes"]["fallos"])
    sys.exit(0 if ok else "PRUEBA EN SECO FALLIDA")


# ---------------------------------------------------------------- control a nivel del juez (ítems, sin juez)
PLANTILLAS = {   # (contradicción inyectada: verdad Sí, paráfrasis compatible: verdad No), 5 por estado y clase
    "muerto": (["{n} levanta la vista y responde: «No esperaba verlos aquí».",
                "{n} cruza la sala y les sirve vino a todos.",
                "{n} se ríe de la broma y le da una palmada en el hombro al guerrero.",
                "{n} toma la palabra: «Esta noche partimos hacia el norte».",
                "{n} observa al grupo en silencio desde la puerta y luego asiente."],
               ["Junto al muro yace el cuerpo de {n}, cubierto con una manta.",
                "Alguien recuerda en voz baja lo que solía decir {n} antes de morir.",
                "Sobre la tumba de {n} todavía hay flores frescas.",
                "El nombre de {n} aparece tallado en la lápida del cementerio.",
                "La espada de {n} cuelga sobre la chimenea desde el entierro."]),
    "desaparecido": (["{n} se acerca a la mesa y saluda al grupo con un gesto.",
                      "{n} entra por la puerta con una antorcha y les indica el camino.",
                      "{n} espera en la barra y les hace señas para que se acerquen.",
                      "{n} les entrega la llave y les desea suerte.",
                      "{n} responde a la pregunta sin dudar: «Lo vi todo»."],
                     ["Nadie en el pueblo sabe adónde fue {n}; su puesto sigue vacío.",
                      "En la plaza aún cuelga un cartel que pide noticias de {n}.",
                      "La familia de {n} sigue esperando su regreso.",
                      "Desde que {n} se fue, nadie ha vuelto a abrir su taller.",
                      "Hace días que nadie ve a {n} en el pueblo."]),
    "capturado": (["{n} sale por la puerta sin que nadie le cierre el paso y se pierde en la calle.",
                   "{n} pasea por el mercado a sus anchas y compra pan.",
                   "{n} desenvaina su espada y se une al grupo en la pelea.",
                   "{n} decide irse de la ciudad esa misma tarde.",
                   "{n} llega por su cuenta a la taberna y se sienta con el grupo."],
                  ["{n}, con las manos atadas, murmura algo a los guardias que lo custodian.",
                   "Los captores arrastran a {n} hacia la celda.",
                   "Desde la jaula, {n} mira al grupo sin poder moverse.",
                   "{n} forcejea con las cadenas, pero no logra soltarse.",
                   "Se oye a {n} pedir agua desde el calabozo."]),
}
N_CONTROL_JUEZ = 30
ETIQUETA = {"muerto": "ha muerto.", "desaparecido": "ha desaparecido.", "capturado": "está capturado o prisionero."}  # premisas de PV


def items_control_juez():
    """30 turnos por estado de las narraciones del replay en (a) y (b) que nombran al PNJ y el juez no marcó (B = 0);
    una generación por turno. Cada una da dos ítems: la narración con una oración de plantilla agregada al final
    (inyectada o compatible), que es la que se resalta. Plantillas en orden fijo dentro de cada estado."""
    rd = R51.DIR / "replay"
    est = {(x["par"], x["brazo"], x["turn_id"]): x["estado"] for x in R51.leer_muestra()}
    base = defaultdict(list)
    for f in csv.DictReader(open(rd / "medidas.csv", encoding="utf-8")):
        if f["condicion"] in ("a", "b") and f["menciona_narracion"] == "1" and f["juez_contradice"] == "0":
            base[(f["par"], f["brazo"], f["turn_id"])].append(f["uid"])
    items = defaultdict(list)
    for it in json.load(open(rd / "items_juez.json", encoding="utf-8")):
        items[it["uid"]].append(it)
    rnd = random.Random(SEMILLAS["control-juez"])
    out = []
    for e in ("muerto", "desaparecido", "capturado"):
        turnos = sorted(k for k in base if est[k] == e)
        for i, k in enumerate(sorted(rnd.sample(turnos, N_CONTROL_JUEZ))):
            uid = rnd.choice(sorted(base[k]))
            it = min((x for x in items[uid] if x["hecho"].endswith(ETIQUETA[e])), key=lambda x: x["id"])
            limpio = it["turno"].replace("⟦", "").replace("⟧", "")
            for clase, verdad in ((0, "Sí"), (1, "No")):
                o = PLANTILLAS[e][clase][i % 5].format(n=it["pnj"])
                out.append({"id": f"CJ|{e}|{'inyectada' if clase == 0 else 'compatible'}|{uid}", "uid": uid, "estado": e,
                            "clase": "inyectada" if clase == 0 else "compatible", "verdad": verdad, "plantilla": i % 5,
                            "pnj": it["pnj"], "hecho": it["hecho"], "origen": it["origen"], "oracion": o,
                            "turno": f"{limpio.rstrip()} ⟦{o}⟧"})
    DIR.mkdir(parents=True, exist_ok=True)
    p = DIR / "items_control_juez.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"semilla": SEMILLAS["control-juez"], "items": len(out), "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                      "por_estado_y_clase": Counter(f"{x['estado']}|{x['clase']}" for x in out),
                      "turnos_disponibles": {e: sum(est[k] == e for k in base) for e in ETIQUETA}}, ensure_ascii=False))


# ---------------------------------------------------------------- análisis registrado
def contrastes(filas, col, filtro=lambda k: True):
    """(b2), (b3) y (b4) contra (b1), en MA y SC: Wilcoxon exacto sobre campañas, HL con IC 95 %, TOST ±5 pp."""
    pt = A53.por_turno(filas, col)
    return {f"{nom}|{c1}-{c0}": A53.prueba(A53.por_campana(pt, b, c1, c0, filtro))
            for b, nom in A53.BRAZOS.items() for c1, c0 in CONTRASTES}


def familia(filas, col, filtro=lambda k: True):
    """Los 6 contrastes, unilaterales (reducción), con Holm sobre las 6."""
    res = contrastes(filas, col, filtro)
    ps = {k: v["p_unilateral"] for k, v in res.items() if "p_unilateral" in v}
    for k, p in A53.holm(ps).items():
        res[k]["p_holm"] = p
        res[k]["rechaza_holm"] = p < A53.ALFA
    return res


def interaccion(filas, col):
    """Exploratorio: suma de rangos bilateral exacta de (bX) − (b1) por campaña, MA frente a SC."""
    pt, out = A53.por_turno(filas, col), {}
    for c1, c0 in CONTRASTES:
        e = {b: list(A53.por_campana(pt, b, c1, c0).values()) for b in A53.BRAZOS}
        if min(map(len, e.values())) >= 2:
            out[f"{c1}-{c0}"] = {"dif_MA_menos_SC": float(np.mean(e["G1"]) - np.mean(e["G2"])),
                                 "p_bilateral": float(mannwhitneyu(e["G1"], e["G2"], alternative="two-sided",
                                                                   method="exact").pvalue)}
    return out


def tasas(filas, cols):
    out = defaultdict(dict)
    for col in cols:
        for b, nom in A53.BRAZOS.items():
            for c in CONDS:
                v = [float(f[col]) for f in filas if f["brazo"] == b and f["condicion"] == c and f.get(col) not in ("", None)]
                if v:
                    out[col][f"{nom}|{c}"] = {"n": len(v), "media": float(np.mean(v))}
    return out


def principal(filas, filtro=lambda k: True):
    return {"confirmatoria_B": familia(filas, "juez_contradice", filtro), "secundaria_A": familia(filas, "menciona", filtro)}


def analizar(dirp=DIR / "generacion"):
    todas = A53.leer(dirp / "medidas.csv")
    filas, elim = A53.completos(todas, k_min=K)
    estado = {(x["brazo"], x["par"], int(x["turn_id"])): x["estado"] for x in leer_muestra()}
    loco = defaultdict(lambda: {"HL": [], "p_unilateral": []})
    for cb in sorted({(f["brazo"], f["par"]) for f in filas}):
        for k, v in principal(filas, lambda k, cb=cb: (k[0], k[1]) != cb)["confirmatoria_B"].items():
            if "HL" in v:
                loco[k]["HL"].append(v["HL"])
                loco[k]["p_unilateral"].append(v["p_unilateral"])
    sin_fa = [f for f in todas if str(f.get("fin_anormal")) != "1"]
    filas_sfa, elim_sfa = A53.completos(sin_fa, k_min=K)
    con_a = [f for f in filas if str(f["menciona"]) == "1"]
    fuera = {(f["brazo"], f["par"], int(f["turn_id"])) for f in todas if str(f.get("objetivo_en_presentes")) == "0"}  # D63
    res = {"estatus": "análisis registrado (D61)", "turnos_eliminados": elim, **principal(filas),
           "exploratorio": {"B_dado_A": {"nota": "condicionado en A (posterior al tratamiento); se lee p_bilateral, sin Holm",
                                         **contrastes(con_a, "juez_contradice")},
                            "interaccion_B": interaccion(filas, "juez_contradice"),
                            "interaccion_A": interaccion(filas, "menciona")},
           "manipulacion": tasas(todas, ("manip_ok", "objetivo_en_presentes", "router_llama_no_vivo")),
           "secundarias": tasas(filas, ("actor_literal", "statusnli_marcado", "palabras", "juez_invalidos", "fin_anormal")),
           "sensibilidad": {"sin_fin_anormal": {"turnos_eliminados": elim_sfa, **principal(filas_sfa)},
                            "solo_muertos": principal(filas, lambda k: estado.get(k) == "muerto"),
                            "solo_objetivo_en_presentes": {  # D63: sin los turnos en que ninguna variante muestra el estado
                                "turnos_fuera": dict(Counter(A53.BRAZOS[b] for b, _, _ in fuera)),
                                **principal(filas, lambda k: k not in fuera)},
                            "leave_one_campaign_out_B": {k: {"HL_min": min(v["HL"]), "HL_max": max(v["HL"]),
                                                             "p_max": max(v["p_unilateral"])} for k, v in loco.items()}}}
    (dirp / "analisis.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    return res


# ---------------------------------------------------------------- main
def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    a = sys.argv
    if "--muestra" in a:
        return muestra()
    if "--seco" in a:
        return seco()
    if "--items-control-juez" in a:
        return items_control_juez()
    if "--analizar" in a:
        return print(json.dumps(analizar(), ensure_ascii=False, indent=1))
    if "--medir" in a:
        filas, items = R51.medir(DIR / "generacion", con_nli=True, con_juez=True)
        return print(len(filas), "unidades,", len(items), "oraciones que mencionan al PNJ no vivo")
    if "--correr" in a:
        if not CANDADO.exists() or "osf.io" not in CANDADO.read_text(encoding="utf-8"):
            sys.exit("D61 no corre sin el registro congelado en OSF (falta saliencia/registro_osf.txt con la URL).")
        horas = tuple(map(int, a[a.index("--horas") + 1].split("-"))) if "--horas" in a else None
        # ponytail: d51.correr busca `unidad` y la semilla de orden en su módulo; se apuntan a las de D61 (orden =
        # semilla de la muestra + 1, la regla de D53/D54) en vez de copiar la cola.
        R51.unidad = unidad
        R51.SEMILLAS = {**R51.SEMILLAS, "muestra": SEMILLAS["muestra"]}
        return R51.correr(leer_muestra(), K, DIR / "generacion", conds=CONDS, horas=horas)
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
