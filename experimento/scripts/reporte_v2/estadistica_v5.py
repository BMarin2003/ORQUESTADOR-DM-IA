"""
Estadística confirmatoria del plan v5 (§2.2), en funciones puras y probadas (test_estadistica_v5.py).

  wilcoxon_exacto  : prueba de rangos con signo (Wilcoxon, 1945), unilateral, con distribución nula EXACTA condicional a
                     los rangos observados (rangos medios en empates; enumeración por programación dinámica sobre las
                     2^n asignaciones de signo). Diferencias nulas: se descartan (regla original de Wilcoxon).
  hodges_lehmann   : mediana de los promedios de Walsh; IC 95 % por los estadísticos de orden de Walsh con el valor
                     crítico de la distribución nula sin empates (Hodges y Lehmann, 1963; Hollander y Wolfe).
  r_biserial       : correlación biserial de rangos (Kerby, 2014): (R_favor − R_contra) / (R_favor + R_contra).
  magnitud_romano  : |r| < .147 despreciable, < .33 pequeño, < .474 mediano, resto grande (Romano et al., 2006).
  holm             : ajuste de Holm (1979) dentro de una familia; p ajustados monótonos y acotados en 1.
  page             : prueba de tendencia de Page (1963), unilateral, filas = campañas, columnas = bloques en el orden
                     predicho. Exacta (scipy.stats.page_trend_test, method="exact") si no hay empates dentro de las
                     filas; si los hay, prueba de permutación dentro de filas con 100 000 réplicas y semilla S5.
  wilson           : intervalo de Wilson (1927) al 95 %.
"""
import math
import numpy as np
from scipy.stats import page_trend_test, rankdata

S5 = 802858525


def _rangos_abs(d):
    return rankdata(np.abs(d), method="average")


def _distribucion_wmas(rangos2):
    """Distribución nula de W+ (en unidades de medio rango) por programación dinámica; rangos2 = 2·rango (enteros)."""
    tot = int(sum(rangos2))
    dist = np.zeros(tot + 1, dtype=np.float64)
    dist[0] = 1.0
    for r in rangos2:
        r = int(r)
        nuevo = dist.copy()
        nuevo[r:] += dist[:tot + 1 - r]
        dist = nuevo
    return dist / dist.sum()


def wilcoxon_exacto(x, y, alternativa):
    """d = x − y. alternativa: 'mayor' (H1: d > 0) o 'menor' (H1: d < 0). Devuelve dict con n útil, W+, W−, p."""
    d = np.asarray(x, float) - np.asarray(y, float)
    d = d[d != 0]
    n = len(d)
    if n == 0:
        return {"n": 0, "w_mas": 0.0, "w_menos": 0.0, "p": 1.0}
    r = _rangos_abs(d)
    w_mas, w_menos = float(r[d > 0].sum()), float(r[d < 0].sum())
    r2 = np.rint(2 * r).astype(int)
    dist = _distribucion_wmas(r2)
    obs = int(round(2 * w_mas))
    p = float(dist[obs:].sum()) if alternativa == "mayor" else float(dist[:obs + 1].sum())
    return {"n": n, "w_mas": w_mas, "w_menos": w_menos, "p": min(1.0, p)}


def hodges_lehmann(x, y, nivel=0.95):
    d = np.asarray(x, float) - np.asarray(y, float)
    n = len(d)
    walsh = np.sort([(d[i] + d[j]) / 2 for i in range(n) for j in range(i, n)])
    est = float(np.median(walsh))
    dist = _distribucion_wmas(2 * np.arange(1, n + 1))
    acum = np.cumsum(dist)
    alfa = (1 - nivel) / 2
    c = int(np.searchsorted(acum, alfa, side="right")) // 2  # mayor W con P(W <= c) <= alfa, en unidades de rango
    c = max(c, 0)
    m = len(walsh)
    lo, hi = (float(walsh[c]), float(walsh[m - 1 - c])) if c < m - c else (float("nan"), float("nan"))
    return {"estimador": est, "ic95": (lo, hi)}


def r_biserial(w_favor, w_contra):
    t = w_favor + w_contra
    return (w_favor - w_contra) / t if t else 0.0


def magnitud_romano(r):
    a = abs(r)
    return "despreciable" if a < .147 else "pequeño" if a < .33 else "mediano" if a < .474 else "grande"


def holm(ps):
    """ps: dict nombre -> p. Devuelve dict nombre -> p ajustado (Holm, 1979)."""
    orden = sorted(ps, key=lambda k: ps[k])
    m, prev, out = len(orden), 0.0, {}
    for i, k in enumerate(orden):
        v = min(1.0, (m - i) * ps[k])
        prev = max(prev, v)
        out[k] = prev
    return out


def page(matriz, sentido):
    """matriz n×k (filas = campañas, columnas = bloques 1..k en orden temporal). sentido: 'crece' o 'decrece'
    (la tendencia predicha por H1). Devuelve dict con L, p y método."""
    a = np.asarray(matriz, float)
    if sentido == "decrece":
        a = -a
    empates = any(len(set(f)) < len(f) for f in a)
    if not empates:
        r = page_trend_test(a, method="exact")
        return {"L": float(r.statistic), "p": float(r.pvalue), "metodo": "exacto (scipy)"}
    k = a.shape[1]
    pesos = np.arange(1, k + 1)
    rang = np.apply_along_axis(lambda f: rankdata(f, method="average"), 1, a)
    L = float((rang.sum(0) * pesos).sum())
    rng = np.random.default_rng(S5)
    B, mayor = 100_000, 0
    n = rang.shape[0]
    for _ in range(B // 1000):
        idx = rng.random((1000, n, k)).argsort(axis=2)
        perm = np.take_along_axis(np.broadcast_to(rang, (1000, n, k)), idx, axis=2)
        Ls = (perm.sum(1) * pesos).sum(1)
        mayor += int((Ls >= L - 1e-9).sum())
    return {"L": L, "p": (mayor + 1) / (B + 1), "metodo": "permutación dentro de filas (100 000; S5)"}


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)
