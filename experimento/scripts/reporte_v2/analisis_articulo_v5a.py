"""
Análisis del artículo (addendum datos/validacion_v2/addendum_v5_jair.md, §5; desviaciones D23-D25).

Candado: se niega a correr si falta datos/validacion_v2/estatus_articulo_v5a.json o si I9/I10 siguen pendientes, o si
faltan los valores de la muestra S1; con --simulado corre sobre datos simulados (prueba del flujo) y marca todo como
NO CONFIRMATORIO.

  - Valores: I9 (proporción de turnos con contradicción; menor es mejor), I9 por 1 000 palabras, I10 (NSP; mayor es mejor),
    I11 (exploratorio). Bloque = media de sus turnos de S1; campaña = media de los 7 bloques (como v5). I4, I5 e I7: de
    datos/datos_v2/v5_valores (plan v5, sin cambios).
  - Familias del artículo (Holm): reactiva = I9 (+ I10 si es confirmatorio); longitudinal = I4; calidad = I5, I7.
    Primario: I9 si es confirmatorio; si no, I4 (D23).
  - Por instrumento: Wilcoxon exacto unilateral a favor de G1, contraria con su propio Holm, Hodges-Lehmann + IC 95 %,
    r biserial; equivalencia TOST: IC 90 % bootstrap pareado (2 000; S5) de r dentro de ±0.20; Page por brazo y
    pendiente de la diferencia G1-G2 por bloque (descriptiva).
  - Efecto mínimo detectable (dz) del Wilcoxon pareado con n pares, 80 % de potencia, alfa de Holm del peor caso (sim.).
  - Control de longitud: palabras medias por brazo; rama de residuos (valor ~ palabras medias, OLS sobre las campañas).
    La rama de truncamiento a longitud común requiere medir de nuevo (pendiente en --medir-truncado del instrumento).
  - Estratos del jugador: pares 01-03 (Hermes), 04-06 (mixto), 07-27 (gemma): mediana de G1-G2 por estrato.
  - Costo (RQ3): llamadas y segundos del lado DM por turno, desde las bitácoras (pares 07-27), con Wilcoxon y HL.
Uso: PYTHONUTF8=1 <venv>/python experimento/scripts/reporte_v2/analisis_articulo_v5a.py [--simulado]
"""
import csv, json, random, re, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent / "brechas"))
import estadistica_v5 as E               # noqa: E402
import analisis_confirmatorio_v5 as AC   # noqa: E402

RAIZ = AQUI.parents[2]
DIR = RAIZ / "datos" / "datos_v2" / "articulo_v5a"
ESTATUS = RAIZ / "datos" / "validacion_v2" / "estatus_articulo_v5a.json"
V5 = RAIZ / "datos" / "datos_v2" / "v5_valores"
S5 = 802858525
MEJOR = {"I9": "menor", "I9_por_mil": "menor", "I10": "mayor", "I11": "mayor", "I4": "menor", "I5": "mayor", "I7": "mayor"}
ESTRATOS = {"Hermes (01-03)": {"01", "02", "03"}, "mixto (04-06)": {"04", "05", "06"}}


def valores_s1(filas):
    """Escribe I9, I9_por_mil, I10, I11 en el formato de v5_valores (par, brazo, unidad, valor, n) y devuelve palabras."""
    por = defaultdict(lambda: defaultdict(list))
    for r in filas:
        por[(r["par"], r["brazo"])][r["bloque"]].append(r)
    out = {k: [] for k in ("I9", "I9_por_mil", "I10", "I11")}
    palabras = {}
    for (p, b), bloques in sorted(por.items()):
        acum = {k: [] for k in out}
        pal = []
        for bl in sorted(bloques, key=int):
            rs = bloques[bl]
            vals = {"I9": np.mean([float(x["i9"]) for x in rs]),
                    "I9_por_mil": 1000 * sum(float(x["i9"]) for x in rs) / max(1, sum(int(x["palabras"]) for x in rs)),
                    "I10": np.mean([float(x["i10"]) for x in rs]),
                    "I11": np.nanmean([float(x["i11"]) for x in rs])}
            pal.append(np.mean([int(x["palabras"]) for x in rs]))
            for k, v in vals.items():
                out[k].append({"par": p, "brazo": b, "unidad": bl, "valor": float(v), "n": len(rs)})
                acum[k].append(v)
        for k in out:
            out[k].append({"par": p, "brazo": b, "unidad": "campana", "valor": float(np.mean(acum[k])), "n": len(acum[k])})
        palabras[(p, b)] = float(np.mean(pal))
    dest = DIR / ("valores_simulados" if "--simulado" in sys.argv else "valores")
    dest.mkdir(parents=True, exist_ok=True)
    for k, rows in out.items():
        with open(dest / f"{k}.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["par", "brazo", "unidad", "valor", "n"])
            w.writeheader()
            w.writerows(rows)
    return dest, palabras


def campana(d):
    pares = sorted({p for p, b in d if (p, "G1") in d and (p, "G2") in d and "campana" in d[(p, "G1")] and "campana" in d[(p, "G2")]})
    return pares, np.array([d[(p, "G1")]["campana"] for p in pares]), np.array([d[(p, "G2")]["campana"] for p in pares])


def tost(g1, g2, mejor, margen=0.20, B=2000):
    """IC 90 % bootstrap pareado de r biserial orientada a G1; equivalencia si cae dentro de ±margen."""
    rnd = np.random.default_rng(S5)
    n, rs = len(g1), []
    for _ in range(B):
        i = rnd.integers(0, n, n)
        w = E.wilcoxon_exacto(g1[i], g2[i], "mayor")
        fav, con = (w["w_mas"], w["w_menos"]) if mejor == "mayor" else (w["w_menos"], w["w_mas"])
        rs.append(E.r_biserial(fav, con))
    lo, hi = float(np.percentile(rs, 5)), float(np.percentile(rs, 95))
    return {"r_ic90": (lo, hi), "equivalente": lo > -margen and hi < margen}


def mde(n, alfa, potencia=0.8, B=400):
    """dz mínimo con potencia >= 0.8 para Wilcoxon exacto unilateral (diferencias normales; simulación, S5)."""
    rnd = np.random.default_rng(S5)
    for dz in np.arange(0.05, 2.01, 0.05):
        ok = sum(E.wilcoxon_exacto(rnd.normal(dz, 1, n), np.zeros(n), "mayor")["p"] < alfa for _ in range(B))
        if ok / B >= potencia:
            return round(float(dz), 2)
    return None


def residuos(d, palabras):
    claves = [k for k in d if "campana" in d[k] and k in palabras]
    x = np.array([palabras[k] for k in claves]); y = np.array([d[k]["campana"] for k in claves])
    a, b = np.polyfit(x, y, 1)
    return {k: {"campana": float(d[k]["campana"] - (a * palabras[k] + b))} for k in claves}


def estratos(pares, g1, g2):
    out = {}
    for nom, s in {**ESTRATOS, "gemma (07-27)": None}.items():
        idx = [i for i, p in enumerate(pares) if (p in s if s else p not in set().union(*ESTRATOS.values()))]
        out[nom] = {"n": len(idx), "mediana_G1_menos_G2": float(np.median(g1[idx] - g2[idx])) if idx else None}
    return out


def costo():
    try:
        import costo_arquitectura as C
    except Exception as e:                          # noqa: BLE001
        return {"error": str(e)}
    camp = {}
    for ruta in sorted((RAIZ / "datos" / "logs").rglob("*_bitacora_completa.md")):
        m = re.match(r"par(\d+)_(g[12])_", ruta.name)
        if m:
            camp[(m.group(1), m.group(2).upper())] = C.resumen_campana(C.leer(ruta))
    pares = sorted({p for p, b in camp if (p, "G1") in camp and (p, "G2") in camp})
    out = {"n_pares": len(pares)}
    for k in ("llamadas_ladodm", "seg_dm", "chars_narracion"):
        g1 = np.array([camp[(p, "G1")][k] for p in pares]); g2 = np.array([camp[(p, "G2")][k] for p in pares])
        hl = E.hodges_lehmann(g1, g2)
        out[k] = {"mediana_G1": float(np.median(g1)), "mediana_G2": float(np.median(g2)),
                  "razon_mediana_G1_G2": float(np.median(g1) / np.median(g2)) if np.median(g2) else None,
                  "p_bilateral": min(1.0, 2 * min(E.wilcoxon_exacto(g1, g2, "mayor")["p"], E.wilcoxon_exacto(g1, g2, "menor")["p"])),
                  "HL": hl["estimador"], "HL_ic95": hl["ic95"]}
    return out


def simular():
    rnd = random.Random(S5)
    filas = []
    for p in [f"{i:02d}" for i in range(1, 28)]:
        for b in ("G1", "G2"):
            for bl in range(1, 8):
                for k in range(20):
                    filas.append({"par": p, "brazo": b, "bloque": str(bl), "turn_id": str(bl * 200 + k),
                                  "palabras": str(rnd.randint(80, 220)), "i9": str(int(rnd.random() < .3)),
                                  "i10": str(rnd.gauss(.8, .2)), "i11": str(rnd.choice([0, .25, .5, .75, 1]))})
    return filas


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    simulado = "--simulado" in sys.argv
    if simulado:
        est = {"I9": "confirmatorio", "I10": "confirmatorio", "I11": "exploratorio"}
        filas = simular()
    else:
        if not ESTATUS.exists():
            sys.exit("Falta estatus_articulo_v5a.json: I9/I10 sin validar. No se corre el análisis.")
        est = json.loads(ESTATUS.read_text(encoding="utf-8"))
        if any(est.get(k) in (None, "pendiente") for k in ("I9", "I10")):
            sys.exit(f"I9/I10 pendientes: {est}. No se corre el análisis.")
        s1 = DIR / "valores_S1.csv"
        filas = list(csv.DictReader(open(s1, encoding="utf-8"))) if s1.exists() else []
        # D27: si I9 e I10 son exploratorios, lo confirmatorio (I4, I5, I7, costo) no depende de S1; la parte exploratoria
        # se agrega al volver a correr con S1 completo.
        if len(filas) < 7560 and not all(est.get(k) == "exploratorio" for k in ("I9", "I10")):
            sys.exit(f"valores_S1.csv incompleto ({len(filas)}/7560). No se corre el análisis.")
    completo = len(filas) >= 7560
    dest, palabras = valores_s1(filas) if completo else (None, {})
    v5est = json.loads((RAIZ / "datos" / "validacion_v2" / "estatus_instrumentos_v5.json").read_text(encoding="utf-8"))
    fam = {"reactiva": ["I9"] + (["I10"] if est["I10"] == "confirmatorio" else []), "longitudinal": ["I4"], "calidad": ["I5", "I7"]}
    if est["I9"] != "confirmatorio":
        fam["reactiva"] = [k for k in fam["reactiva"] if k != "I9"]
    primario = "I9" if est["I9"] == "confirmatorio" else "I4"
    res = {"confirmatorio": not simulado, "estatus": est, "primario": primario, "familias": {}, "exploratorio": {}}
    for f, insts in fam.items():
        comp, deg = {}, {}
        for k in insts:
            d = AC.leer(dest if k in ("I9", "I10") else V5, k)
            if simulado and k not in ("I9", "I10"):
                d = AC.leer(dest, "I10")
            comp[k] = AC.comparar(d, MEJOR[k])
            pares, g1, g2 = campana(d)
            comp[k]["tost"] = tost(g1, g2, MEJOR[k])
            comp[k]["estratos_jugador"] = estratos(pares, g1, g2)
            deg[k] = {"G2": AC.degradar(d, MEJOR[k])}
            if k in ("I9", "I10"):
                comp[k]["control_longitud_residuos"] = AC.comparar(residuos(d, palabras), MEJOR[k])
        s, adj, adjc = AC.decidir(comp, "p_favor_G1", "p_contra")
        for k in comp:
            comp[k]["p_holm"], comp[k]["p_contra_holm"] = adj.get(k), adjc.get(k)
        res["familias"][f] = {"k": len(comp), "sostenida": s, "instrumentos": comp, "degradacion": deg,
                              "mde_dz": mde(min(c["n_util"] for c in comp.values()), 0.05 / len(comp)) if comp else None}
    if completo:
        for k in ("I9", "I10", "I11", "I9_por_mil"):
            if k in ("I9", "I10") and est.get(k) == "confirmatorio":
                continue
            d = AC.leer(dest, k)
            res["exploratorio"][k] = AC.comparar(d, MEJOR[k])
            if k in ("I9", "I10"):
                res["exploratorio"][k]["control_longitud_residuos"] = AC.comparar(residuos(d, palabras), MEJOR[k])
        res["palabras_medias"] = {b: float(np.median([v for (p, bb), v in palabras.items() if bb == b])) for b in ("G1", "G2")}
    else:
        res["exploratorio"] = "pendiente: valores_S1.csv incompleto (D27)"
    res["costo"] = costo() if not simulado else {"nota": "no se calcula en simulado"}
    res["pendiente"] = ["rama de truncamiento a longitud común (multiverso)", "multiverso NLI de I9 con XLM-R"]
    salida = DIR / ("resultados_simulados.json" if simulado else "resultados_articulo_v5a.json")
    salida.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print("escrito:", salida, "| confirmatorio:", res["confirmatorio"], "| primario:", primario)
    if simulado:
        for f, v in res["familias"].items():
            print(f, "k =", v["k"], "| sostenida:", v["sostenida"], "| MDE dz:", v["mde_dz"])


if __name__ == "__main__":
    main()
