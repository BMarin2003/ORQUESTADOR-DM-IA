"""D32: análisis complementarios pedidos por la revisión simulada del artículo v7 (23/11/2026). Solo lee datos ya
calculados (valores congelados, JSON de robustez, corpus NLI de I4, respuestas del lote C, base y bitácoras); no genera
ni puntúa texto nuevo con ningún modelo. Todo es descriptivo o exploratorio y no cambia el estatus de ningún instrumento.
  (1) Veredicto de la familia léxica según la regla congelada (lee resultados_articulo_v5a.json y multiverso_longitud.json).
  (2) Criterio de robustez del 80 % (addendum): proporción de especificaciones con la misma dirección y significancia
      unilateral al 5 %: I4 (16 especificaciones de robustez_articulo.json) e I7 (principal, truncamiento, residuos y
      la variante con todos los turnos, I7_todos_multiverso).
  (3) I4 con los 10 pares completos: razón de odds común de Mantel-Haenszel (estratos = pares; pondera por turnos) y
      contraste pareado excluyendo los pares con menos de 30 turnos elegibles en algún brazo.
  (4) Exactitud del hecho registrado por el extractor (q1 del lote C, mayoría de evaluadores retenidos; empates fuera),
      por brazo y por estrato (marcado / no marcado).
  (5) Fallos de generación por brazo: turnos no válidos (1-1400) en las 54 campañas y, en los pares con bitácora
      (07-27), líneas de rechazo (✗) en validación y escritura por turno.
  (6) Muestra de la Tabla 5 al umbral congelado (τ = 0.8), con semilla fija, para la lectura de los autores.
-> datos/datos_v2/articulo_v5a/d32_revision_v7.json
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d32_revision_v7_v5a.py
"""
import csv, json, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent
for _p in (AQUI, AQUI.parent / "instrumentos", AQUI.parent / "sensibilidad", AQUI.parent):
    sys.path.insert(0, str(_p))
import analisis_confirmatorio_v5 as AC   # noqa: E402
import recalcular_persona2 as R          # noqa: E402
from statsmodels.stats.contingency_tables import StratifiedTable  # noqa: E402

RAIZ = AQUI.parents[2]
D = RAIZ / "datos" / "datos_v2"
A5 = D / "articulo_v5a"
V5 = D / "v5_valores"
LC = RAIZ / "datos" / "validacion_v2"
SAL = A5 / "d32_revision_v7.json"
SEMILLA = 20261123
def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    res = {}
    tau = json.loads((D / "nli_v5" / "validacion" / "resultados.json").read_text(encoding="utf-8"))["I4|principal"]["tau"]

    # (1) familia léxica con la regla congelada
    ra = json.loads((A5 / "resultados_articulo_v5a.json").read_text(encoding="utf-8"))
    ml = json.loads((A5 / "multiverso_longitud.json").read_text(encoding="utf-8"))
    res["familia_lexica"] = {"principal_sostenida": ra["familias"]["calidad"]["sostenida"],
                             "principal_instrumentos": ra["familias"]["calidad"]["instrumentos"],
                             "truncamiento_sostenida": ml["truncamiento"]["calidad"]["sostenida"],
                             "residuos_sostenida": ml["residuos_longitud"]["calidad"]["sostenida"],
                             "longitudinal_principal_sostenida": ra["familias"]["longitudinal"]["sostenida"]}

    # (2) criterio del 80 %
    rob = json.loads((A5 / "robustez_articulo.json").read_text(encoding="utf-8"))["I4"]
    i4 = [{"esp": k, "p_contra": v["p_contra"], "p_favor": v["p_favor_G1"]} for k, v in rob.items()]
    i7_todos = AC.comparar(AC.leer(V5, "I7_todos_multiverso"), "mayor")
    i7 = [{"esp": "principal", "sost": ra["familias"]["calidad"]["sostenida"]},
          {"esp": "truncamiento", "sost": ml["truncamiento"]["calidad"]["sostenida"]},
          {"esp": "residuos", "sost": ml["residuos_longitud"]["calidad"]["sostenida"]},
          {"esp": "todos_los_turnos", "sost": bool(i7_todos["p_favor_G1"] < 0.05), "detalle": i7_todos}]
    res["criterio_80"] = {
        "I4_contra_G1": {"especificaciones": len(i4), "significativas": sum(x["p_contra"] < 0.05 for x in i4),
                         "proporcion": sum(x["p_contra"] < 0.05 for x in i4) / len(i4)},
        "I4_favor_G1": {"significativas": sum(x["p_favor"] < 0.05 for x in i4)},
        "I7_favor_G1": {"especificaciones": i7, "proporcion": sum(bool(x["sost"]) for x in i7) / len(i7)}}

    # (3) I4: Mantel-Haenszel y exclusión de pares desbalanceados
    cuentas = {}
    for f in sorted((D / "nli_v5" / "corpus" / "I4_principal").glob("par*_G?.csv")):
        mt = defaultdict(float)
        for r in csv.DictReader(open(f, encoding="utf-8")):
            mt[int(r["turn_id"])] = max(mt[int(r["turn_id"])], float(r["p_contradiccion"]))
        cuentas[(f.stem[3:5], f.stem[-2:])] = (sum(v >= tau for v in mt.values()), len(mt))
    ambos = sorted(p for p in {p for p, _ in cuentas} if cuentas.get((p, "G1"), (0, 0))[1] and cuentas.get((p, "G2"), (0, 0))[1])
    tablas = [np.array([[cuentas[(p, "G1")][0], cuentas[(p, "G1")][1] - cuentas[(p, "G1")][0]],
                        [cuentas[(p, "G2")][0], cuentas[(p, "G2")][1] - cuentas[(p, "G2")][0]]], float) for p in ambos]
    st = StratifiedTable(tablas)
    lo, hi = st.oddsratio_pooled_confint()
    d = AC.leer(V5, "I4")
    keep = [p for p in ambos if min(cuentas[(p, "G1")][1], cuentas[(p, "G2")][1]) >= 30]
    res["I4_ponderado"] = {"pares": ambos, "OR_MH": float(st.oddsratio_pooled), "OR_MH_ic95": [float(lo), float(hi)],
                           "p_homogeneidad_BD": float(st.test_equal_odds().pvalue), "p_OR_1": float(st.test_null_odds().pvalue),
                           "pares_min30": keep,
                           "pareado_min30": AC.comparar({k: v for k, v in d.items() if k[0] in keep}, "menor")}

    # (4) exactitud del extractor por brazo y estado (lote C)
    clave = {r["id"]: r for r in csv.DictReader(open(LC / "lote_C" / "clave_C.csv", encoding="utf-8-sig"))}
    excluidos = {("E2", "C3")}            # resultados_lote_C.md: E2 en C3 falló 3/6 controles
    votos = defaultdict(list)
    for f in sorted((LC / "respuestas" / "lote_C").glob("etiquetas_C*_E*.csv")):
        for r in csv.DictReader(open(f, encoding="utf-8-sig")):
            if (r["evaluador"], r["lote"]) in excluidos or not r.get("q1"):
                continue
            votos[r["id"]].append(r["q1"])
    def mayoria(vs):
        c = Counter(vs)
        si, no = c.get("Sí", 0), c.get("No", 0)
        return None if si == no else si > no
    items = [(i, c) for i, c in clave.items() if c.get("inst") == "I4" and c.get("estrato") != "control" and i in votos]
    por = defaultdict(lambda: [0, 0, 0])   # [correctos, decididos, empates]
    for i, c in items:
        m = mayoria(votos[i])
        for k in ("total", f"brazo_{c['brazo']}", f"estrato_{c['estrato']}"):
            if m is None:
                por[k][2] += 1
            else:
                por[k][0] += int(m); por[k][1] += 1
    res["extractor_lote_C"] = {k: {"correctos": v[0], "decididos": v[1], "empates": v[2]} for k, v in sorted(por.items())}

    # (5) fallos de generación
    validos = {}
    with R.datos.abrir_conexion() as conn:
        for par in R._pares.todos():
            for brazo in ("G1", "G2"):
                cid = par["campaign_g1" if brazo == "G1" else "campaign_g2"]
                dc = R.datos.DatosCampana(conn, cid, brazo, par["par"])
                presentes = [t for t in range(1, 1401) if dc.turnos.get(t)]
                validos[(par["par"], brazo)] = (sum(1 for t in presentes if R.turno_valido(dc.turnos[t])), len(presentes))
    res["turnos_validos"] = {b: {"validos": sum(v[0] for (p, bb), v in validos.items() if bb == b),
                                 "presentes": sum(v[1] for (p, bb), v in validos.items() if bb == b),
                                 "campanas_con_invalidos": sum(1 for (p, bb), v in validos.items() if bb == b and v[0] < v[1])}
                             for b in ("G1", "G2")}
    rech = defaultdict(lambda: Counter())
    for ruta in sorted((RAIZ / "datos" / "logs").rglob("*_bitacora_completa.md")):
        m = re.match(r"par(\d+)_(g[12])_", ruta.name)
        if not m:
            continue
        b = m.group(2).upper()
        vistos, actual, sec = set(), None, None
        for linea in open(ruta, encoding="utf-8", errors="replace"):
            mm = re.match(r"^## Turno (\d+)\b", linea)
            if mm:
                t = int(mm.group(1))
                actual = None if (t > 1400 or t in vistos) else t
                vistos.add(t); sec = None
                if actual is not None:
                    rech[b]["turnos"] += 1
                continue
            s = re.match(r"^### \[\d+\] (.+)$", linea)
            if s:
                sec = s.group(1).upper(); continue
            if actual is None or sec is None or "✗" not in linea:
                continue
            if "VALIDACI" in sec:
                rech[b]["rechazos_validacion"] += 1
            elif "ESCRITURA" in sec:
                rech[b]["rechazos_escritura"] += 1
    res["rechazos_bitacora"] = {b: dict(c) for b, c in rech.items()}

    # (6) muestra para la Tabla 5 al umbral congelado
    rnd = random.Random(SEMILLA)
    muestra = {}
    for brazo in ("G1", "G2"):
        filas = []
        for f in sorted((D / "nli_v5" / "corpus" / "I4_principal").glob(f"par*_{brazo}.csv")):
            if 7 <= int(f.stem[3:5]) <= 27:
                filas += [dict(r, par=f.stem[3:5]) for r in csv.DictReader(open(f, encoding="utf-8")) if float(r["p_contradiccion"]) >= tau]
        muestra[brazo] = [{k: x[k] for k in ("par", "turn_id", "premisa", "oracion", "p_contradiccion", "evidencia")}
                          for x in rnd.sample(filas, 6)]
    res["muestra_tabla5"] = muestra

    SAL.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__":
    main()
