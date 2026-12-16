# Results by case

Categories: **delivered**: the state reached the prompt. **Conditional by design**: a documented activation rule left it out, such as top-k similarity, a keyword trigger or a per-agent provider. **Lost by defect**: with default settings and documented use, the state did not reach the prompt and the user saw no error or warning. Controls inject the defect and must fail; they are not counted.

| Framework | Cases | Delivered | Conditional by design | Lost by defect | Injected defect detected |
|---|---|---|---|---|---|
| CrewAI 1.15.48 | 8 | 5 | 2 | 1 | yes |
| Microsoft Agent Framework 1.26.0 | 6 | 4 | 2 | 0 | yes |
| SillyTavern 1.19.1 | 9 | 3 | 4 | 2 | yes |
| **Total** | **23** | **12** | **8** | **3** | **3 of 3** |

Fields: `yes` means the literal value is in the prompt of that request.

## CrewAI 1.15.48

| Case | Category | What the case does |
|---|---|---|
| `npc_named` | delivered | the task names the NPC; one memory record |
| `npc_not_named` | delivered | the task does not name the NPC; one memory record |
| `npc_named_10_distractors` | delivered | named; 10 unrelated records in memory |
| `npc_not_named_10_distractors` | conditional by design | not named; 10 unrelated records (recall is top-5) |
| `state_updated_with_update` | delivered | status changed with `Memory.update()` |
| `state_updated_with_remember` | conditional by design | status changed with a second `remember()`: old and new values both arrive; merging is up to the LLM |
| `two_agents_shared_memory` | delivered | two agents share the crew memory |
| `recall_failure` | **lost by defect** | the embedding call fails at recall time |
| `control_memory_off` | control (injected defect) | memory disabled: the test must fail |

| Case | Category | Agent | Turn | character | status | location | relation | Evidence (JSONL line) |
|---|---|---|---|---|---|---|---|---|
| `npc_named` | delivered | Narrator | 1 | yes | yes | yes | yes | `crewai/positivo_N.jsonl`: 4 |
| `npc_not_named` | delivered | Narrator | 1 | yes | yes | yes | yes | `crewai/S_sin_distractores.jsonl`: 4 |
| `npc_named_10_distractors` | delivered | Narrator | 1 | yes | yes | yes | yes | `crewai/N_con_10_distractores.jsonl`: 24 |
| `npc_not_named_10_distractors` | conditional by design | Narrator | 1 | **no** | **no** | **no** | **no** | `crewai/S_con_10_distractores.jsonl`: 24 |
| `state_updated_with_update` | delivered | Narrator | 1 | yes | yes | yes | yes | `crewai/actualizado_update.jsonl`: 5 |
| `state_updated_with_remember` | conditional by design | Narrator | 1 | yes | yes | yes | yes | `crewai/actualizado_remember.jsonl`: 7 |
| `two_agents_shared_memory` | delivered | Actor | 1 | yes | yes | yes | yes | `crewai/dos_agentes.jsonl`: 7 |
| `two_agents_shared_memory` | delivered | Narrator | 1 | yes | yes | yes | yes | `crewai/dos_agentes.jsonl`: 4 |
| `recall_failure` | **lost by defect** | Narrator | 1 | yes | **no** | **no** | **no** | `crewai/fallo_recuperacion.jsonl`: 6 |
| `control_memory_off` | control (injected defect) | Narrator | 1 | yes | **no** | **no** | **no** | `crewai/defecto_sin_memoria.jsonl`: 3 |

## Microsoft Agent Framework 1.26.0

| Case | Category | What the case does |
|---|---|---|
| `npc_named` | delivered | context provider injects the state; the message names the NPC |
| `npc_not_named` | delivered | the message does not name the NPC |
| `state_updated_between_turns` | delivered | status changes between turn 1 and turn 2 |
| `sequential_provider_on_both` | delivered | two sequential agents, provider on both |
| `sequential_provider_on_first_only_instructions` | conditional by design | provider (instructions) only on the first agent |
| `sequential_provider_on_first_only_messages` | conditional by design | provider (messages) only on the first agent |
| `control_no_provider` | control (injected defect) | no context provider: the test must fail |

| Case | Category | Agent | Turn | character | status | location | relation | Evidence (JSONL line) |
|---|---|---|---|---|---|---|---|---|
| `npc_named` | delivered | Narrator | 1 | yes | yes | yes | yes | `maf/positivo_N.jsonl`: 1 |
| `npc_not_named` | delivered | Narrator | 1 | yes | yes | yes | yes | `maf/S.jsonl`: 1 |
| `state_updated_between_turns` | delivered | Narrator | 1 | yes | yes | yes | yes | `maf/actualizado_entre_turnos.jsonl`: 1, 2 |
| `sequential_provider_on_both` | delivered | Actor | 1 | yes | yes | yes | yes | `maf/secuencial_provider_en_ambos.jsonl`: 2 |
| `sequential_provider_on_both` | delivered | Narrator | 1 | yes | yes | yes | yes | `maf/secuencial_provider_en_ambos.jsonl`: 1 |
| `sequential_provider_on_first_only_instructions` | conditional by design | Actor | 1 | yes | **no** | **no** | **no** | `maf/secuencial_provider_en_narrador_instrucciones.jsonl`: 2 |
| `sequential_provider_on_first_only_instructions` | conditional by design | Narrator | 1 | yes | yes | yes | yes | `maf/secuencial_provider_en_narrador_instrucciones.jsonl`: 1 |
| `sequential_provider_on_first_only_messages` | conditional by design | Actor | 1 | yes | **no** | **no** | **no** | `maf/secuencial_provider_en_narrador_mensajes.jsonl`: 2 |
| `sequential_provider_on_first_only_messages` | conditional by design | Narrator | 1 | yes | yes | yes | yes | `maf/secuencial_provider_en_narrador_mensajes.jsonl`: 1 |
| `control_no_provider` | control (injected defect) | Narrator | 1 | yes | **no** | **no** | **no** | `maf/defecto_sin_provider.jsonl`: 1 |

## SillyTavern 1.19.1

| Case | Category | What the case does |
|---|---|---|
| `npc_named` | delivered | lorebook entry keyed on the name; the message names the NPC |
| `constant_entry_npc_not_named` | delivered | entry set to constant; NPC not named |
| `state_updated_same_tab` | delivered | entry edited in the chat's own tab |
| `npc_not_named` | conditional by design | NPC not named: the keyword does not fire |
| `npc_named_by_alias` | conditional by design | NPC named by an alias that is not a key |
| `pronoun_after_unnamed_turn` | conditional by design | pronoun only; the name never appeared |
| `pronoun_after_named_turn` | conditional by design | pronoun in turn 2; the name is in turn 1, beyond the default scan depth |
| `state_updated_other_tab` | **lost by defect** | entry edited from another open tab |
| `state_updated_on_server` | **lost by defect** | entry file changed on the server |
| `control_entry_disabled` | control (injected defect) | entry disabled: the test must fail |

| Case | Category | Agent | Turn | character | status | location | relation | Evidence (JSONL line) |
|---|---|---|---|---|---|---|---|---|
| `npc_named` | delivered | SillyTavern | 1 | yes | yes | yes | yes | `sillytavern/positivo_N.jsonl`: 1 |
| `constant_entry_npc_not_named` | delivered | SillyTavern | 1 | yes | yes | yes | yes | `sillytavern/constante_S.jsonl`: 1 |
| `state_updated_same_tab` | delivered | SillyTavern | 1 | yes | **no** | yes | yes | `sillytavern/actualizado_desde_la_ui.jsonl`: 1 |
| `state_updated_same_tab` | delivered | SillyTavern | 2 | yes | yes | yes | yes | `sillytavern/actualizado_desde_la_ui.jsonl`: 2 |
| `npc_not_named` | conditional by design | SillyTavern | 1 | **no** | **no** | **no** | **no** | `sillytavern/S.jsonl`: 1 |
| `npc_named_by_alias` | conditional by design | SillyTavern | 1 | **no** | **no** | **no** | **no** | `sillytavern/alias_A.jsonl`: 1 |
| `pronoun_after_unnamed_turn` | conditional by design | SillyTavern | 1 | **no** | **no** | **no** | **no** | `sillytavern/pronombre_tras_S.jsonl`: 1 |
| `pronoun_after_unnamed_turn` | conditional by design | SillyTavern | 2 | **no** | **no** | **no** | **no** | `sillytavern/pronombre_tras_S.jsonl`: 2 |
| `pronoun_after_named_turn` | conditional by design | SillyTavern | 1 | yes | yes | yes | yes | `sillytavern/pronombre_tras_N.jsonl`: 1 |
| `pronoun_after_named_turn` | conditional by design | SillyTavern | 2 | yes | **no** | **no** | **no** | `sillytavern/pronombre_tras_N.jsonl`: 2 |
| `state_updated_other_tab` | **lost by defect** | SillyTavern | 1 | yes | **no** | yes | yes | `sillytavern/actualizado_desde_otra_pestana.jsonl`: 1 |
| `state_updated_other_tab` | **lost by defect** | SillyTavern | 2 | yes | **no** | yes | yes | `sillytavern/actualizado_desde_otra_pestana.jsonl`: 2 |
| `state_updated_on_server` | **lost by defect** | SillyTavern | 1 | yes | **no** | yes | yes | `sillytavern/actualizado_en_el_servidor.jsonl`: 1 |
| `state_updated_on_server` | **lost by defect** | SillyTavern | 2 | yes | **no** | yes | yes | `sillytavern/actualizado_en_el_servidor.jsonl`: 2 |
| `control_entry_disabled` | control (injected defect) | SillyTavern | 1 | yes | **no** | **no** | **no** | `sillytavern/defecto_entrada_desactivada.jsonl`: 1 |
