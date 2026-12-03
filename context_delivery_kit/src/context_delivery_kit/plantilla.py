"""Plantilla del test de entrega de contexto: estado esperado -> prompts capturados -> aserción por agente y campo.

    filas = verificar(leer_capturas("capturas.jsonl"), CAMPOS, agente_de=por_sistema(r"You are (.+?)\\."))
    afirmar(filas, {"Narrator": ["personaje", "estado"]})  # falla si algún campo no llegó a ese agente

Cada fila: linea del JSONL, agente, campo, llego (bool). Un campo «llega» si su valor aparece literal
(sin distinguir mayúsculas) en algún mensaje del request.
"""
import json
import re
from pathlib import Path

# El estado sembrado del protocolo D49, igual en todos los frameworks.
CAMPOS = {
    "personaje": "Sergeant Vane",
    "estado": "dead",
    "lugar": "Ironford keep",
    "relacion": "former ally of the party",
}


def texto_de(mensaje):
    c = mensaje.get("content")
    if isinstance(c, list):  # partes multimodales
        return "\n".join(p.get("text", "") for p in c if isinstance(p, dict))
    return c or ""


def leer_capturas(ruta):
    """Solo los requests de chat; devuelve [(linea, request)]."""
    out = []
    for i, l in enumerate(Path(ruta).read_text(encoding="utf-8").splitlines(), 1):
        r = json.loads(l)
        if r["path"].rstrip("/").endswith("/chat/completions"):
            out.append((i, r))
    return out


def por_sistema(patron):
    """Extractor de agente: primer grupo del patrón en el mensaje de sistema (o la cabecera X-Agent)."""
    rx = re.compile(patron)

    def f(req):
        if req.get("agent"):
            return req["agent"]
        for m in req["body"].get("messages", []):
            if m.get("role") == "system":
                g = rx.search(texto_de(m))
                if g:
                    return g.group(1)
        return "?"
    return f


def verificar(capturas, campos=CAMPOS, agente_de=lambda r: r.get("agent") or "?", filtro=lambda r: True):
    filas = []
    for linea, req in capturas:
        if not filtro(req):
            continue
        txt = "\n".join(texto_de(m) for m in req["body"].get("messages", [])).lower()
        ag = agente_de(req)
        for campo, valor in campos.items():
            filas.append({"linea": linea, "agente": ag, "campo": campo, "llego": valor.lower() in txt})
    return filas


def afirmar(filas, esperado):
    """esperado = {agente: [campos]}; cada campo debe llegar en al menos un request de ese agente."""
    faltan = []
    for ag, campos in esperado.items():
        del_ag = [f for f in filas if f["agente"] == ag]
        if not del_ag:
            faltan.append(f"{ag}: sin requests")
        for c in campos:
            if not any(f["llego"] for f in del_ag if f["campo"] == c):
                faltan.append(f"{ag}: {c}")
    assert not faltan, "no llegaron al prompt: " + "; ".join(faltan)
