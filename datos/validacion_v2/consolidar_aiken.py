"""
V de Aiken por ítem para las reglas de persona2 v4.3 (plan §4, I8).
  V = S / (n·(c − 1)), S = Σ (r − 1), con c = 4 (Aiken, 1985).
  IC 95 % por puntaje (Penfield y Giacobbi, 2004, Ecs. 2-3, p. 217), k = c − 1 = 3, z = 1.96:
     L, U = [2nkV + z² ∓ z·sqrt(4nkV(1 − V) + z²)] / [2(nk + z²)]
  Criterio (Aiken, 1985, Tabla 1; n = 5, c = 4): V ≥ .87, que es S ≥ 13 (13/15 = .867 redondeado); se compara S. Con otro n se informa V e IC sin criterio tabulado.
Entrada: datos/validacion_v2/respuestas/aiken/aiken_E#.csv. Salida: datos/validacion_v2/aiken/resultados_aiken.{json,md}.
"""
import csv, json, math, sys
from collections import defaultdict
from pathlib import Path
AQUI = Path(__file__).resolve().parent
C, Z = 4, 1.96


def ic_penfield(V, n, k=C - 1, z=Z):
    a = 2 * n * k * V + z * z
    b = z * math.sqrt(4 * n * k * V * (1 - V) + z * z)
    d = 2 * (n * k + z * z)
    return (a - b) / d, (a + b) / d


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    carpeta = AQUI / "respuestas" / "aiken"
    items = json.loads((AQUI / "aiken" / "items_aiken.json").read_text(encoding="utf-8"))
    val, com = defaultdict(dict), defaultdict(list)
    for f in sorted(carpeta.glob("aiken_E*.csv")):
        for r in csv.DictReader(open(f, encoding="utf-8-sig")):
            val[r["id"]][r["evaluador"]] = int(r["valor"])
            if r["comentario"].strip():
                com[r["id"]].append(f"{r['evaluador']}: {r['comentario'].strip()}")
    res, L = {}, ["# V de Aiken — reglas de persona2 v4.3", "", "| Ítem | Tipo | n | S | V | IC 95 % (Penfield y Giacobbi) | Criterio V ≥ .87 |", "|---|---|---|---|---|---|---|"]
    for it in items:
        v = val.get(it["id"], {})
        n = len(v)
        if not n:
            continue
        S = sum(x - 1 for x in v.values())
        V = S / (n * (C - 1))
        lo, hi = ic_penfield(V, n)
        crit = (S >= 13) if n == 5 else None   # .87 es 13/15 = .867 redondeado en la tabla de Aiken: se compara S
        res[it["id"]] = {"n": n, "S": S, "V": V, "ic95": (lo, hi), "cumple": crit, "valores": v, "comentarios": com[it["id"]]}
        L.append(f"| {it['id']} | {it['tipo']} | {n} | {S} | {V:.3f} | [{lo:.3f}, {hi:.3f}] | {'—' if crit is None else ('**cumple**' if crit else '**no cumple**')} |")
    L += ["", "## Comentarios", ""] + [f"- **{k}** — " + " · ".join(v) for k, v in com.items()]
    (AQUI / "aiken" / "resultados_aiken.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    (AQUI / "aiken" / "resultados_aiken.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
