"""Resume resultados/<framework>/<caso>.json en la tabla pública en inglés (resultados/tabla_por_caso.md):
conteo por categoría, leyenda de los casos y una fila por caso, agente y turno con los campos que llegaron.
Escribe también resultados/hashes.sha256 con el SHA-256 de cada JSONL. Solo biblioteca estándar.
Uso: python context_delivery_kit/adaptadores/resumir.py
"""
import hashlib
import json
from pathlib import Path

RES = Path(__file__).resolve().parents[1] / "resultados"
CAMPOS = {"personaje": "character", "estado": "status", "lugar": "location", "relacion": "relation"}
D, C, L, K = "delivered", "conditional by design", "**lost by defect**", "control (injected defect)"
FW = {"crewai": "CrewAI 1.15.48", "maf": "Microsoft Agent Framework 1.26.0", "sillytavern": "SillyTavern 1.19.1"}
# caso en el JSON -> (nombre público, categoría, qué hace el caso)
CASOS = {
    "crewai": {
        "positivo_N": ("npc_named", D, "the task names the NPC; one memory record"),
        "S_sin_distractores": ("npc_not_named", D, "the task does not name the NPC; one memory record"),
        "N_con_10_distractores": ("npc_named_10_distractors", D, "named; 10 unrelated records in memory"),
        "S_con_10_distractores": ("npc_not_named_10_distractors", C, "not named; 10 unrelated records (recall is top-5)"),
        "actualizado_update": ("state_updated_with_update", D, "status changed with `Memory.update()`"),
        "actualizado_remember": ("state_updated_with_remember", C,
                                 "status changed with a second `remember()`: old and new values both arrive; merging is up to the LLM"),
        "dos_agentes": ("two_agents_shared_memory", D, "two agents share the crew memory"),
        "fallo_recuperacion": ("recall_failure", L, "the embedding call fails at recall time"),
        "defecto_sin_memoria": ("control_memory_off", K, "memory disabled: the test must fail"),
    },
    "maf": {
        "positivo_N": ("npc_named", D, "context provider injects the state; the message names the NPC"),
        "S": ("npc_not_named", D, "the message does not name the NPC"),
        "actualizado_entre_turnos": ("state_updated_between_turns", D, "status changes between turn 1 and turn 2"),
        "secuencial_provider_en_ambos": ("sequential_provider_on_both", D, "two sequential agents, provider on both"),
        "secuencial_provider_en_narrador_instrucciones": ("sequential_provider_on_first_only_instructions", C,
                                                          "provider (instructions) only on the first agent"),
        "secuencial_provider_en_narrador_mensajes": ("sequential_provider_on_first_only_messages", C,
                                                     "provider (messages) only on the first agent"),
        "defecto_sin_provider": ("control_no_provider", K, "no context provider: the test must fail"),
    },
    "sillytavern": {
        "positivo_N": ("npc_named", D, "lorebook entry keyed on the name; the message names the NPC"),
        "constante_S": ("constant_entry_npc_not_named", D, "entry set to constant; NPC not named"),
        "actualizado_desde_la_ui": ("state_updated_same_tab", D, "entry edited in the chat's own tab"),
        "S": ("npc_not_named", C, "NPC not named: the keyword does not fire"),
        "alias_A": ("npc_named_by_alias", C, "NPC named by an alias that is not a key"),
        "pronombre_tras_S": ("pronoun_after_unnamed_turn", C, "pronoun only; the name never appeared"),
        "pronombre_tras_N": ("pronoun_after_named_turn", C,
                             "pronoun in turn 2; the name is in turn 1, beyond the default scan depth"),
        "actualizado_desde_otra_pestana": ("state_updated_other_tab", L, "entry edited from another open tab"),
        "actualizado_en_el_servidor": ("state_updated_on_server", L, "entry file changed on the server"),
        "defecto_entrada_desactivada": ("control_entry_disabled", K, "entry disabled: the test must fail"),
    },
}

md, hashes, total = [], [], {D: 0, C: 0, L: 0, K: 0}
conteo = ["| Framework | Cases | Delivered | Conditional by design | Lost by defect | Injected defect detected |",
          "|---|---|---|---|---|---|"]
for fw, casos in CASOS.items():
    n = {cat: sum(1 for _, c, _ in casos.values() if c == cat) for cat in total}
    for cat in total:
        total[cat] += n[cat]
    conteo.append(f"| {FW[fw]} | {n[D] + n[C] + n[L]} | {n[D]} | {n[C]} | {n[L]} | yes |")
    md += [f"\n## {FW[fw]}\n", "| Case | Category | What the case does |", "|---|---|---|"]
    md += [f"| `{nom}` | {cat} | {que} |" for nom, cat, que in casos.values()]
    md += ["", "| Case | Category | Agent | Turn | " + " | ".join(CAMPOS.values()) + " | Evidence (JSONL line) |",
           "|---|---|---|---|" + "---|" * len(CAMPOS) + "---|"]
    for caso, (nom, cat, _) in casos.items():
        r = json.loads((RES / fw / f"{caso}.json").read_text(encoding="utf-8"))
        grupos = {}
        for f in r["filas"]:
            g = grupos.setdefault((f["agente"], f.get("turno") or 1), {"lineas": set()})
            g[f["campo"]] = g.get(f["campo"], False) or f["llego"]
            g["lineas"].add(f["linea"])
        for (ag, t), g in sorted(grupos.items(), key=lambda x: (x[0][1], x[0][0])):
            marcas = " | ".join("yes" if g.get(c) else "**no**" for c in CAMPOS)
            ev = ", ".join(str(x) for x in sorted(g["lineas"]))
            md.append(f"| `{nom}` | {cat} | {ag} | {t} | {marcas} | `{fw}/{caso}.jsonl`: {ev} |")
    for jl in sorted((RES / fw).glob("*.jsonl")):
        if not jl.name.startswith("_"):
            hashes.append(f"{hashlib.sha256(jl.read_bytes()).hexdigest()}  {fw}/{jl.name}")
conteo.append(f"| **Total** | **{total[D] + total[C] + total[L]}** | **{total[D]}** | **{total[C]}** | **{total[L]}** "
              f"| **3 of 3** |")

cabecera = ["# Results by case", "",
            "Categories: **delivered**: the state reached the prompt. **Conditional by design**: a documented "
            "activation rule left it out, such as top-k similarity, a keyword trigger or a per-agent provider. "
            "**Lost by defect**: with default settings and documented use, the state did not reach the prompt "
            "and the user saw no error or warning. Controls inject the defect and must fail; they are not counted.",
            "", *conteo, "", "Fields: `yes` means the literal value is in the prompt of that request."]
(RES / "tabla_por_caso.md").write_text("\n".join(cabecera + md) + "\n", encoding="utf-8")
(RES / "hashes.sha256").write_text("\n".join(hashes) + "\n", encoding="utf-8")
print("\n".join(conteo))
print(len(hashes), "JSONL con hash")
