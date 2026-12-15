# [BUG] Memory recall failure is invisible: the agent runs without memory and nothing is printed or logged

**Version:** crewai 1.15.48 (pip), also present on `main@ae7e4dc`. Python 3.12, Windows 11.

## Description

When memory recall fails (for example, the embedding provider is down, rate-limited or the key was revoked), `Agent` falls back to running the task without memory. The fallback itself is intentional (`core.py`: *"any other failure degrades to no memory"*). The problem is that the user is never told:

- `kickoff()` returns normally;
- the prompt sent to the LLM has no "Relevant memories" block;
- nothing about the recall failure is printed to the console or written to the `logging` output;
- the only trace is `MemoryRetrievalFailedEvent`, which no built-in console handler consumes (unlike `MCPToolExecutionFailedEvent`, which the console formatter prints).

The output of a run with memory and one without it looks the same, so an outage of the embedding provider silently changes what the agent knows.

## Steps to reproduce

No network and no API key are needed. A custom `BaseLLM` records the prompts it receives. A custom embedding callable stands in for a provider that goes down after the memory was written.

```python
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
SEEN = []    # every prompt the LLM receives
FAILED = []  # only to show that the event does fire


@crewai_event_bus.on(MemoryRetrievalFailedEvent)
def _collect(_, event):
    FAILED.append(event.error)


class RecordingLLM(BaseLLM):
    def call(self, messages, *args, **kwargs):
        text = messages if isinstance(messages, str) else "\n".join(str(m.get("content")) for m in messages)
        SEEN.append(text)
        return "Thought: I have what I need.\nFinal Answer: OK."


class Embedder:
    """Hashed bag of words; raises like an unreachable provider once `up` is False."""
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
memory.remember(FACT, scope="/", categories=["npc"], importance=1.0)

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
```

## Observed

```
--- provider up: memory in the agent prompt = True; MemoryRetrievalFailedEvent = []
--- provider down: kickoff
[CrewAIEventsBus] Warning: Ending event 'memory_save_failed' emitted with empty
scope stack. Missing starting event?
--- provider down: memory in the agent prompt = False; MemoryRetrievalFailedEvent = ['embedding provider unreachable']
```

In the failed run, the only console line comes from the event bus and concerns the memory **save** after the task. Nothing mentions that recall failed or that the agent ran without memory. Without the `FAILED` listener, the recall error leaves no trace at all.

## Expected

The task can still degrade to no memory, but the user should see it, for example:

```
Memory recall failed for agent 'Narrator' (ConnectionError: embedding provider unreachable); continuing without memory.
```

## Where

- `lib/crewai/src/crewai/agent/core.py:972-985` (task path) and `:2013-2023` (`kickoff` path): `except Exception` emits `MemoryRetrievalFailedEvent` and returns the prompt unchanged.
- `lib/crewai/src/crewai/events/event_listener.py`: there are handlers for `MemorySaveCompletedEvent`, `MemoryQueryCompletedEvent` and `MemoryRetrievalCompletedEvent` (telemetry only). There is none for `MemoryRetrievalFailedEvent`.

## Proposed fix

1. In the `except` branch of both paths, add `logger.warning(...)` with the agent role and the exception. This is one line each.
2. Add a console handler for `MemoryRetrievalFailedEvent` in `event_listener.py`, as is already done for `MCPToolExecutionFailedEvent`.
3. Optional: a flag such as `Memory(fail_on_recall_error=True)` that re-raises, for applications where running without memory is worse than failing.
