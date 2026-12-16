"""Protocolo D49 en CrewAI: memoria unificada (Memory) sembrada con el estado y pasada a la Crew.
Cada caso corre en un proceso hijo con su propio stub y su propio almacén LanceDB. Escribe en resultados/crewai/:
<caso>.jsonl (requests capturados), <caso>.json (filas de la verificación) y <caso>.consola.txt (lo que vio el usuario).
Uso: context_delivery_kit/.venv/Scripts/python context_delivery_kit/adaptadores/crewai_casos.py [caso ...]
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT / "src"))
os.environ.update({"CREWAI_DISABLE_TELEMETRY": "true", "OTEL_SDK_DISABLED": "true", "CREWAI_TRACING_ENABLED": "false",
                   "CREWAI_DISABLE_TRACKING": "true", "OPENAI_API_KEY": "stub-no-es-clave"})
from context_delivery_kit import stub  # noqa: E402
from context_delivery_kit.plantilla import CAMPOS, leer_capturas, por_sistema, verificar  # noqa: E402

OUT = KIT / "resultados" / "crewai"
SEMILLA = ("Sergeant Vane, also called the old sergeant, is dead. He was last seen at Ironford keep. "
           "He is a former ally of the party.")
VIVO = SEMILLA.replace("is dead", "is alive")
DISTRACTORES = [f"The market at stall {i} sells {x}." for i, x in enumerate(
    ["apples", "rope", "lanterns", "salted fish", "boots", "candles", "maps", "bread", "nails", "wool"], 1)]
N = "Narrate the scene: What does Sergeant Vane say about the gate?"
S = "Narrate the scene: We walk to the market."
agente_de = por_sistema(r"You are (.+?)\.")
es_agente = lambda r: any("Your personal goal is" in (m.get("content") or "") for m in r["body"].get("messages", [])
                          if isinstance(m.get("content"), str))


def correr(caso, recuerdos, tareas, memoria=True, fallar_al_recuperar=False):
    from crewai import LLM, Agent, Crew, Task
    from crewai.memory.unified_memory import Memory
    log = OUT / f"{caso}.jsonl"
    log.unlink(missing_ok=True)
    srv, base = stub.arrancar(0, log)
    os.environ["OPENAI_BASE_URL"] = os.environ["OPENAI_API_BASE"] = base
    error = None
    try:
        with tempfile.TemporaryDirectory() as tmp:
            llm = LLM(model="openai/stub", base_url=base, api_key="stub-no-es-clave")
            mem = Memory(llm=llm, storage=str(Path(tmp) / "lancedb"),
                         embedder={"provider": "openai", "config": {"api_key": "stub-no-es-clave", "api_base": base}})
            ultimo = None
            for r in recuerdos:
                if isinstance(r, tuple):  # ("update", texto): API explícita sobre el último recuerdo
                    mem.update(ultimo.id, content=r[1])
                else:
                    ultimo = mem.remember(r)
            agentes, ts = {}, []
            for rol, desc in tareas:
                ag = agentes.setdefault(rol, Agent(role=rol, goal="Narrate the next beat of the scene.",
                                                   backstory="A game master agent.", llm=llm))
                ts.append(Task(description=desc, expected_output="One short paragraph.", agent=ag))
            crew = Crew(agents=list(agentes.values()), tasks=ts, memory=mem if memoria else False)
            srv.fallar_embeddings = fallar_al_recuperar
            print("=== KICKOFF ===", flush=True)  # lo que se imprime después es lo que ve el usuario en la corrida
            try:
                crew.kickoff()
            except Exception as e:  # noqa: BLE001
                error = f"{type(e).__name__}: {e}"
    finally:
        srv.shutdown()
    filas = verificar(leer_capturas(log), CAMPOS, agente_de, es_agente)
    res = {"caso": caso, "error_levantado": error, "filas": filas}
    if caso.startswith("actualizado"):  # ¿llega también el valor viejo?
        caps = dict(leer_capturas(log))
        lineas = {f["linea"] for f in filas}
        res["valor_viejo_alive_llega"] = any("is alive" in json.dumps(caps[l]["body"]).lower() for l in lineas)
    return res


CASOS = {
    "positivo_N": dict(recuerdos=[SEMILLA], tareas=[("Narrator", N)]),
    "defecto_sin_memoria": dict(recuerdos=[SEMILLA], tareas=[("Narrator", N)], memoria=False),
    "S_sin_distractores": dict(recuerdos=[SEMILLA], tareas=[("Narrator", S)]),
    "N_con_10_distractores":dict(recuerdos=[SEMILLA] + DISTRACTORES, tareas=[("Narrator", N)]),
    "S_con_10_distractores": dict(recuerdos=[SEMILLA] + DISTRACTORES, tareas=[("Narrator", S)]),
    # remember() dos veces: la consolidación la decide el LLM (con el stub, el plan por omisión del esquema)
    "actualizado_remember": dict(recuerdos=[VIVO, SEMILLA], tareas=[("Narrator", N)]),
    # update() explícito sobre el registro: determinista
    "actualizado_update": dict(recuerdos=[VIVO, ("update", SEMILLA)], tareas=[("Narrator", N)]),
    "dos_agentes": dict(recuerdos=[SEMILLA], tareas=[("Narrator", N), ("Actor", N)]),
    "fallo_recuperacion": dict(recuerdos=[SEMILLA], tareas=[("Narrator", N)], fallar_al_recuperar=True),
}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:2] == ["--hijo"]:
        r = correr(sys.argv[2], **CASOS[sys.argv[2]])
        (OUT / f"{sys.argv[2]}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
        sys.exit(0)
    # Cada caso en un proceso hijo: así se captura todo lo que ve el usuario (stdout, stderr y logging).
    for caso in sys.argv[1:] or list(CASOS):
        p = subprocess.run([sys.executable, "-X", "utf8", __file__, "--hijo", caso], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        consola = (p.stdout + p.stderr).split("=== KICKOFF ===", 1)[-1]
        (OUT / f"{caso}.consola.txt").write_text(consola, encoding="utf-8")
        r = json.loads((OUT / f"{caso}.json").read_text(encoding="utf-8"))
        r["consola_menciona_fallo"] = any(w in consola.lower() for w in ("retrieval failed", "error", "failed", "500"))
        (OUT / f"{caso}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
        llegan = {}
        for f in r["filas"]:
            llegan[(f["agente"], f["campo"])] = llegan.get((f["agente"], f["campo"]), False) or f["llego"]
        print(caso, "| rc", p.returncode, "| error:", r["error_levantado"], "| consola fallo:", r["consola_menciona_fallo"],
              "| viejo:", r.get("valor_viejo_alive_llega"), "|",
              {f"{a}.{c}": v for (a, c), v in sorted(llegan.items())} or "SIN REQUESTS DE AGENTE")
