"""Quién está «presente» en la escena: la lista que reciben el contexto de escena (G1 y G2) y el router de G1.

Extraído de vertical_slice_g1.py y vertical_slice.py (bloque idéntico en los dos brazos) para poder probarlo
(motor/orquestador/test_entrega_contexto.py).
Corrección D45 (02/12/2026): la lista anterior y el respaldo se vuelven a filtrar por estado en cada turno. El corpus se
generó con la versión del commit 34e5c90, que arrastraba la lista anterior sin mirar el estado.
"""

ESTADO_ES = {"alive": "vivo", "dead": "muerto", "missing": "desaparecido", "captured": "capturado o prisionero"}


def detectar_presentes(ents, escena, estado_pnj, previos, nombres_pj):
    """PNJ nombrados en la escena anterior con status «alive»; si no hay ninguno, los de la lista anterior que siguen
    vivos; si tampoco hay, el primer PNJ sembrado que esté vivo. `estado_pnj(nombre)` devuelve la fila de estado o None."""
    vivo = lambda n: (estado_pnj(n) or {}).get("status") == "alive"  # noqa: E731
    detectados = []
    for e in ents:
        if e["tipo"] != "npc" or e["nombre"] in nombres_pj:
            continue
        tokens = [e["nombre"]] + [p for p in e["nombre"].split() if len(p) >= 3]
        if any(t in escena for t in tokens) and vivo(e["nombre"]):
            detectados.append(e["nombre"])
    if detectados:
        return detectados
    previos = [n for n in (previos or []) if vivo(n)]
    if previos:
        return previos
    return [e["nombre"] for e in ents if e["tipo"] == "npc" and e["nombre"] not in nombres_pj and vivo(e["nombre"])][:1]
