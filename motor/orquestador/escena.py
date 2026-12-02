"""Quién está «presente» en la escena: la lista que reciben el contexto de escena (G1 y G2) y el router de G1.

Extraído de vertical_slice_g1.py y vertical_slice.py (bloque idéntico en los dos brazos) para poder probarlo
(motor/orquestador/test_entrega_contexto.py). Esta versión reproduce la conducta con la que se generó el corpus.
"""

ESTADO_ES = {"alive": "vivo", "dead": "muerto", "missing": "desaparecido", "captured": "capturado o prisionero"}


def detectar_presentes(ents, escena, estado_pnj, previos, nombres_pj):
    """PNJ nombrados en la escena anterior con status «alive»; si no hay ninguno, se conserva la lista anterior;
    si tampoco hay, el primer PNJ sembrado. `estado_pnj(nombre)` devuelve la fila de estado o None."""
    detectados = []
    for e in ents:
        if e["tipo"] != "npc" or e["nombre"] in nombres_pj:
            continue
        tokens = [e["nombre"]] + [p for p in e["nombre"].split() if len(p) >= 3]
        if any(t in escena for t in tokens):
            estado = estado_pnj(e["nombre"])
            if estado and estado["status"] == "alive":
                detectados.append(e["nombre"])
    if detectados:
        return detectados
    if previos:
        return list(previos)
    npcs_conocidos = [e["nombre"] for e in ents if e["tipo"] == "npc"]
    return npcs_conocidos[:1]
