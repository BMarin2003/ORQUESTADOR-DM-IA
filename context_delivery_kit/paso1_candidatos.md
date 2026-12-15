# Kit de entrega de contexto: Paso 1, candidatos (02/12/2026)

Leí el código fuente con `gh api`, en modo lectura y sin clonar ni instalar nada. Las referencias `archivo:línea` corresponden al commit fijado en cada fila. No se registra nada en el registro de desviaciones todavía: Dev-49 se fija con el protocolo del Paso 2, antes de correrlo.

## Candidatos

| Framework (commit) | Tipo | Licencia | ¿Local, sin cuenta ni pago? | ¿Backend OpenAI-compatible? | Dónde arma el prompt | ¿La inyección es del framework? | Costo estimado |
|---|---|---|---|---|---|---|---|
| **CrewAI** `main@ae7e4dc` (1.15.48) | orquestación con memoria compartida | MIT | Sí, con `pip install crewai`. Hay que apagar la telemetría con `CREWAI_DISABLE_TELEMETRY=true` y `OTEL_SDK_DISABLED=true`. | Sí: `LLM(base_url=…)` vía litellm. El embedder también se apunta al stub. | `lib/crewai/src/crewai/agent/core.py:952-959`: `query = task.description`, `recall(query, limit=5)` y `task_prompt += …` | **Sí, automática.** Solo entran los 5 recuerdos más parecidos a la descripción de la tarea. | 4–6 h. El stub debe servir `/v1/embeddings` (vectores deterministas) y devolver JSON válido a las llamadas de análisis de la memoria (`memory/encoding_flow.py:300`, `memory/recall_flow.py:320`). |
| **Microsoft Agent Framework** `main@2b97ed5` (python-1.26.0) | memoria de agente (context providers) | MIT | Sí: `pip install agent-framework`. | Sí: cliente OpenAI con `base_url`. | `python/packages/core/agent_framework/_sessions.py:797` (`before_run`) y `:667` (`extend_instructions`). `_agents.py:2010-2011` une las instrucciones de los providers en el prompt de sistema. | Mixta: el provider de estado lo escribe el usuario, y el framework decide a qué llamada y a qué agente llega. | 2–3 h |
| **LangGraph** `main@84b42d3` (1.2.25) | orquestación con store | MIT | Sí: `pip install langgraph langchain-openai`, con `InMemoryStore`. | Sí: `ChatOpenAI(base_url=…)`. | `libs/prebuilt/langgraph/prebuilt/chat_agent_executor.py:138` (`_get_prompt_runnable`) y `:279-302` (`create_react_agent(…, store=…)`). | **No.** El store no se inyecta solo: lo lee la función `prompt` del usuario. Se prueba el patrón documentado. | 2–3 h |
| **SillyTavern** `release@82b64a4` (1.19.1) | rol con lorebook (world info) | AGPL-3.0 | Sí, con Node y `git clone`. | Sí: fuente «Custom» de Chat Completion. | `public/scripts/world-info.js:4709` (`checkWorldInfo`), `:337` (`matchKeys`) y `:892` (`getWorldInfoPrompt`). | **Sí, automática.** Una entrada se activa por palabra clave en el texto reciente. | ~1 día. El prompt se arma **en el navegador**: hay que manejar la interfaz con Playwright. |
| **Letta** `0.16.8` (Python) | memoria de agente (bloques) | Apache-2.0 | Sí, con `pip install letta` y `letta server` (sin verificar si arranca con SQLite). | Sí: endpoint OpenAI con `base_url`. | `letta/schemas/memory.py:149` (renderiza `<memory_blocks>`) y `:688` (`compile`); `letta/prompts/prompt_generator.py:107`. | **Sí, automática** (bloques de núcleo en el prompt de sistema). | ½–1 día, por el servidor y sus dependencias. **El `main` del repo quedó vacío**: el código activo pasó a `letta-ai/letta-code` (TypeScript, npm). Un issue sobre la versión Python iría a un código que ya no se desarrolla. |
| **Talemate** `main@1c38956` (0.40.1) | rol con world state | AGPL-3.0 | Sí, con `uv` y un frontend en Node. | Sí: `src/talemate/client/openai_compat.py:103` y `:201`. | `src/talemate/world_state/__init__.py:715` (`render`); `prompts/templates/narrator/narrate-scene.jinja2:9`. | **Sí, automática.** | 1–1,5 días: la app completa por WebSocket, con escenas en archivo. |

Descarté **AutoGen** (`microsoft/autogen@8390985`, código MIT). Inyecta la memoria en `autogen_core/memory/_list_memory.py:123-127`, pero su README dice que está pasando a archivado y remite a Microsoft Agent Framework: no se le podrían abrir issues.

## Elección recomendada

Elegí los tres más baratos de instrumentar, que cubren dos tipos:

1. **CrewAI**, orquestación con memoria compartida. Es el único barato cuya inyección es del framework, y su recuperación ya trae los casos del protocolo:
   - el estado se filtra por parecido con `task.description`, así que un personaje que la tarea no nombra puede quedarse fuera del top 5;
   - si la recuperación falla, el prompt sale sin memoria y solo se emite un evento (`core.py:983`).

   Es el equivalente de nuestro defecto de presentes.
2. **Microsoft Agent Framework**, memoria de agente. Caso límite: en un flujo con varios agentes, ¿un context provider llega a todos?
3. **LangGraph**, orquestación con store. Es la demostración más barata de la plantilla del kit, pero lo que prueba es el patrón documentado, no el framework.

**Alternativa:** cambiar LangGraph por **SillyTavern**. Cubre el tipo «rol con lorebook», el más cercano a la tesis, y su caso límite (activar la entrada con un alias o un pronombre) es el de nuestro corpus. Cuesta alrededor de un día más.
