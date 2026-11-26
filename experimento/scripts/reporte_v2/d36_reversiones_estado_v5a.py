"""D36 (3c): fiabilidad del estado de referencia (C4 de la revision ciega). Exploratorio y descriptivo, solo SELECT.
En todos los PNJ de las 54 campanas (no solo los del corpus de I4): cuantos pasan a «dead» y luego a otro estado
(reversion de un estado terminal), cuantos alternan estados no vivos y cuantos vuelven a «alive» desde
«missing»/«captured». No es una medida de resultado: describe cuan estable es el estado contra el que I4 compara.
-> datos/datos_v2/articulo_v5a/d36_reversiones_estado.json
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d36_reversiones_estado_v5a.py
"""
import json, sys
from collections import defaultdict
from pathlib import Path
AQUI = Path(__file__).resolve().parent
for _p in (AQUI, AQUI.parent / "instrumentos", AQUI.parent / "sensibilidad", AQUI.parent):
    sys.path.insert(0, str(_p))
import recalcular_persona2 as R          # noqa: E402
import analisis_confirmatorio_v5 as AC   # noqa: E402

RAIZ = AQUI.parents[2]
SAL = RAIZ / "datos" / "datos_v2" / "articulo_v5a" / "d36_reversiones_estado.json"


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    por = {}
    with R.datos.abrir_conexion() as conn:
        for par in R._pares.todos():
            for b in ("G1", "G2"):
                cid = par["campaign_g1" if b == "G1" else "campaign_g2"]
                h = defaultdict(list)
                for r in conn.execute("""SELECT entity_id, turn_id, new_value FROM state_deltas
                                         WHERE campaign_id=%s AND entity_type='npc' AND field_name='status' AND turn_id <= 1400
                                         ORDER BY turn_id, id""", (cid,)):
                    h[r["entity_id"]].append(r["new_value"])
                npcs = conn.execute("SELECT count(*) AS n FROM npcs WHERE campaign_id=%s", (cid,)).fetchone()["n"]
                c = {"npcs": npcs, "con_cambio": 0, "muertos": 0, "muerto_revierte": 0, "no_vivo_a_alive": 0, "no_vivo": 0}
                for vals in h.values():
                    c["con_cambio"] += 1
                    nv = [i for i, v in enumerate(vals) if v != "alive"]
                    if nv:
                        c["no_vivo"] += 1
                        if any(vals[j] == "alive" for j in range(nv[0] + 1, len(vals))):
                            c["no_vivo_a_alive"] += 1
                    if "dead" in vals:
                        c["muertos"] += 1
                        i = vals.index("dead")
                        if any(v != "dead" for v in vals[i + 1:]):
                            c["muerto_revierte"] += 1
                por[(par["par"], b)] = c
    res = {"totales": {b: {k: sum(v[k] for (p, bb), v in por.items() if bb == b) for k in next(iter(por.values()))} for b in ("G1", "G2")}}
    res["muertos_que_revierten_por_campana"] = AC.comparar({k: {"campana": v["muerto_revierte"]} for k, v in por.items()}, "menor")
    res["no_vivos_que_vuelven_por_campana"] = AC.comparar({k: {"campana": v["no_vivo_a_alive"]} for k, v in por.items()}, "menor")
    res["por_campana"] = {f"{p}_{b}": v for (p, b), v in sorted(por.items())}
    SAL.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("totales", "muertos_que_revierten_por_campana", "no_vivos_que_vuelven_por_campana")}, ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__":
    main()
