"""
I5 (MTLD), I6 (MATTR, W = 500) e I7 (distinct-2 sobre 100 palabras) del plan v5 (§4, I5-I7; precisiones de D9).

Implementación (sin cambios respecto de la tesis):
  - MTLD y MATTR: funciones `mtld` y `mattr` de experimento/scripts/sensibilidad/instrumentos_texto.py, ya probadas en
    test_diversidad_lexica.py (McCarthy y Jarvis, 2010: umbral .720, factor parcial, media de los dos sentidos;
    Covington y McFall, 2010: ventana móvil que avanza de una en una palabra).
  - Tokens: `_palabras` del mismo módulo (\\w+ en minúsculas, por formas, sin lematizar).
  - Texto: narración normalizada (`normalizar_turno`: solo prosa, sin bloque «mecánica» ni etiquetas) de los turnos
    válidos (`turno_valido`).
  - distinct-2 (Li et al., 2016): bigramas distintos / bigramas totales en las primeras 100 palabras de cada turno.
Unidad (D9): valor por bloque de 200 turnos (7 bloques); valor por campaña = media de los 7 bloques (como §3 para I1/I2).
  - I5 e I6: sobre la narración concatenada del bloque.
  - I7: media por bloque de los turnos con al menos 100 palabras; los más cortos se excluyen (se reporta cuántos).
  - Multiverso: MATTR W = 50; distinct-2 con todos los turnos (los cortos con todas sus palabras).
Modos:
  --sensibilidad : validación local (§4): ventanas de 8 turnos consecutivos (como P9), 100 por brazo, semilla
                   S_qn1 = 1908138290 (regla de semillas del plan: SHA-256 de «tesis-v5|sensibilidad-qn1|20261104»).
                   P7 (perturbaciones.py, _p7) se aplica a cada turno de la ventana; P9 permuta el orden de los turnos.
                   MATTR se valida con W = 500 (principal) y W = 50 (multiverso).
                   Criterio (D9): con P7, I5, I6 e I7 deben BAJAR con |δ de Cliff| >= 0.33; con P9, I5 e I6 deben
                   mantenerse con |δ| < 0.147 (I7 es por turno y no cambia por construcción).
  --corpus       : escribe datos/datos_v2/qn1_v5/qn1_v5_bloques.csv y qn1_v5_campanas.csv.
Uso: PYTHONUTF8=1 <venv>/python experimento/scripts/reporte_v2/medir_qn1_v5.py --sensibilidad | --corpus
"""
import csv, json, random, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
for p in (AQUI, AQUI.parent / "instrumentos", AQUI.parent / "sensibilidad", AQUI.parent):
    sys.path.insert(0, str(p))
import recalcular_persona2 as R          # noqa: E402
import instrumentos_texto as T           # noqa: E402
import perturbaciones as PT              # noqa: E402

S_QN1 = 1908138290
BLOQUES = [(1 + 200 * k, 200 * (k + 1)) for k in range(7)]
SALIDA = AQUI.parents[2] / "datos" / "datos_v2" / "qn1_v5"


def distinct2(palabras):
    bg = list(zip(palabras, palabras[1:]))
    return len(set(bg)) / len(bg) if bg else None


def i7_turno(texto, n=100, todas=False):
    p = T._palabras(texto)
    if len(p) < n and not todas:
        return None
    return distinct2(p[:n])


def textos_campana(conn, par, brazo):
    cid = par["campaign_g1" if brazo == "G1" else "campaign_g2"]
    dc = R.datos.DatosCampana(conn, cid, brazo, par["par"])
    out = {}
    for t in range(1, 1401):
        f = dc.turnos.get(t)
        if f and R.turno_valido(f):
            out[t] = R.normalizar_turno(f["dm_output"], brazo)
    return out


def medidas(textos, w=500):
    """I5, I6 (W) e I7 (media de turnos >= 100 palabras) de una lista de textos de turno."""
    p = T._palabras(" ".join(textos))
    d = [v for v in (i7_turno(x) for x in textos) if v is not None]
    return {"I5_mtld": T.mtld(p), "I6_mattr": T.mattr(p, ventana=w), "I7_distinct2": (sum(d) / len(d)) if d else None}


def cliff(a, b):
    """δ de Cliff de b frente a a: P(b > a) - P(b < a)."""
    mayor = sum(1 for x in a for y in b if y > x)
    menor = sum(1 for x in a for y in b if y < x)
    return (mayor - menor) / (len(a) * len(b))


class _Ctx:
    def copia(self, **_):
        return self


def sensibilidad():
    rnd = random.Random(S_QN1)
    filas = []
    with R.datos.abrir_conexion() as conn:
        campanas = [(par, b) for par in R._pares.todos() for b in ("G1", "G2")]
        cache = {}
        for brazo in ("G1", "G2"):
            sel = [c for c in campanas if c[1] == brazo]
            for _ in range(100):
                par, b = rnd.choice(sel)
                k = (par["par"], b)
                if k not in cache:
                    cache[k] = textos_campana(conn, par, b)
                ts = sorted(cache[k])
                i = rnd.randrange(0, len(ts) - 8)
                ventana = [cache[k][t] for t in ts[i:i + 8]]
                p7 = [PT._p7(x, _Ctx(), rnd).texto if x.strip() else x for x in ventana]
                p9 = PT.perturbar_ventana("P9", ventana, rnd).textos
                o, a, c = medidas(ventana), medidas(p7), medidas(p9)
                for d, xs in ((o, ventana), (a, p7), (c, p9)):
                    d["I6_mattr_w50"] = T.mattr(T._palabras(" ".join(xs)), ventana=50)
                    d["palabras"] = len(T._palabras(" ".join(xs)))
                filas.append({"brazo": brazo, "par": par["par"], "ini": ts[i], **{f"orig_{x}": o[x] for x in o},
                              **{f"p7_{x}": a[x] for x in a}, **{f"p9_{x}": c[x] for x in c}})
    res = {}
    pal = [f["orig_palabras"] for f in filas]
    res["palabras_por_ventana"] = {"min": min(pal), "mediana": sorted(pal)[len(pal) // 2], "menores_de_500": sum(p < 500 for p in pal)}
    print(res["palabras_por_ventana"])
    for m in ("I5_mtld", "I6_mattr", "I6_mattr_w50", "I7_distinct2"):
        o = [f[f"orig_{m}"] for f in filas if f[f"orig_{m}"] is not None and f[f"p7_{m}"] is not None]
        a = [f[f"p7_{m}"] for f in filas if f[f"orig_{m}"] is not None and f[f"p7_{m}"] is not None]
        o9 = [f[f"orig_{m}"] for f in filas if f[f"p9_{m}"] is not None and f[f"orig_{m}"] is not None]
        c9 = [f[f"p9_{m}"] for f in filas if f[f"p9_{m}"] is not None and f[f"orig_{m}"] is not None]
        d7, d9 = cliff(o, a), cliff(o9, c9)
        baja = sum(y < x for x, y in zip(o, a)) / len(o)
        res[m] = {"n": len(o), "P7_delta": round(d7, 3), "P7_prop_baja": round(baja, 3), "P7_pasa": d7 <= -0.33,
                  "P9_delta": round(d9, 3), "P9_pasa": abs(d9) < 0.147 if m != "I7_distinct2" else None}
        print(m, res[m])
    print("Nota: en ventanas de menos de 500 palabras, MATTR con W = 500 se reduce al TTR de la ventana (así lo define `mattr`).")
    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "sensibilidad_qn1_v5.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


def corpus():
    SALIDA.mkdir(parents=True, exist_ok=True)
    bloques, camp = [], []
    with R.datos.abrir_conexion() as conn:
        for par in R._pares.todos():
            for brazo in ("G1", "G2"):
                tx = textos_campana(conn, par, brazo)
                vals = []
                for k, (a, b) in enumerate(BLOQUES, 1):
                    xs = [tx[t] for t in range(a, b + 1) if t in tx]
                    m = medidas(xs)
                    m["I6_mattr_w50"] = T.mattr(T._palabras(" ".join(xs)), ventana=50)
                    todos = [v for v in (i7_turno(x, todas=True) for x in xs) if v is not None]
                    m["I7_distinct2_todos"] = sum(todos) / len(todos) if todos else None
                    m["I7_excluidos_cortos"] = sum(1 for x in xs if len(T._palabras(x)) < 100)
                    m["turnos"] = len(xs)
                    m["palabras"] = len(T._palabras(" ".join(xs)))
                    bloques.append({"par": par["par"], "brazo": brazo, "bloque": k, **m})
                    vals.append(m)
                fila = {"par": par["par"], "brazo": brazo}
                for x in ("I5_mtld", "I6_mattr", "I7_distinct2", "I6_mattr_w50", "I7_distinct2_todos"):
                    v = [m[x] for m in vals if m[x] is not None]
                    fila[x] = round(sum(v) / len(v), 4) if v else None
                fila["I7_excluidos_cortos"] = sum(m["I7_excluidos_cortos"] for m in vals)
                fila["turnos"] = sum(m["turnos"] for m in vals)
                camp.append(fila)
                print(par["par"], brazo, fila, flush=True)
    for nombre, filas in (("qn1_v5_bloques.csv", bloques), ("qn1_v5_campanas.csv", camp)):
        with open(SALIDA / nombre, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(filas[0]))
            w.writeheader()
            w.writerows(filas)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if "--sensibilidad" in sys.argv:
        sensibilidad()
    elif "--corpus" in sys.argv:
        corpus()
    else:
        print(__doc__)
