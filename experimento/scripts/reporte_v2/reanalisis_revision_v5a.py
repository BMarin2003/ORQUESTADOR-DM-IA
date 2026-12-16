"""D30: reanálisis pedido por la revisión simulada del 23/11/2026, sobre datos ya calculados (no genera ni mide texto
nuevo; solo lee la base para contar palabras por turno). Todo es descriptivo o exploratorio: no cambia el estatus de
ningún instrumento ni las decisiones del análisis congelado.
  (1) I4: turnos elegibles por campaña y brazo (denominadores).
  (2) I4: modelo binomial por bloque (GEE logit, conglomerado = par, intercambiable) con brazo y bloque.
  (3) Longitud: por campaña, OLS con efectos fijos de par, brazo y palabras medias por turno centradas dentro del
      brazo (pendiente dentro de brazo) y, aparte, centradas globalmente (efecto ajustado); errores HC1. Solapamiento
      de longitudes entre brazos. Instrumentos I4, I5, I7, I9.
  (4) Sensibilidad por subconjunto de pares: sin 01-06; 07-17 frente a 18-27 (AC.comparar).
  (5) Costo del sistema completo (lee docs/reportes/brechas/costo_arquitectura.csv) y conciliación palabras/caracteres.
-> datos/datos_v2/articulo_v5a/reanalisis_revision.json"""
import csv, json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent
for _p in (AQUI, AQUI.parent / "instrumentos", AQUI.parent / "sensibilidad", AQUI.parent, AQUI.parent / "brechas"):
    sys.path.insert(0, str(_p))
import analisis_confirmatorio_v5 as AC   # noqa: E402
import multiverso_longitud_v5a as ML      # noqa: E402
import recalcular_persona2 as R          # noqa: E402
import instrumentos_texto as T           # noqa: E402
import statsmodels.api as sm             # noqa: E402

RAIZ = AQUI.parents[2]
V5 = RAIZ / "datos" / "datos_v2" / "v5_valores"
A5 = RAIZ / "datos" / "datos_v2" / "articulo_v5a"
SAL = A5 / "reanalisis_revision.json"
MEJOR = {"I4": "menor", "I5": "mayor", "I7": "mayor", "I9": "menor"}
res = {}


def leer(k):
    return AC.leer(A5 / "valores" if k == "I9" else V5, k)


# ---- palabras por turno (misma normalización que multiverso_longitud_v5a)
with R.datos.abrir_conexion() as conn:
    tx = ML.textos(conn)
pal = {k: [len(T._palabras(x)) for x in ts.values()] for k, ts in tx.items()}
media = {k: float(np.mean(v)) for k, v in pal.items()}

# (1) denominadores de I4
cnt = defaultdict(dict)
for r in csv.DictReader(open(V5 / "I4.csv", encoding="utf-8")):
    cnt[(r["par"], r["brazo"])][r["unidad"]] = int(r["n"] or 0)
res["I4_elegibles"] = {
    "por_campana": {f"{p}_{b}": v.get("campana", 0) for (p, b), v in sorted(cnt.items())},
    "total_G1": sum(v.get("campana", 0) for (p, b), v in cnt.items() if b == "G1"),
    "total_G2": sum(v.get("campana", 0) for (p, b), v in cnt.items() if b == "G2"),
    "campanas_con_elegibles_G1": sum(1 for (p, b), v in cnt.items() if b == "G1" and v.get("campana", 0) > 0),
    "campanas_con_elegibles_G2": sum(1 for (p, b), v in cnt.items() if b == "G2" and v.get("campana", 0) > 0),
    "pares_con_ambos": sum(1 for p in {p for p, _ in cnt} if cnt[(p, "G1")].get("campana", 0) and cnt[(p, "G2")].get("campana", 0)),
}
g1 = np.array([cnt[(p, "G1")].get("campana", 0) for p in sorted({p for p, _ in cnt})], float)
g2 = np.array([cnt[(p, "G2")].get("campana", 0) for p in sorted({p for p, _ in cnt})], float)
w = AC.E.wilcoxon_exacto(g1, g2, "mayor")
res["I4_elegibles"]["wilcoxon_G1_mas_elegibles_p_unilateral"] = w["p"]

# (2) GEE binomial por bloque
filas = []
for r in csv.DictReader(open(V5 / "I4.csv", encoding="utf-8")):
    if r["unidad"] in [str(i) for i in range(1, 8)] and r["valor"] != "" and int(r["n"]) > 0:
        n = int(r["n"]); k = round(float(r["valor"]) * n)
        filas.append((r["par"], 1.0 if r["brazo"] == "G1" else 0.0, int(r["unidad"]), k, n))
y = np.array([[k, n - k] for _, _, _, k, n in filas], float)
X = sm.add_constant(np.array([[g, b] for _, g, b, _, _ in filas], float))
grp = np.array([int(p) for p, *_ in filas])
gee = sm.GEE(y, X, groups=grp, family=sm.families.Binomial(), cov_struct=sm.cov_struct.Exchangeable()).fit()
ci = gee.conf_int()
res["I4_GEE"] = {"n_bloques": len(filas), "n_pares": int(len(set(grp))), "turnos": int(y.sum()),
                 "OR_G1": float(np.exp(gee.params[1])), "OR_G1_ic95": [float(np.exp(ci[1][0])), float(np.exp(ci[1][1]))],
                 "p_G1": float(gee.pvalues[1]), "OR_bloque": float(np.exp(gee.params[2])),
                 "OR_bloque_ic95": [float(np.exp(ci[2][0])), float(np.exp(ci[2][1]))], "p_bloque": float(gee.pvalues[2])}

# (3) longitud
def ols_long(k):
    d = leer(k)
    pares = sorted({p for p, b in d if (p, "G1") in d and (p, "G2") in d and "campana" in d[(p, "G1")]
                    and "campana" in d[(p, "G2")] and (p, "G1") in media and (p, "G2") in media})
    obs = [(p, b, d[(p, b)]["campana"], media[(p, b)]) for p in pares for b in ("G1", "G2")]
    mb = {b: np.mean([m for _, bb, _, m in obs if bb == b]) for b in ("G1", "G2")}
    mg = np.mean([m for *_, m in obs])
    fe = np.array([[1.0 if p == q else 0.0 for q in pares[1:]] for p, *_ in obs])
    yv = np.array([v for _, _, v, _ in obs])
    out = {"n_pares": len(pares)}
    for nombre, cen in (("centrada_en_brazo", lambda b, m: m - mb[b]), ("centrada_global", lambda b, m: m - mg)):
        Xo = np.column_stack([np.ones(len(obs)), [1.0 if b == "G1" else 0.0 for _, b, _, _ in obs],
                              [cen(b, m) for _, b, _, m in obs], fe])
        f = sm.OLS(yv, Xo).fit(cov_type="HC1")
        c = f.conf_int()
        out[nombre] = {"beta_G1": float(f.params[1]), "beta_G1_ic95": [float(c[1][0]), float(c[1][1])], "p_G1": float(f.pvalues[1]),
                       "pendiente_por_palabra": float(f.params[2]), "pendiente_ic95": [float(c[2][0]), float(c[2][1])],
                       "p_pendiente": float(f.pvalues[2])}
    return out


res["longitud"] = {k: ols_long(k) for k in ("I4", "I5", "I7", "I9")}
m1 = np.array([v for (p, b), v in media.items() if b == "G1"]); m2 = np.array([v for (p, b), v in media.items() if b == "G2"])
t1 = np.concatenate([v for (p, b), v in pal.items() if b == "G1"]); t2 = np.concatenate([v for (p, b), v in pal.items() if b == "G2"])
res["solapamiento"] = {
    "campana_media_G1": [float(m1.min()), float(np.median(m1)), float(m1.max())],
    "campana_media_G2": [float(m2.min()), float(np.median(m2)), float(m2.max())],
    "campanas_G1_dentro_rango_G2": int(((m1 >= m2.min()) & (m1 <= m2.max())).sum()),
    "campanas_G2_dentro_rango_G1": int(((m2 >= m1.min()) & (m2 <= m1.max())).sum()),
    "turno_p10_p50_p90_G1": [float(np.percentile(t1, q)) for q in (10, 50, 90)],
    "turno_p10_p50_p90_G2": [float(np.percentile(t2, q)) for q in (10, 50, 90)],
    "turnos_G1_bajo_mediana_G2": float((t1 <= np.median(t2)).mean()),
}
np.savez(A5 / "longitudes_por_turno.npz", G1=t1, G2=t2, camp_G1=m1, camp_G2=m2)

# (4) sensibilidad por subconjuntos de pares
def sub(k, keep):
    d = {kk: v for kk, v in leer(k).items() if kk[0] in keep}
    c = AC.comparar(d, MEJOR[k])
    return {x: c[x] for x in ("n_pares", "HL_G1_menos_G2", "HL_ic95", "r_biserial_favor_G1", "p_favor_G1", "p_contra")}


todos = sorted({p for p, _ in leer("I5")})
grupos = {"sin_01_06": [p for p in todos if int(p) >= 7], "07_17": [p for p in todos if 7 <= int(p) <= 17],
          "18_27": [p for p in todos if int(p) >= 18]}
res["sensibilidad_pares"] = {g: {k: sub(k, set(ps)) for k in ("I4", "I5", "I7", "I9")} for g, ps in grupos.items()}

# (5) costo del sistema completo y conciliación
cost = list(csv.DictReader(open(RAIZ / "docs" / "reportes" / "brechas" / "costo_arquitectura.csv", encoding="utf-8")))
res["costo_csv_columnas"] = list(cost[0].keys()) if cost else []
res["costo_csv"] = cost[:12]
p721 = [p for p in todos if int(p) >= 7]
res["palabras_pares_07_27"] = {b: float(np.mean([media[(p, b)] for p in p721 if (p, b) in media])) for b in ("G1", "G2")}
res["palabras_todos"] = {b: float(np.mean([media[(p, b)] for p in todos if (p, b) in media])) for b in ("G1", "G2")}
SAL.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
print(json.dumps({k: v for k, v in res.items() if k not in ("costo_csv",)}, ensure_ascii=False, indent=1, default=float)[:9000])
