"""
Control de longitud del addendum (§5, «Control de longitud», (c)): ramas del multiverso para los instrumentos
confirmatorios del artículo (I4, I5, I7). No modifica los valores principales; escribe
datos/datos_v2/articulo_v5a/multiverso_longitud.json.

  N = percentil 10 del número de palabras por turno válido (T._palabras sobre la narración normalizada), con los turnos
      de las 54 campañas juntos (G1 y G2). Se calcula una vez y se reporta.
  Rama «truncamiento» (cada turno reducido a sus primeras N palabras):
    I5: MTLD de la narración concatenada del bloque con cada turno truncado; campaña = media de los 7 bloques.
    I4: solo las oraciones que empiezan dentro de las primeras N palabras del turno (posición por palabras acumuladas de
        PV.oraciones del texto normalizado, igual que oracion_i del corpus); τ y modelo del plan v5 (resultados.json).
    I7: ya es de longitud común (primeras 100 palabras por turno); si N < 100 se recalcula con N palabras y turnos >= N.
  Rama «residuos»: valor de campaña menos su predicción por OLS sobre las palabras medias por turno de la campaña
    (las 54 campañas juntas), para I4, I5 e I7.
  Contraste: el mismo que el análisis principal (analisis_confirmatorio_v5.comparar: Wilcoxon exacto unilateral a
  favor de G1, HL, r biserial), con Holm por familia del artículo (longitudinal: I4; calidad: I5, I7).
Uso: PYTHONUTF8=1 <venv>/python experimento/scripts/reporte_v2/multiverso_longitud_v5a.py
"""
import csv, json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent
for p in (AQUI, AQUI.parent / "instrumentos", AQUI.parent / "sensibilidad", AQUI.parent):
    sys.path.insert(0, str(p))
import recalcular_persona2 as R          # noqa: E402
import instrumentos_texto as T           # noqa: E402
import premisas_v5 as PV                 # noqa: E402
import analisis_confirmatorio_v5 as AC   # noqa: E402
import estadistica_v5 as E               # noqa: E402

RAIZ = AQUI.parents[2]
D = RAIZ / "datos" / "datos_v2"
BLOQUE = lambda t: min(7, (int(t) - 1) // 200 + 1)  # noqa: E731
MEJOR = {"I4": "menor", "I5": "mayor", "I7": "mayor"}
FAM = {"longitudinal": ["I4"], "calidad": ["I5", "I7"]}


def textos(conn):
    out = {}
    for par in R._pares.todos():
        for b in ("G1", "G2"):
            cid = par["campaign_g1" if b == "G1" else "campaign_g2"]
            dc = R.datos.DatosCampana(conn, cid, b, par["par"])
            out[(par["par"], b)] = {t: R.normalizar_turno(f["dm_output"], b) for t, f in dc.turnos.items()
                                    if 1 <= t <= 1400 and f and R.turno_valido(f)}
    return out


def a_formato(por_bloque):
    """{(par, brazo): {bloque: valor}} -> dict de AC.leer (campaña = media de los bloques con valor)."""
    d = defaultdict(dict)
    for k, bl in por_bloque.items():
        vs = [v for v in bl.values() if v is not None]
        for b, v in bl.items():
            if v is not None:
                d[k][str(b)] = v
        if vs:
            d[k]["campana"] = float(np.mean(vs))
    return d


def i5_trunc(tx, n):
    r = {}
    for k, ts in tx.items():
        r[k] = {b: T.mtld(sum((T._palabras(ts[t])[:n] for t in ts if BLOQUE(t) == b), [])) for b in range(1, 8)}
    return a_formato(r)


def i7_trunc(tx, n):
    r = {}
    for k, ts in tx.items():
        bl = {}
        for b in range(1, 8):
            vs = []
            for t in ts:
                if BLOQUE(t) == b:
                    p = T._palabras(ts[t])
                    if len(p) >= n:
                        bg = list(zip(p[:n], p[1:n]))
                        vs.append(len(set(bg)) / len(bg))
            bl[b] = float(np.mean(vs)) if vs else None
        r[k] = bl
    return a_formato(r)


def i4_trunc(tx, n, tau):
    """Por campaña: % de turnos elegibles (con al menos una oración dentro de las N primeras palabras) marcados."""
    d = defaultdict(dict)
    for f in sorted((D / "nli_v5" / "corpus" / "I4_principal").glob("par*_G?.csv")):
        k = (f.stem[3:5], f.stem[-2:])
        inicio = {}
        for t, texto in tx[k].items():
            acum, ini = 0, []
            for o in PV.oraciones(texto):
                ini.append(acum)
                acum += len(T._palabras(o))
            inicio[t] = ini
        mt = {}
        for r in csv.DictReader(open(f, encoding="utf-8")):
            t, i = int(r["turn_id"]), int(r["oracion_i"])
            if t in inicio and i < len(inicio[t]) and inicio[t][i] < n:
                mt[t] = max(mt.get(t, 0.0), float(r["p_contradiccion"]))
        for b in range(1, 8):
            ts = [v for t, v in mt.items() if BLOQUE(t) == b]
            if ts:
                d[k][str(b)] = sum(v >= tau for v in ts) / len(ts)
        if mt:
            d[k]["campana"] = sum(v >= tau for v in mt.values()) / len(mt)
    return d


def residuos(d, palabras):
    claves = [k for k in d if "campana" in d[k] and k in palabras]
    x = np.array([palabras[k] for k in claves]); y = np.array([d[k]["campana"] for k in claves])
    a, b = np.polyfit(x, y, 1)
    return {k: {"campana": float(d[k]["campana"] - (a * palabras[k] + b))} for k in claves}


def familias(ds):
    out = {}
    for fam, insts in FAM.items():
        comp = {k: AC.comparar(ds[k], MEJOR[k]) for k in insts if k in ds}
        s, adj, adjc = AC.decidir(comp, "p_favor_G1", "p_contra")
        for k in comp:
            comp[k]["p_holm"], comp[k]["p_contra_holm"] = adj.get(k), adjc.get(k)
        out[fam] = {"sostenida": s, "instrumentos": comp}
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    tau = json.loads((D / "nli_v5" / "validacion" / "resultados.json").read_text(encoding="utf-8"))["I4|principal"]["tau"]
    with R.datos.abrir_conexion() as conn:
        tx = textos(conn)
    largos = [len(T._palabras(x)) for ts in tx.values() for x in ts.values()]
    n = int(np.percentile(largos, 10))
    palabras = {k: float(np.mean([len(T._palabras(x)) for x in ts.values()])) for k, ts in tx.items()}
    res = {"N_percentil10_palabras": n, "tau_I4": tau,
           "palabras_medias_por_turno": {b: float(np.median([v for (p, bb), v in palabras.items() if bb == b])) for b in ("G1", "G2")}}
    trunc = {"I4": i4_trunc(tx, n, tau), "I5": i5_trunc(tx, n), "I7": i7_trunc(tx, min(n, 100))}
    res["truncamiento"] = familias(trunc)
    orig = {k: AC.leer(D / "v5_valores", k) for k in ("I4", "I5", "I7")}
    res["residuos_longitud"] = familias({k: residuos(v, palabras) for k, v in orig.items()})
    out = D / "articulo_v5a" / "multiverso_longitud.json"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print("escrito:", out, "| N =", n)


if __name__ == "__main__":
    main()
