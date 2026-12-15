"""D42 (2)–(8): análisis exploratorios por la revisión simulada de la v15 (fijados en D42 antes de correrlos).
Sin llamadas a ninguna API: solo datos ya guardados y SELECT en la base local.
  (2) κ de cada juez y precisión y falsa omisión de I4 con y sin D41 (de d39_d41_auditoria.json).
  (3) IC de κ: método de todos los IC; IC bootstrap por ítem para los κ de Fleiss del lote C.
  (4) Unidad de análisis: leave-one-pair-out del contraste congelado, la tasa incondicional y la tasa por turno válido
      de los jueces; aparte, sin los pares 11 y 13.
  (5) Error del extractor frente al del narrador: lote D ponderado como D37 (original y v2) y auditoría de D39.
  (6) Wilcoxon con la regla de Pratt para los contrastes que descartan ceros.
  (7) Holm por separado (solo cómo se reporta).
  (8) Mediana de persistencia con la mediana usual.
-> datos/datos_v2/articulo_v5a/d42_analisis.json
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d42_analisis_v5a.py
"""
import csv, json, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import wilcoxon
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import d40_juez_claude as M                  # noqa: E402
import d39_d41_auditoria_v5a as A           # noqa: E402
import consolidar_lote_C as CL              # noqa: E402

AC, AD, E, R = A.AC, A.AD, M.E, A.R
D, VAL, LD = M.D, M.VAL, M.LD
SAL = D / "articulo_v5a" / "d42_analisis.json"
SEMILLA_BOOT = 20261124


# ---------------------------------------------------------------- (3) κ de Fleiss del lote C con IC
def fleiss_lote_C():
    clave = {r["id"]: r for r in csv.DictReader(open(CL.CLAVE, encoding="utf-8"))}
    resp, _, _ = CL.leer_respuestas(CL.RESP)
    res = json.loads((VAL / "lote_C" / "resultados_lote_C.json").read_text(encoding="utf-8"))
    out = {}
    for lote, info in res["lotes"].items():
        evs = info["retenidos"]
        for q in ("q1", "q2"):
            if q not in info:
                continue
            items = [i for i, c in clave.items() if c["lote"] == lote and c["estrato"] != "control" and (q == "q2" or c["inst"] == "I4")]
            tabla = []
            for i in items:
                vals = [resp[(e, lote)][i][q] for e in evs if i in resp[(e, lote)] and resp[(e, lote)][i][q]]
                if len(vals) == len(evs) and len(evs) >= 2:
                    tabla.append(dict(Counter(vals)))
            if not tabla:
                continue
            rng = np.random.default_rng(SEMILLA_BOOT)
            vs = [CL.fleiss([tabla[j] for j in rng.integers(0, len(tabla), len(tabla))]) for _ in range(2000)]
            vs = sorted(v for v in vs if v == v)
            out[f"{lote}|{q}"] = {"items_completos": len(tabla), "kappa_fleiss": CL.fleiss(tabla), "guardado": info[q]["kappa_fleiss"],
                                  "ic95_bootstrap_items": [float(np.percentile(vs, 2.5)), float(np.percentile(vs, 97.5))]}
    return out


# ---------------------------------------------------------------- tasas por turno válido de los jueces, por campaña
def por_turno_juez(conn, carpeta, items, tam, nval):
    """Igual que el estimando 3 de D40: Σ w·y de la campaña / turnos válidos (w = elegibles del PNJ / juzgadas del PNJ)."""
    p = carpeta / "aplicacion_raw.jsonl"
    if not p.exists():
        return None
    juez = {j["id"]: j["q2"] for j in map(json.loads, open(p, encoding="utf-8"))}
    if sum(1 for it in items if juez.get(it["id"]) in M.CATS) < len(items):
        return None
    nj = Counter((it["par"], it["brazo"], it["entidad"]) for it in items)
    cam = defaultdict(float)
    for it in items:
        k = (it["par"], it["brazo"], it["entidad"])
        cam[(it["par"], it["brazo"])] += tam[f"{k[0]}|{k[1]}|{k[2]}"] / nj[k] * (juez[it["id"]] == "Sí")
    return {k: {"campana": cam[k] / nval[k]} for k in nval}


# ---------------------------------------------------------------- (4) y (6)
def pares_completos(d):
    return sorted({p for p, b in d if (p, "G1") in d and (p, "G2") in d})


def lopo(d):
    base = A.bilateral(AC.comparar(d, "menor"))
    filas = []
    for p in pares_completos(d):
        c = A.bilateral(AC.comparar({k: v for k, v in d.items() if k[0] != p}, "menor"))
        filas.append({"sin_par": p, "HL": c["HL_G1_menos_G2"], "HL_ic95": c["HL_ic95"], "p_bilateral": c["p_bilateral"], "n_pares": c["n_pares"]})
    s1113 = A.bilateral(AC.comparar({k: v for k, v in d.items() if k[0] not in ("11", "13")}, "menor"))
    hl = [f["HL"] for f in filas]
    return {"completo": {k: base[k] for k in ("n_pares", "HL_G1_menos_G2", "HL_ic95", "p_bilateral")},
            "rango_HL": [min(hl), max(hl)], "rango_p": [min(f["p_bilateral"] for f in filas), max(f["p_bilateral"] for f in filas)],
            "p_menor_0.05": sum(f["p_bilateral"] < 0.05 for f in filas), "ic_excluye_0": sum(f["HL_ic95"][0] > 0 or f["HL_ic95"][1] < 0 for f in filas),
            "por_par": filas,
            "sin_11_y_13": {k: s1113[k] for k in ("n_pares", "HL_G1_menos_G2", "HL_ic95", "p_bilateral")}}


def pratt(d):
    ps = pares_completos(d)
    g1, g2 = np.array([d[(p, "G1")]["campana"] for p in ps]), np.array([d[(p, "G2")]["campana"] for p in ps])
    w = wilcoxon(g1, g2, zero_method="pratt", alternative="two-sided")
    ex = A.bilateral(AC.comparar(d, "menor"))
    return {"n_pares": len(ps), "ceros": int(sum(g1 == g2)), "p_pratt_bilateral": float(w.pvalue),
            "p_wilcoxon_exacto_sin_ceros": ex["p_bilateral"], "metodo": "scipy.stats.wilcoxon, zero_method='pratt', method auto"}


# ---------------------------------------------------------------- (5)
def extractor_narrador():
    tau = json.loads((D / "nli_v5" / "validacion" / "resultados.json").read_text(encoding="utf-8"))["I4|principal"]["tau"]
    pob = defaultdict(int)
    for f in sorted(A.CORPUS.glob("par*_G?.csv")):
        b = f.stem[-2:]
        for r in csv.DictReader(open(f, encoding="utf-8")):
            if r["particion"] == "prueba":
                e = next(v for s, v in (("ha muerto.", "muerto"), ("ha desaparecido.", "desaparecido"), ("prisionero.", "capturado")) if r["premisa"].endswith(s))
                pob[(b, e, float(r["p_contradiccion"]) >= tau)] += 1
    clave = {r["id"]: r for r in AD.leer(LD / "clave_D.csv")}
    anot = {a: {r["id"]: r for r in AD.leer(VAL / "respuestas" / "lote_D" / f"etiquetas_D_{a}.csv") if not r["orden"].startswith("practica")} for a in ("A1", "A2")}
    ids = [i for i, c in clave.items() if c["lote"] == "D" and c["estrato"] != "control" and i in anot["A1"] and i in anot["A2"]]
    NSS = "No se puede saber"
    out = {"ponderacion": "celdas estado × marca por su tamaño en la partición de prueba (como D37); IC bootstrap por ítem dentro de cada celda, 2000 réplicas, semilla 20261124",
           "definiciones": {"estado_erroneo": "P(q1 = No)", "indeterminado": "P(q1 = NSS, o q1 = Sí y q2 = NSS)",
                            "contradiccion_dado_estado_correcto": "P(q2 = Sí | q1 = Sí)",
                            "cota_mejor_caso": "P(q1 = Sí y q2 = Sí)", "cota_peor_caso": "P(q1 = Sí y q2 = Sí) + P(indeterminado)"}}
    for nombre, archivo in (("original", "adjudicacion_D.csv"), ("v2", "adjudicacion_D_v2.csv")):
        adj = {r["id"]: r for r in AD.leer(LD / archivo)}
        ref = {i: {q: (anot["A1"][i][q] if anot["A1"][i][q] == anot["A2"][i][q] else adj[i][q]) for q in ("q1", "q2")} for i in ids}
        cel = defaultdict(list)
        for i in ids:
            c, r = clave[i], ref[i]
            cel[(c["brazo"], c["estado"], c["marcado"] == "True")].append(
                (r["q1"] == "No", r["q1"] == NSS or (r["q1"] == "Sí" and r["q2"] == NSS), r["q1"] == "Sí", r["q1"] == "Sí" and r["q2"] == "Sí"))
        rng = np.random.default_rng(SEMILLA_BOOT)

        def est(cs, b):
            ks = [k for k in cs if k[0] == b]
            w = np.array([pob[k] for k in ks], float)
            w = w / w.sum()
            m = [sum(wi * np.mean([x[j] for x in cs[k]]) for wi, k in zip(w, ks)) for j in range(4)]
            return {"estado_erroneo": m[0], "indeterminado": m[1], "estado_correcto": m[2], "contradiccion_dado_estado_correcto": m[3] / m[2] if m[2] else None,
                    "cota_mejor_caso": m[3], "cota_peor_caso": m[3] + m[1]}

        o = {}
        for b in ("G1", "G2"):
            pt = est(cel, b)
            bs = defaultdict(list)
            for _ in range(2000):
                x = est({k: [v[j] for j in rng.integers(0, len(v), len(v))] for k, v in cel.items()}, b)
                for k, v in x.items():
                    if v is not None:
                        bs[k].append(v)
            o[b] = {k: {"p": v, "ic95": [float(np.percentile(bs[k], 2.5)), float(np.percentile(bs[k], 97.5))]} for k, v in pt.items()}
            o[b]["celdas_sin_items"] = [f"{k[1]}|{k[2]}" for k in pob if k[0] == b and k not in cel]
        out[nombre] = o
    _, aud = A.auditoria()
    out["auditoria_D39_nivel_PNJ"] = {b: {"P1_no_erroneo": x["P1_no"], "P1_dudoso_indeterminado": x["P1"].get("dudoso", 0),
                                          "P2_si_entre_P1_si": x["P2_por_P1"]["sí"], "pnj": x["pnj_auditados"]} for b, x in aud["por_brazo"].items()}
    return out


# ---------------------------------------------------------------- (8)
def persistencia():
    d = json.loads((D / "articulo_v5a" / "d36_pnj_no_vivos.json").read_text(encoding="utf-8"))
    out = {}
    for b in ("G1", "G2"):
        v = [r["persistencia"] or 0 for r in d["filas"] if r["brazo"] == b]
        out[b] = {"n": len(v), "mediana": statistics.median(v), "valor_central_superior_d36": d[b]["persistencia_mediana"]}
    out["nota"] = "d36 usaba sorted(x)[n // 2], el valor central superior con n par; la mediana usual promedia los dos centrales"
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    tau = json.loads((D / "nli_v5" / "validacion" / "resultados.json").read_text(encoding="utf-8"))["I4|principal"]["tau"]
    d4141 = json.loads((D / "articulo_v5a" / "d39_d41_auditoria.json").read_text(encoding="utf-8"))
    with R.datos.abrir_conexion() as conn:
        nval = M.turnos_validos(conn)
        items, tam = M.muestra_aplicacion(conn)
        claude = por_turno_juez(conn, D / "articulo_v5a" / "d40_juez_claude", items, tam, nval)
        gemini = por_turno_juez(conn, D / "articulo_v5a" / "d42_juez_gemini", items, tam, nval)
    mt, _ = A.turnos_max(set())
    cond = {k: {"campana": sum(v >= tau for v in ts.values()) / len(ts)} for k, ts in mt.items() if ts}
    inc = {k: {"campana": sum(v >= tau for v in mt.get(k, {}).values()) / nv} for k, nv in nval.items() if nv}
    casos, _ = A.auditoria()
    mt_x, _ = A.turnos_max({(c["par"], c["brazo"], c["pnj"]) for c in casos if c["P1_final"] == "no"})
    inc_x = {k: {"campana": sum(v >= tau for v in mt_x.get(k, {}).values()) / nv} for k, nv in nval.items() if nv}
    res = {"estatus": "exploratorio (D42), posterior a ver los datos",
           "2_con_y_sin_D41": d4141["D41_lote_D"],
           "3_ic_kappa": {"metodo": "todos los κ con IC: bootstrap por ítem (analizar_lote_D.boot), 2000 réplicas, semilla 20261124, percentiles 2.5 y 97.5",
                          "fleiss_lote_C": fleiss_lote_C()},
           "4_unidad": {"por_turno_valido": "agregado por campaña (Σ w·y / turnos válidos de la campaña) antes del Wilcoxon pareado; ver por_turno_juez",
                        "mann_whitney_por_PNJ": "solo descriptivo: los PNJ de una campaña no son independientes",
                        "lopo_condicional_congelado": lopo(cond), "lopo_incondicional": lopo(inc),
                        "lopo_por_turno_claude": lopo(claude) if claude else None,
                        "lopo_por_turno_gemini": lopo(gemini) if gemini else None},
           "5_extractor_narrador": extractor_narrador(),
           "6_pratt": {"incondicional": pratt(inc), "incondicional_sin_P1_no": pratt(inc_x),
                       "por_turno_claude": pratt(claude) if claude else None, "por_turno_gemini": pratt(gemini) if gemini else None},
           "7_holm": "El contraste congelado se queda en la familia confirmatoria del plan con su Holm; la tasa incondicional es exploratoria y se reporta sin ajustar.",
           "8_persistencia": persistencia()}
    SAL.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print("escrito", SAL)


if __name__ == "__main__":
    main()
