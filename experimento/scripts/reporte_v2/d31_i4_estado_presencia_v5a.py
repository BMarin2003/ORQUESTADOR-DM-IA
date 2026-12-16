"""D31: análisis complementarios de I4 pedidos por la segunda revisión simulada (23/11/2026). Solo lee datos ya
calculados (corpus NLI de I4, base de datos y bitácoras); no genera ni puntúa texto nuevo. Todo es exploratorio y no
cambia el estatus de I4 ni ninguna decisión del análisis congelado.
  (1) I4 por tipo de estado del PNJ (muerto, desaparecido, capturado o prisionero): turnos elegibles y tasa por
      campaña al mismo umbral congelado; comparación pareada donde ambos brazos tienen turnos elegibles.
  (2) Tasa incondicional: turnos con contradicción de I4 sobre todos los turnos válidos de la campaña (1-1400), en los
      27 pares; así la elegibilidad, que difiere por brazo, deja de condicionar el denominador.
  (3) GEE binomial por bloque solo con los 10 pares con turnos elegibles en ambos brazos, con la corrección de
      Mancl y DeRouen para pocos conglomerados (cov_type="bias_reduced").
  (4) Presencia en el prompt: en cada turno elegible de los pares con bitácora completa (07-27), si el PNJ mencionado
      figuraba en el bloque [1] del contexto que recibió el DM y con qué estado. Separa «el DM tenía el dato y lo
      contradijo» de «el DM no tenía el dato».
-> datos/datos_v2/articulo_v5a/d31_i4_estado_presencia.json
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d31_i4_estado_presencia_v5a.py
"""
import csv, json, re, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent
for _p in (AQUI, AQUI.parent / "instrumentos", AQUI.parent / "sensibilidad", AQUI.parent):
    sys.path.insert(0, str(_p))
import analisis_confirmatorio_v5 as AC   # noqa: E402
import recalcular_persona2 as R          # noqa: E402
import statsmodels.api as sm             # noqa: E402

RAIZ = AQUI.parents[2]
D = RAIZ / "datos" / "datos_v2"
CORPUS = D / "nli_v5" / "corpus" / "I4_principal"
SAL = D / "articulo_v5a" / "d31_i4_estado_presencia.json"
BLOQUE = lambda t: min(7, (int(t) - 1) // 200 + 1)  # noqa: E731  (igual que preparar_valores_v5)
TIPO = {"ha muerto.": "dead", "ha desaparecido.": "missing", "está capturado o prisionero.": "captured"}
RX_TURNO = re.compile(r"^## Turno (\d+)\b")
RX_SECCION = re.compile(r"^### \[(\d+)\]")
RX_PNJ = re.compile(r"^\s+(.+?): (alive|dead|missing|captured)\b")


def tipo_y_nombre(premisa):
    for suf, t in TIPO.items():
        if premisa.endswith(" " + suf):
            return t, premisa[: -len(suf) - 1]
    raise ValueError(premisa)


def plano(s):
    import unicodedata
    s = unicodedata.normalize("NFD", (s or "").lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn").strip()


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    val = json.loads((D / "nli_v5" / "validacion" / "resultados.json").read_text(encoding="utf-8"))
    tau = val["I4|principal"]["tau"]
    res = {"tau": tau}

    # turnos con pares premisa-oración: máx. P(contradicción) por turno, global y por tipo; nombres por turno
    mt, mtt, nombres = {}, {}, {}
    for f in sorted(CORPUS.glob("par*_G?.csv")):
        par, brazo = f.stem[3:5], f.stem[-2:]
        a, b, c = defaultdict(float), defaultdict(lambda: defaultdict(float)), defaultdict(dict)
        for r in csv.DictReader(open(f, encoding="utf-8")):
            t, p = int(r["turn_id"]), float(r["p_contradiccion"])
            tp, nom = tipo_y_nombre(r["premisa"])
            a[t] = max(a[t], p)
            b[tp][t] = max(b[tp][t], p)
            c[t][nom] = (max(c[t].get(nom, (0.0, tp))[0], p), tp)
        mt[(par, brazo)], mtt[(par, brazo)], nombres[(par, brazo)] = a, b, c

    # control: la tasa global por campaña debe reproducir v5_valores/I4.csv
    ref = AC.leer(D / "v5_valores", "I4")
    dif = [abs(sum(v >= tau for v in mt[k].values()) / len(mt[k]) - ref[k]["campana"]) for k in mt if mt[k] and "campana" in ref.get(k, {})]
    res["control_reproduce_I4_campana_max_dif"] = max(dif) if dif else None

    # (1) por tipo de estado
    por_tipo = {}
    for tp in ("dead", "missing", "captured"):
        d, n = defaultdict(dict), {}
        for k, porti in mtt.items():
            ts = porti.get(tp, {})
            n[k] = len(ts)
            if ts:
                d[k]["campana"] = sum(v >= tau for v in ts.values()) / len(ts)
        out = {"turnos_G1": sum(v for (p, b), v in n.items() if b == "G1"), "turnos_G2": sum(v for (p, b), v in n.items() if b == "G2"),
               "campanas_G1": sum(1 for (p, b), v in n.items() if b == "G1" and v), "campanas_G2": sum(1 for (p, b), v in n.items() if b == "G2" and v),
               "contradicciones_G1": sum(sum(x >= tau for x in mtt[k].get(tp, {}).values()) for k in mtt if k[1] == "G1"),
               "contradicciones_G2": sum(sum(x >= tau for x in mtt[k].get(tp, {}).values()) for k in mtt if k[1] == "G2")}
        try:
            c = AC.comparar(d, "menor")
            out["pareado"] = c if c["n_pares"] >= 3 else {"n_pares": c["n_pares"]}
        except Exception as e:                      # noqa: BLE001
            out["pareado"] = {"error": str(e)}
        por_tipo[tp] = out
    res["I4_por_tipo"] = por_tipo

    # (2) tasa incondicional sobre turnos válidos
    validos = {}
    with R.datos.abrir_conexion() as conn:
        for par in R._pares.todos():
            for brazo in ("G1", "G2"):
                cid = par["campaign_g1" if brazo == "G1" else "campaign_g2"]
                dc = R.datos.DatosCampana(conn, cid, brazo, par["par"])
                validos[(par["par"], brazo)] = sum(1 for t in range(1, 1401) if dc.turnos.get(t) and R.turno_valido(dc.turnos[t]))
    d = defaultdict(dict)
    for k, nv in validos.items():
        if nv:
            d[k]["campana"] = sum(v >= tau for v in mt.get(k, {}).values()) / nv
    res["I4_incondicional"] = {"comparacion": AC.comparar(d, "menor"),
                               "turnos_validos": {f"{p}_{b}": v for (p, b), v in sorted(validos.items())}}

    # (3) GEE en los pares con elegibles en ambos brazos, corrección para pocos conglomerados
    ambos = sorted({p for p, b in mt if mt.get((p, "G1")) and mt.get((p, "G2"))})
    filas = []
    for p in ambos:
        for brazo in ("G1", "G2"):
            for bl in range(1, 8):
                ts = [v for t, v in mt[(p, brazo)].items() if BLOQUE(t) == bl]
                if ts:
                    filas.append((int(p), 1.0 if brazo == "G1" else 0.0, bl, sum(v >= tau for v in ts), len(ts)))
    y = np.array([[k, n - k] for *_, k, n in filas], float)
    X = sm.add_constant(np.array([[g, b] for _, g, b, _, _ in filas], float))
    grp = np.array([p for p, *_ in filas])
    gee = {}
    for cov in ("robust", "bias_reduced"):
        f = sm.GEE(y, X, groups=grp, family=sm.families.Binomial(), cov_struct=sm.cov_struct.Exchangeable()).fit(cov_type=cov)
        ci = f.conf_int()
        gee[cov] = {"OR_G1": float(np.exp(f.params[1])), "OR_G1_ic95": [float(np.exp(ci[1][0])), float(np.exp(ci[1][1]))],
                    "p_G1": float(f.pvalues[1]), "OR_bloque": float(np.exp(f.params[2])), "p_bloque": float(f.pvalues[2])}
    res["I4_GEE_pares_completos"] = {"pares": ambos, "n_bloques": len(filas), "turnos": int(y.sum()), **gee}

    # (4) presencia en el prompt (bloque [1] de la bitácora)
    ctx = {}
    for ruta in sorted((RAIZ / "datos" / "logs").rglob("*_bitacora_completa.md")):
        m = re.match(r"par(\d+)_(g[12])_", ruta.name)
        if not m:
            continue
        turnos, actual, sec = {}, None, None
        with open(ruta, encoding="utf-8", errors="replace") as fh:
            for linea in fh:
                mm = RX_TURNO.match(linea)
                if mm:
                    t = int(mm.group(1))
                    actual = None if (t > 1400 or t in turnos) else turnos.setdefault(t, {})
                    sec = None
                    continue
                s = RX_SECCION.match(linea)
                if s:
                    sec = s.group(1)
                    continue
                if actual is not None and sec == "1":
                    q = RX_PNJ.match(linea)
                    if q:
                        actual[plano(q.group(1))] = q.group(2)
        ctx[(m.group(1), m.group(2).upper())] = turnos
    pres = {}
    for brazo in ("G1", "G2"):
        cnt = defaultdict(int)
        for k, porturno in nombres.items():
            if k[1] != brazo or k not in ctx:
                continue
            for t, noms in porturno.items():
                if t not in ctx[k]:
                    cnt["turno_sin_bitacora"] += 1
                    continue
                for nom, (p, tp) in noms.items():
                    est = ctx[k][t].get(plano(nom))
                    clase = "ausente" if est is None else ("presente_mismo_estado" if est == tp else "presente_otro_estado")
                    cnt[f"{clase}"] += 1
                    cnt[f"{clase}|contradice"] += int(p >= tau)
        tot = sum(cnt[c] for c in ("ausente", "presente_mismo_estado", "presente_otro_estado"))
        pres[brazo] = {**cnt, "menciones": tot,
                       "tasa_contradiccion_si_presente": (cnt["presente_mismo_estado|contradice"] / cnt["presente_mismo_estado"]) if cnt["presente_mismo_estado"] else None,
                       "tasa_contradiccion_si_ausente": (cnt["ausente|contradice"] / cnt["ausente"]) if cnt["ausente"] else None,
                       "proporcion_presente_mismo_estado": (cnt["presente_mismo_estado"] / tot) if tot else None}
    res["presencia_prompt"] = {"pares_con_bitacora": sorted({p for p, _ in ctx}), **pres}

    SAL.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "I4_incondicional"} | {"I4_incondicional": res["I4_incondicional"]["comparacion"]},
                     ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__":
    main()
