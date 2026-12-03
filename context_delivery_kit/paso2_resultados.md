# Kit de entrega de contexto: Paso 2, resultados (D49, 02/12/2026)

Seguí el protocolo de D49 al pie de la letra: sin ningún LLM, con el stub OpenAI-compatible y USD 0. Los casos se corrieron con estas versiones:
- CrewAI 1.15.48;
- Microsoft Agent Framework (`agent-framework-core` 1.26.0);
- SillyTavern 1.19.1 (`82b64a4`), manejado con Playwright 1.60 sobre Edge headless del sistema.

La tabla de cada request está en `resultados/tabla_por_caso.md`, con caso, agente, turno, campo y línea del JSONL. Los SHA-256 de los 26 JSONL están en `resultados/hashes.sha256`.

## Resumen

| Framework | Casos (sin el control) | Entregado | Entregado condicionalmente por diseño | Perdido por defecto | ¿El test detecta el defecto inyectado? |
|---|---|---|---|---|---|
| CrewAI | 8 | 5 | 2 | **1** | sí: falla sin memoria |
| Agent Framework | 6 | 4 | 2 | 0 | sí: falla sin provider |
| SillyTavern | 9 | 3 | 4 | **2** (una sola causa) | sí: falla con la entrada desactivada |
| **Total** | **23** | **12** | **8** | **3** (2 causas) | **3 de 3** |

LangGraph no entra en la tabla: solo se usa como plantilla (Paso 3).

## Por framework

### CrewAI: memoria unificada (`Memory`) compartida por la tripulación

| Caso | Categoría | Qué pasó | Evidencia |
|---|---|---|---|
| positivo_N | entregado | Los 4 campos llegan al Narrator. | `positivo_N.jsonl`: 4 |
| S_sin_distractores | entregado | Con un solo recuerdo llega aunque la tarea no nombre al personaje. | `S_sin_distractores.jsonl`: 4 |
| N_con_10_distractores | entregado | Nombrado, entra en el top 5. | `N_con_10_distractores.jsonl`: 24 |
| S_con_10_distractores | condicional por diseño | Sin nombrarlo y con 10 recuerdos del mercado, no entra en el top 5 por parecido con `task.description` (`agent/core.py:952-953`). | `S_con_10_distractores.jsonl`: 24 |
| actualizado_update | entregado | Con `Memory.update()` llega el valor nuevo («dead») y no el viejo. | `actualizado_update.jsonl`: 5 |
| actualizado_remember | condicional por diseño | Con dos `remember()`, consolidar o no lo decide el LLM (`ConsolidationPlan`). Con el plan por omisión del esquema (`insert_new: true`, sin acciones), llegan los dos registros, «alive» y «dead». Lo que pasaría con un LLM real no se puede saber con el stub. | `actualizado_remember.jsonl`: 7 |
| dos_agentes | entregado | La memoria de la tripulación llega al Narrator y al Actor. | `dos_agentes.jsonl`: 4, 7 |
| fallo_recuperacion | **perdido por defecto** | `/embeddings` responde 500 al recuperar. La tarea corre sin memoria, `kickoff()` no levanta nada, y la consola completa del proceso solo muestra avisos de tokens. La causa es `agent/core.py:972-985`: el `except Exception` emite un evento y sigue. | `fallo_recuperacion.jsonl`: 3–6; `fallo_recuperacion.consola.txt` |
| *defecto_sin_memoria* (control) | — | Faltan estado, lugar y relación: el test falla, como debe. | `defecto_sin_memoria.jsonl`: 3 |

### Microsoft Agent Framework: context provider (`ContextProvider.before_run` + `extend_instructions`/`extend_messages`)

| Caso | Categoría | Qué pasó | Evidencia |
|---|---|---|---|
| positivo_N | entregado | Las instrucciones del provider se unen al prompt de sistema (`_agents.py:2011`). | `positivo_N.jsonl`: 1 |
| S | entregado | El provider inyecta en cada corrida, se nombre o no al personaje. | `S.jsonl`: 1 |
| actualizado_entre_turnos | entregado | El registro cambia de «dead» a «alive» entre turnos. En el turno 2 llega «alive» y no queda «dead» del turno 1 en el historial. | `actualizado_entre_turnos.jsonl`: 2 |
| secuencial_provider_en_ambos | entregado | Los dos agentes del `SequentialBuilder` reciben el estado. | `secuencial_provider_en_ambos.jsonl`: 1, 2 |
| secuencial_provider_en_narrador_instrucciones | condicional por diseño | El Actor no recibe el estado: los providers son por agente, y el flujo secuencial pasa la conversación, no el contexto de otro agente. | `…_instrucciones.jsonl`: 2 |
| secuencial_provider_en_narrador_mensajes | condicional por diseño | Lo mismo con `extend_messages`: los mensajes del provider no pasan a la conversación compartida. | `…_mensajes.jsonl`: 2 |
| *defecto_sin_provider* (control) | — | El test falla, como debe. | `defecto_sin_provider.jsonl`: 1 |

La inyección es código del usuario (el provider). Lo que se prueba del framework es a qué llamada y a qué agente llega.

### SillyTavern: entrada de lorebook (world info) con clave `Sergeant Vane`

| Caso | Categoría | Qué pasó | Evidencia |
|---|---|---|---|
| positivo_N | entregado | La entrada se activa y llega completa. | `positivo_N.jsonl`: 1 |
| constante_S | entregado | Con la entrada en modo constante llega aunque no se lo nombre (control). | `constante_S.jsonl`: 1 |
| actualizado_desde_la_ui | entregado | Si la edición se hace en la misma pestaña, en el turno 2 llega «dead». | `actualizado_desde_la_ui.jsonl`: 2 |
| S | condicional por diseño | No se lo nombra, así que la clave no se activa. | `S.jsonl`: 1 |
| alias_A | condicional por diseño | «the old sergeant» no es una clave. El alias sí figura en el contenido de la entrada, pero el escaneo solo mira las claves. | `alias_A.jsonl`: 1 |
| pronombre_tras_S | condicional por diseño | «him» no activa nada. | `pronombre_tras_S.jsonl`: 2 |
| pronombre_tras_N | condicional por diseño | En el turno 2 («Ask him…») el nombre del turno 1 quedó fuera de la profundidad de escaneo por omisión (2 mensajes). **El prompt trae el nombre en el historial, pero no su estado:** es la misma forma que el defecto de nuestro corpus. | `pronombre_tras_N.jsonl`: 2 |
| actualizado_desde_otra_pestana | **perdido por defecto** | Otra pestaña guarda la entrada con «dead» y el archivo en disco queda con «dead». La pestaña del chat sigue mandando «alive» y no avisa. | `actualizado_desde_otra_pestana.jsonl`: 2 |
| actualizado_en_el_servidor | **perdido por defecto** (misma causa) | Igual si el archivo se edita con `POST /api/worldinfo/edit`. La causa es `public/scripts/world-info.js:2036-2042`: `loadWorldInfo()` devuelve la caché de la pestaña sin revalidar, y la caché solo se refresca con los guardados propios (`:4183`). | `actualizado_en_el_servidor.jsonl`: 2 |
| *defecto_entrada_desactivada* (control) | — | El test falla, como debe. | `defecto_entrada_desactivada.jsonl`: 1 |

## Textos de issue (solo para la tercera categoría; sin publicar)

- `issues/crewai_memory_recall_silent_failure.md`, para crewAIInc/crewAI. No encontré ningún issue igual. El #8394 trata de fallos al **guardar**, no de la recuperación.
- `issues/sillytavern_world_info_stale_cache.md`, para SillyTavern/SillyTavern. No encontré ningún issue igual.

## Salvedades

- **El campo «personaje» casi nunca discrimina:** el mensaje del usuario ya trae el nombre. Los que deciden son estado, lugar y relación.
- **El stub cambia lo que el LLM decidiría** en los pasos internos de CrewAI (análisis y consolidación de la memoria). El caso `actualizado_remember` no se puede concluir con el stub. Por eso el caso determinista es `actualizado_update`.
- Corregí el stub durante la corrida. Al principio, la instancia mínima del esquema ponía `insert_new: false`, que ignoraba el `default: true` declarado. Ahora respeta los `default`, y lo cubre `tests/test_stub.py`. Todos los casos de CrewAI se volvieron a correr con el stub corregido.
- **Navegador:** Playwright 1.60 espera Chromium 1223, que no está instalado. Para no descargar nada usé Edge del sistema (`channel="msedge"`, configurable con `CDK_BROWSER_CHANNEL`).
