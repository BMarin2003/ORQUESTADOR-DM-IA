"""
Valores por campaña y por bloque de cada instrumento v5, en un formato común para analisis_confirmatorio_v5.py:
datos/datos_v2/v5_valores/<instrumento>.csv con columnas par, brazo, unidad (1..7 = bloque; «campana»), valor, n.
No calcula ninguna prueba.

Definiciones (plan §3-§4; D6, D8, D9):
  I3, I4  : % de turnos elegibles (que nombran a un PNJ con premisa) con al menos una oración marcada (máximo de
            P(contradicción) ≥ τ). Modelo y τ según datos/datos_v2/nli_v5/validacion/resultados.json: I3 con XLM-R
            (D6), I4 con mDeBERTa. Campaña = sobre todos sus turnos elegibles; sin turnos elegibles = faltante.
  I3_oracion, I4_oracion (D8, sensibilidad): oraciones marcadas / oraciones que nombran al PNJ.
  I5, I7  : de datos/datos_v2/qn1_v5 (D9: campaña = media de los 7 bloques). I6 (anexo) se escribe como exploratorio.
  I8      : turnos con usurpación (v4.3, D13) / turnos válidos, de datos/datos_v2/persona2_v43.
  I1, I2  : pendientes (G-Eval).
Uso: PYTHONUTF8=1 <venv>/python experimento/scripts/reporte_v2/preparar_valores_v5.py
"""
import csv, json, sys
from collections import defaultdict
from pathlib import Path
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
D = RAIZ / "datos" / "datos_v2"
SALIDA = D / "v5_valores"
BLOQUE = lambda t: min(7, (int(t) - 1) // 200 + 1)  # noqa: E731


def escribir(nombre, filas):
    SALIDA.mkdir(parents=True, exist_ok=True)
    with open(SALIDA / f"{nombre}.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["par", "brazo", "unidad", "valor", "n"])
        w.writeheader()
        w.writerows(filas)
    print(nombre, len(filas), "filas")


def nli(inst, carpeta, tau):
    turnos_f, orac_f = [], []
    for f in sorted((D / "nli_v5" / "corpus" / carpeta).glob("par*_G?.csv")):
        par, brazo = f.stem[3:5], f.stem[-2:]
        mt, mo = defaultdict(float), defaultdict(float)
        for r in csv.DictReader(open(f, encoding="utf-8")):
            p = float(r["p_contradiccion"])
            mt[int(r["turn_id"])] = max(mt[int(r["turn_id"])], p)
            k = (int(r["turn_id"]), int(r["oracion_i"]))
            mo[k] = max(mo[k], p)
        for unidad, filtro in [(b, (lambda b: lambda t: BLOQUE(t) == b)(b)) for b in range(1, 8)] + [("campana", lambda t: True)]:
            ts = [v for t, v in mt.items() if filtro(t)]
            os_ = [v for (t, _), v in mo.items() if filtro(t)]
            turnos_f.append({"par": par, "brazo": brazo, "unidad": unidad, "valor": (sum(v >= tau for v in ts) / len(ts)) if ts else "", "n": len(ts)})
            orac_f.append({"par": par, "brazo": brazo, "unidad": unidad, "valor": (sum(v >= tau for v in os_) / len(os_)) if os_ else "", "n": len(os_)})
    escribir(inst, turnos_f)
    escribir(f"{inst}_oracion", orac_f)


def qn1():
    bloques = list(csv.DictReader(open(D / "qn1_v5" / "qn1_v5_bloques.csv", encoding="utf-8")))
    camp = list(csv.DictReader(open(D / "qn1_v5" / "qn1_v5_campanas.csv", encoding="utf-8")))
    for inst, col in (("I5", "I5_mtld"), ("I7", "I7_distinct2"), ("I6_anexo", "I6_mattr"), ("I6_w50_exploratorio", "I6_mattr_w50"),
                      ("I7_todos_multiverso", "I7_distinct2_todos")):
        filas = [{"par": r["par"], "brazo": r["brazo"], "unidad": int(r["bloque"]), "valor": r[col], "n": r["turnos"]} for r in bloques]
        filas += [{"par": r["par"], "brazo": r["brazo"], "unidad": "campana", "valor": r[col], "n": r["turnos"]} for r in camp]
        escribir(inst, filas)


def persona2(inst, carpeta):
    filas = []
    for f in sorted((D / carpeta).glob("par*_G?.csv")):
        par, brazo = f.stem[3:5], f.stem[-2:]
        rs = list(csv.DictReader(open(f, encoding="utf-8")))
        for unidad, filtro in [(b, (lambda b: lambda t: BLOQUE(t) == b)(b)) for b in range(1, 8)] + [("campana", lambda t: True)]:
            sel = [int(r["primaria"]) for r in rs if filtro(r["turn_id"])]
            filas.append({"par": par, "brazo": brazo, "unidad": unidad, "valor": (sum(sel) / len(sel)) if sel else "", "n": len(sel)})
    escribir(inst, filas)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    val = json.loads((D / "nli_v5" / "validacion" / "resultados.json").read_text(encoding="utf-8"))
    nli("I3", "I3_secundario", val["I3|secundario"]["tau"])
    nli("I4", "I4_principal", val["I4|principal"]["tau"])
    qn1()
    persona2("I8", "persona2_v43")   # D13: v4.3 (antes v4.2)


if __name__ == "__main__":
    main()
