"""D87: el 0.82 de la sección 5.1 (D43 (b)) con la regla de D43 y con la coincidencia por palabras de la nota a D74.
Sin llamadas. Lee las bitácoras completas y el corpus de I4 con las funciones de D43. Escribe datos/datos_v2/revision_v36/d87_resultados.json (archivo posterior al manifiesto)."""
import json, sys
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "experimento" / "scripts" / "reporte_v2"))
import d43_diagnosticos_v5a as D43  # noqa: E402
import d74_revision_v35 as D74      # noqa: E402

TOPE = 80                                     # la bitácora guarda los primeros 80 caracteres de cada línea del actor


def main():
    bit, el = D43.bitacoras(), D43.elegibles()
    c = {s: Counter() for s in ("elegibles", "marcados")}
    lineas = Counter()
    for (par, b), tur in el.items():
        if b != "G1" or (par, b) not in bit:
            continue
        log = bit[(par, b)]
        for t, noms in tur.items():
            if t not in log:
                continue
            L = log[t]
            marcado = max(p for _, p in noms.values()) >= D43.TAU
            narr_p = D43.plano(L["narr"])
            propias = [(an, lin) for an, lin in L["actores"].items() if any(D43.plano(n) == D43.plano(an) for n in noms)]
            d43 = any(len(D43.plano(lin)) >= 15 and D43.plano(lin)[:60] in narr_p for _, lin in propias)
            tipos = [D74.tramos_cita(L["narr"], lin)[1] for _, lin in propias]
            palabras = any(x in ("exacta", "normalizada") for x in tipos)
            trunc = any(len(lin) >= TOPE for _, lin in propias)
            for (_, lin), x in zip(propias, tipos):
                lineas["total"] += 1
                lineas["truncadas"] += len(lin) >= TOPE
                lineas[x] += 1
                lineas[f"{x}_truncada"] += len(lin) >= TOPE
            for s in ("elegibles",) + (("marcados",) if marcado else ()):
                k = c[s]
                k["turnos"] += 1
                k["con_linea_del_pnj"] += bool(propias)
                k["d43"] += d43
                k["palabras"] += palabras
                k["turnos_con_linea_truncada"] += trunc
                if not trunc:
                    k["sin_truncar_turnos"] += 1
                    k["sin_truncar_d43"] += d43
                    k["sin_truncar_palabras"] += palabras
    res = {"lineas_del_actor_de_pnj_no_vivo": dict(lineas)}
    for s, k in c.items():
        res[s] = {**dict(k), "prop_d43": round(k["d43"] / k["turnos"], 4), "prop_palabras": round(k["palabras"] / k["turnos"], 4),
                  "prop_sin_truncar_d43": round(k["sin_truncar_d43"] / k["sin_truncar_turnos"], 4),
                  "prop_sin_truncar_palabras": round(k["sin_truncar_palabras"] / k["sin_truncar_turnos"], 4)}
    out = RAIZ / "datos" / "datos_v2" / "revision_v36" / "d87_resultados.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
