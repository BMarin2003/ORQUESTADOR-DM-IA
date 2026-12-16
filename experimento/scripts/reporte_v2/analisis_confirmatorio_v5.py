"""
Análisis confirmatorio del plan v5 (§2): H1a-H1f y Hg. Lee los valores de datos/datos_v2/v5_valores/ y el estatus de
cada instrumento de datos/validacion_v2/estatus_instrumentos_v5.json. Escribe datos/datos_v2/v5_resultados/.

Comparación (H1d, H1e, H1f; dimensiones reactiva, longitudinal, calidad):
  - Por instrumento confirmatorio: Wilcoxon de rangos con signo exacto, pareado en los pares con valor en ambos brazos,
    unilateral a favor de G1 (G1 > G2 si «mayor» es mejor; G1 < G2 si «menor»). Hodges-Lehmann de G1 − G2 con IC 95 %,
    r biserial de rangos orientada (positiva = a favor de G1) y su magnitud (Romano et al., 2006).
  - Holm dentro de la familia de la dimensión (k = número de instrumentos confirmatorios de la familia).
  - También se calcula la prueba unilateral en el sentido contrario, con su propio Holm.
  - Decisión (§2.2): la hipótesis se sostiene si al menos una prueba se rechaza tras Holm (α = .05) y ninguna muestra un
    efecto significativo en sentido contrario tras Holm.
Degradación (H1a, H1b, H1c; solo G2):
  - Por instrumento: prueba de Page unilateral sobre los 7 bloques (sentido de empeoramiento), con las campañas que
    tienen valor en los 7 bloques; Holm dentro de la familia; misma regla de decisión.
  - Complemento descriptivo: Wilcoxon exacto B1 frente a B7 en G2 (unilateral hacia el empeoramiento), sin Holm.
Hg (Berger y Hsu, 1996): se sostiene solo si se sostienen H1d, H1e y H1f.
Si algún instrumento está «pendiente», el script se niega a correr salvo con --parcial, y entonces marca todo el
informe como NO CONFIRMATORIO (sirve para el multiverso y para probar el flujo).
Uso: PYTHONUTF8=1 <venv>/python experimento/scripts/reporte_v2/analisis_confirmatorio_v5.py [--parcial] [--valores <dir>] [--salida <dir>]
"""
import csv, json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import estadistica_v5 as E               # noqa: E402

RAIZ = AQUI.parents[2]
ESTATUS = RAIZ / "datos" / "validacion_v2" / "estatus_instrumentos_v5.json"
ALFA = 0.05
FAMILIAS = {"reactiva": ("H1a", "H1d"), "longitudinal": ("H1b", "H1e"), "calidad": ("H1c", "H1f")}


def arg(nombre, defecto):
    return Path(sys.argv[sys.argv.index(nombre) + 1]) if nombre in sys.argv else defecto


def leer(valores, inst):
    d = defaultdict(dict)
    for r in csv.DictReader(open(valores / f"{inst}.csv", encoding="utf-8")):
        if r["valor"] != "":
            d[(r["par"], r["brazo"])][r["unidad"]] = float(r["valor"])
    return d


def comparar(d, mejor):
    pares = sorted({p for p, b in d if (p, "G1") in d and (p, "G2") in d and "campana" in d[(p, "G1")] and "campana" in d[(p, "G2")]})
    g1 = np.array([d[(p, "G1")]["campana"] for p in pares])
    g2 = np.array([d[(p, "G2")]["campana"] for p in pares])
    fav, con = ("mayor", "menor") if mejor == "mayor" else ("menor", "mayor")
    w = E.wilcoxon_exacto(g1, g2, fav)
    wc = E.wilcoxon_exacto(g1, g2, con)
    w_fav, w_con = (w["w_mas"], w["w_menos"]) if mejor == "mayor" else (w["w_menos"], w["w_mas"])
    r = E.r_biserial(w_fav, w_con)
    hl = E.hodges_lehmann(g1, g2)
    return {"n_pares": len(pares), "n_util": w["n"], "mediana_G1": float(np.median(g1)), "mediana_G2": float(np.median(g2)),
            "p_favor_G1": w["p"], "p_contra": wc["p"], "HL_G1_menos_G2": hl["estimador"], "HL_ic95": hl["ic95"],
            "r_biserial_favor_G1": r, "magnitud": E.magnitud_romano(r)}


def degradar(d, mejor):
    filas, camp = [], []
    for (p, b), v in sorted(d.items()):
        if b == "G2" and all(str(k) in v for k in range(1, 8)):
            filas.append([v[str(k)] for k in range(1, 8)])
            camp.append(p)
    if len(filas) < 2:
        return {"n_campanas": len(filas), "p": None}
    m = np.array(filas)
    sentido = "decrece" if mejor == "mayor" else "crece"
    pg = E.page(m, sentido)
    w = E.wilcoxon_exacto(m[:, 6], m[:, 0], "menor" if mejor == "mayor" else "mayor")
    return {"n_campanas": len(filas), "L": pg["L"], "p": pg["p"], "metodo": pg["metodo"],
            "medianas_bloque": [float(np.median(m[:, k])) for k in range(7)], "B7_vs_B1_p": w["p"]}


def decidir(resultados, clave_p, clave_contra):
    ps = {k: v[clave_p] for k, v in resultados.items() if v.get(clave_p) is not None}
    if not ps:
        return None, {}, {}
    adj = E.holm(ps)
    adjc = E.holm({k: resultados[k][clave_contra] for k in ps}) if clave_contra else {}
    sost = any(v < ALFA for v in adj.values()) and not any(v < ALFA for v in adjc.values())
    return sost, adj, adjc


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    valores = arg("--valores", RAIZ / "datos" / "datos_v2" / "v5_valores")
    salida = arg("--salida", RAIZ / "datos" / "datos_v2" / "v5_resultados")
    est = json.loads(Path(arg("--estatus", ESTATUS)).read_text(encoding="utf-8"))
    insts = {k: v for k, v in est.items() if not k.startswith("_")}
    pend = [k for k, v in insts.items() if v["estatus"] == "pendiente"]
    parcial = "--parcial" in sys.argv
    if pend and not parcial:
        sys.exit(f"Instrumentos pendientes de validación: {pend}. No se corre el análisis confirmatorio (use --parcial para probar el flujo).")
    res = {"confirmatorio": not pend, "pendientes": pend, "familias": {}}
    for dim, (h_deg, h_comp) in FAMILIAS.items():
        conf = [k for k, v in insts.items() if v["dimension"] == dim and v["estatus"] == "confirmatorio"]
        comp, deg = {}, {}
        for k in conf:
            if not (valores / f"{k}.csv").exists():
                continue
            d = leer(valores, k)
            comp[k] = comparar(d, insts[k]["mejor"])
            deg[k] = degradar(d, insts[k]["mejor"])
        s_comp, adj, adjc = decidir(comp, "p_favor_G1", "p_contra")
        for k in comp:
            comp[k]["p_holm"] = adj.get(k)
            comp[k]["p_contra_holm"] = adjc.get(k)
        s_deg, adjd, _ = decidir(deg, "p", None)
        for k in deg:
            deg[k]["p_holm"] = adjd.get(k)
        res["familias"][dim] = {"k": len(comp), h_comp: {"sostenida": s_comp, "instrumentos": comp},
                                h_deg: {"sostenida": s_deg, "instrumentos": deg}}
    h = {fam[hc]["sostenida"] for dim, (hd, hc) in FAMILIAS.items() for fam in [res["familias"][dim]]}
    res["Hg"] = all(res["familias"][dim][hc]["sostenida"] for dim, (hd, hc) in FAMILIAS.items())
    salida.mkdir(parents=True, exist_ok=True)
    (salida / "resultados_confirmatorios_v5.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    L = ["# Resultados confirmatorios v5", ""]
    if not res["confirmatorio"]:
        L += [f"**INFORME NO CONFIRMATORIO (--parcial).** Instrumentos pendientes: {', '.join(pend)}.", ""]
    for dim, (hd, hc) in FAMILIAS.items():
        F = res["familias"][dim]
        L += [f"## Dimensión {dim} (k = {F['k']})", "", f"**{hc}** (G1 supera a G2): {'se sostiene' if F[hc]['sostenida'] else 'no se sostiene' if F[hc]['sostenida'] is not None else 'sin instrumentos'}", "",
              "| Instr. | Pares | Mediana G1 | Mediana G2 | HL G1−G2 [IC 95 %] | r (a favor de G1) | Magnitud | p | p Holm | p contra (Holm) |", "|---|---|---|---|---|---|---|---|---|---|"]
        for k, v in F[hc]["instrumentos"].items():
            L.append(f"| {k} | {v['n_pares']} ({v['n_util']}) | {v['mediana_G1']:.4g} | {v['mediana_G2']:.4g} | {v['HL_G1_menos_G2']:.4g} [{v['HL_ic95'][0]:.4g}, {v['HL_ic95'][1]:.4g}] | "
                     f"{v['r_biserial_favor_G1']:.3f} | {v['magnitud']} | {v['p_favor_G1']:.4g} | {v['p_holm']:.4g} | {v['p_contra_holm']:.4g} |")
        L += ["", f"**{hd}** (G2 se degrada): {'se sostiene' if F[hd]['sostenida'] else 'no se sostiene' if F[hd]['sostenida'] is not None else 'sin instrumentos'}", "",
              "| Instr. | Campañas | L de Page | Método | p | p Holm | B7 vs B1 (p) |", "|---|---|---|---|---|---|---|"]
        for k, v in F[hd]["instrumentos"].items():
            if v.get("p") is None:
                L.append(f"| {k} | {v['n_campanas']} | — | — | — | — | — |")
            else:
                L.append(f"| {k} | {v['n_campanas']} | {v['L']:.1f} | {v['metodo']} | {v['p']:.4g} | {v['p_holm']:.4g} | {v['B7_vs_B1_p']:.4g} |")
        L.append("")
    L += [f"**Hg** (intersección-unión): {'se sostiene' if res['Hg'] else 'no se sostiene'}"]
    (salida / "resultados_confirmatorios_v5.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
