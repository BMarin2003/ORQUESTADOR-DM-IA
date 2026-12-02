"""Estado de los PNJ en cada turno, reconstruido del registro de cambios (D46).

Cada cambio pasa por apply_delta() o create_entity() y queda en state_deltas con turn_id (NOT NULL) y valor anterior
y nuevo (motor/migrations/001_schema.sql: tabla en la línea 692, escrituras en 1108 y 1497). El id es bigserial, así
que dentro de un turno el orden de los cambios es exacto.

estados_en(conn, campaign_id, t) devuelve {npc_id: (nombre, status)} después de aplicar los cambios con turn_id <= t:
  - un PNJ existe en t si fue sembrado (sin delta «_created») o si su «_created» tiene turn_id <= t;
  - su status inicial es el old_value del primer cambio de status, o el status actual si nunca cambió.
La bitácora imprime al abrir el turno t el estado anterior a ese turno, que es estados_en(..., t - 1).
"""


def _valor(v):
    return v.get("status") if isinstance(v, dict) else v


def linea_de_tiempo(conn, campaign_id):
    """(pnj, creados, cambios) de una campaña, para consultar muchos turnos sin repetir las consultas."""
    pnj = {r[0]: (r[1], r[2]) for r in conn.execute(
        "SELECT id, name, status FROM npcs WHERE campaign_id=%s", (campaign_id,)).fetchall()}
    creados = {r[0]: r[1] for r in conn.execute(
        """SELECT entity_id, min(turn_id) FROM state_deltas WHERE campaign_id=%s AND entity_type='npc'
           AND field_name='_created' GROUP BY entity_id""", (campaign_id,)).fetchall()}
    cambios = conn.execute(
        """SELECT entity_id, turn_id, old_value, new_value FROM state_deltas
           WHERE campaign_id=%s AND entity_type='npc' AND field_name='status' ORDER BY turn_id, id""",
        (campaign_id,)).fetchall()
    return pnj, creados, cambios


def estados_desde(linea, t):
    pnj, creados, cambios = linea
    inicial = {}
    for eid, _, viejo, _ in cambios:
        inicial.setdefault(eid, _valor(viejo))
    est = {eid: (nombre, inicial.get(eid) or actual) for eid, (nombre, actual) in pnj.items()
           if creados.get(eid, 0) <= t}
    for eid, turno, _, nuevo in cambios:
        if turno > t:
            break
        if eid in est:
            est[eid] = (est[eid][0], _valor(nuevo))
    return est


def estados_en(conn, campaign_id, t):
    return estados_desde(linea_de_tiempo(conn, campaign_id), t)
