"""
D20 (16/11/2026, decidida por L. Mostacero): prueba de signos exacta sobre las diferencias intrapar G1 − G2 de I5 (MTLD,
valor de campaña), SOLO como sensibilidad descriptiva del Wilcoxon confirmatorio: sin valor decisorio, fuera de Holm.
Motivo: las diferencias de I5 son asimétricas (normalidad_v5.md: asimetría 1.16, p = .014) y la prueba de signos no supone
simetría. Bilateral y unilateral en el sentido de la hipótesis H1f (G1 > G2, porque en I5 mayor es mejor).
Mismo candado que analisis_confirmatorio_v5.py: no corre mientras algún instrumento esté «pendiente» (salvo --parcial,
que marca la salida como NO CONFIRMATORIA y sirve solo para probar el flujo).
Diferencias nulas: se descartan (convención de la prueba de signos; igual que el Wilcoxon congelado, D11).
Uso: PYTHONUTF8=1 <venv>/python experimento/scripts/reporte_v2/signos_I5_v5.py [--parcial] [--valores <dir>] [--salida <dir>]
Salida: datos/datos_v2/v5_resultados/signos_I5_D20.json y .md
"""
import csv, json, sys
from collections import defaultdict
from pathlib import Path
from scipy.stats import binomtest

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
ESTATUS = RAIZ / "datos" / "validacion_v2" / "estatus_instrumentos_v5.json"


def arg(nombre, defecto):
    return Path(sys.argv[sys.argv.index(nombre) + 1]) if nombre in sys.argv else defecto


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    valores = arg("--valores", RAIZ / "datos" / "datos_v2" / "v5_valores")
    salida = arg("--salida", RAIZ / "datos" / "datos_v2" / "v5_resultados")
    est = json.loads(Path(arg("--estatus", ESTATUS)).read_text(encoding="utf-8"))
    pend = [k for k, v in est.items() if not k.startswith("_") and v["estatus"] == "pendiente"]
    parcial = "--parcial" in sys.argv
    if pend and not parcial:
        sys.exit(f"Instrumentos pendientes de validación: {pend}. No se corre (use --parcial para probar el flujo).")
    d = defaultdict(dict)
    for r in csv.DictReader(open(valores / "I5.csv", encoding="utf-8")):
        if r["valor"] != "" and r["unidad"] == "campana":
            d[r["par"]][r["brazo"]] = float(r["valor"])
    pares = sorted(p for p, v in d.items() if "G1" in v and "G2" in v)
    dif = [d[p]["G1"] - d[p]["G2"] for p in pares]
    mas, menos, nulas = sum(x > 0 for x in dif), sum(x < 0 for x in dif), sum(x == 0 for x in dif)
    n = mas + menos
    res = {"D20": "sensibilidad descriptiva, sin valor decisorio, fuera de Holm", "confirmatorio": not pend, "pendientes": pend,
           "instrumento": "I5 (MTLD)", "n_pares": len(pares), "positivas_G1_mayor": mas, "negativas": menos, "nulas_descartadas": nulas,
           "p_bilateral": binomtest(mas, n, 0.5, alternative="two-sided").pvalue if n else None,
           "p_unilateral_G1_mayor": binomtest(mas, n, 0.5, alternative="greater").pvalue if n else None}
    salida.mkdir(parents=True, exist_ok=True)
    (salida / "signos_I5_D20.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    L = ["# D20: prueba de signos exacta para I5 (sensibilidad descriptiva)", ""]
    if pend:
        L += [f"**NO CONFIRMATORIO (--parcial).** Instrumentos pendientes: {', '.join(pend)}.", ""]
    L += [f"- Pares: {res['n_pares']} (positivas {mas}, negativas {menos}, nulas descartadas {nulas})",
          f"- p bilateral = {res['p_bilateral']}", f"- p unilateral (G1 > G2) = {res['p_unilateral_G1_mayor']}",
          "- No decide H1f: el Wilcoxon congelado (D11) es la prueba confirmatoria."]
    (salida / "signos_I5_D20.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
