# Depósito: código, corpus y estado del mundo

Este README va en la raíz del suplemento. Describe qué se libera para reconstruir el estado del mundo y con qué código se generó el corpus.

## Estado del mundo por turno (`datos/deposito/estado_por_turno/`)

La base del motor no guarda una foto del estado en cada turno. Guarda un registro de cambios: cada cambio pasa por `apply_delta()` o `create_entity()` y queda con su turno, el valor anterior y el nuevo (`motor/migrations/001_schema.sql`, tabla `state_deltas`). Con ese registro, el estado de cada PNJ en cualquier turno se puede reconstruir exactamente.

| Archivo | Contenido |
|---|---|
| `cambios.csv` | Los 17 455 cambios de las 54 campañas, altas `_created` incluidas. Columnas: `par`, `brazo` (G1 = MA, G2 = SC), `orden` (el orden exacto dentro del turno), `turn_id`, `entity_type`, `entity_id`, `field_name`, `old_value` y `new_value` (en JSON). |
| `pnj.csv` | Los 351 PNJ, con `par`, `brazo`, `npc_id`, `nombre`, `status_final` y `created_at_turn`. |
| `verificar_contra_bitacora.py` | Reconstruye, sin la base, el status del primer PNJ presente al abrir cada turno de los pares 07–27 y lo compara con el que imprimió la bitácora: coinciden 58 390 de 58 390. |

Solo se exportan campos del juego. Quedan fuera los identificadores internos de la base (`tenant_id`, `campaign_id`, `session_id`), el origen del cambio (`source`), la cita de la narración que lo justifica (`evidence`), la visibilidad y las marcas de tiempo.

**Cómo se reconstruye.** `motor/orquestador/estado_por_turno.py`:
- `linea_de_tiempo_desde_csv(carpeta, par, brazo)` carga una campaña;
- `estados_desde(linea, t)` devuelve el status de cada PNJ después de aplicar los cambios hasta el turno t.

La bitácora imprime al abrir el turno t el estado de t − 1. Tests: `motor/orquestador/test_estado_desde_archivos.py` (sin base) y `test_estado_por_turno.py` (con la base local).

## Código con el que se generó el corpus

La etiqueta git **`corpus-generacion`** apunta al commit `0dac2dc` (12/10/2026). **Es una aproximación**:
- El corpus se generó entre el 10 y el 20/09/2026.
- Ningún commit coincide exactamente con el código de ese momento.
- `0dac2dc` es el primer commit posterior a la generación. **No se pueden descartar cambios entre el 20/09 y el 12/10.**
- El commit anterior, `ec4cbb6` (14/09/2026), es de mitad de la generación.
- Después de `0dac2dc` solo hubo docstrings (`a2e7fb9`) y el traslado de carpetas a `motor/` (`e8cb207`).

En el código actual, la corrección de D45 y D46 (el estado en el contexto y los presentes filtrados) está detrás de dos interruptores apagados por omisión. Sin activarlos, se reproduce la conducta de ese commit.

### Diferencias funcionales entre `ec4cbb6` (14/09) y `0dac2dc` (12/10)

Son cambios que el motor incorporó durante o después de la generación. Por eso algunas campañas se generaron con una versión anterior.

| # | Cambio | Dónde | A qué campañas afecta, según el código y el registro |
|---|---|---|---|
| 1 | Output check: regenera hasta dos veces una narración con comentarios entre corchetes de 20 caracteres o más | `jugador/dados.py` (META_OOC); `vertical_slice*.py` | pares 18–27 |
| 2 | Modelo del jugador por omisión: Hermes-3-Llama-3.1-70B → gemma-4-31B-it | `vertical_slice*.py` | Hermes en los pares 1–3 y en los primeros turnos de los pares 4–6 |
| 3 | Las tiradas usan la ficha de cada personaje (modificador de característica más competencia; ataque, ataque mágico e iniciativa) en lugar de una tabla plana compartida | `jugador/dados.py` (`tabla_pj`), `generar_personajes.py`, `personajes_jugadores.json` | la ficha con características D&D 5e se agregó el 16/09 |
| 4 | El prompt del jugador declara también `{Ataque}`, `{Ataque mágico}` e `{Iniciativa}` | `jugador/prompt.md` | igual que el punto 3 |
| 5 | Reloj del mundo determinista: un día de juego cada 20 turnos; los relojes de facción avanzan y disparan | `orquestador/db.py` (`sincronizar_dia`) | en los pares 1–17 los relojes nunca dispararon (según el propio código); relojes narrativos en los pares 18–27 |
| 6 | Sin escena ni PNJ por defecto: se exige el turno 0 sembrado, la lista de presentes arranca vacía y el respaldo es el primer PNJ sembrado (antes era «Sargento Brea» fijo) | `vertical_slice*.py` | corrección tras el par 02 (15/09) |
| 7 | Las salidas mal formadas del agente de mundo y del extractor, y los deltas que rechaza la base, se omiten y se registran en vez de detener la corrida | `vertical_slice*.py` | robustez; no cambia los prompts |
| 8 | Reintentos con espera ante HTTP 429 y 5xx, y reintentos de conexión a la base | `vertical_slice*.py`, `db.py` | transporte |

Sin efecto en la generación: el costo por modelo, los nombres de las bitácoras y la codificación UTF-8 de la consola.
