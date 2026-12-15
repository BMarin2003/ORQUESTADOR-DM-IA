"""D59: intervalos descriptivos del replay que d53_analisis_replay.py no calcula (registrado después de ver el análisis
preregistrado; no cambia ninguna prueba). Importa d53 sin cambiarlo.
  1. Deriva de (a) frente a la bitácora (A y StatusNLI): HL e IC exacto sobre la misma unidad que d53.deriva().
  2. Tasas por brazo y condición (A y B) en replay/, control/ y generador2/: proporción sobre generaciones, IC bootstrap
     por campaña (2 000 réplicas).
  3. Segundo generador: b − a por campaña, HL, IC exacto y Wilcoxon exacto bilateral.
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d59_replay_descriptivos.py
"""
import hashlib, json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import d53_analisis_replay as D  # noqa: E402

DIR = D.RAIZ / "datos" / "datos_v2" / "replay_fase3"
SEMILLA = int(hashlib.sha256(b"tesis-v5|D59-bootstrap|20261207").hexdigest()[:8], 16)


def tasas_ic(filas):
    out = {}
    for m, col in D.MEDIDAS.items():
        for b, nom in D.BRAZOS.items():
            for c in ("a", "b", "c"):
                por_camp = defaultdict(list)
                for f in filas:
                    if f["brazo"] == b and f["condicion"] == c and f.get(col) not in ("", None):
                        por_camp[f["par"]].append(float(f[col]))
                if not por_camp:
                    continue
                camps = sorted(por_camp)
                rnd = np.random.default_rng(SEMILLA)
                bs = []
                for _ in range(D.NBOOT):
                    v = [x for p in rnd.choice(camps, len(camps)) for x in por_camp[p]]
                    bs.append(np.mean(v))
                todo = [x for p in camps for x in por_camp[p]]
                out[f"{nom}|{c}|{m}"] = {"n": len(todo), "n_campanas": len(camps), "tasa": float(np.mean(todo)),
                                         "ic95_bootstrap_campana": [float(np.percentile(bs, 2.5)),
                                                                    float(np.percentile(bs, 97.5))]}
    return out


def deriva_ic(filas, originales):
    out = {}
    for med, col in (("A", "menciona"), ("statusnli", "statusnli_marcado")):
        pt = D.por_turno(filas, col)
        for b, nom in D.BRAZOS.items():
            d = defaultdict(list)
            for k, cs in pt.items():
                if k[0] == b and "a" in cs and k in originales:
                    d[k[1]].append(cs["a"] - originales[k][med])
            v = [float(np.mean(x)) for x in d.values()]
            hl, ic = D.hl_ic(v)
            out[f"{nom}|{med}"] = {"n_campanas": len(v), "media": float(np.mean(v)), "HL": hl, "HL_ic95": ic,
                                   "p_bilateral": D.p_wilcoxon(v, "two-sided")}
    return out


def g2_b_menos_a(filas):
    out = {}
    for m, col in D.MEDIDAS.items():
        v = list(D.por_campana(D.por_turno(filas, col), "G2", "b", "a").values())
        hl, ic = D.hl_ic(v)
        out[f"SC|b-a|{m}"] = {"n_campanas": len(v), "media": float(np.mean(v)), "HL": hl, "HL_ic95": ic,
                              "p_bilateral": D.p_wilcoxon(v, "two-sided")}
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    orig, _, _ = D.insumos_corpus()
    rep, _ = D.completos(D.leer(DIR / "replay" / "medidas.csv"))
    ctl, _ = D.completos(D.leer(DIR / "control" / "medidas.csv"))
    g2 = D.leer(DIR / "generador2" / "medidas.csv")          # k = 1: sin regla de D54 (sección 9)
    res = {"estatus": "descriptivo, D59 (registrado después de ver el análisis preregistrado)", "semilla": SEMILLA,
           "deriva_a_vs_bitacora": deriva_ic(rep, orig), "tasas_replay": tasas_ic(rep), "tasas_control": tasas_ic(ctl),
           "tasas_generador2": tasas_ic(g2), "generador2_b_menos_a": g2_b_menos_a(g2)}
    sal = DIR / "d59_descriptivos.json"
    sal.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("->", sal)


if __name__ == "__main__":
    main()
