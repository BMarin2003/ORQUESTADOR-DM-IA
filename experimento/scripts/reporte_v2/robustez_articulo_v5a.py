"""Robustez del artículo (addendum §5, multiverso heredado de v5), sobre valores ya calculados y congelados en
datos/datos_v2/v5_valores/multiverso (no se mide nada nuevo):
  - I4: 2 modelos NLI x 4 tau x 2 unidades (turno, oración) = 16 especificaciones;
  - I6b: MATTR W = 50 (robustez de I5, sin valor decisorio).
Mismo contraste que el análisis congelado (AC.comparar). Regla del addendum: robusto si dirección y significación
(p < .05 unilateral) se mantienen en >= 80 % de las especificaciones. -> datos/datos_v2/articulo_v5a/robustez_articulo.json"""
import json, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI)); sys.path.insert(0, str(AQUI.parent / "brechas"))
import analisis_confirmatorio_v5 as AC   # noqa: E402

RAIZ = AQUI.parents[2]
MV = RAIZ / "datos" / "datos_v2" / "v5_valores" / "multiverso"
SAL = RAIZ / "datos" / "datos_v2" / "articulo_v5a" / "robustez_articulo.json"
res = {"I4": {}, "I6b": None}
for m in ("mdeberta", "xlmr"):
    for t in ("0.5", "0.7", "0.8", "0.9"):
        for suf in ("", "_oracion"):
            k = f"I4__{m}_t{t}{suf}"
            c = AC.comparar(AC.leer(MV, k), "menor")
            res["I4"][k] = {x: c[x] for x in ("n_pares", "mediana_G1", "mediana_G2", "HL_G1_menos_G2", "HL_ic95",
                                              "r_biserial_favor_G1", "p_favor_G1", "p_contra")}
esp = res["I4"].values()
res["I4_resumen"] = {"especificaciones": len(esp),
                     "favor_G1_significativo": sum(e["p_favor_G1"] < .05 for e in esp),
                     "contra_G1_significativo": sum(e["p_contra"] < .05 for e in esp),
                     "HL_positivo_G1_peor": sum(e["HL_G1_menos_G2"] > 0 for e in esp)}
res["I6b"] = AC.comparar(AC.leer(MV, "I6_w50_exploratorio"), "mayor")
SAL.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({"I4_resumen": res["I4_resumen"], "I6b": res["I6b"]}, ensure_ascii=False, indent=1))
for k, e in res["I4"].items():
    print(f"{k:28s} n={e['n_pares']:2d} HL={e['HL_G1_menos_G2']:+.3f} r={e['r_biserial_favor_G1']:+.2f} p_fav={e['p_favor_G1']:.3f} p_con={e['p_contra']:.3f}")
