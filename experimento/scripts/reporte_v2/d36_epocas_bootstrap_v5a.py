"""D36 (5)-(6): I4 por epoca del corpus y contrastes por pares remuestreados (revision ciega de v13). Exploratorio.
Solo lee valores ya calculados (corpus NLI de I4, v5_valores y D31); no consulta la base.
  (5) Epocas: pares 01-06 (jugador Hermes-3 en 1-3 y al inicio de 4-6), 07-17 y 18-27 (relojes narrativos y
      regeneracion). Diferencia G1-G2 por par en I4 condicionado, I4 incondicional, I7 y palabras por turno; mediana y
      signos por epoca y prueba de Kruskal-Wallis de las diferencias entre epocas (interaccion brazo x epoca).
  (6) I4 en los 10 pares completos: proporcion combinada de turnos marcados y razon de odds combinada (sumando
      conteos), con IC por bootstrap de pares (2000 replicas, semilla 20261124) y prueba exacta de permutacion que
      intercambia los brazos dentro de cada par (2^10 asignaciones).
-> datos/datos_v2/articulo_v5a/d36_epocas_bootstrap.json
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d36_epocas_bootstrap_v5a.py
"""
import csv, itertools, json, sys
from pathlib import Path
import numpy as np
from scipy import stats
AQUI = Path(__file__).resolve().parent
for _p in (AQUI, AQUI.parent / "instrumentos", AQUI.parent / "sensibilidad", AQUI.parent):
    sys.path.insert(0, str(_p))
import analisis_confirmatorio_v5 as AC   # noqa: E402

RAIZ = AQUI.parents[2]
D = RAIZ / "datos" / "datos_v2"
A5 = D / "articulo_v5a"
SAL = A5 / "d36_epocas_bootstrap.json"
EPOCA = lambda p: "01-06" if int(p) <= 6 else ("07-17" if int(p) <= 17 else "18-27")  # noqa: E731


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    tau = json.loads((D / "nli_v5" / "validacion" / "resultados.json").read_text(encoding="utf-8"))["I4|principal"]["tau"]
    eleg, marc = {}, {}
    for f in sorted((D / "nli_v5" / "corpus" / "I4_principal").glob("par*_G?.csv")):
        mt = {}
        for r in csv.DictReader(open(f, encoding="utf-8")):
            t = int(r["turn_id"])
            mt[t] = max(mt.get(t, 0.0), float(r["p_contradiccion"]))
        k = (f.stem[3:5], f.stem[-2:])
        eleg[k], marc[k] = len(mt), sum(v >= tau for v in mt.values())
    validos = {tuple(s.split("_")): v for s, v in json.loads((A5 / "d31_i4_estado_presencia.json").read_text(encoding="utf-8"))["I4_incondicional"]["turnos_validos"].items()}
    dens = json.loads((A5 / "d36_i4_densidad.json").read_text(encoding="utf-8"))
    medidas = {
        "I4_condicionado": {k: eleg[k] and marc[k] / eleg[k] or (0.0 if eleg.get(k) else None) for k in eleg},
        "I4_incondicional": {k: marc.get(k, 0) / v for k, v in validos.items() if v},
        "I7": {k: v["campana"] for k, v in AC.leer(D / "v5_valores", "I7").items() if "campana" in v},
    }
    medidas["I4_condicionado"] = {k: marc[k] / eleg[k] for k in eleg if eleg[k]}
    pares = sorted({p for p, _ in validos})
    res = {"tau": tau, "epocas": {}}
    for nombre, d in medidas.items():
        dif = {p: d[(p, "G1")] - d[(p, "G2")] for p in pares if (p, "G1") in d and (p, "G2") in d}
        por = {}
        for e in ("01-06", "07-17", "18-27"):
            x = [v for p, v in dif.items() if EPOCA(p) == e]
            por[e] = {"n_pares": len(x), "mediana_dif_G1_menos_G2": float(np.median(x)) if x else None,
                      "G1_mayor": sum(v > 0 for v in x), "G1_menor": sum(v < 0 for v in x)}
        grupos = [[v for p, v in dif.items() if EPOCA(p) == e] for e in ("01-06", "07-17", "18-27")]
        grupos = [g for g in grupos if len(g) >= 2]
        kw = stats.kruskal(*grupos) if len(grupos) >= 2 else None
        res["epocas"][nombre] = {"por_epoca": por, "kruskal_wallis": {"H": float(kw.statistic), "p": float(kw.pvalue), "grupos": len(grupos)} if kw else None}
    # (6) diez pares completos
    comp = sorted(p for p in pares if eleg.get((p, "G1")) and eleg.get((p, "G2")))
    m = np.array([[marc[(p, "G1")], eleg[(p, "G1")], marc[(p, "G2")], eleg[(p, "G2")]] for p in comp], float)

    def resumen(x):
        a, n1, c, n2 = x.sum(0)
        return a / n1 - c / n2, (a * (n2 - c)) / ((n1 - a) * c)
    dif0, or0 = resumen(m)
    rng = np.random.default_rng(20261124)
    bs = np.array([resumen(m[rng.integers(0, len(m), len(m))]) for _ in range(2000)])
    perm = []
    for signos in itertools.product((0, 1), repeat=len(m)):
        x = m.copy()
        for i, s in enumerate(signos):
            if s:
                x[i] = x[i][[2, 3, 0, 1]]
        perm.append(resumen(x)[1])
    perm = np.array(perm)

    # Nota D36 (26/11): la OR de conteos sumados no estratifica por par; al permutar se mueven celdas de tamano
    # muy distinto entre brazos y la observada resulta ser la maxima (p = 2/1024, el piso). Se anade la OR de
    # Mantel-Haenszel estratificada por par, con su bootstrap de pares y su permutacion exacta dentro de par.
    def mh(x):
        a, n1, c, n2 = x.T
        return np.sum(a * (n2 - c) / (n1 + n2)) / np.sum((n1 - a) * c / (n1 + n2))
    mh0 = mh(m)
    rng2 = np.random.default_rng(20261126)
    bs_mh = np.array([mh(m[rng2.integers(0, len(m), len(m))]) for _ in range(2000)])
    perm_mh = []
    for signos in itertools.product((0, 1), repeat=len(m)):
        x = m.copy()
        for i, s in enumerate(signos):
            if s:
                x[i] = x[i][[2, 3, 0, 1]]
        perm_mh.append(mh(x))
    perm_mh = np.array(perm_mh)
    res["pares_completos_MH"] = {"OR_MH": float(mh0),
                                 "bootstrap_ic95_OR_MH": [float(v) for v in np.percentile(bs_mh, [2.5, 97.5])],
                                 "permutacion_p_bilateral_OR_MH": float(np.mean(np.abs(np.log(perm_mh)) >= abs(np.log(mh0)) - 1e-12)),
                                 "nota": "la OR de conteos sumados alcanza el piso de la permutacion (2/1024) porque no estratifica por par"}
    res["pares_completos"] = {"pares": comp, "dif_proporcion_combinada": float(dif0), "OR_combinada": float(or0),
                              "bootstrap_ic95_dif": [float(v) for v in np.percentile(bs[:, 0], [2.5, 97.5])],
                              "bootstrap_ic95_OR": [float(v) for v in np.percentile(bs[:, 1], [2.5, 97.5])],
                              "permutacion_p_bilateral_OR": float(np.mean(np.abs(np.log(perm)) >= abs(np.log(or0)) - 1e-12)),
                              "permutacion_p_contra_G1_OR": float(np.mean(perm >= or0 - 1e-12))}
    SAL.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__":
    main()
