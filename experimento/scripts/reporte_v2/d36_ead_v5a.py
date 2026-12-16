"""D36 (4): diversidad lexica con EAD (Liu et al., ACL 2022) sobre el texto completo, sin truncar (C7 de la revision
ciega de v13). Exploratorio. EAD = N / (V [1 - ((V-1)/V)^C]), con N bigramas distintos, C bigramas totales y V el
numero de bigramas distintos del corpus completo de ambos brazos (regla del repositorio de los autores para metodos
evaluados con un vocabulario comun). Mismos tokens que I7 (T._palabras sobre la narracion normalizada).
  (a) por turno: EAD-2 de cada turno valido completo (sin minimo de palabras), media por campana;
  (b) por campana: EAD-2 sobre todos los bigramas de la campana;
  ambos tambien con G1 sin la seccion «presion»; y distinct-2 por turno sin truncar como referencia.
-> datos/datos_v2/articulo_v5a/d36_ead.json
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d36_ead_v5a.py
"""
import json, sys
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent
for _p in (AQUI, AQUI.parent / "instrumentos", AQUI.parent / "sensibilidad", AQUI.parent):
    sys.path.insert(0, str(_p))
import analisis_confirmatorio_v5 as AC   # noqa: E402
import recalcular_persona2 as R          # noqa: E402
import instrumentos_texto as T           # noqa: E402
import normalizacion as N                # noqa: E402
from d36_i4_sin_presion_v5a import tramos_g1  # noqa: E402

RAIZ = AQUI.parents[2]
SAL = RAIZ / "datos" / "datos_v2" / "articulo_v5a" / "d36_ead.json"


def bigr(p):
    return list(zip(p, p[1:]))


def ead(n, c, v):
    return n / (v * (1 - ((v - 1) / v) ** c)) if c else None


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    tok, tok_sp = {}, {}
    with R.datos.abrir_conexion() as conn:
        for par in R._pares.todos():
            for b in ("G1", "G2"):
                cid = par["campaign_g1" if b == "G1" else "campaign_g2"]
                dc = R.datos.DatosCampana(conn, cid, b, par["par"])
                ok = [f for t, f in sorted(dc.turnos.items()) if 1 <= t <= 1400 and f and R.turno_valido(f)]
                k = (par["par"], b)
                tok[k] = [T._palabras(R.normalizar_turno(f["dm_output"], b)) for f in ok]
                tok_sp[k] = [T._palabras(N._quitar_lineas_de_tirada(tramos_g1(f["dm_output"])[0])) for f in ok] if b == "G1" else tok[k]
    V = len({g for ts in tok.values() for p in ts for g in bigr(p)})
    res = {"V_bigramas_corpus": V}
    for nombre, fuente in (("original", tok), ("G1_sin_presion", tok_sp)):
        por_turno, por_camp, dist = {}, {}, {}
        for k, ts in fuente.items():
            e, d = [], []
            todos = []
            for p in ts:
                g = bigr(p)
                if g:
                    e.append(ead(len(set(g)), len(g), V))
                    d.append(len(set(g)) / len(g))
                    todos.extend(g)
            por_turno[k] = {"campana": float(np.mean(e))}
            dist[k] = {"campana": float(np.mean(d))}
            por_camp[k] = {"campana": ead(len(set(todos)), len(todos), V)}
        res[nombre] = {"EAD2_por_turno": AC.comparar(por_turno, "mayor"), "EAD2_por_campana": AC.comparar(por_camp, "mayor"),
                       "distinct2_por_turno_sin_truncar": AC.comparar(dist, "mayor")}
    SAL.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    for n in ("original", "G1_sin_presion"):
        for m, c in res[n].items():
            print(n, m, {x: c[x] for x in ("mediana_G1", "mediana_G2", "HL_G1_menos_G2", "HL_ic95", "p_favor_G1", "p_contra")})
    print("V", V)


if __name__ == "__main__":
    main()
