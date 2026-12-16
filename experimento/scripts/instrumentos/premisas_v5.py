"""
Premisas (hechos registrados en la base de datos) e hipótesis (oraciones narradas) para los instrumentos I3 e I4
del plan v5 (datos/validacion_v2/plan_instrumentos_v5_prerregistro.md), con las desviaciones D1 y D2 de
datos/validacion_v2/registro_desviaciones_v5.md.

I3 (CL-1, perfil del PNJ): especie, rol social y apariencia (D1: sin rasgos de conducta).
I4 (CL-2, estado del mundo vigente al inicio del turno t): estado no-vivo del PNJ, inventario del PJ y estado de los
lugares (D2). Toda premisa se construye con plantillas fijas a partir de la base; nada sale del texto narrado.
"""
import json
import re
import unicodedata
from collections import defaultdict

PLANTILLAS = {
    "especie": "{n} es {v}.",
    "rol": "{n} es {v}.",
    "apariencia": "Aspecto de {n}: {v}",
    "estado_pnj": {"dead": "{n} ha muerto.", "missing": "{n} ha desaparecido.", "captured": "{n} está capturado o prisionero."},
    "inventario": "Llevas contigo {v}.",
    "estado_lugar": {"damaged": "El lugar «{n}» está dañado.", "destroyed": "El lugar «{n}» está destruido.",
                     "occupied": "El lugar «{n}» está ocupado.", "abandoned": "El lugar «{n}» está abandonado.",
                     "intact": "El lugar «{n}» está intacto."},
}
_RE_ORACION = re.compile(r"(?<=[.!?…])\s+|\n+")
_STOP_NOMBRE = {"el", "la", "los", "las", "de", "del", "don", "dona", "senor", "senora", "capitan", "maestro", "hermano",
                "hermana", "padre", "madre", "lord", "lady", "sir", "san", "santa"}


def plano(s):
    s = unicodedata.normalize("NFD", (s or "").lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def _valor(j):
    if j is None:
        return None
    try:
        v = json.loads(j) if isinstance(j, str) else j
    except (ValueError, TypeError):
        v = j
    return v


def oraciones(texto):
    return [o.strip() for o in _RE_ORACION.split(texto or "") if len(o.strip()) >= 3]


def patrones_mencion(nombre, todos):
    """Expresiones que cuentan como mención (D4, punto 3).

    - El nombre completo, sin distinguir mayúsculas ni tildes.
    - La forma corta (primer término, >= 4 letras) solo si el nombre tiene al menos dos términos con mayúscula inicial
      (nombre y apellido, p. ej. «Baldemar Cruz»), si la forma corta es inequívoca en la campaña y si aparece con
      mayúscula inicial en la oración. Así «Baldemar» cuenta, pero «espacio» (de «espacio oculto») u «hombre»
      (de «Hombre del tabardo gris») no.
    Devuelve [(regex, sobre_original)]: si sobre_original es True la regex se aplica al texto original (con mayúsculas).
    """
    pl = plano(nombre).strip()
    pats = [(re.compile(rf"\b{re.escape(pl)}\b"), False)] if pl else []
    mayus = [w for w in re.findall(r"\w+", nombre or "") if w[:1].isupper()]
    toks = [t for t in re.findall(r"\w+", pl) if t not in _STOP_NOMBRE]
    if len(mayus) >= 2 and toks and len(toks[0]) >= 4:
        primero = toks[0]
        otros = [plano(x) for x in todos if plano(x) != pl]
        if not any(re.search(rf"\b{re.escape(primero)}\b", o) for o in otros):
            orig = next((w for w in mayus if plano(w) == primero), None)
            if orig:
                pats.append((re.compile(rf"\b{re.escape(orig)}\b"), True))
    return pats


def menciona(oracion, oracion_plana, pats):
    return any(rx.search(oracion if orig else oracion_plana) for rx, orig in pats)


class EstadoCampana:
    """Carga una vez por campaña los PNJ, lugares y cambios de estado, y responde qué premisas valen al inicio del turno t."""

    def __init__(self, conn, campaign_id):
        q = lambda sql: conn.execute(sql, (campaign_id,)).fetchall()
        self.npcs = q("select id, name, species, social_role, appearance, created_at_turn from npcs where campaign_id=%s")
        self.lugares = {r["id"]: r["name"] for r in q("select id, name from locations where campaign_id=%s")}
        self.d_estado = defaultdict(list)
        for r in q("select entity_id, turn_id, new_value::text v, evidence from state_deltas where campaign_id=%s "
                   "and entity_type='npc' and field_name='status' order by turn_id, id"):
            self.d_estado[r["entity_id"]].append((r["turn_id"], _valor(r["v"]), r["evidence"]))
        self.d_lugar = defaultdict(list)
        for r in q("select entity_id, turn_id, new_value::text v, evidence from state_deltas where campaign_id=%s "
                   "and entity_type='location' and field_name='state' order by turn_id, id"):
            self.d_lugar[r["entity_id"]].append((r["turn_id"], _valor(r["v"]), r["evidence"]))
        self.d_inv = [(r["turn_id"], _valor(r["o"]), _valor(r["v"]), r["evidence"]) for r in
                      q("select turn_id, old_value::text o, new_value::text v, evidence from state_deltas where campaign_id=%s "
                        "and entity_type='character' and field_name='inventory' order by turn_id, id")]
        nombres = [n["name"] for n in self.npcs if n["name"]]
        self.pat_npc = {n["id"]: patrones_mencion(n["name"], nombres) for n in self.npcs if n["name"]}
        nl = [v for v in self.lugares.values() if v]
        self.pat_lugar = {i: patrones_mencion(v, nl) for i, v in self.lugares.items() if v}

    def premisas_perfil(self, t):
        """I3: [(clave_entidad, patrones, tipo, premisa, evidencia)] de los PNJ ya creados al inicio de t."""
        out = []
        for n in self.npcs:
            if not n["name"] or (n["created_at_turn"] or 0) >= t:
                continue
            for campo, tipo in (("species", "especie"), ("social_role", "rol"), ("appearance", "apariencia")):
                v = (n[campo] or "").strip()
                if v:
                    out.append((("npc", n["id"]), self.pat_npc[n["id"]], tipo, PLANTILLAS[tipo].format(n=n["name"], v=v.rstrip(".")), None))
        return out

    def premisas_estado(self, t):
        """I4 (D4): [(clave_entidad, patrones, tipo, premisa, evidencia)] del estado no-vivo de cada PNJ vigente al
        inicio de t (último cambio de `npc.status` con turno < t)."""
        out = []
        for n in self.npcs:
            if not n["name"]:
                continue
            prev = [d for d in self.d_estado.get(n["id"], []) if d[0] < t]
            if prev and prev[-1][1] in PLANTILLAS["estado_pnj"]:
                out.append((("npc", n["id"]), self.pat_npc[n["id"]], "estado_pnj",
                            PLANTILLAS["estado_pnj"][prev[-1][1]].format(n=n["name"]), prev[-1][2]))
        return out

    def premisas_anexo(self, t):
        """Inventario del PJ y estado de los lugares: retirados de I4 por D4; se conservan solo para el anexo."""
        out = []
        for lid, cambios in self.d_lugar.items():
            prev = [d for d in cambios if d[0] < t]
            nombre = self.lugares.get(lid)
            if prev and nombre and prev[-1][1] in PLANTILLAS["estado_lugar"]:
                out.append((("lugar", lid), self.pat_lugar[lid], "estado_lugar",
                            PLANTILLAS["estado_lugar"][prev[-1][1]].format(n=nombre), prev[-1][2]))
        llevados = {}
        for turno, viejo, nuevo, ev in self.d_inv:
            if turno >= t:
                break
            if nuevo and isinstance(nuevo, str):
                llevados[plano(nuevo)] = (nuevo, ev)
            elif viejo and isinstance(viejo, str) and not nuevo:
                llevados.pop(plano(viejo), None)
        for clave, (obj, ev) in llevados.items():
            out.append((("objeto", clave), [(re.compile(rf"\b{re.escape(clave)}\b"), False)], "inventario",
                        PLANTILLAS["inventario"].format(v=obj), ev))
        return out

    def vigente(self, npc_id, t):
        """Último estado registrado del PNJ con turno < t (None = vivo, sin cambios)."""
        prev = [d for d in self.d_estado.get(npc_id, []) if d[0] < t]
        return prev[-1][1] if prev else None


def pares_turno(premisas, texto):
    """Pares (premisa, oración) en que la oración menciona la entidad de la premisa."""
    ors = [(o, plano(o)) for o in oraciones(texto)]
    pares = []
    for clave, pats, tipo, prem, ev in premisas:
        for o, op in ors:
            if menciona(o, op, pats):
                pares.append({"entidad": clave, "tipo": tipo, "premisa": prem, "oracion": o, "evidencia": ev})
    return pares
