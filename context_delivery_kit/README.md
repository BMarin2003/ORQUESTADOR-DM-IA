# context-delivery-kit

**Does the state your agent framework is supposed to inject actually reach each agent's prompt?**

This kit tests that question without calling any LLM. A local OpenAI-compatible stub answers with fixed text and records every request as JSONL. A small template then checks, per agent and per state field, whether the expected value appears in the prompt. Running it costs nothing and needs no keys and no GPU.

The kit comes from a study of LLM game masters. There, a multi-agent design and a single-call design both "contradicted" a dead NPC's recorded status. The cause was that the status never reached any prompt: the state was in the database, not in the context. A logging line had suggested otherwise, and only a test on the prompt-building code caught it. This kit generalises that test.

## One-page checklist

0. **Write down which state fields must reach which agent.** For example: NPC status → narrator, actor and world agent.
1. **One test per agent and per field.** Build the prompt the way production does, then assert that the field's value is in it. Do not infer it from logs.
2. **Re-filter carried-over lists.** Any list carried from the previous turn (present characters, active quests, retrieved memories) must be filtered again against the current state before it reaches a prompt or a router.
3. **Log full prompts and token counts** for every call, so delivery can be audited after the fact.
4. **Prove the test can fail.** Inject the defect (turn the injection off) and check that the test fails. A test that cannot fail tests nothing.

Also try the edge cases each framework is likely to have:
- state updated after creation;
- a character named by alias or pronoun;
- retrieval that silently fails;
- state edited in another session;
- memory shared across agents.

## Install

```bash
pip install -e ./context_delivery_kit            # stub + template: standard library only
pip install -e "./context_delivery_kit[maf]"     # plus the framework you want to test: crewai | maf | langgraph | sillytavern
```

## Use it on your own code

```python
from context_delivery_kit import stub
from context_delivery_kit.plantilla import leer_capturas, verificar, afirmar

srv, base_url = stub.arrancar(0, "captures.jsonl")      # point your framework's OpenAI base_url here
# ... seed your state, run 1-3 turns of your agents ...
srv.shutdown()

fields = {"status": "dead", "location": "Ironford keep"}
rows = verificar(leer_capturas("captures.jsonl"), fields, agente_de=lambda r: r.get("agent") or "?")
afirmar(rows, {"narrator": ["status", "location"]})      # AssertionError lists what did not arrive
```

The API names are Spanish (`arrancar` = start, `verificar` = check, `afirmar` = assert, `leer_capturas` = read captures). `adaptadores/langgraph_plantilla.py` is a complete minimal example: a positive case and an injected defect.

## Adapters and results

| Adapter | Framework (version) | Run |
|---|---|---|
| `adaptadores/motor_casos.py` | our game-master engine, without its database | `python adaptadores/motor_casos.py` |
| `adaptadores/crewai_casos.py` | CrewAI 1.15.48, unified `Memory` | `python adaptadores/crewai_casos.py` |
| `adaptadores/maf_casos.py` | Microsoft Agent Framework 1.26.0, `ContextProvider` | `python adaptadores/maf_casos.py` |
| `adaptadores/sillytavern_casos.py` | SillyTavern 1.19.1, World Info | needs a local SillyTavern checkout in `terceros/SillyTavern` and Playwright |
| `adaptadores/langgraph_plantilla.py` | LangGraph 1.2.25, store | template example only: the store is injected by user code |

Each result is classified as:
- **delivered**;
- **conditionally delivered by design**: a documented activation rule left it out, such as top-k similarity or a keyword trigger;
- **lost by defect**: with default settings and documented use, the state did not arrive and the user saw no error or warning.

| Framework | Cases | Delivered | Conditional by design | Lost by defect | Injected defect detected |
|---|---|---|---|---|---|
| CrewAI | 8 | 5 | 2 | 1 | yes |
| Agent Framework | 6 | 4 | 2 | 0 | yes |
| SillyTavern | 9 | 3 | 4 | 2 (one cause) | yes |
| **Total** | **23** | **12** | **8** | **3** (two causes) | **3 of 3** |

**CrewAI.** Unified `Memory` reaches every agent of the crew, and `Memory.update()` replaces the old value. Recall is top-5 by similarity to the task description: with ten unrelated records, an NPC the task does not name drops out, by design. If recall fails (for example, the embedding provider is down), the agent runs without memory and nothing is printed or logged (`agent/core.py:972-985`).

**Microsoft Agent Framework.** A `ContextProvider` injects the state on every run, whether or not the NPC is named, and picks up changes between turns. Providers belong to one agent: in a sequential workflow, the next agent gets the conversation but not the first agent's provider context, by design. No losses.

**SillyTavern.** A lorebook entry arrives when its key appears within the scan depth, or always if the entry is constant. An alias, a pronoun, or a name older than the scan depth does not trigger it, by design: in that last case the prompt carries the name in the history but not the state. If the lorebook is changed in another tab or on disk, an open chat keeps sending its cached copy until the page is reloaded (`public/scripts/world-info.js:2036-2042`).

`resultados/tabla_por_caso.md` has a legend of the cases and one row per case, agent and turn, with the JSONL line of each request. SHA-256 hashes are in `resultados/hashes.sha256`.

## Notebook

`notebook/context_delivery_demo.ipynb` runs in about two minutes on Colab, without keys or GPU. It shows:
1. our engine with the defect: the test fails;
2. the same engine with the fix: the test passes;
3. a third-party framework (Microsoft Agent Framework) producing its table live.

## Limits

- The stub answers fixed text, so any decision a framework delegates to the LLM is not exercised as in production. Examples are memory consolidation and query rewriting. Those cases are marked as not conclusive.
- A field "arrives" if its literal value is in the prompt. Paraphrased or summarised state would need a fuzzier matcher.

License: MIT (this kit). Third-party frameworks keep their own licenses. SillyTavern is AGPL-3.0 and is not redistributed here.
