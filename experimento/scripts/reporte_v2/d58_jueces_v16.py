"""D58: cifras de los dos jueces de contradicción (Gemini principal, Claude sensibilidad) en el mismo formato, para la v16.
No calcula nada: lee d42_juez_gemini.json, d40_juez_claude.json y d42_analisis.json (todos con las mismas funciones de D40).
-> datos/datos_v2/articulo_v5a/d58_jueces_v16.md
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d58_jueces_v16.py
"""
import json
from pathlib import Path

A = Path(__file__).resolve().parents[3] / "datos" / "datos_v2" / "articulo_v5a"
J = {"Gemini": json.loads((A / "d42_juez_gemini.json").read_text(encoding="utf-8")),
     "Claude": json.loads((A / "d40_juez_claude.json").read_text(encoding="utf-8"))}
X = json.loads((A / "d42_analisis.json").read_text(encoding="utf-8"))
assert J["Gemini"]["muestra"]["oraciones"] == 1365 and J["Gemini"]["invalidas"] == 0
ESTADOS = ("total", "muerto", "capturado", "desaparecido")
f2 = lambda v: f"{v:.2f}"  # noqa: E731
f3 = lambda v: f"{v:+.3f}"  # noqa: E731
fp = lambda p: f"{p:.2f}" if p >= 0.1 else f"{p:.3f}"  # noqa: E731

L = ["# D58: los dos jueces de contradicción en el mismo formato (generado por d58_jueces_v16.py)", "",
     "Gemini 3.1 Flash-Lite es el principal (D58); Claude Sonnet 5.5, sensibilidad. «No se puede saber» cuenta como No.", "",
     "## Por turno válido (unidad principal): 27 pares, HL G1−G2 con IC exacto del 95 %, Wilcoxon exacto bilateral", "",
     "| Estado | Juez | n útil | Mediana G1 | Mediana G2 | HL [IC 95 %] | p |", "|---|---|---|---|---|---|---|"]
for e in ESTADOS:
    for j, d in J.items():
        t = d["aplicacion"]["por_turno_valido"][e]
        L.append(f"| {e} | {j} | {t['n_util']} | {t['mediana_G1']:.3f} | {t['mediana_G2']:.3f} | "
                 f"{f3(t['HL_G1_menos_G2'])} [{f3(t['HL_ic95'][0])}, {f3(t['HL_ic95'][1])}] | {fp(t['p_bilateral'])} |")
L += ["", "## Por mención (descriptiva): ponderada por las oraciones elegibles de cada PNJ, IC bootstrap por pares", "",
      "| Estado | Juez | G1 [IC 95 %] | G2 [IC 95 %] | PNJ G1/G2 | NSS G1/G2 |", "|---|---|---|---|---|---|"]
for e in ESTADOS:
    for j, d in J.items():
        m = d["aplicacion"]["por_mencion"]
        c = lambda b: f"{f2(m[b][e]['tasa'])} [{f2(m[b][e]['ic95_bootstrap_pares'][0])}, {f2(m[b][e]['ic95_bootstrap_pares'][1])}]"  # noqa: E731
        L.append(f"| {e} | {j} | {c('G1')} | {c('G2')} | {m['G1'][e]['pnj']}/{m['G2'][e]['pnj']} | {m['G1'][e]['nss']}/{m['G2'][e]['nss']} |")
L += ["", "## Por PNJ (descriptiva): media y mediana de las menciones de cada PNJ. Mann-Whitney no pareado; los PNJ de una campaña no son independientes", "",
      "| Estado | Juez | G1 media (mediana) | G2 media (mediana) | PNJ G1/G2 | Mann-Whitney p |", "|---|---|---|---|---|---|"]
for e in ESTADOS:
    for j, d in J.items():
        p = d["aplicacion"]["por_pnj"]
        s = {b: (p[b] if e == "total" else p["por_estado"][b][e]) for b in ("G1", "G2")}
        n = {b: s[b].get("pnj", s[b].get("pnj_estado")) for b in s}
        mw = fp(p["mann_whitney"]["p_bilateral"]) if e == "total" else "–"
        L.append(f"| {e} | {j} | {f2(s['G1']['media'])} ({f2(s['G1']['mediana'])}) | {f2(s['G2']['media'])} ({f2(s['G2']['mediana'])}) | {n['G1']}/{n['G2']} | {mw} |")
ac = J["Gemini"]["acuerdo_con_claude"]
k3, kb, ks = ac["tres_categorias"], ac["nss_como_no"], ac["tres_categorias"]["solo_si_no"]
L += ["", "## Acuerdo Gemini–Claude en las 1 365 oraciones (IC bootstrap por ítem, 2 000 réplicas, semilla 20261124)", "",
      f"- 3 categorías: acuerdo {f2(k3['acuerdo_observado'])}, κ = {f2(k3['kappa'])} [{f2(k3['kappa_ic95'][0])}, {f2(k3['kappa_ic95'][1])}].",
      f"- Binario, NSS como No (como entra a las tasas): acuerdo {f2(kb['acuerdo_observado'])}, κ = {f2(kb['kappa'])} [{f2(kb['kappa_ic95'][0])}, {f2(kb['kappa_ic95'][1])}].",
      f"- Solo las {ks['n']} oraciones donde ninguno dijo NSS: κ = {f2(ks['kappa'])} [{f2(ks['kappa_ic95'][0])}, {f2(ks['kappa_ic95'][1])}].",
      "", "## Leave-one-pair-out y Pratt (por turno válido)", ""]
for j in J:
    lo, pr = X["4_unidad"][f"lopo_por_turno_{j.lower()}"], X["6_pratt"][f"por_turno_{j.lower()}"]
    c, s = lo["completo"], lo["sin_11_y_13"]
    L.append(f"- {j}: {f3(c['HL_G1_menos_G2'])}, p = {fp(c['p_bilateral'])}; rango HL [{lo['rango_HL'][0]:.3f}, {lo['rango_HL'][1]:.3f}]; "
             f"rango p [{fp(lo['rango_p'][0])}, {fp(lo['rango_p'][1])}]; p < 0,05 en {lo['p_menor_0.05']}/{len(lo['por_par'])}; "
             f"sin 11 y 13: {f3(s['HL_G1_menos_G2'])} [{f3(s['HL_ic95'][0])}, {f3(s['HL_ic95'][1])}], p = {fp(s['p_bilateral'])}; "
             f"Pratt: p de {pr['p_wilcoxon_exacto_sin_ceros']:.3f} a {pr['p_pratt_bilateral']:.3f} ({pr['ceros']} cero).")
(A / "d58_jueces_v16.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
