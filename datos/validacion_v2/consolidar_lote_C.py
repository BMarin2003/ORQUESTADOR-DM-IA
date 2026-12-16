"""
Consolidación del lote C (I3 e I4) de la validación humana v5 (plan §5; desviaciones D3, D6 y D7).

Entrada: datos/validacion_v2/respuestas/lote_C/etiquetas_C?_E#.csv (tal como los exporta el formulario)
         datos/validacion_v2/lote_C/clave_C.csv
Salida:  datos/validacion_v2/lote_C/resultados_lote_C.{json,md}

Reglas prerregistradas (§5):
  - Exclusión por lote: se excluye al evaluador de un lote si falla más del 20 % de los controles del lote o si da la
    misma respuesta a todos los ítems (en la pregunta 2, que está en todos). Un control se cuenta fallado si alguna de
    sus preguntas no coincide con la respuesta esperada.
  - Referencia: mayoría de los evaluadores retenidos, por ítem y pregunta.
  - Acuerdo: κ de Fleiss (1971) sobre los ítems con respuesta de todos los retenidos; α de Krippendorff (nominal,
    admite faltantes); se reporta el acuerdo observado, la prevalencia de «Sí» y 2·Po − 1 (corregido por prevalencia
    y sesgo, en el espíritu de Byrt et al., 1993).
Reglas de implementación (no fijadas en §5; se declaran aquí):
  - Empates en la mayoría (número par de retenidos): el ítem se excluye del cálculo principal; se reporta cuántos hubo
    y la precisión con los empates contados como «Sí» y como «No» (cotas).
  - Ítems sin respuesta de un evaluador: no invalidan al evaluador; cuentan como faltantes.
  - Si el código del CSV no coincide con el del nombre del archivo, se usa el del CSV y se avisa.
  - Si en un lote quedan menos de 3 evaluadores retenidos, la referencia se marca como débil en el informe (no se
    cambia la regla de exclusión: se reporta para que la decisión sobre el instrumento lo tenga a la vista).
Métricas:
  - I4 (C1): precisión = proporción de «contradice» (pregunta 2 = Sí) entre los pares MARCADOS cuyo hecho es correcto
    (pregunta 1 = Sí) (D3). Tasa de hechos incorrectos del extractor = pregunta 1 = No entre todos los ítems reales de I4.
  - I3 (C2): precisión = pregunta 2 = Sí entre los pares marcados.
  - Criterio (§4): precisión ≥ 0.60 con límite inferior de Wilson ≥ 0.45.
  - No marcados (C1, C2 y C3): proporción de contradicciones que el instrumento no marcó (descriptivo; en I4 solo con
    hechos correctos).
Uso: PYTHONUTF8=1 <venv>/python datos/validacion_v2/consolidar_lote_C.py [--respuestas <carpeta>]
"""
import csv, json, math, re, sys
from collections import Counter, defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CLAVE = AQUI / "lote_C" / "clave_C.csv"
RESP = AQUI / "respuestas" / "lote_C"
SALIDA = AQUI / "lote_C"
MAX_FALLO_CONTROLES = 0.20
CRITERIO = (0.60, 0.45)


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(c - h, 4), round(c + h, 4))


def fleiss(tabla):
    """tabla: lista de dicts {categoría: n} con el mismo total de evaluadores por ítem."""
    if not tabla:
        return float("nan")
    n = sum(tabla[0].values())
    if n < 2:
        return float("nan")
    cats = sorted({c for t in tabla for c in t})
    N = len(tabla)
    P = [(sum(v * v for v in t.values()) - n) / (n * (n - 1)) for t in tabla]
    pj = [sum(t.get(c, 0) for t in tabla) / (N * n) for c in cats]
    Pb, Pe = sum(P) / N, sum(p * p for p in pj)
    return float("nan") if Pe == 1 else (Pb - Pe) / (1 - Pe)


def krippendorff_nominal(unidades):
    """unidades: lista de listas de valores (faltantes ya omitidos). α nominal (Krippendorff, 2004)."""
    o = defaultdict(float)
    for vals in unidades:
        m = len(vals)
        if m < 2:
            continue
        for i, a in enumerate(vals):
            for j, b in enumerate(vals):
                if i != j:
                    o[(a, b)] += 1 / (m - 1)
    cats = sorted({a for a, _ in o})
    nc = {c: sum(o[(c, k)] for k in cats) for c in cats}
    n = sum(nc.values())
    if n <= 1:
        return float("nan")
    do = sum(o[(a, b)] for a in cats for b in cats if a != b)
    de = sum(nc[a] * nc[b] for a in cats for b in cats if a != b) / (n - 1)
    return float("nan") if de == 0 else 1 - do / de


def leer_respuestas(carpeta):
    resp, avisos, practica = defaultdict(dict), [], defaultdict(list)
    for f in sorted(Path(carpeta).glob("etiquetas_C?_*.csv")):
        m = re.match(r"etiquetas_(C\d)_(E\d+)", f.stem)
        for r in csv.DictReader(open(f, encoding="utf-8-sig")):
            ev, lote = r["evaluador"].strip().upper(), r["lote"].strip()
            if m and (ev != m.group(2) or lote != m.group(1)):
                avisos.append(f"{f.name}: el CSV dice {ev}/{lote}; se usa lo que dice el CSV")
            if r["orden"].startswith("practica"):
                practica[(ev, lote)].append(r["orden"])
                continue
            resp[(ev, lote)][r["id"]] = {"q1": r["q1"] or None, "q2": r["q2"] or None}
    intentos = {k: max(int(x.split("-")[1]) for x in v) for k, v in practica.items()}
    return resp, avisos, intentos


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    carpeta = Path(sys.argv[sys.argv.index("--respuestas") + 1]) if "--respuestas" in sys.argv else RESP
    clave = {r["id"]: r for r in csv.DictReader(open(CLAVE, encoding="utf-8"))}
    resp, avisos, intentos = leer_respuestas(carpeta)
    res = {"avisos": avisos, "evaluadores": {}, "lotes": {}, "metricas": {}}

    # 1) exclusión por lote
    retenidos = defaultdict(list)
    for (ev, lote), rs in sorted(resp.items()):
        ctrl = [i for i, c in clave.items() if c["lote"] == lote and c["estrato"] == "control"]
        reales = [i for i, c in clave.items() if c["lote"] == lote and c["estrato"] != "control"]
        fallados = sum(1 for i in ctrl if i in rs and any(
            c and rs[i].get(q) != c for q, c in (("q1", clave[i]["esperada_q1"]), ("q2", clave[i]["esperada_q2"]))))
        resp_ctrl = sum(1 for i in ctrl if i in rs)
        q2 = [rs[i]["q2"] for i in reales + ctrl if i in rs and rs[i]["q2"]]
        unica = len(set(q2)) == 1 and len(q2) > 1
        tasa = fallados / resp_ctrl if resp_ctrl else float("nan")
        excl = (resp_ctrl == 0) or tasa > MAX_FALLO_CONTROLES or unica
        res["evaluadores"][f"{ev}|{lote}"] = {"respondidos": len(rs), "de": len(ctrl) + len(reales),
                                              "controles_fallados": fallados, "controles_respondidos": resp_ctrl,
                                              "respuesta_unica": unica, "intentos_practica": intentos.get((ev, lote)),
                                              "excluido": excl}
        if not excl:
            retenidos[lote].append(ev)

    # 2) referencia por mayoría y acuerdo
    ref = {}
    for lote in sorted({c["lote"] for c in clave.values()}):
        evs = retenidos.get(lote, [])
        info = {"retenidos": evs, "empates": {"q1": 0, "q2": 0}, "referencia_debil": len(evs) < 3}
        if len(evs) < 3:
            avisos.append(f"{lote}: solo {len(evs)} evaluador(es) retenido(s); la referencia por mayoría es débil")
        for q in ("q1", "q2"):
            items = [i for i, c in clave.items() if c["lote"] == lote and c["estrato"] != "control"
                     and (q == "q2" or c["inst"] == "I4")]
            unidades, completas, po = [], [], []
            for i in items:
                vals = [resp[(e, lote)][i][q] for e in evs if i in resp[(e, lote)] and resp[(e, lote)][i][q]]
                unidades.append(vals)
                cnt = Counter(vals)
                if len(vals) == len(evs) and len(evs) >= 2:
                    completas.append(dict(cnt))
                    n = len(vals)
                    po.append(sum(v * (v - 1) for v in cnt.values()) / (n * (n - 1)))
                if not vals:
                    ref[(i, q)] = None
                elif cnt["Sí"] == cnt["No"]:
                    ref[(i, q)] = "empate"
                    info["empates"][q] += 1
                else:
                    ref[(i, q)] = cnt.most_common(1)[0][0]
            todos = [v for u in unidades for v in u]
            Po = sum(po) / len(po) if po else float("nan")
            info[q] = {"n_items": len(items), "items_completos": len(completas),
                       "kappa_fleiss": round(fleiss(completas), 4), "alfa_krippendorff": round(krippendorff_nominal(unidades), 4),
                       "acuerdo_observado": round(Po, 4), "prevalencia_si": round(todos.count("Sí") / len(todos), 4) if todos else None,
                       "pabak_2Po_menos_1": round(2 * Po - 1, 4) if po else None}
        res["lotes"][lote] = info

    # 3) métricas
    def proporcion(ids, q, nombre, condicion=None):
        sel = [i for i in ids if condicion is None or condicion(i)]
        vals = [ref.get((i, q)) for i in sel]
        k, n = vals.count("Sí"), vals.count("Sí") + vals.count("No")
        e = vals.count("empate")
        out = {"n": n, "si": k, "proporcion": round(k / n, 4) if n else None, "wilson95": wilson(k, n),
               "empates_excluidos": e, "sin_referencia": vals.count(None),
               "cota_empates_como_si": round((k + e) / (n + e), 4) if n + e else None,
               "cota_empates_como_no": round(k / (n + e), 4) if n + e else None}
        res["metricas"][nombre] = out
        return out

    reales = {i: c for i, c in clave.items() if c["estrato"] != "control"}
    hecho_ok = lambda i: ref.get((i, "q1")) == "Sí"  # noqa: E731
    i4_marc = [i for i, c in reales.items() if c["inst"] == "I4" and c["estrato"] == "marcado"]
    i3_marc = [i for i, c in reales.items() if c["inst"] == "I3" and c["estrato"] == "marcado"]
    for nombre, ids, cond in (("I4_precision", i4_marc, hecho_ok), ("I3_precision", i3_marc, None)):
        m = proporcion(ids, "q2", nombre, cond)
        m["cumple_criterio"] = bool(m["n"]) and m["proporcion"] >= CRITERIO[0] and m["wilson95"][0] >= CRITERIO[1]
        for brazo in ("G1", "G2"):
            proporcion([i for i in ids if reales[i]["brazo"] == brazo], "q2", f"{nombre}_{brazo}", cond)
    proporcion([i for i, c in reales.items() if c["inst"] == "I4"], "q1", "I4_hecho_correcto_extractor")
    proporcion(i4_marc, "q1", "I4_hecho_correcto_entre_marcados")
    proporcion([i for i, c in reales.items() if c["inst"] == "I4" and c["estrato"] == "no_marcado"], "q2", "I4_omitidas_no_marcados", hecho_ok)
    proporcion([i for i, c in reales.items() if c["inst"] == "I3" and c["estrato"] == "no_marcado"], "q2", "I3_omitidas_no_marcados")

    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "resultados_lote_C.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    L = ["# Resultados del lote C (I3 e I4)", "", f"Fuente: `{carpeta.name}`", ""]
    if avisos:
        L += ["**Avisos:**", *[f"- {a}" for a in avisos], ""]
    L += ["## Evaluadores", "", "| Evaluador · lote | Respondidos | Controles fallados | Respuesta única | Intentos de práctica | Excluido |", "|---|---|---|---|---|---|"]
    for k, v in res["evaluadores"].items():
        L.append(f"| {k.replace('|', ' · ')} | {v['respondidos']}/{v['de']} | {v['controles_fallados']}/{v['controles_respondidos']} | "
                 f"{'sí' if v['respuesta_unica'] else 'no'} | {v['intentos_practica'] or '—'} | {'**sí**' if v['excluido'] else 'no'} |")
    L += ["", "## Acuerdo", "", "| Lote | Pregunta | Retenidos | Ítems (completos) | κ Fleiss | α Krippendorff | Po | Prevalencia de «Sí» | 2·Po − 1 | Empates |", "|---|---|---|---|---|---|---|---|---|---|"]
    for lote, v in res["lotes"].items():
        for q in ("q1", "q2"):
            a = v[q]
            if a["n_items"]:
                L.append(f"| {lote} | {q} | {len(v['retenidos'])} | {a['n_items']} ({a['items_completos']}) | {a['kappa_fleiss']} | {a['alfa_krippendorff']} | "
                         f"{a['acuerdo_observado']} | {a['prevalencia_si']} | {a['pabak_2Po_menos_1']} | {v['empates'][q]} |")
    L += ["", "## Métricas", "", "| Métrica | n | «Sí» | Proporción | IC 95 % (Wilson) | Empates | Cotas (empate = Sí / No) | Criterio |", "|---|---|---|---|---|---|---|---|"]
    for k, m in res["metricas"].items():
        crit = "" if "cumple_criterio" not in m else ("**cumple**" if m["cumple_criterio"] else "**no cumple**")
        L.append(f"| {k} | {m['n']} | {m['si']} | {m['proporcion']} | {m['wilson95']} | {m['empates_excluidos']} | "
                 f"{m['cota_empates_como_si']} / {m['cota_empates_como_no']} | {crit} |")
    (SALIDA / "resultados_lote_C.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
