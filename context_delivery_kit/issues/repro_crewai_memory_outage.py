"""Minimal repro: when the memory embedder fails at recall time, the task runs without memory and nothing is printed.

No network and no API key: a custom LLM records what the agent receives, and a custom embedding callable
stands in for an embedding provider that goes down after the memory was written.
Run: python repro_crewai_memory_outage.py
"""
import hashlib
import os

os.environ.setdefault("CREWAI_DISABLE_TELEMETRY", "true")
os.environ.setdefault("OTEL_SDK_DISABLED", "true")
os.environ.setdefault("CREWAI_TRACING_ENABLED", "false")

from crewai import Agent, Crew, Task
from crewai.events import MemoryRetrievalFailedEvent, crewai_event_bus
from crewai.llms.base_llm import BaseLLM
from crewai.memory.unified_memory import Memory

FACT = "Sergeant Vane is dead."
SEEN = []  # every prompt the LLM receives
FAILED = []  # MemoryRetrievalFailedEvent errors (collected here only to show the event does fire)


@crewai_event_bus.on(MemoryRetrievalFailedEvent)
def _collect(_, event):
    FAILED.append(event.error)


class RecordingLLM(BaseLLM):
    """Returns a fixed answer and keeps every prompt it receives."""
    def call(self, messages, *args, **kwargs):
        text = messages if isinstance(messages, str) else "\n".join(str(m.get("content")) for m in messages)
        SEEN.append(text)
        return "Thought: I have what I need.\nFinal Answer: OK."


class Embedder:
    """Deterministic hashed bag of words; raises like an unreachable provider once `up` is False."""
    up = True

    def __call__(self, texts):
        if not self.up:
            raise ConnectionError("embedding provider unreachable")
        out = []
        for t in texts:
            v = [0.0] * 64
            for w in t.lower().split():
                v[int(hashlib.sha256(w.encode()).hexdigest(), 16) % 64] += 1.0
            out.append(v)
        return out


llm, emb = RecordingLLM(model="recording"), Embedder()
memory = Memory(llm=llm, embedder=emb, storage="./repro_lancedb")
memory.remember(FACT, scope="/", categories=["npc"], importance=1.0)  # explicit fields: no LLM analysis

agent = Agent(role="Narrator", goal="Narrate the next beat.", backstory="A game master.", llm=llm)
task = Task(description="What does Sergeant Vane say about the gate?", expected_output="One paragraph.", agent=agent)

for label, up in (("provider up", True), ("provider down", False)):
    emb.up = up
    SEEN.clear()
    FAILED.clear()
    print(f"--- {label}: kickoff")
    Crew(agents=[agent], tasks=[task], memory=memory).kickoff()
    agent_prompts = [p for p in SEEN if "Your personal goal is" in p]
    print(f"--- {label}: memory in the agent prompt = {any(FACT in p for p in agent_prompts)}; "
          f"MemoryRetrievalFailedEvent = {FAILED}")
