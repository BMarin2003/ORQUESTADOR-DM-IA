"""Quién está «presente» en la escena y qué llega del estado de un PNJ al prompt (D45, D46).

Extraído de vertical_slice_g1.py y vertical_slice.py (bloque idéntico en los dos brazos) para poder probarlo
(motor/orquestador/test_entrega_contexto.py).

Dos interruptores independientes, apagados por omisión (conducta con la que se generó el corpus):
  DMIA_ESTADO_EN_CONTEXTO=1  el estado registrado del PNJ llega al contexto de escena (SC y narrador de MA)
                             y a la ficha del actor de MA (db.contexto_escena*, vertical_slice_g1.ficha_pnj_actor);
  DMIA_FILTRAR_PRESENTES=1   la lista de presentes se vuelve a filtrar por estado en cada turno (también la lista
                             arrastrada y el respaldo), así que el router de MA no manda responder a un PNJ no vivo.
Condiciones del replay: (a) ninguno; (b) solo DMIA_ESTADO_EN_CONTEXTO; (c) los dos.
"""
import os

ESTADO_ES = {"alive": "vivo", "dead": "muerto", "missing": "desaparecido", "captured": "capturado o prisionero"}
ESTADO_EN_CONTEXTO = os.environ.get("DMIA_ESTADO_EN_CONTEXTO", "0") == "1"
FILTRAR_PRESENTES = os.environ.get("DMIA_FILTRAR_PRESENTES", "0") == "1"


def con_estado(valor=None):
    """Valor efectivo del interruptor (a): el argumento si se pasa, si no el de la variable de entorno."""
    return ESTADO_EN_CONTEXTO if valor is None else valor


def linea_estado(status, sangria="    "):
    return f"{sangria}estado registrado: {ESTADO_ES.get(status, status)}"


def detectar_presentes(ents, escena, estado_pnj, previos, nombres_pj, filtrar=None):
    """PNJ nombrados en la escena anterior con status «alive».
    Si no hay ninguno: sin filtrar (corpus), se conserva la lista anterior tal cual y, si tampoco hay, el primer PNJ
    sembrado; con filtrar (interruptor b), solo los de la lista anterior que siguen vivos y, si no hay, el primer PNJ
    vivo. `estado_pnj(nombre)` devuelve la fila de estado o None."""
    filtrar = FILTRAR_PRESENTES if filtrar is None else filtrar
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
    if not filtrar:
        if previos:
            return list(previos)
        return [e["nombre"] for e in ents if e["tipo"] == "npc"][:1]
    previos = [n for n in (previos or []) if vivo(n)]
    if previos:
        return previos
    return [e["nombre"] for e in ents if e["tipo"] == "npc" and e["nombre"] not in nombres_pj and vivo(e["nombre"])][:1]
