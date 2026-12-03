"""Template example (not counted in the results): LangGraph's store is injected by the user's own prompt function,
so this shows how to wire the kit to code you control. Positive case: the prompt reads the store. Injected defect:
a prompt function that forgets to. The same assertion must pass for the first and fail for the second.
Usage: python context_delivery_kit/adaptadores/langgraph_plantilla.py
"""
import sys
import tempfile
from pathlib import Path

from langchain_core.messages import SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.config import get_store
from langgraph.prebuilt import create_react_agent
from langgraph.store.memory import InMemoryStore

from context_delivery_kit import stub
from context_delivery_kit.plantilla import CAMPOS, afirmar, leer_capturas, verificar

STATE = "Sergeant Vane is dead. Last seen at Ironford keep. Former ally of the party."


def prompt_reads_store(state):
    item = get_store().get(("world",), "Sergeant Vane")
    return [SystemMessage(f"You are the Narrator.\nWorld state: {item.value['text']}")] + state["messages"]


def prompt_forgets_store(state):  # the injected defect
    return [SystemMessage("You are the Narrator.")] + state["messages"]


def run(prompt_fn, log):
    srv, base = stub.arrancar(0, log)
    try:
        store = InMemoryStore()
        store.put(("world",), "Sergeant Vane", {"text": STATE})
        llm = ChatOpenAI(model="stub", base_url=base, api_key="stub-not-a-key")
        agent = create_react_agent(llm, tools=[], prompt=prompt_fn, store=store)
        agent.invoke({"messages": [("user", "What does Sergeant Vane say about the gate?")]})
    finally:
        srv.shutdown()
    return verificar(leer_capturas(log), CAMPOS, lambda r: "Narrator")


if __name__ == "__main__":
    tmp = Path(tempfile.mkdtemp())
    for name, fn in (("positive", prompt_reads_store), ("injected defect", prompt_forgets_store)):
        try:
            afirmar(run(fn, tmp / f"{name}.jsonl"), {"Narrator": ["estado", "lugar", "relacion"]})
            print(f"{name}: PASS")
        except AssertionError as e:
            print(f"{name}: FAIL ({e})")
    sys.exit(0)
