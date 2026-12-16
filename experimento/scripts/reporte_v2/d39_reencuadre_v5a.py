"""D39: análisis exploratorios para la v15 del artículo (revisión simulada de v14, 28/11/2026). Posteriores a ver los
datos. Solo leen valores ya calculados, el corpus NLI de I4 y el texto de la base con SELECT; mismo umbral congelado y
misma estadística del plan (estadistica_v5.py). Sin pesos nuevos ni llamadas a modelos.
  (1) C1  tasa de mención: turnos y oraciones elegibles de I4 por turno válido y por 10 000 palabras, por campaña;
          Wilcoxon exacto pareado (bilateral = 2 x el menor unilateral), HL e IC 95 % sobre los 27 pares.
  (2) M3  fracción de las contradicciones reales que capta la marca, en una sola unidad (par oración-PNJ, la unidad
          del lote D): f = m·P / (m·P + (1 − m)·O), con m = fracción marcada de las oraciones elegibles, P = precisión
          y O = falsa omisión (ambas condicionadas a q1 = Sí, referencia de los autores, por brazo). Se reproduce la
          cifra de v14 y se calcula la variante por turno.
  (3) C6  equivalencia léxica: márgenes post hoc ±1 % de la mediana de G2 (distinct-2 truncado, MATTR-50) y ±5 % (EAD
          por turno y por campaña); TOST pareado con Wilcoxon exacto (α = 0.05 cada lado) e IC 90 % del HL; fracción
          de turnos de menos de 100 palabras por brazo.
  (4) R8  efecto mínimo detectable (simulación de analisis_articulo_v5a.mde: Wilcoxon exacto unilateral, α = 0.05,
          potencia 0.80, diferencias normales, semilla S5) para n = 10 y 27, en d_z y en puntos porcentuales con la DE
          observada de las diferencias por par; pares necesarios para la diferencia observada.
  (5) R9  HL condicional e incondicional en los pares 07–27 y 18–27.
  (6) R10 no se calcula: las puntuaciones por ítem de la validación no se guardaron (ver D39).
  (7) M6  tratamiento de los ceros del Wilcoxon exacto y diferencias nulas de la tasa incondicional.
-> datos/datos_v2/articulo_v5a/d39_reencuadre.json
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d39_reencuadre_v5a.py
"""
import csv, json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent
for _p in (AQUI, AQUI.parent / "instrumentos", AQUI.parent / "sensibilidad", AQUI.parent):
    sys.path.insert(0, str(_p))
import analisis_confirmatorio_v5 as AC   # noqa: E402
import estadistica_v5 as E               # noqa: E402
import recalcular_persona2 as R          # noqa: E402
import instrumentos_texto as T           # noqa: E402
from analisis_articulo_v5a import mde, S5  # noqa: E402
from d36_ead_v5a import bigr, ead        # noqa: E402

RAIZ = AQUI.parents[2]
D = RAIZ / "datos" / "datos_v2"
A5 = D / "articulo_v5a"
LD = RAIZ / "datos" / "validacion_v2" / "lote_D"
SAL = A5 / "d39_reencuadre.json"


def bilateral(d, mejor="menor"):
    """AC.comparar con p bilateral (2 x el menor unilateral, como en el artículo)."""
    c = AC.comparar({k: {"campana": v} for k, v in d.items() if v is not None}, mejor)
    c["p_bilateral"] = min(1.0, 2 * min(c["p_favor_G1"], c["p_contra"]))
    return c


def vectores(d, pares=None):
    ps = sorted(p for p in {p for p, _ in d} if (p, "G1") in d and (p, "G2") in d and (pares is None or p in pares))
    return ps, np.array([d[(p, "G1")] for p in ps]), np.array([d[(p, "G2")] for p in ps])


def tost(d, pct):
    ps, g1, g2 = vectores(d)
    m = pct * float(np.median(g2))
    p_inf = E.wilcoxon_exacto(g1 + m, g2, "mayor")["p"]     # H0: G1 − G2 <= −m
    p_sup = E.wilcoxon_exacto(g1 - m, g2, "menor")["p"]     # H0: G1 − G2 >= +m
    hl90 = E.hodges_lehmann(g1, g2, nivel=0.90)
    lo, hi = hl90["ic95"]
    return {"n": len(ps), "mediana_G1": float(np.median(g1)), "mediana_G2": float(np.median(g2)), "margen_pct_mediana_G2": pct,
            "margen": m, "HL": hl90["estimador"], "HL_ic90": [lo, hi], "p_TOST_inferior": p_inf, "p_TOST_superior": p_sup,
            "p_TOST": max(p_inf, p_sup), "equivalencia_TOST_wilcoxon": max(p_inf, p_sup) < 0.05,
            "equivalencia_IC90_HL": -m < lo and hi < m}


def potencia(dz, n, alfa=0.05, B=400):
    rnd = np.random.default_rng(S5)
    return sum(E.wilcoxon_exacto(rnd.normal(dz, 1, n), np.zeros(n), "mayor")["p"] < alfa for _ in range(B)) / B


def pares_necesarios(dz, tope=400):
    if dz <= 0:
        return None
    lo, hi = 2, tope
    if potencia(dz, hi) < 0.8:
        return f">{tope}"
    while lo < hi:                                # búsqueda binaria; la potencia simulada crece con n
        mid = (lo + hi) // 2
        if potencia(dz, mid) >= 0.8:
            hi = mid
        else:
            lo = mid + 1
    return lo


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    tau = json.loads((D / "nli_v5" / "validacion" / "resultados.json").read_text(encoding="utf-8"))["I4|principal"]["tau"]
    res = {"tau": tau, "estatus": "exploratorio (D39), posterior a ver los datos"}
    # --- corpus de I4
    el_t, el_o, mc_t = defaultdict(set), defaultdict(set), defaultdict(set)
    unid = defaultdict(lambda: defaultdict(set))   # (particion, brazo) -> clase -> conjunto
    for f in sorted((D / "nli_v5" / "corpus" / "I4_principal").glob("par*_G?.csv")):
        k = (f.stem[3:5], f.stem[-2:])
        for r in csv.DictReader(open(f, encoding="utf-8")):
            t, i, e, p = int(r["turn_id"]), int(r["oracion_i"]), r["entidad"], float(r["p_contradiccion"])
            el_t[k].add(t); el_o[k].add((t, i))
            if p >= tau:
                mc_t[k].add(t)
            for part in (r["particion"], "todas"):
                u = unid[(part, k[1])]
                u["pares"].add((k, t, i, e)); u["turnos"].add((k, t))
                if p >= tau:
                    u["pares_marcados"].add((k, t, i, e)); u["turnos_marcados"].add((k, t))
    # --- texto de la base (solo SELECT)
    nval, pal, corto, tok = {}, {}, {}, {}
    with R.datos.abrir_conexion() as conn:
        for par in R._pares.todos():
            for b in ("G1", "G2"):
                dc = R.datos.DatosCampana(conn, par["campaign_g1" if b == "G1" else "campaign_g2"], b, par["par"])
                ok = [f for t, f in sorted(dc.turnos.items()) if 1 <= t <= 1400 and f and R.turno_valido(f)]
                k = (par["par"], b)
                ws = [T._palabras(R.normalizar_turno(f["dm_output"], b)) for f in ok]
                nval[k], pal[k], tok[k] = len(ok), sum(map(len, ws)), ws
                corto[k] = sum(len(w) < 100 for w in ws) / len(ws)
    camp = sorted(nval)
    # (1) C1
    res["C1_tasa_de_mencion"] = {
        "turnos_elegibles_por_turno_valido": bilateral({k: len(el_t[k]) / nval[k] for k in camp}),
        "oraciones_elegibles_por_turno_valido": bilateral({k: len(el_o[k]) / nval[k] for k in camp}),
        "turnos_elegibles_por_10000_palabras": bilateral({k: 1e4 * len(el_t[k]) / pal[k] for k in camp}),
        "oraciones_elegibles_por_10000_palabras": bilateral({k: 1e4 * len(el_o[k]) / pal[k] for k in camp}),
        "totales": {b: {"turnos_elegibles": sum(len(el_t[k]) for k in camp if k[1] == b),
                        "oraciones_elegibles": sum(len(el_o[k]) for k in camp if k[1] == b),
                        "turnos_marcados": sum(len(mc_t[k]) for k in camp if k[1] == b),
                        "turnos_validos": sum(nval[k] for k in camp if k[1] == b),
                        "palabras": sum(pal[k] for k in camp if k[1] == b),
                        "campanas_con_elegibles": sum(1 for k in camp if k[1] == b and el_t[k])} for b in ("G1", "G2")}}
    # (2) M3
    rl = json.loads((LD / "resultados_lote_D.json").read_text(encoding="utf-8"))
    c37 = json.loads((LD / "correccion_extractor_D37.json").read_text(encoding="utf-8"))
    f = lambda m, P, O: m * P / (m * P + (1 - m) * O)  # noqa: E731
    m3 = {"formula": "f = m·P / (m·P + (1 − m)·O); m = fracción marcada de los pares oración–PNJ elegibles de la partición de prueba (marco del lote D); "
                     "P = precisión y O = falsa omisión de la referencia de los autores en el lote D, por brazo, condicionadas a q1 = Sí, «No se puede saber» = No",
          "por_brazo": {}}
    for b in ("G1", "G2"):
        u, ut = unid[("prueba", b)], unid[("todas", b)]
        dP, dO = rl["I4_lote_D"][b]["precision|nss_como_no"], rl["I4_lote_D"][b]["omision|nss_como_no"]
        m_or = len(u["pares_marcados"]) / len(u["pares"])
        m_tu = len(ut["turnos_marcados"]) / len(ut["turnos"])
        cj = c37["lote_J_juez"][b]
        m3["por_brazo"][b] = {
            "m_oracion_prueba": [len(u["pares_marcados"]), len(u["pares"]), m_or],
            "P_autores": [dP["k"], dP["n"], dP["p"]], "O_autores": [dO["k"], dO["n"], dO["p"]],
            "f_oracion_autores": f(m_or, dP["p"], dO["p"]),
            "m_turno_todas": [len(ut["turnos_marcados"]), len(ut["turnos"]), m_tu],
            "f_turno_autores_mezcla_unidades": f(m_tu, dP["p"], dO["p"]),
            "reproduce_v14_juez_D37": f(m_or, cj["marcados"]["P_contradiccion_real"], cj["no_marcados"]["P_contradiccion_real"])}
    m3["lectura"] = ("P y O son tasas por par oración–PNJ (el lote D muestrea y estratifica por la marca de la oración), así que m debe ser la fracción "
                     "marcada de esas mismas unidades. La fracción por turno (1 858 / 4 821) cuenta como marcado todo turno con alguna oración marcada "
                     "e incluye en él oraciones no marcadas: mezcla unidades y sobrestima m. La cifra de v14 (0.30 / 0.26) usaba las celdas del juez de D37, "
                     "que dependen de su respuesta de estado (q1, κ = 0.24) y no están condicionadas a un estado correcto.")
    res["M3_fraccion_captada"] = m3
    # (3) C6
    lee = lambda inst: {k: v["campana"] for k, v in AC.leer(D / "v5_valores", inst).items() if "campana" in v}  # noqa: E731
    V = len({g for ws in tok.values() for p in ws for g in bigr(p)})
    ead_t, ead_c = {}, {}
    for k, ws in tok.items():
        gs = [bigr(p) for p in ws]
        ead_t[k] = float(np.mean([ead(len(set(g)), len(g), V) for g in gs if g]))
        todos = [x for g in gs for x in g]
        ead_c[k] = ead(len(set(todos)), len(todos), V)
    ref = json.loads((A5 / "d36_ead.json").read_text(encoding="utf-8"))["original"]
    assert abs(np.median([v for k, v in ead_t.items() if k[1] == "G2"]) - ref["EAD2_por_turno"]["mediana_G2"]) < 1e-9
    assert abs(np.median([v for k, v in ead_c.items() if k[1] == "G2"]) - ref["EAD2_por_campana"]["mediana_G2"]) < 1e-9
    res["C6_equivalencia_lexica"] = {
        "nota": "márgenes declarados post hoc (D39)",
        "I7_distinct2_truncado": tost(lee("I7"), 0.01), "MATTR50": tost(lee("I6_w50_exploratorio"), 0.01),
        "EAD2_por_turno": tost(ead_t, 0.05), "EAD2_por_campana": tost(ead_c, 0.05), "V_bigramas_corpus": V,
        "fraccion_turnos_menos_de_100_palabras": {
            "por_campana": bilateral(corto, "menor"),
            "agrupada": {b: sum(corto[k] * nval[k] for k in camp if k[1] == b) / sum(nval[k] for k in camp if k[1] == b) for b in ("G1", "G2")}}}
    # (4)-(5)-(7) I4 por par
    cond = lee("I4")
    incond = {k: len(mc_t[k]) / nval[k] for k in camp}
    t4 = {"condicional": bilateral(cond), "incondicional": bilateral(incond)}
    assert round(t4["condicional"]["HL_G1_menos_G2"], 3) == 0.067 and round(t4["incondicional"]["HL_G1_menos_G2"], 3) == 0.026, t4
    r8 = {"metodo": "analisis_articulo_v5a.mde: Wilcoxon exacto unilateral, α = 0.05, potencia 0.80, diferencias normales, B = 400, semilla S5, paso 0.05 en d_z",
          "reproduce_tabla4": {k: [v["HL_G1_menos_G2"], v["p_bilateral"]] for k, v in t4.items()}}
    dif = {}
    for nombre, d in (("condicional", cond), ("incondicional", incond)):
        ps, g1, g2 = vectores(d)
        x = g1 - g2
        dif[nombre] = x
        sd = float(np.std(x, ddof=1))
        dz = float(np.mean(x) / sd)
        r8[nombre] = {"n_pares": len(ps), "media_dif": float(np.mean(x)), "de_dif": sd, "dz_observado": dz,
                      "pares_necesarios_para_dz_observado": pares_necesarios(dz)}
    for n in (10, 27):
        dz = mde(n, 0.05)
        r8[f"mde_n{n}"] = {"dz": dz, **{f"pp_{k}": 100 * dz * r8[k]["de_dif"] for k in ("condicional", "incondicional")}}
    res["R8_efecto_minimo_detectable"] = r8
    res["R9_por_epoca"] = {}
    for nom, s in (("07-27", {f"{i:02d}" for i in range(7, 28)}), ("18-27", {f"{i:02d}" for i in range(18, 28)})):
        res["R9_por_epoca"][nom] = {k: bilateral({kk: v for kk, v in d.items() if kk[0] in s}) for k, d in (("condicional", cond), ("incondicional", incond))}
    res["M6_ceros"] = {"tratamiento": "Wilcoxon (1945): las diferencias nulas se descartan antes de asignar rangos (estadistica_v5.wilcoxon_exacto: d = d[d != 0]); no Pratt",
                       "diferencias_nulas_incondicional": int(np.sum(dif["incondicional"] == 0)), "pares_incondicional": int(len(dif["incondicional"])),
                       "diferencias_nulas_condicional": int(np.sum(dif["condicional"] == 0)),
                       "n_util_incondicional": t4["incondicional"]["n_util"]}
    res["R10_estadistico_pareado"] = {"calculado": False, "motivo": "articulo_instr_v5a.py --validar no guarda las puntuaciones por ítem; solo validacion_v5a.json con agregados (D39)"}
    SAL.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    corto_c = lambda c: {x: c.get(x) for x in ("n_util", "mediana_G1", "mediana_G2", "HL_G1_menos_G2", "HL_ic95", "p_bilateral")}  # noqa: E731
    for k, v in res["C1_tasa_de_mencion"].items():
        print("C1", k, json.dumps(corto_c(v) if "HL_G1_menos_G2" in v else v, default=float))
    print("M3", json.dumps(m3["por_brazo"], default=float))
    for k, v in res["C6_equivalencia_lexica"].items():
        print("C6", k, json.dumps(v if not isinstance(v, dict) or "por_campana" not in v else {"agrupada": v["agrupada"], "campana": corto_c(v["por_campana"])}, default=float))
    print("R8", json.dumps(r8, default=float))
    for k, v in res["R9_por_epoca"].items():
        print("R9", k, json.dumps({kk: corto_c(vv) for kk, vv in v.items()}, default=float))
    print("M6", json.dumps(res["M6_ceros"], ensure_ascii=False))


if __name__ == "__main__":
    main()
