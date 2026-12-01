"""Escribe partes/gemini_valores.tex (macros con los resultados del juez Gemini de D42) desde d42_juez_gemini.json
y d42_analisis.json. Sin esos archivos completos no escribe nada y sale con código 1.
Uso: python gemini_valores.py <carpeta articulo_v5a> <salida.tex>
"""
import json, sys
from pathlib import Path
A = Path(sys.argv[1])
g = json.loads((A / "d42_juez_gemini.json").read_text(encoding="utf-8"))
x = json.loads((A / "d42_analisis.json").read_text(encoding="utf-8"))
ap, ac = g["aplicacion"], g["acuerdo_con_claude"]
lo = x["4_unidad"]["lopo_por_turno_gemini"]
pr = x["6_pratt"]["por_turno_gemini"]
if g["muestra"]["oraciones"] != 1365 or not lo or not pr:
    sys.exit("resultados de Gemini incompletos")
f2, f3 = (lambda v: f"{v:.2f}"), (lambda v: f"{v:.3f}")
s = lambda v: f"{v:+.3f}".replace("+", "$+$").replace("-", "$-$")  # noqa: E731
m = {b: ap["por_mencion"][b]["total"] for b in ("G1", "G2")}
t = ap["por_turno_valido"]["total"]
ci = lambda c: f"[{f2(c[0])}, {f2(c[1])}]"  # noqa: E731
mac = {
    "GEMgone": f"{f2(m['G1']['tasa'])} {ci(m['G1']['ic95_bootstrap_pares'])}",
    "GEMgtwo": f"{f2(m['G2']['tasa'])} {ci(m['G2']['ic95_bootstrap_pares'])}",
    "GEMhl": f"{s(t['HL_G1_menos_G2'])} [{s(t['HL_ic95'][0])}, {s(t['HL_ic95'][1])}]",
    "GEMp": f2(t["p_bilateral"]) if t["p_bilateral"] >= 0.01 else f3(t["p_bilateral"]),
}
e = {b: ap["por_mencion"][b] for b in ("G1", "G2")}
mac["GEMdetalle"] = (f"Gemini gives, per NPC, {f2(ap['por_pnj']['G1']['media'])} in G1 and {f2(ap['por_pnj']['G2']['media'])} in G2; per mention by status, "
                     f"dead {f2(e['G1']['muerto']['tasa'])} and {f2(e['G2']['muerto']['tasa'])}, captured {f2(e['G1']['capturado']['tasa'])} and "
                     f"{f2(e['G2']['capturado']['tasa'])}, missing {f2(e['G1']['desaparecido']['tasa'])} and {f2(e['G2']['desaparecido']['tasa'])}. "
                     f"Gemini answered ``cannot tell'' for {ap['por_mencion']['G1']['total']['nss'] + ap['por_mencion']['G2']['total']['nss']} sentences and produced no invalid answers ({g['invalidas']} invalid).")
k3, k2 = ac["tres_categorias"], ac["nss_como_no"]
mac["GEMacuerdo"] = (f"On the 1\\,365 sentences of the 66 NPCs, Gemini and Claude agree on {f2(k3['acuerdo_observado'])} of the contradiction labels "
                     f"($\\kappa={f2(k3['kappa'])}$ [{f2(k3['kappa_ic95'][0])}, {f2(k3['kappa_ic95'][1])}] with the three categories; "
                     f"$\\kappa={f2(k2['kappa'])}$ [{f2(k2['kappa_ic95'][0])}, {f2(k2['kappa_ic95'][1])}] with ``cannot tell'' counted as no).")
mac["GEMlopo"] = (f"Gemini, per valid turn (27) & {s(lo['completo']['HL_G1_menos_G2'])}, $p={f2(lo['completo']['p_bilateral'])}$ & "
                  f"[{f3(lo['rango_HL'][0])}, {f3(lo['rango_HL'][1])}]; [{f2(lo['rango_p'][0])}, {f2(lo['rango_p'][1])}] & {lo['p_menor_0.05']}/{len(lo['por_par'])} & "
                  f"{s(lo['sin_11_y_13']['HL_G1_menos_G2'])} [{f3(lo['sin_11_y_13']['HL_ic95'][0])}, {f3(lo['sin_11_y_13']['HL_ic95'][1])}], $p={f2(lo['sin_11_y_13']['p_bilateral'])}$\\\\")
mac["GEMpratt"] = f", and of Gemini's from {f3(pr['p_wilcoxon_exacto_sin_ceros'])} to {f3(pr['p_pratt_bilateral'])}"
Path(sys.argv[2]).write_text("".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in mac.items()), encoding="utf-8")
print("\n".join(f"{k}: {v}" for k, v in mac.items()))
