"""D36 (2) y (3): I4 normalizado por longitud y origen de la elegibilidad (revision ciega de v13, 25/11/2026).
Exploratorio. Solo lee el corpus NLI de I4 ya calculado y el texto de la base; mismo umbral congelado.
  (2a) longitud: palabras por turno valido por campana, total y, en G1, sin la seccion «presion»; razon G1/G2 por par;
  (2b) I4 por oracion elegible: oraciones marcadas / oraciones elegibles (pares turno-oracion unicos);
  (2c) densidad: oraciones marcadas por cada 10 000 palabras de todos los turnos validos (al estilo de la CED de
       ConStory-Bench), con y sin «presion» en G1;
  (3)  elegibilidad: turnos elegibles por 1 000 turnos validos, oraciones elegibles por 10 000 palabras y PNJ no
       vivos distintos mencionados, por campana.
Comparaciones pareadas con AC.comparar (Wilcoxon exacto y HL); se reportan ambos lados.
-> datos/datos_v2/articulo_v5a/d36_i4_densidad.json
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d36_i4_densidad_v5a.py
"""
import csv, json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent
for _p in (AQUI, AQUI.parent / "instrumentos", AQUI.parent / "sensibilidad", AQUI.parent):
    sys.path.insert(0, str(_p))
import analisis_confirmatorio_v5 as AC   # noqa: E402
import recalcular_persona2 as R          # noqa: E402
import instrumentos_texto as T           # noqa: E402
import normalizacion as N                # noqa: E402
from d36_i4_sin_presion_v5a import tramos_g1, plano  # noqa: E402

RAIZ = AQUI.parents[2]
D = RAIZ / "datos" / "datos_v2"
CORPUS = D / "nli_v5" / "corpus" / "I4_principal"
SAL = D / "articulo_v5a" / "d36_i4_densidad.json"


def cmp(d):
    c = AC.comparar({k: {"campana": v} for k, v in d.items() if v is not None}, "menor")
    return c


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    tau = json.loads((D / "nli_v5" / "validacion" / "resultados.json").read_text(encoding="utf-8"))["I4|principal"]["tau"]
    nval, pal, pal_sp, pres = {}, {}, {}, {}
    with R.datos.abrir_conexion() as conn:
        for par in R._pares.todos():
            for b in ("G1", "G2"):
                cid = par["campaign_g1" if b == "G1" else "campaign_g2"]
                dc = R.datos.DatosCampana(conn, cid, b, par["par"])
                ok = {t: f for t, f in dc.turnos.items() if 1 <= t <= 1400 and f and R.turno_valido(f)}
                k = (par["par"], b)
                nval[k] = len(ok)
                pal[k] = sum(len(T._palabras(R.normalizar_turno(f["dm_output"], b))) for f in ok.values())
                if b == "G1":
                    tr = {t: tramos_g1(f["dm_output"]) for t, f in ok.items()}
                    pal_sp[k] = sum(len(T._palabras(N._quitar_lineas_de_tirada(n))) for n, _ in tr.values())
                    pres[par["par"]] = {t: plano(p) for t, (_, p) in tr.items()}
                else:
                    pal_sp[k] = pal[k]
    eleg_s, marc_s, eleg_s_sp, marc_s_sp, eleg_t, ents, top = {}, {}, {}, {}, {}, {}, {}
    marc_ent = defaultdict(lambda: defaultdict(set))
    for f in sorted(CORPUS.glob("par*_G?.csv")):
        par, b = f.stem[3:5], f.stem[-2:]
        k = (par, b)
        smax, smax_sp, e, por_ent = {}, {}, set(), defaultdict(set)
        for r in csv.DictReader(open(f, encoding="utf-8")):
            t, i, p = int(r["turn_id"]), int(r["oracion_i"]), float(r["p_contradiccion"])
            smax[(t, i)] = max(smax.get((t, i), 0.0), p)
            e.add(r["entidad"])
            por_ent[r["entidad"]].add((t, i))
            if p >= tau:
                marc_ent[k][r["entidad"]].add((t, i))
            o = plano(r["oracion"])
            if not (b == "G1" and o and o in pres[par].get(t, "")):
                smax_sp[(t, i)] = max(smax_sp.get((t, i), 0.0), p)
        eleg_s[k], marc_s[k] = len(smax), sum(v >= tau for v in smax.values())
        eleg_s_sp[k], marc_s_sp[k] = len(smax_sp), sum(v >= tau for v in smax_sp.values())
        eleg_t[k], ents[k] = len({t for t, _ in smax}), len(e)
        top[k] = max(len(v) for v in por_ent.values()) / len(smax) if smax else None
    claves = [k for k in nval if nval[k]]
    res = {"tau": tau}
    ppt = {k: pal[k] / nval[k] for k in claves}
    ppt_sp = {k: pal_sp[k] / nval[k] for k in claves}
    razon = lambda d: [d[(p, "G1")] / d[(p, "G2")] for p in sorted({p for p, _ in claves}) if (p, "G1") in d and (p, "G2") in d]  # noqa: E731
    res["longitud"] = {"palabras_turno_mediana": {b: float(np.median([v for (p, bb), v in ppt.items() if bb == b])) for b in ("G1", "G2")},
                       "G1_sin_presion_mediana": float(np.median([v for (p, bb), v in ppt_sp.items() if bb == "G1"])),
                       "razon_G1_G2_por_par_mediana": float(np.median(razon(ppt))),
                       "razon_G1sinpresion_G2_por_par_mediana": float(np.median(razon(ppt_sp))),
                       "contraste_total": cmp(ppt), "contraste_G1_sin_presion": cmp(ppt_sp)}
    res["I4_por_oracion_elegible"] = {"original": cmp({k: marc_s[k] / eleg_s[k] if eleg_s.get(k) else None for k in claves}),
                                      "G1_sin_presion": cmp({k: marc_s_sp[k] / eleg_s_sp[k] if eleg_s_sp.get(k) else None for k in claves})}
    res["I4_por_10000_palabras"] = {"original": cmp({k: 1e4 * marc_s.get(k, 0) / pal[k] for k in claves}),
                                    "G1_sin_presion": cmp({k: 1e4 * marc_s_sp.get(k, 0) / pal_sp[k] for k in claves})}
    res["elegibilidad"] = {"turnos_elegibles_por_1000_validos": cmp({k: 1e3 * eleg_t.get(k, 0) / nval[k] for k in claves}),
                           "oraciones_elegibles_por_10000_palabras": cmp({k: 1e4 * eleg_s.get(k, 0) / pal[k] for k in claves}),
                           "oraciones_elegibles_por_10000_palabras_G1_sin_presion": cmp({k: 1e4 * eleg_s_sp.get(k, 0) / pal_sp[k] for k in claves}),
                           "pnj_no_vivos_mencionados": cmp({k: ents.get(k, 0) for k in claves}),
                           "cuota_oraciones_del_pnj_mas_mencionado": cmp({k: top.get(k) for k in claves}),
                           "cuota_marcadas_del_pnj_con_mas_marcas": {b: sum(max((len(s) for s in marc_ent[k].values()), default=0) for k in list(marc_ent) if k[1] == b)
                                                                       / max(1, sum(len(s) for k in list(marc_ent) if k[1] == b for s in marc_ent[k].values())) for b in ("G1", "G2")},
                           "campanas_con_pnj_no_vivo_mencionado": {b: sum(1 for (p, bb), v in ents.items() if bb == b and v) for b in ("G1", "G2")},
                           "totales": {"oraciones_elegibles": {b: sum(v for (p, bb), v in eleg_s.items() if bb == b) for b in ("G1", "G2")},
                                       "oraciones_marcadas": {b: sum(v for (p, bb), v in marc_s.items() if bb == b) for b in ("G1", "G2")},
                                       "pnj_no_vivos": {b: sum(v for (p, bb), v in ents.items() if bb == b) for b in ("G1", "G2")}}}
    SAL.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    corto = lambda c: {x: c.get(x) for x in ("n_util", "mediana_G1", "mediana_G2", "HL_G1_menos_G2", "HL_ic95", "p_favor_G1", "p_contra")}  # noqa: E731
    def recorrer(d, pre=""):
        for k, v in d.items():
            if isinstance(v, dict) and "HL_G1_menos_G2" in v:
                print(pre + k, json.dumps(corto(v), default=float))
            elif isinstance(v, dict):
                recorrer(v, pre + k + ".")
            else:
                print(pre + k, v)
    recorrer(res)


if __name__ == "__main__":
    main()
