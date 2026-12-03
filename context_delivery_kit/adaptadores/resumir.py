"""Resume resultados/<framework>/<caso>.json en una tabla markdown (caso | agente | turno | campos que llegaron |
evidencia) y escribe resultados/hashes.sha256 con el SHA-256 de cada JSONL. Solo biblioteca estándar.
Uso: python context_delivery_kit/adaptadores/resumir.py
"""
import hashlib
import json
from pathlib import Path

RES = Path(__file__).resolve().parents[1] / "resultados"
CAMPOS = ["personaje", "estado", "lugar", "relacion"]

lineas_md, hashes = [], []
for fw in ("crewai", "maf", "sillytavern"):
    lineas_md += [f"\n### {fw}\n", "| caso | agente | turno | " + " | ".join(CAMPOS) + " | evidencia (línea del JSONL) |",
                  "|---|---|---|" + "---|" * len(CAMPOS) + "---|"]
    for js in sorted((RES / fw).glob("*.json")):
        r = json.loads(js.read_text(encoding="utf-8"))
        grupos = {}
        for f in r["filas"]:
            g = grupos.setdefault((f["agente"], f.get("turno") or 1), {"lineas": set()})
            g[f["campo"]] = g.get(f["campo"], False) or f["llego"]
            g["lineas"].add(f["linea"])
        if not grupos:
            lineas_md.append(f"| {r['caso']} | — | — | " + " | ".join("—" for _ in CAMPOS) + " | sin requests |")
        for (ag, t), g in sorted(grupos.items(), key=lambda x: (x[0][1], x[0][0])):
            marcas = " | ".join("sí" if g.get(c) else "**no**" for c in CAMPOS)
            ev = ", ".join(str(l) for l in sorted(g["lineas"]))
            lineas_md.append(f"| {r['caso']} | {ag} | {t} | {marcas} | `{fw}/{r['caso']}.jsonl`: {ev} |")
    for jl in sorted((RES / fw).glob("*.jsonl")):
        if not jl.name.startswith("_"):
            hashes.append(f"{hashlib.sha256(jl.read_bytes()).hexdigest()}  {fw}/{jl.name}")

(RES / "tabla_por_caso.md").write_text("\n".join(lineas_md) + "\n", encoding="utf-8")
(RES / "hashes.sha256").write_text("\n".join(hashes) + "\n", encoding="utf-8")
print("\n".join(lineas_md))
print(len(hashes), "JSONL con hash")
