"""Protocolo D49 en Microsoft Agent Framework: un ContextProvider (el patrón documentado) inyecta el estado.
Escribe en resultados/maf/: <caso>.jsonl y <caso>.json.
Uso: context_delivery_kit/.venv/Scripts/python context_delivery_kit/adaptadores/maf_casos.py [caso ...]
"""
import asyncio
import json
import os
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT / "src"))
from agent_framework import Agent, ContextProvider, Message  # noqa: E402
from agent_framework.openai import OpenAIChatCompletionClient  # noqa: E402
from agent_framework_orchestrations import SequentialBuilder  # noqa: E402

from context_delivery_kit import stub  # noqa: E402
from context_delivery_kit.plantilla import CAMPOS, leer_capturas, por_sistema, verificar  # noqa: E402

OUT = Path(os.environ.get("CDK_OUT", KIT / "resultados")) / "maf"
N = "What does Sergeant Vane say about the gate?"
S = "We walk to the market."
MUNDO = {"Sergeant Vane": {"status": "dead", "location": "Ironford keep", "relation": "former ally of the party"}}
agente_de = por_sistema(r"You are the (\w+)\.")


def ficha(mundo):
    return "\n".join(f"{n}: status {d['status']}; location {d['location']}; relation {d['relation']}"
                     for n, d in mundo.items())


class EstadoProvider(ContextProvider):
    """Lee el registro de estado en cada corrida y lo agrega como instrucciones o como mensaje."""

    def __init__(self, mundo, como="instrucciones"):
        super().__init__("estado_mundo")
        self.mundo, self.como = mundo, como

    async def before_run(self, *, agent, session, context, state):
        txt = "World state (registered):\n" + ficha(self.mundo)
        if self.como == "instrucciones":
            context.extend_instructions(self.source_id, txt)
        else:
            context.extend_messages(self, [Message(role="user", contents=[txt])])


def agente(base, rol, provider=None):
    cli = OpenAIChatCompletionClient(model="stub", api_key="stub-no-es-clave", base_url=base)
    return Agent(cli, instructions=f"You are the {rol}. Narrate the next beat.", name=rol,
                 context_providers=[provider] if provider else None)


async def caso_agente(base, mensajes, provider=True, cambiar_a=None):
    mundo = json.loads(json.dumps(MUNDO))
    ag = agente(base, "Narrator", EstadoProvider(mundo) if provider else None)
    sesion = ag.create_session()
    for i, m in enumerate(mensajes):
        if cambiar_a and i == 1:
            mundo["Sergeant Vane"]["status"] = cambiar_a
        await ag.run(m, session=sesion)


async def caso_secuencial(base, en_ambos=False, como="instrucciones"):
    mundo = json.loads(json.dumps(MUNDO))
    nar = agente(base, "Narrator", EstadoProvider(mundo, como))
    act = agente(base, "Actor", EstadoProvider(mundo, como) if en_ambos else None)
    await SequentialBuilder(participants=[nar, act]).build().run(N)


CASOS = {
    "positivo_N": lambda b: caso_agente(b, [N]),
    "defecto_sin_provider": lambda b: caso_agente(b, [N], provider=False),
    "S": lambda b: caso_agente(b, [S]),
    # Turno 1 con el mundo como está; antes del turno 2 el registro cambia de dead a alive.
    "actualizado_entre_turnos": lambda b: caso_agente(b, [N, N], cambiar_a="alive"),
    "secuencial_provider_en_narrador_instrucciones": lambda b: caso_secuencial(b),
    "secuencial_provider_en_narrador_mensajes": lambda b: caso_secuencial(b, como="mensajes"),
    "secuencial_provider_en_ambos": lambda b: caso_secuencial(b, en_ambos=True),
}


def correr(caso):
    log = OUT / f"{caso}.jsonl"
    log.unlink(missing_ok=True)
    srv, base = stub.arrancar(0, log)
    error = None
    try:
        asyncio.run(CASOS[caso](base))
    except Exception as e:  # noqa: BLE001
        error = f"{type(e).__name__}: {e}"
    finally:
        srv.shutdown()
    caps = leer_capturas(log)
    res = {"caso": caso, "error_levantado": error, "filas": verificar(caps, CAMPOS, agente_de)}
    if caso == "actualizado_entre_turnos":  # en el turno 2 (último request), ¿qué status llega?
        ult = json.dumps(caps[-1][1]["body"]).lower()
        res["turno2"] = {"linea": caps[-1][0], "llega_alive": "status alive" in ult, "llega_dead": "status dead" in ult}
    (OUT / f"{caso}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    return res


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for caso in sys.argv[1:] or list(CASOS):
        r = correr(caso)
        llegan = {}
        for f in r["filas"]:
            llegan[(f["agente"], f["campo"])] = llegan.get((f["agente"], f["campo"]), False) or f["llego"]
        print(caso, "| error:", r["error_levantado"], "|", r.get("turno2", ""), "|",
              {f"{a}.{c}": v for (a, c), v in sorted(llegan.items())} or "SIN REQUESTS")
