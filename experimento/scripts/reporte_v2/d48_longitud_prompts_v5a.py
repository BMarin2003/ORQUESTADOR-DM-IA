"""D48 (Paso 0 del plan de impacto): longitud de los prompts reconstruidos de los turnos elegibles, pares 07-27.

Turno elegible = turno del corpus de I4 (alguna oración de la narración nombra a un PNJ no vivo; D43.elegibles()).
Los prompts se arman con las funciones REALES del motor (db.Campaña.contexto_escena, contexto_escena_narrador,
get_persona, estado_pnj, eventos_reloj_turno, lugar_estado, semillas_sin_ubicar; escena.detectar_presentes;
router.clasificar_turno; arbitro.resolver_veredicto; mundo.resolver_mundo; vertical_slice_g1.ficha_pnj_actor;
dados.resolver_turno). Solo la conexión es falsa: responde con el estado AL INICIO del turno t, reconstruido así:
  - existencia: created_at_turn < t;
  - campos con registro de cambios (status, affinity, knows_about_party, quest.status, location.detail): el
    old_value del primer cambio con turn_id >= t; si no hay, el valor actual;
  - secretos revelados: revealed_at_turn < t; conocimiento: learned_at_turn < t; semillas: planted_at_turn >= t o
    nula; descripción canónica: observed_at_turn < t; relojes: fired_at_turn = t - 1 (solo el último disparo).
Prompts de sistema: los del tag corpus-generacion (dm/*.md). Conteo: tokenizador de gemma-4-31b-it con su plantilla
de chat (system + user + inicio de respuesta), datos/tokenizador_gemma4/ (descargado en D48).
Condiciones: (a) corpus; (b) estado en contexto; (c) estado en contexto y presentes refiltrados.
Partes no recuperables del turno original (línea completa del actor, boceto del Mundo, veredicto del Árbitro LLM): la
versión «reconstruida» usa lo que guarda la bitácora (la línea del actor viene cortada a 80 caracteres) y la «cota»
rellena con el máximo de salida de ese agente (actor 250, mundo 400, árbitro 300 tokens). El umbral se aplica a la cota.
-> datos/datos_v2/articulo_v5a/d48_longitud_prompts.json y d48_longitud_por_turno.csv
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d48_longitud_prompts_v5a.py [--pares 07,08]
"""
import ast, csv, json, re, statistics, subprocess, sys
from collections import Counter, defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
sys.path.insert(0, str(RAIZ / "experimento" / "scripts" / "sensibilidad"))
sys.path.insert(0, str(AQUI))
import datos as R                     # noqa: E402  (añade motor/orquestador y motor/jugador al path)
import arbitro as arb                 # noqa: E402
import dados                          # noqa: E402
import db as bd                       # noqa: E402
import escena as esc                  # noqa: E402
import mundo as mun                   # noqa: E402
import router as rtr                  # noqa: E402
import vertical_slice_g1 as g1        # noqa: E402
import d43_diagnosticos_v5a as D43    # noqa: E402

SAL = RAIZ / "datos" / "datos_v2" / "articulo_v5a"
TOK_DIR = RAIZ / "datos" / "tokenizador_gemma4"
UMBRAL = 14000
COTA_SALIDA = {"actor": 250, "mundo": 400, "arbitro": 300}
ORDEN_ESTADO = {"dead", "missing", "captured"}


# ---------------------------------------------------------------- tokenizador
def tokenizador():
    from transformers import PreTrainedTokenizerFast
    tok = PreTrainedTokenizerFast(tokenizer_file=str(TOK_DIR / "tokenizer.json"))
    tok.chat_template = (TOK_DIR / "chat_template.jinja").read_text(encoding="utf-8")
    return lambda system, user: len(tok(tok.apply_chat_template(
        [{"role": "system", "content": system}, {"role": "user", "content": user}],
        tokenize=False, add_generation_prompt=True), add_special_tokens=False)["input_ids"])


def prompts_sistema():
    leer = lambda f: subprocess.run(["git", "show", f"corpus-generacion:dm/{f}.md"], cwd=RAIZ, capture_output=True,  # noqa: E731
                                    text=True, encoding="utf-8", check=True).stdout
    return {k: leer(f) for k, f in (("sc", "prompt_g2"), ("narrador", "prompt_narrador_g1"), ("actor", "prompt_actor_g1"),
                                    ("mundo", "prompt_mundo_g1"), ("arbitro", "prompt_arbitro_g1"))}


# ---------------------------------------------------------------- bitácora
RX_TURNO = re.compile(r"^## Turno (\d+)\b")
RX_SEC = re.compile(r"^### \[(\w+)\] (.+)$")
RX_PRES = re.compile(r"^\s+(.+?): (alive|dead|missing|captured)\b")
RX_CTX = re.compile(r"contexto de (\d+) caracteres")
RX_ACTOR = re.compile(r"^  (.+?) \(\d+ ms\): «(.*)»\s*$")


def leer_bitacora(ruta):
    """{turno: {presente0, ctx, modo, responden, actores, mundo_llm, arbitro_llm}}; primera aparición <= 1400."""
    tur, t, sec = {}, None, ""
    for linea in open(ruta, encoding="utf-8", errors="replace"):
        m = RX_TURNO.match(linea)
        if m:
            n = int(m.group(1))
            t = None if (n > 1400 or n in tur) else tur.setdefault(n, {"presente0": None, "ctx": None, "modo": None,
                                                                         "responden": None, "actores": {}, "mundo_llm": False,
                                                                         "arbitro_llm": False})
            sec = ""
            continue
        if t is None:
            continue
        s = RX_SEC.match(linea)
        if s:
            sec = s.group(2).upper()
            continue
        if sec.startswith("ESTADO"):
            q = RX_PRES.match(linea)
            if q and t["presente0"] is None:
                t["presente0"] = q.group(1)
            q = RX_CTX.search(linea)
            if q:
                t["ctx"] = int(q.group(1))
        if "pnj_que_responden=" in linea:
            t["modo"] = linea.split("modo=")[1].split(" · ")[0].strip()
            t["responden"] = ast.literal_eval(linea.split("pnj_que_responden=")[1].split(" · ")[0].strip())
        if sec.startswith("ACTOR"):
            q = RX_ACTOR.match(linea)
            if q:
                t["actores"][q.group(1)] = q.group(2)
        if sec.startswith("MUNDO") and "necesita_llm=True" in linea:
            t["mundo_llm"] = True
        if "RBITRO" in sec and " ms" in linea:
            t["arbitro_llm"] = True
    return tur


# ---------------------------------------------------------------- estado en el turno t
def _v(x):
    return x.get("status") if isinstance(x, dict) and "status" in x else x


def banda(a):
    if a is None:
        return None
    a = float(a)
    return ("hostile" if a <= -60 else "wary" if a <= -25 else "cold" if a <= -8 else "neutral" if a < 8
            else "cordial" if a < 25 else "loyal" if a < 60 else "devoted")


class Estado:
    """Una campaña cargada una vez; `t` fija el turno cuyo inicio se reconstruye."""

    def __init__(self, conn, cid):
        q = lambda sql, *p: conn.execute(sql, p or (cid,)).fetchall()  # noqa: E731
        self.cid, self.t = cid, 1
        self.npcs = q("SELECT * FROM npcs WHERE campaign_id=%s ORDER BY name")
        self.npc_por_nombre = {n["name"]: n for n in self.npcs}
        ids = [n["id"] for n in self.npcs]
        self.ibf = {r["npc_id"]: r for r in conn.execute("SELECT * FROM npc_ibf WHERE npc_id = ANY(%s)", (ids,)).fetchall()}
        self.vin = defaultdict(list)
        for r in conn.execute("""SELECT b.npc_id, b.target_type, COALESCE(l.name, f.name, q.title, n2.name) AS nombre
                                   FROM npc_bond_targets b LEFT JOIN locations l ON l.id = b.target_id
                                   LEFT JOIN factions f ON f.id = b.target_id LEFT JOIN quests q ON q.id = b.target_id
                                   LEFT JOIN npcs n2 ON n2.id = b.target_id WHERE b.npc_id = ANY(%s)""", (ids,)).fetchall():
            self.vin[r["npc_id"]].append(r)
        self.sec = defaultdict(list)
        for r in conn.execute("SELECT * FROM npc_secrets WHERE npc_id = ANY(%s) ORDER BY id", (ids,)).fetchall():
            self.sec[r["npc_id"]].append(r)
        self.disp = {r["npc_id"]: r for r in conn.execute(
            "SELECT * FROM npc_disposition WHERE npc_id = ANY(%s) AND pc_id IS NULL", (ids,)).fetchall()}
        self.con = defaultdict(list)
        for r in conn.execute("SELECT * FROM npc_knowledge WHERE npc_id = ANY(%s) ORDER BY learned_at_turn, id", (ids,)).fetchall():
            self.con[r["npc_id"]].append(r)
        self.quests = q("SELECT * FROM quests WHERE campaign_id=%s ORDER BY id")
        self.factions = q("SELECT * FROM factions WHERE campaign_id=%s ORDER BY id")
        self.fac_nombre = {f["id"]: f["name"] for f in self.factions}
        self.relojes = q("SELECT * FROM faction_clocks WHERE campaign_id=%s ORDER BY id")
        self.lugares = {r["id"]: r for r in q("SELECT * FROM locations WHERE campaign_id=%s")}
        self.semillas = q("SELECT * FROM session_seeds WHERE campaign_id=%s ORDER BY id")
        self.turnos = {r["turn_id"]: r for r in q(
            """SELECT t.turn_id, t.player_buffer, t.dm_output, t.location_id, t.router_modo, n.name AS ultimo_pnj
                 FROM turn_log t LEFT JOIN npcs n ON n.id = t.router_last_npc WHERE t.campaign_id=%s ORDER BY t.turn_id""")}
        self.deltas = defaultdict(list)
        for r in q("""SELECT entity_type, entity_id, field_name, turn_id, old_value, new_value FROM state_deltas
                       WHERE campaign_id=%s ORDER BY turn_id, id"""):
            self.deltas[(r["entity_type"], str(r["entity_id"]), r["field_name"])].append(r)
        self.promesas = q("""SELECT d.turn_id, d.new_value ->> 'detail' AS texto, n.name AS pnj FROM state_deltas d
                               JOIN npcs n ON n.id = d.entity_id WHERE d.campaign_id=%s AND d.field_name='promise_made'""")
        self.cab = conn.execute("""SELECT world_tone, party_register, rules_visibility, content_boundaries
                                     FROM campaigns WHERE id=%s""", (cid,)).fetchone()

    # -- valor de un campo al inicio de t
    def val(self, etype, eid, campo, actual):
        for d in self.deltas.get((etype, str(eid), campo), ()):
            if d["turn_id"] >= self.t:
                return d["old_value"]
        return actual

    def existe(self, fila):
        return (fila.get("created_at_turn") or 0) < self.t

    def npc_en_t(self, nombre):
        n = self.npc_por_nombre.get(nombre)
        if not n or not self.existe(n):
            return None
        return {**n, "status": _v(self.val("npc", n["id"], "status", n["status"]))}

    def afinidad(self, npc_id):
        d = self.disp.get(npc_id)
        return None if d is None else self.val("npc", npc_id, "affinity", d["affinity"])

    def ents(self):
        return [{"tipo": "npc", "nombre": n["name"]} for n in self.npcs if self.existe(n)]

    def estado_pnj(self, nombre):
        n = self.npc_en_t(nombre)
        if not n:
            return None
        a = self.afinidad(n["id"])
        return {"name": n["name"], "status": n["status"], "affinity": None if a is None else round(float(a), 1),
                "banda": banda(a), "hechos": sum(1 for k in self.con[n["id"]] if k["learned_at_turn"] < self.t),
                "secretos_revelados": sum(1 for s in self.sec[n["id"]]
                                          if s["revealed_at_turn"] is not None and s["revealed_at_turn"] < self.t)}

    # -- respuestas a las consultas de db.Campaña
    def responder(self, sql, p):
        t = self.t
        if "FROM npcs n LEFT JOIN npc_ibf" in sql:
            n = self.npc_en_t(p[1])
            if not n:
                return []
            i = self.ibf.get(n["id"]) or {}
            return [{"id": n["id"], "name": n["name"], "status": n["status"], "bond_text": i.get("bond_text"),
                     "ideal_text": i.get("ideal_text"), "flaw_text": i.get("flaw_text")}]
        if "FROM npc_bond_targets" in sql:
            return self.vin.get(p[0], [])
        if "FROM npc_secrets WHERE npc_id=%s AND revealed_at_turn IS NULL" in sql:
            return [s for s in self.sec[p[0]] if s["revealed_at_turn"] is None or s["revealed_at_turn"] >= t]
        if "AS b FROM npc_disposition" in sql:
            a = self.afinidad(p[0])
            return [] if p[0] not in self.disp else [{"b": banda(a)}]
        if "FROM quests WHERE campaign_id=%s AND status IN" in sql:
            out = []
            for x in self.quests:
                st = self.val("quest", x["id"], "status", x["status"])
                if self.existe(x) and _v(st) in ("unknown", "active"):
                    out.append({"key_title": x["title"], "status": _v(st), "completion_condition": x["completion_condition"]})
            return out
        if "SELECT name, knows_about_party FROM factions" in sql:
            return [{"name": f["name"], "knows_about_party": self.val("faction", f["id"], "knows_about_party", f["knows_about_party"])}
                    for f in self.factions if self.existe(f)]
        if "field_name='promise_made'" in sql:
            return [{"texto": x["texto"], "pnj": x["pnj"]} for x in self.promesas if x["turn_id"] < t]
        if "AS hechos" in sql:
            e = self.estado_pnj(p[1])
            return [e] if e else []
        if "SELECT id, name, species" in sql:
            n = self.npc_en_t(p[1])
            return [n] if n else []
        if "FROM npc_ibf WHERE npc_id" in sql:
            return [self.ibf[p[0]]] if p[0] in self.ibf else []
        if "FROM npc_knowledge" in sql:
            return [k for k in self.con[p[0]] if k["learned_at_turn"] < t]
        if "SELECT content, reveal_condition, revealed_at_turn FROM npc_secrets" in sql:
            return [{**s, "revealed_at_turn": s["revealed_at_turn"] if (s["revealed_at_turn"] is not None
                                                                        and s["revealed_at_turn"] < t) else None}
                    for s in self.sec[p[0]]]
        if "round(affinity,1) AS affinity" in sql:
            if p[0] not in self.disp:
                return []
            a = self.afinidad(p[0])
            return [{"affinity": None if a is None else round(float(a), 1), "banda": banda(a)}]
        if "FROM faction_clocks" in sql:
            return [{"faccion": self.fac_nombre.get(c["faction_id"]), "agenda": c["agenda"], "on_fire_event": c["on_fire_event"]}
                    for c in self.relojes if c["fired_at_turn"] == p[1]]
        if "FROM locations WHERE id=%s" in sql:
            l = self.lugares.get(p[0])
            if not l or not self.existe(l):
                return []
            obs = l["observed_at_turn"] is not None and l["observed_at_turn"] < t
            return [{"id": l["id"], "kind": l["kind"], "detail": self.val("location", l["id"], "detail", l["detail"]),
                     "description_canonical": l["description_canonical"] if obs else None,
                     "observed_at_turn": l["observed_at_turn"] if obs else None}]
        if "FROM session_seeds" in sql:
            return [s for s in self.semillas if s["planted_at_turn"] is None or s["planted_at_turn"] >= t][: p[-1]]
        raise KeyError(f"consulta no prevista: {sql[:120]}")


class _Res:
    def __init__(self, filas):
        self.f = filas

    def fetchone(self):
        return self.f[0] if self.f else None

    def fetchall(self):
        return list(self.f)


class _Conn:
    def __init__(self, est):
        self.e = est

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def execute(self, sql, p=()):
        return _Res(self.e.responder(" ".join(sql.split()), p))


class CampanaEnTurno(bd.Campaña):
    """db.Campaña con la conexión falsa: los métodos reales leen el estado al inicio de est.t."""

    def __init__(self, est):
        super().__init__(est.cid)
        self.est = est

    def _conn(self):
        return _Conn(self.est)

    def _tx(self, conn):
        pass


# ---------------------------------------------------------------- prompts de un turno
def limites(cab):
    cb = cab.get("content_boundaries") or {}
    rojas, velos = cb.get("hard_lines") or [], cb.get("veils") or []
    sc = ("\nLÍMITES DE CONTENIDO\n"
          + f"  líneas rojas (NUNCA aparecen): {', '.join(rojas) if rojas else 'ninguna declarada'}\n"
          + f"  velos (se cortan en negro): {', '.join(velos) if velos else 'ninguno'}\n"
          + "  No escales el material más allá de lo que el estado describe.\n"
          + "  Si la base dice 'desalojo de puestos', es un desalojo de\n"
          + "  puestos: no lo conviertas en algo peor.\n")
    ma = (f"líneas rojas (NUNCA aparecen): {', '.join(rojas) if rojas else 'ninguna declarada'}\n"
          f"velos (se cortan en negro): {', '.join(velos) if velos else 'ninguno'}")
    return sc, ma


def relleno(n_tokens):
    return " palabra" * n_tokens          # ~1 token por repetición; solo para la cota superior


def prompts_turno(camp, est, dc, t, brazo, presentes, cond, log_t):
    """{agente: [(system_key, user_reconstruido, user_cota)]} del turno t en la condición cond ('a'|'b'|'c')."""
    con_estado = cond in ("b", "c")
    cab = est.cab
    lim_sc, lim_ma = limites(cab)
    escena = est.turnos[t - 1]["dm_output"] if (t - 1) in est.turnos else ""
    accion = dc.accion(t)
    buffer_txt, _, _ = dados.resolver_turno(accion, est.cid, t, tabla_modificadores=dados.tabla_pj(dc.pj) if dc.pj else None)
    eventos = camp.eventos_reloj_turno(t - 1) if t > 1 else []
    conf = (f"CONFIGURACIÓN\n  tono: {cab['world_tone']} · registro: {cab['party_register']} · visibilidad de reglas: "
            f"{cab['rules_visibility']}\n")
    if brazo == "G2":
        ctx = camp.contexto_escena(presentes, eventos, con_estado=con_estado)
        u = f"{conf}{lim_sc}{ctx}\nESCENA ACTUAL\n{escena}\n\nTURNO DEL JUGADOR\n{buffer_txt}"
        return {"narrador_sc": [("sc", u, u)]}, {"ctx": len(ctx)}
    out = defaultdict(list)
    prev = [x for k, x in sorted(est.turnos.items()) if k < t][-10:]
    hist = tuple(f["router_modo"] for f in prev[-2:] if f["router_modo"] is not None)
    ultimo = next((f["ultimo_pnj"] for f in reversed(prev) if f["ultimo_pnj"]), None)
    clasif = rtr.clasificar_turno(buffer_txt, presentes, ultimo, hist)
    info = {"responden": clasif["pnj_que_responden"], "modo": clasif["modo"]}
    if clasif["modo"] == "fuera_de_rol":
        u = (f"MODO: tutor\nBUFFER DEL JUGADOR\n{buffer_txt}\n\nCONFIGURACIÓN\n  visibilidad de reglas: "
             f"{cab['rules_visibility']}\n{lim_ma}")
        out["arbitro"].append(("arbitro", u, u))
        info.update(mundo_llm=False, arbitro_llm=True)
        return out, info
    veredicto = None
    if clasif["requiere_arbitro"]:
        b = None
        if clasif["pnj_que_responden"]:
            e = camp.estado_pnj(clasif["pnj_que_responden"][0])
            b = e["banda"] if e else None
        ver = arb.resolver_veredicto(buffer_txt, clasif["altera_estado"], b)
        if ver and ver.get("necesita_juicio"):
            u = (f"MODO: veredicto_sin_tirada\nBUFFER DEL JUGADOR\n{buffer_txt}\n\nCONTEXTO\n{escena}\n"
                 f"disposición del PNJ interpelado: {b or 'n/a'}\n{lim_ma}")
            out["arbitro"].append(("arbitro", u, u))
            veredicto = {"veredicto": "exito_parcial", "razon": ""}       # forma aproximada; la cota la rellena
        else:
            veredicto = ver
    interv, interv_cota = [], []
    for nombre in clasif["pnj_que_responden"]:
        persona = camp.get_persona(nombre, t)
        if not persona:
            continue
        ficha = g1.ficha_pnj_actor(persona, con_estado=con_estado)
        u = f"{ficha}\n\nESCENA ACTUAL\n{escena}\n\nEL JUGADOR ACABA DE HACER/DECIR\n{buffer_txt}"
        out["actor"].append(("actor", u, u))
        linea = (log_t or {}).get("actores", {}).get(nombre, "")
        interv.append({"pnj": nombre, "linea": linea})
        interv_cota.append({"pnj": nombre, "linea": relleno(COTA_SALIDA["actor"])})
    lugar = camp.lugar_estado(est.turnos[t - 1]["location_id"]) if est.turnos.get(t - 1, {}).get("location_id") else None
    res = mun.resolver_mundo(lugar, eventos, camp.semillas_sin_ubicar(), "?" in buffer_txt and not clasif["pnj_que_responden"])
    boceto, boceto_cota = res["descripcion"], res["descripcion"]
    if res["necesita_llm"]:
        u = (f"lugar_necesita_boceto: {res['lugar_necesita_boceto']}\nfijar_al_responder: {res['fijar_al_responder']}\n"
             f"semilla_candidata: {json.dumps(res['semilla_candidata'], ensure_ascii=False)}\n\n"
             f"CONTEXTO\n{escena}\n\nTURNO DEL JUGADOR\n{buffer_txt}\n{lim_ma}")
        out["mundo"].append(("mundo", u, u))
        boceto_cota = relleno(COTA_SALIDA["mundo"])
    info.update(mundo_llm=res["necesita_llm"], arbitro_llm=bool(out["arbitro"]))
    reloj = g1.renderizar_eventos_reloj(eventos)
    ctxn = camp.contexto_escena_narrador(presentes, con_estado=con_estado)

    def narr(iv, bo):
        partes = ([f"ya ocurrió y aún no se narró:\n{reloj}"] if reloj else []) + ([bo] if bo else [])
        frag = {"modo": clasif["modo"], "veredicto": veredicto, "intervenciones": iv,
                "boceto_mundo": "\n\n".join(partes) or None, "faltantes": []}
        return (f"{conf}{lim_ma}\n\nFRAGMENTOS\n{json.dumps(frag, ensure_ascii=False, indent=2, default=str)}\n\n"
                f"CONTEXTO ADICIONAL DE LA BASE\n{ctxn}\n\nESCENA ANTERIOR\n{escena}\n\nTURNO DEL JUGADOR\n{buffer_txt}")
    cota_arb = relleno(COTA_SALIDA["arbitro"]) if out["arbitro"] else ""
    out["narrador_ma"].append(("narrador", narr(interv, boceto), narr(interv_cota, boceto_cota) + cota_arb))
    return out, info


# ---------------------------------------------------------------- recorrido
def percentiles(xs):
    xs = sorted(xs)
    if not xs:
        return None
    p95 = xs[min(len(xs) - 1, int(round(0.95 * (len(xs) - 1))))]
    return {"n": len(xs), "mediana": statistics.median(xs), "p95": p95, "max": xs[-1], "media": round(statistics.mean(xs), 1)}


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    solo = sys.argv[sys.argv.index("--pares") + 1].split(",") if "--pares" in sys.argv else None
    contar, sist = tokenizador(), prompts_sistema()
    el = D43.elegibles()
    bit = {}
    for ruta in sorted((RAIZ / "datos" / "logs").rglob("*_bitacora_completa.md")):
        m = re.match(r"par(\d+)_(g[12])_", ruta.name)
        if m and 7 <= int(m.group(1)) <= 27 and (solo is None or m.group(1) in solo):
            bit[(m.group(1), m.group(2).upper())] = leer_bitacora(ruta)
    filas, calib, router_ok, pres_ok, llm_ok = [], Counter(), Counter(), Counter(), Counter()
    with R.abrir_conexion() as conn:
        for par in R.cargar_pares():
            pp = f"{int(par['par']):02d}"
            if not (7 <= int(pp) <= 27) or (solo and pp not in solo):
                continue
            for brazo in ("G1", "G2"):
                cid = par["campaign_g1" if brazo == "G1" else "campaign_g2"]
                est, dc = Estado(conn, cid), R.DatosCampana(conn, cid, brazo, pp)
                camp, log = CampanaEnTurno(est), bit.get((pp, brazo), {})
                eleg = el.get((pp, brazo), {})
                pres = {"a": [], "c": []}
                for t in range(1, max(est.turnos) + 1):
                    if t > 1400 or (t - 1) not in est.turnos or t not in est.turnos:
                        continue
                    est.t = t
                    escena = est.turnos[t - 1]["dm_output"] or ""
                    for k, filtrar in (("a", False), ("c", True)):
                        pres[k] = esc.detectar_presentes(est.ents(), escena, camp.estado_pnj, pres[k], dc.nombres_pj, filtrar=filtrar)
                    lt = log.get(t)
                    if lt and lt["presente0"] is not None:
                        pres_ok[(brazo, (pres["a"][:1] or [None])[0] == lt["presente0"])] += 1
                    if t not in eleg:
                        continue
                    estados = {v[0] for v in eleg[t].values()}
                    for cond in ("a", "b", "c"):
                        pr, info = prompts_turno(camp, est, dc, t, brazo, pres["c" if cond == "c" else "a"], cond, lt)
                        if cond == "a" and lt:
                            if brazo == "G2" and lt["ctx"] is not None:
                                calib[lt["ctx"] == info["ctx"]] += 1
                            if brazo == "G1" and lt["responden"] is not None:
                                router_ok[sorted(lt["responden"]) == sorted(info["responden"])] += 1
                                for ag in ("mundo_llm", "arbitro_llm"):
                                    llm_ok[(ag, lt[ag] == info[ag])] += 1
                        for agente, lista in pr.items():
                            for sk, u, uc in lista:
                                filas.append({"par": pp, "brazo": brazo, "turn_id": t, "condicion": cond, "agente": agente,
                                              "estado": "|".join(sorted(estados)), "tokens": contar(sist[sk], u),
                                              "tokens_cota": contar(sist[sk], uc) if uc != u else None})
                print(pp, brazo, len(eleg), "elegibles", flush=True)
    for f in filas:
        f["tokens_cota"] = f["tokens_cota"] or f["tokens"]
    with open(SAL / "d48_longitud_por_turno.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    resumen = {}
    for b in ("G1", "G2"):
        for cond in ("a", "b", "c"):
            for ag in sorted({f["agente"] for f in filas if f["brazo"] == b}):
                xs = [f for f in filas if f["brazo"] == b and f["condicion"] == cond and f["agente"] == ag]
                if xs:
                    resumen[f"{b}|{cond}|{ag}"] = {"reconstruido": percentiles([f["tokens"] for f in xs]),
                                                   "cota": percentiles([f["tokens_cota"] for f in xs])}
    excl = sorted({(f["par"], f["brazo"], f["turn_id"]) for f in filas if f["tokens_cota"] > UMBRAL})
    n_el = Counter((f["brazo"]) for f in {(f["par"], f["brazo"], f["turn_id"]): f for f in filas}.values())
    out = {"estatus": "descriptivo (D48, Paso 0 del plan de impacto)", "umbral_tokens": UMBRAL,
           "turnos_elegibles": dict(n_el), "excluidos_por_umbral": [list(x) for x in excl],
           "proporcion_excluida": {b: sum(1 for x in excl if x[1] == b) / n_el[b] for b in n_el},
           "calibracion_sc_contexto_caracteres": {"coincide": calib[True], "no_coincide": calib[False],
                                                  "proporcion": calib[True] / max(1, sum(calib.values()))},
           "router_g1_coincide_con_bitacora": {"si": router_ok[True], "no": router_ok[False],
                                               "proporcion": router_ok[True] / max(1, sum(router_ok.values()))},
           "llamadas_llm_g1_coinciden_con_bitacora": {f"{a}|{k}": v for (a, k), v in sorted(llm_ok.items(), key=str)},
           "primer_presente_coincide_con_bitacora": {f"{b}|{k}": v for (b, k), v in sorted(pres_ok.items(), key=str)},
           "tokens_por_brazo_condicion_agente": resumen,
           "tokenizador": "google/gemma-4-31b-it tokenizer.json + chat_template.jinja (system + user + inicio de respuesta)"}
    (SAL / "d48_longitud_prompts.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("turnos_elegibles", "proporcion_excluida", "calibracion_sc_contexto_caracteres",
                                          "router_g1_coincide_con_bitacora", "llamadas_llm_g1_coinciden_con_bitacora",
                                          "primer_presente_coincide_con_bitacora")},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
