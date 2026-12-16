"""Complemento del addendum §5 que analisis_articulo_v5a.py omitió (D28): Page en G1 y pendiente de la diferencia
G1 - G2 por bloque (descriptiva). Además, conteo descriptivo de pares por signo de la diferencia (I4, I5, I7).
No modifica ningún resultado existente; escribe datos/datos_v2/articulo_v5a/complemento_degradacion.json.
Misma lectura (AC.leer) y misma prueba (E.page, sentido de deterioro) que el análisis congelado."""
import json, sys
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI)); sys.path.insert(0, str(AQUI.parent / "brechas"))
import estadistica_v5 as E               # noqa: E402
import analisis_confirmatorio_v5 as AC   # noqa: E402

RAIZ = AQUI.parents[2]
V5 = RAIZ / "datos" / "datos_v2" / "v5_valores"
SAL = RAIZ / "datos" / "datos_v2" / "articulo_v5a" / "complemento_degradacion.json"
MEJOR = {"I4": "menor", "I5": "mayor", "I7": "mayor"}


def page_brazo(d, brazo, mejor):
    filas = [[v[str(k)] for k in range(1, 8)] for (p, b), v in sorted(d.items())
             if b == brazo and all(str(k) in v for k in range(1, 8))]
    if len(filas) < 2:
        return {"n_campanas": len(filas), "p": None}
    m = np.array(filas)
    pg = E.page(m, "decrece" if mejor == "mayor" else "crece")
    return {"n_campanas": len(filas), "L": pg["L"], "p": pg["p"], "metodo": pg["metodo"],
            "medianas_bloque": [float(np.median(m[:, k])) for k in range(7)]}


def pendiente_diferencia(d):
    pares = sorted({p for p, b in d})
    pend = []
    for p in pares:
        a, b = d.get((p, "G1"), {}), d.get((p, "G2"), {})
        xs = [k for k in range(1, 8) if str(k) in a and str(k) in b]
        if len(xs) >= 3:
            pend.append(float(np.polyfit(xs, [a[str(k)] - b[str(k)] for k in xs], 1)[0]))
    if not pend:
        return {"n_pares": 0}
    return {"n_pares": len(pend), "mediana_pendiente": float(np.median(pend)),
            "pendientes_positivas": int(sum(x > 0 for x in pend)), "pendientes_negativas": int(sum(x < 0 for x in pend))}


def signos(d):
    pares = sorted({p for p, b in d if "campana" in d.get((p, "G1"), {}) and "campana" in d.get((p, "G2"), {})})
    dif = [d[(p, "G1")]["campana"] - d[(p, "G2")]["campana"] for p in pares]
    return {"n": len(dif), "G1_mayor": int(sum(x > 0 for x in dif)), "G1_menor": int(sum(x < 0 for x in dif)),
            "empates": int(sum(x == 0 for x in dif))}


res = {}
for k, m in MEJOR.items():
    d = AC.leer(V5, k)
    res[k] = {"page_G1": page_brazo(d, "G1", m), "page_G2": page_brazo(d, "G2", m),
              "pendiente_diferencia_G1_menos_G2": pendiente_diferencia(d), "signos_campana": signos(d)}
SAL.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))
