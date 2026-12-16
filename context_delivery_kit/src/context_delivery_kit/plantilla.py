"""Context-delivery test template: expected state -> captured prompts -> assertion per agent and field.

    filas = verificar(leer_capturas("capturas.jsonl"), CAMPOS, agente_de=por_sistema(r"You are (.+?)\\."))
    afirmar(filas, {"Narrator": ["personaje", "estado"]})  # fails if a field did not reach that agent

Each row: JSONL line, agent, field, arrived (bool). A field "arrives" if its value appears verbatim
(case-insensitive) in any message of the request. Field keys are Spanish (personaje = character, estado = status,
lugar = location, relacion = relation) because the kit comes from a Spanish-language study.
"""
import json
import re
from pathlib import Path

# The seeded state of the protocol, identical in every framework.
CAMPOS = {
    "personaje": "Sergeant Vane",
    "estado": "dead",
    "lugar": "Ironford keep",
    "relacion": "former ally of the party",
}


def texto_de(mensaje):
    c = mensaje.get("content")
    if isinstance(c, list):  # multimodal parts
        return "\n".join(p.get("text", "") for p in c if isinstance(p, dict))
    return c or ""


def leer_capturas(ruta):
    """Chat requests only; returns [(line, request)]."""
    out = []
    for i, l in enumerate(Path(ruta).read_text(encoding="utf-8").splitlines(), 1):
        r = json.loads(l)
        if r["path"].rstrip("/").endswith("/chat/completions"):
            out.append((i, r))
    return out


def por_sistema(patron):
    """Agent extractor: first group of the pattern in the system message (or the X-Agent header)."""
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
    """esperado = {agent: [fields]}; each field must arrive in at least one request of that agent."""
    faltan = []
    for ag, campos in esperado.items():
        del_ag = [f for f in filas if f["agente"] == ag]
        if not del_ag:
            faltan.append(f"{ag}: no requests")
        for c in campos:
            if not any(f["llego"] for f in del_ag if f["campo"] == c):
                faltan.append(f"{ag}: {c}")
    assert not faltan, "did not reach the prompt: " + "; ".join(faltan)
