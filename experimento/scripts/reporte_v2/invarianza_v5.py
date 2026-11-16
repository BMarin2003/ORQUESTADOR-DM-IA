"""
Invarianza de la exactitud de los instrumentos entre brazos (D19). Responde: ¿el instrumento se equivoca lo mismo en
G1 que en G2? Si no, la diferencia G1 − G2 podría ser un artefacto de medición (funcionamiento diferencial).

Medidas por brazo (las que ya producen los scripts congelados):
  I3, I4 : precisión frente a la referencia humana del lote C (consolidar_lote_C.py: métricas I?_precision_G1/G2).
  I1, I2 : ρ de Spearman juez-humanos del lote B por brazo (cuando exista geval_v5/lote_B_por_brazo.json:
           {"I1": {"G1": {"rho": r, "n": n}, "G2": {...}}, "I2": {...}}).
  I8     : exhaustividad de las inyecciones por brazo (D12/D13; descriptivo, I8 está en el anexo).
Métodos:
  - Diferencia de proporciones G1 − G2: intervalo híbrido de Wilson, método 10 de Newcombe (1998), Statistics in
    Medicine, 17(8), 873-890, doi:10.1002/(SICI)1097-0258(19980430)17:8<873::AID-SIM779>3.0.CO;2-I.
  - Diferencia de correlaciones independientes: método de Zou (2007), Psychological Methods, 12(4), 399-413,
    doi:10.1037/1082-989X.12.4.399, con los límites de Fisher z de cada ρ.
  - Equivalencia por dos pruebas unilaterales (TOST): Lakens (2017), Social Psychological and Personality Science,
    8(4), 355-362, doi:10.1177/1948550617697177: equivalencia si el IC al 90 % cae entero dentro de ±margen.
Márgenes (fijados aquí, antes de la referencia final): proporciones ±0.15; correlaciones ±0.20.
Clasificación por instrumento:
  - «diferencial demostrado»: el IC al 95 % excluye 0 -> la comparación G1-G2 de ese instrumento se reporta
    CONDICIONADA, con un análisis de sensibilidad que corrige la tasa de cada brazo por su precisión (tasa × precisión).
  - «equivalencia demostrada»: el IC al 90 % cae dentro de ±margen -> comparable.
  - «sin evidencia de diferencial, equivalencia no demostrada»: los demás casos -> comparable con la limitación
    declarada de que el tamaño de muestra no permite demostrar la equivalencia.
Salida: datos/datos_v2/v5_resultados/invarianza_v5.{json,md}
Uso: PYTHONUTF8=1 <venv>/python experimento/scripts/reporte_v2/invarianza_v5.py
"""
import json, math, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import estadistica_v5 as E               # noqa: E402

RAIZ = AQUI.parents[2]
MARGEN_P, MARGEN_R = 0.15, 0.20
Z95, Z90 = 1.959964, 1.644854


def newcombe(k1, n1, k2, n2, z=Z95):
    """IC de p1 − p2 (método 10 de Newcombe, 1998)."""
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = E.wilson(k1, n1, z)
    l2, u2 = E.wilson(k2, n2, z)
    d = p1 - p2
    return d, d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2), d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)


def _fisher(r, n, z):
    zr, se = math.atanh(max(min(r, 0.999999), -0.999999)), 1 / math.sqrt(n - 3)
    return math.tanh(zr - z * se), math.tanh(zr + z * se)


def zou(r1, n1, r2, n2, z=Z95):
    """IC de r1 − r2, correlaciones independientes (Zou, 2007, Ecs. 12-13)."""
    l1, u1 = _fisher(r1, n1, z)
    l2, u2 = _fisher(r2, n2, z)
    d = r1 - r2
    return d, d - math.sqrt((r1 - l1) ** 2 + (u2 - r2) ** 2), d + math.sqrt((u1 - r1) ** 2 + (r2 - l2) ** 2)


def clasificar(ic95, ic90, margen):
    if ic95[1] < 0 or ic95[0] > 0:
        return "diferencial demostrado"
    if -margen < ic90[0] and ic90[1] < margen:
        return "equivalencia demostrada"
    return "sin evidencia de diferencial, equivalencia no demostrada"


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    res = {}
    fc = RAIZ / "datos" / "validacion_v2" / "lote_C" / "resultados_lote_C.json"
    if fc.exists():
        m = json.loads(fc.read_text(encoding="utf-8"))["metricas"]
        for inst in ("I3", "I4"):
            a, b = m.get(f"{inst}_precision_G1"), m.get(f"{inst}_precision_G2")
            if a and b and a["n"] and b["n"]:
                d, lo, hi = newcombe(a["si"], a["n"], b["si"], b["n"])
                _, lo9, hi9 = newcombe(a["si"], a["n"], b["si"], b["n"], Z90)
                res[inst] = {"medida": "precisión (lote C)", "G1": [a["si"], a["n"]], "G2": [b["si"], b["n"]], "diferencia": d,
                             "ic95": (lo, hi), "ic90": (lo9, hi9), "margen": MARGEN_P, "clase": clasificar((lo, hi), (lo9, hi9), MARGEN_P)}
    fb = RAIZ / "datos" / "datos_v2" / "geval_v5" / "lote_B_por_brazo.json"
    if fb.exists():
        b = json.loads(fb.read_text(encoding="utf-8"))
        for inst in ("I1", "I2"):
            if inst in b:
                g1, g2 = b[inst]["G1"], b[inst]["G2"]
                d, lo, hi = zou(g1["rho"], g1["n"], g2["rho"], g2["n"])
                _, lo9, hi9 = zou(g1["rho"], g1["n"], g2["rho"], g2["n"], Z90)
                res[inst] = {"medida": "ρ de Spearman (lote B)", "G1": [g1["rho"], g1["n"]], "G2": [g2["rho"], g2["n"]], "diferencia": d,
                             "ic95": (lo, hi), "ic90": (lo9, hi9), "margen": MARGEN_R, "clase": clasificar((lo, hi), (lo9, hi9), MARGEN_R)}
    for etiqueta, f in (("I8_v4.2", "persona2_v42"), ("I8_v4.3", "persona2_v43")):
        fi = RAIZ / "datos" / "datos_v2" / f / "inyeccion" / "resultados.json"
        if fi.exists():
            pb = json.loads(fi.read_text(encoding="utf-8"))["por_brazo"]
            (k1, n1), (k2, n2) = pb["G1"], pb["G2"]
            d, lo, hi = newcombe(k1, n1, k2, n2)
            _, lo9, hi9 = newcombe(k1, n1, k2, n2, Z90)
            res[etiqueta] = {"medida": "exhaustividad (inyección; anexo, descriptivo)", "G1": [k1, n1], "G2": [k2, n2], "diferencia": d,
                             "ic95": (lo, hi), "ic90": (lo9, hi9), "margen": MARGEN_P, "clase": clasificar((lo, hi), (lo9, hi9), MARGEN_P)}
    out = RAIZ / "datos" / "datos_v2" / "v5_resultados"
    out.mkdir(parents=True, exist_ok=True)
    (out / "invarianza_v5.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    L = ["# Invarianza de la exactitud entre brazos (D19)", "", "| Instr. | Medida | G1 | G2 | G1 − G2 | IC 95 % | IC 90 % (TOST) | Margen | Clasificación |", "|---|---|---|---|---|---|---|---|---|"]
    for k, v in res.items():
        L.append(f"| {k} | {v['medida']} | {v['G1']} | {v['G2']} | {v['diferencia']:+.3f} | [{v['ic95'][0]:+.3f}, {v['ic95'][1]:+.3f}] | "
                 f"[{v['ic90'][0]:+.3f}, {v['ic90'][1]:+.3f}] | ±{v['margen']} | {v['clase']} |")
    (out / "invarianza_v5.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
