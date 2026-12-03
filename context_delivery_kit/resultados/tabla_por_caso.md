
### crewai

| caso | agente | turno | personaje | estado | lugar | relacion | evidencia (línea del JSONL) |
|---|---|---|---|---|---|---|---|
| actualizado_remember | Narrator | 1 | sí | sí | sí | sí | `crewai/actualizado_remember.jsonl`: 7 |
| actualizado_update | Narrator | 1 | sí | sí | sí | sí | `crewai/actualizado_update.jsonl`: 5 |
| defecto_sin_memoria | Narrator | 1 | sí | **no** | **no** | **no** | `crewai/defecto_sin_memoria.jsonl`: 3 |
| dos_agentes | Actor | 1 | sí | sí | sí | sí | `crewai/dos_agentes.jsonl`: 7 |
| dos_agentes | Narrator | 1 | sí | sí | sí | sí | `crewai/dos_agentes.jsonl`: 4 |
| fallo_recuperacion | Narrator | 1 | sí | **no** | **no** | **no** | `crewai/fallo_recuperacion.jsonl`: 6 |
| N_con_10_distractores | Narrator | 1 | sí | sí | sí | sí | `crewai/N_con_10_distractores.jsonl`: 24 |
| positivo_N | Narrator | 1 | sí | sí | sí | sí | `crewai/positivo_N.jsonl`: 4 |
| S_con_10_distractores | Narrator | 1 | **no** | **no** | **no** | **no** | `crewai/S_con_10_distractores.jsonl`: 24 |
| S_sin_distractores | Narrator | 1 | sí | sí | sí | sí | `crewai/S_sin_distractores.jsonl`: 4 |

### maf

| caso | agente | turno | personaje | estado | lugar | relacion | evidencia (línea del JSONL) |
|---|---|---|---|---|---|---|---|
| actualizado_entre_turnos | Narrator | 1 | sí | sí | sí | sí | `maf/actualizado_entre_turnos.jsonl`: 1, 2 |
| defecto_sin_provider | Narrator | 1 | sí | **no** | **no** | **no** | `maf/defecto_sin_provider.jsonl`: 1 |
| positivo_N | Narrator | 1 | sí | sí | sí | sí | `maf/positivo_N.jsonl`: 1 |
| S | Narrator | 1 | sí | sí | sí | sí | `maf/S.jsonl`: 1 |
| secuencial_provider_en_ambos | Actor | 1 | sí | sí | sí | sí | `maf/secuencial_provider_en_ambos.jsonl`: 2 |
| secuencial_provider_en_ambos | Narrator | 1 | sí | sí | sí | sí | `maf/secuencial_provider_en_ambos.jsonl`: 1 |
| secuencial_provider_en_narrador_instrucciones | Actor | 1 | sí | **no** | **no** | **no** | `maf/secuencial_provider_en_narrador_instrucciones.jsonl`: 2 |
| secuencial_provider_en_narrador_instrucciones | Narrator | 1 | sí | sí | sí | sí | `maf/secuencial_provider_en_narrador_instrucciones.jsonl`: 1 |
| secuencial_provider_en_narrador_mensajes | Actor | 1 | sí | **no** | **no** | **no** | `maf/secuencial_provider_en_narrador_mensajes.jsonl`: 2 |
| secuencial_provider_en_narrador_mensajes | Narrator | 1 | sí | sí | sí | sí | `maf/secuencial_provider_en_narrador_mensajes.jsonl`: 1 |

### sillytavern

| caso | agente | turno | personaje | estado | lugar | relacion | evidencia (línea del JSONL) |
|---|---|---|---|---|---|---|---|
| actualizado_desde_la_ui | SillyTavern | 1 | sí | **no** | sí | sí | `sillytavern/actualizado_desde_la_ui.jsonl`: 1 |
| actualizado_desde_la_ui | SillyTavern | 2 | sí | sí | sí | sí | `sillytavern/actualizado_desde_la_ui.jsonl`: 2 |
| actualizado_desde_otra_pestana | SillyTavern | 1 | sí | **no** | sí | sí | `sillytavern/actualizado_desde_otra_pestana.jsonl`: 1 |
| actualizado_desde_otra_pestana | SillyTavern | 2 | sí | **no** | sí | sí | `sillytavern/actualizado_desde_otra_pestana.jsonl`: 2 |
| actualizado_en_el_servidor | SillyTavern | 1 | sí | **no** | sí | sí | `sillytavern/actualizado_en_el_servidor.jsonl`: 1 |
| actualizado_en_el_servidor | SillyTavern | 2 | sí | **no** | sí | sí | `sillytavern/actualizado_en_el_servidor.jsonl`: 2 |
| alias_A | SillyTavern | 1 | **no** | **no** | **no** | **no** | `sillytavern/alias_A.jsonl`: 1 |
| constante_S | SillyTavern | 1 | sí | sí | sí | sí | `sillytavern/constante_S.jsonl`: 1 |
| defecto_entrada_desactivada | SillyTavern | 1 | sí | **no** | **no** | **no** | `sillytavern/defecto_entrada_desactivada.jsonl`: 1 |
| positivo_N | SillyTavern | 1 | sí | sí | sí | sí | `sillytavern/positivo_N.jsonl`: 1 |
| pronombre_tras_N | SillyTavern | 1 | sí | sí | sí | sí | `sillytavern/pronombre_tras_N.jsonl`: 1 |
| pronombre_tras_N | SillyTavern | 2 | sí | **no** | **no** | **no** | `sillytavern/pronombre_tras_N.jsonl`: 2 |
| pronombre_tras_S | SillyTavern | 1 | **no** | **no** | **no** | **no** | `sillytavern/pronombre_tras_S.jsonl`: 1 |
| pronombre_tras_S | SillyTavern | 2 | **no** | **no** | **no** | **no** | `sillytavern/pronombre_tras_S.jsonl`: 2 |
| S | SillyTavern | 1 | **no** | **no** | **no** | **no** | `sillytavern/S.jsonl`: 1 |
