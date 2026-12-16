"""Normalidad y simetría de las diferencias intrapar G1 - G2 (valor de campaña) por instrumento del plan v5.
Descriptivo: justifica el uso de pruebas no paramétricas exactas; NO ejecuta ningún contraste confirmatorio
(el candado de analisis_confirmatorio_v5.py sigue vigente). Lee datos/datos_v2/v5_valores/*.csv (unidad = 'campana').
Shapiro-Wilk (Shapiro y Wilk, 1965) sobre las diferencias; asimetría (Fisher-Pearson ajustada, scipy bias=False) y
test de asimetría de D'Agostino (n >= 8) como diagnóstico del supuesto de simetría de Wilcoxon.
También Shapiro-Wilk por bloque b1..b7 en G2 (valores de bloque), para H1a-H1c.
Uso: PYTHONUTF8=1 <venv>/python datos/validacion_v2/normalidad_v5.py
Salida: datos/validacion_v2/normalidad_v5.csv, normalidad_v5_bloques_G2.csv, normalidad_v5.md
"""
import csv
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import shapiro, skew, skewtest

RAIZ = Path(__file__).resolve().parents[2]
VAL = RAIZ / "datos" / "datos_v2" / "v5_valores"
SAL = Path(__file__).resolve().parent
INS = [("I3", "I3.csv", "NLI perfil PNJ (longitudinal)", "pendiente (C2)"),
       ("I4", "I4.csv", "NLI estado PNJ (longitudinal)", "confirmatorio"),
       ("I5", "I5.csv", "MTLD (calidad)", "confirmatorio"),
       ("I6", "I6_anexo.csv", "MATTR W=500 (calidad)", "anexo"),
       ("I6-w50", "I6_w50_exploratorio.csv", "MATTR W=50 (multiverso)", "multiverso"),
       ("I7", "I7.csv", "distinct-2 (calidad)", "confirmatorio"),
       ("I8", "I8.csv", "persona2 v4.3 (calidad)", "anexo")]


def leer(f):
    d = defaultdict(dict)
    for r in csv.DictReader(open(VAL / f, encoding="utf-8")):
        if r["valor"] != "":
            d[(r["par"], r["brazo"])][r["unidad"]] = float(r["valor"])
    return d


def fmt_p(p):
    return "<0.0001" if p < 0.0001 else f"{p:.4f}"


def main():
    out, blo = [], []
    for cod, f, nom, est in INS:
        d = leer(f)
        pares = sorted({p for p, b in d if "campana" in d.get((p, "G1"), {}) and "campana" in d.get((p, "G2"), {})})
        dif = np.array([d[(p, "G1")]["campana"] - d[(p, "G2")]["campana"] for p in pares])
        nz = int(np.sum(dif != 0))
        fila = {"codigo": cod, "instrumento": nom, "estatus": est, "n_pares": len(dif), "dif_no_nulas": nz,
                "mediana_dif": f"{np.median(dif):.4g}" if len(dif) else "", "W": "", "p_SW": "", "normal_a05": "",
                "asimetria": "", "p_asimetria": ""}
        if len(dif) >= 3 and np.ptp(dif) > 0:
            w, p = shapiro(dif)
            fila.update(W=f"{w:.3f}", p_SW=fmt_p(p), normal_a05="sí" if p >= 0.05 else "no",
                        asimetria=f"{skew(dif, bias=False):.2f}")
            if len(dif) >= 8:
                fila["p_asimetria"] = fmt_p(skewtest(dif).pvalue)
        out.append(fila)
        print(fila)
        for k in range(1, 8):
            x = np.array([d[(p, "G2")][str(k)] for p, b in d if b == "G2" and str(k) in d[(p, "G2")]])
            if len(x) >= 3 and np.ptp(x) > 0:
                w, p = shapiro(x)
                blo.append({"codigo": cod, "bloque": k, "n": len(x), "W": f"{w:.3f}", "p_SW": fmt_p(p),
                            "normal_a05": "sí" if p >= 0.05 else "no"})
            else:
                blo.append({"codigo": cod, "bloque": k, "n": len(x), "W": "", "p_SW": "", "normal_a05": "no evaluable"})
    for nombre, filas in (("normalidad_v5.csv", out), ("normalidad_v5_bloques_G2.csv", blo)):
        with open(SAL / nombre, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(filas[0]))
            w.writeheader()
            w.writerows(filas)
    L = ["# Normalidad de las diferencias G1 - G2 (plan v5)", "",
         "| Código | Instrumento | Estatus | Pares | Dif. ≠ 0 | Mediana dif. | W | p (S-W) | ¿Normal? | Asimetría | p (asim.) |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    L += [f"| {r['codigo']} | {r['instrumento']} | {r['estatus']} | {r['n_pares']} | {r['dif_no_nulas']} | {r['mediana_dif']} | {r['W']} | {r['p_SW']} | {r['normal_a05']} | {r['asimetria']} | {r['p_asimetria']} |" for r in out]
    L += ["", "## Bloques de G2 (b1..b7)", "", "| Código | Bloque | n | W | p | ¿Normal? |", "|---|---|---|---|---|---|"]
    L += [f"| {r['codigo']} | {r['bloque']} | {r['n']} | {r['W']} | {r['p_SW']} | {r['normal_a05']} |" for r in blo]
    (SAL / "normalidad_v5.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
