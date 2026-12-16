"""Pruebas de estadistica_v5.py contra scipy y contra casos conocidos."""
import numpy as np
from scipy.stats import wilcoxon
import estadistica_v5 as E


def test_wilcoxon_igual_a_scipy_sin_empates():
    rng = np.random.default_rng(1)
    for _ in range(30):
        x, y = rng.normal(size=27), rng.normal(size=27) + .3
        for alt, sc in (("mayor", "greater"), ("menor", "less")):
            a = E.wilcoxon_exacto(x, y, alt)["p"]
            b = wilcoxon(x, y, alternative=sc, method="exact").pvalue
            assert abs(a - b) < 1e-10, (a, b)


def test_wilcoxon_con_empates_cerca_de_permutacion():
    rng = np.random.default_rng(2)
    x = rng.integers(0, 4, 20).astype(float); y = rng.integers(0, 4, 20).astype(float)
    d = x - y; d = d[d != 0]
    r = E._rangos_abs(d); obs = r[d > 0].sum()
    sims = [(r * (rng.random(len(d)) < .5)).sum() for _ in range(200000)]
    pm = np.mean(np.array(sims) >= obs - 1e-9)
    assert abs(E.wilcoxon_exacto(x, y, "mayor")["p"] - pm) < 0.005


def test_hodges_lehmann_desplazamiento():
    rng = np.random.default_rng(3)
    x = rng.normal(size=27); y = x - 2.0
    h = E.hodges_lehmann(x, y)
    assert abs(h["estimador"] - 2.0) < 1e-9 and h["ic95"][0] <= 2.0 <= h["ic95"][1]


def test_hodges_lehmann_cobertura():
    rng = np.random.default_rng(4); ok = 0
    for _ in range(400):
        d = rng.normal(size=27)
        lo, hi = E.hodges_lehmann(d, np.zeros(27))["ic95"]
        ok += lo <= 0 <= hi
    assert 0.92 <= ok / 400 <= 0.99, ok / 400


def test_holm():
    a = E.holm({"a": .01, "b": .04, "c": .03})
    assert abs(a["a"] - .03) < 1e-12 and abs(a["c"] - .06) < 1e-12 and abs(a["b"] - .06) < 1e-12


def test_page_detecta_y_calibra():
    rng = np.random.default_rng(5)
    m = rng.normal(size=(27, 7)) - np.arange(7) * .5
    assert E.page(m, "decrece")["p"] < 1e-4 and E.page(m, "crece")["p"] > .9
    rech = sum(E.page(rng.normal(size=(27, 7)), "crece")["p"] < .05 for _ in range(300))
    assert 0.02 <= rech / 300 <= 0.09


def test_page_con_empates_usa_permutacion():
    m = np.zeros((27, 7)); m[:, 6] = 1
    r = E.page(m, "crece")
    assert r["metodo"].startswith("permutación") and r["p"] < .001


def test_r_y_magnitud():
    assert E.r_biserial(300, 78) > 0 and E.magnitud_romano(.5) == "grande" and E.magnitud_romano(.1) == "despreciable"


def test_page_permutacion_calibra_con_empates():
    rng = np.random.default_rng(9)
    rech = 0
    for _ in range(100):
        m = (rng.random((27, 7)) < .1).astype(float)
        rech += E.page(m, "crece")["p"] < .05
    assert rech / 100 <= 0.10


def test_page_permutacion_coincide_con_exacto_sin_empates():
    rng = np.random.default_rng(10)
    m = rng.normal(size=(27, 7)) + np.arange(7) * .15
    ex = E.page(m, "crece")["p"]
    m2 = m.copy(); m2[0, 1] = m2[0, 0]          # un empate fuerza el camino de permutación
    pe = E.page(m2, "crece")["p"]
    assert abs(ex - pe) < 0.02, (ex, pe)
