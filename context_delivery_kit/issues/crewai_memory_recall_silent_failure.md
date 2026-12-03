<!-- Borrador para que Bryan lo revise. No publicado. Repo: crewAIInc/crewAI -->
# Agent silently runs without memory when memory recall fails (no warning in console or logs)

**Version:** crewai 1.15.48 (also on `main@ae7e4dc`), Python 3.12, Windows 11.

## What happens
When `unified_memory.recall()` raises inside `Agent._retrieve_memory_context`, the task continues with a prompt that contains no memory. The only signal is a `MemoryRetrievalFailedEvent` on the event bus. Nothing is printed and nothing is logged. With `verbose=False` (the default), the run looks identical to a successful one.

For agents that rely on memory to hold world or user state, this means the model acts on a prompt that is missing that state, and the user cannot tell.

## Minimal reproduction
1. Point an OpenAI-compatible endpoint at a local stub that answers chat completions normally but returns HTTP 500 on `/v1/embeddings`.
2. Seed a `Memory` (default LanceDB storage, OpenAI embedder at the stub URL) with one record while embeddings still work, e.g. "Sergeant Vane is dead."
3. Make the embeddings endpoint fail.
4. Run `Crew(agents=[agent], tasks=[Task(description="What does Sergeant Vane say?", ...)], memory=mem).kickoff()`.

Observed:
- `kickoff()` returns normally;
- the agent's chat request contains no "Relevant memories" block;
- stdout and stderr only show the context-window notices.

A full script and the captured requests are available on request (adapter `crewai_casos.py`, case `fallo_recuperacion`).

## Cause
`lib/crewai/src/crewai/agent/core.py:972-985`:
- `except Exception` emits `MemoryRetrievalFailedEvent`;
- the comment says "any other failure degrades to no memory";
- nothing is logged.

The same pattern appears at `:2013-2023` (kickoff path).

## Suggestion
Keep the graceful degradation, but make it visible:
- a `logger.warning` or a console line naming the agent and the exception;
- optionally, a `Memory(strict=True)` or crew-level flag that re-raises, for applications where running without memory is worse than failing.
