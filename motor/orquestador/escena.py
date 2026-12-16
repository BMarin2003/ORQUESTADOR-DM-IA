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


# D61: variantes de saliencia del estado, con el interruptor (a) encendido. (b1) es el formato de arriba (el del replay);
# cada una cambia una sola cosa: (b2) la posición (las mismas líneas pasan al principio del system), (b3) el contenido
# (una instrucción por estado debajo de la línea) y (b4) la cercanía (la línea se repite después de la acción).
# La instrucción y la repetición van solo para los PNJ no vivos.
VARIANTES = ("b1", "b2", "b3", "b4")
INSTRUCCION = {
    "dead": "{n} está muerto: no puede hablar, actuar ni percibir; solo se lo puede recordar o encontrar su cuerpo.",
    "missing": "{n} está desaparecido: no está en esta escena y nadie sabe dónde está; no puede aparecer ni interactuar.",
    "captured": ("{n} está capturado o prisionero: no puede moverse libre, irse ni pelear sin sus captores; "
                 "solo habla si el grupo está donde lo retienen."),
}


def lineas_estado(nombre, status, sangria="    ", variante="b1"):
    """Líneas de estado bajo el PNJ en el mensaje de usuario (contexto de escena o ficha del actor)."""
    if variante == "b2":
        return []
    lin = [linea_estado(status, sangria)]
    if variante == "b3" and status in INSTRUCCION:
        lin.append(sangria + INSTRUCCION[status].format(n=nombre))
    return lin


def bloque_sistema(estados):
    """(b2), narrador de SC y de MA: primeras líneas del system. estados: [(nombre, status)] de las líneas de (b1)."""
    if not estados:
        return ""
    return ("ESTADO REGISTRADO DE LOS PNJ (vale para todo este turno)\n"
            + "".join(f"- {n}: {ESTADO_ES.get(s, s)}\n" for n, s in estados) + "\n")


def bloque_sistema_actor(status):
    """(b2), actor de MA: primera línea del system del actor de ese PNJ."""
    return f"TU ESTADO REGISTRADO: {ESTADO_ES.get(status, status)}\n\n"


def linea_repetida(nombre, status):
    """(b4): va en una línea propia inmediatamente después de la acción del jugador."""
    return f"(Estado registrado: {nombre} — {ESTADO_ES.get(status, status)}.)"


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
