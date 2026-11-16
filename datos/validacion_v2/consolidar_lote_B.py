"""
Consolidación del lote B (I1 coherencia e I2 arraigo de G-Eval) de la validación humana v5 (plan §4 y §5; D19).

Entrada: datos/validacion_v2/respuestas/lote_B/etiquetas_B?_E#.csv (tal como los exporta el formulario)
         datos/validacion_v2/lote_B/clave_B.csv
         datos/datos_v2/geval_v5/puntajes.csv (puntajes del juez; si aún no existe, se reporta solo la parte humana)
Salida:  datos/validacion_v2/lote_B/resultados_lote_B.{json,md}
         datos/datos_v2/geval_v5/lote_B_por_brazo.json (ρ por brazo; lo lee invarianza_v5.py)

Reglas prerregistradas (§4, §5):
  - Exclusión por lote: se excluye al evaluador de un lote si falla más del 20 % de los controles del lote o si da la
    misma respuesta a todos los ítems (en las dos preguntas).
  - Referencia: en la escala de 1 a 5, la MEDIA de los evaluadores retenidos, por ítem y pregunta.
  - Criterio de I1 (pregunta 1) e I2 (pregunta 2): ρ de Spearman entre el puntaje del juez y la referencia humana sobre
    los ítems reales de B1 + B2: ρ ≥ 0.40 y límite inferior del IC del 95 % ≥ 0.20 (transformación de Fisher).
  - Invarianza (D19): ρ por brazo -> lote_B_por_brazo.json -> invarianza_v5.py (método de Zou, 2007; TOST ±0.20).
  - El estatus final de cada instrumento exige además la sensibilidad (geval_v5/sensibilidad.json); aquí se muestra
    la combinación, pero la decisión se registra aparte.
Reglas de implementación (no fijadas en §5; se declaran aquí y en el registro de desviaciones):
  - Control fallado: si en alguna de sus preguntas que cuentan la respuesta cae del lado equivocado:
    esperada «bajo» -> fallado si la respuesta es 3, 4 o 5; esperada «alto» -> fallado si es 1 o 2.
  - Ítems sin respuesta de un evaluador: no invalidan al evaluador; cuentan como faltantes. La referencia de un ítem
    es la media de las respuestas disponibles de los retenidos (si no tiene ninguna, el ítem queda fuera).
  - Acuerdo: CCI(2,1) y CCI(2,k) de Shrout y Fleiss (1979), doi:10.1037/0033-2909.86.2.420, sobre los ítems con
    respuesta de todos los retenidos; α de Krippendorff ordinal (admite faltantes).
  - ρ de Spearman con rangos promedio en los empates; IC de Fisher con error estándar 1/√(n − 3), igual que
    invarianza_v5.py.
  - Si en un lote quedan menos de 3 evaluadores retenidos, se marca la referencia como débil (no cambia la regla).
Uso: PYTHONUTF8=1 <venv>/python datos/validacion_v2/consolidar_lote_B.py [--respuestas <carpeta>] [--puntajes <csv>]
"""
import csv, json, math, re, sys
from collections import defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
CLAVE = AQUI / "lote_B" / "clave_B.csv"
RESP = AQUI / "respuestas" / "lote_B"
SALIDA = AQUI / "lote_B"
PUNTAJES = RAIZ / "datos" / "datos_v2" / "geval_v5" / "puntajes.csv"
SENS = RAIZ / "datos" / "datos_v2" / "geval_v5" / "sensibilidad.json"
POR_BRAZO = RAIZ / "datos" / "datos_v2" / "geval_v5" / "lote_B_por_brazo.json"
MAX_FALLO_CONTROLES = 0.20
CRITERIO = (0.40, 0.20)
Z95 = 1.959964
INST = {"q1": "I1", "q2": "I2"}


def rangos(v):
    o = sorted(range(len(v)), key=lambda k: v[k])
    r = [0.0] * len(v)
    k = 0
    while k < len(o):
        j = k
        while j + 1 < len(o) and v[o[j + 1]] == v[o[k]]:
            j += 1
        for m in range(k, j + 1):
            r[o[m]] = (k + j) / 2 + 1
        k = j + 1
    return r


def pearson(a, b):
    n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    sa = math.sqrt(sum((x - ma) ** 2 for x in a))
    sb = math.sqrt(sum((y - mb) ** 2 for y in b))
    return float("nan") if sa == 0 or sb == 0 else sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb)


def spearman(a, b):
    n = len(a)
    if n < 4:
        return {"rho": float("nan"), "n": n, "ic95": (float("nan"), float("nan"))}
    r = pearson(rangos(a), rangos(b))
    if math.isnan(r):
        return {"rho": r, "n": n, "ic95": (r, r)}
    z, se = math.atanh(max(min(r, 0.999999), -0.999999)), 1 / math.sqrt(n - 3)
    return {"rho": round(r, 4), "n": n, "ic95": (round(math.tanh(z - Z95 * se), 4), round(math.tanh(z + Z95 * se), 4))}


def icc2(matriz):
    """CCI(2,1) y CCI(2,k) de Shrout y Fleiss (1979): efectos aleatorios de dos vías. matriz: ítems × evaluadores."""
    n, k = len(matriz), len(matriz[0]) if matriz else 0
    if n < 2 or k < 2:
        return float("nan"), float("nan")
    g = sum(map(sum, matriz)) / (n * k)
    fil = [sum(f) / k for f in matriz]
    col = [sum(f[j] for f in matriz) / n for j in range(k)]
    ssr = k * sum((m - g) ** 2 for m in fil)
    ssc = n * sum((m - g) ** 2 for m in col)
    sst = sum((x - g) ** 2 for f in matriz for x in f)
    sse = sst - ssr - ssc
    bms, jms, ems = ssr / (n - 1), ssc / (k - 1), sse / ((n - 1) * (k - 1))
    d1 = bms + (k - 1) * ems + k * (jms - ems) / n
    d2 = bms + (jms - ems) / n
    return (float("nan") if d1 == 0 else (bms - ems) / d1), (float("nan") if d2 == 0 else (bms - ems) / d2)


def krippendorff_ordinal(unidades, cats=(1, 2, 3, 4, 5)):
    """α de Krippendorff (2004) con la métrica ordinal; unidades = listas de valores (faltantes omitidos)."""
    o = defaultdict(float)
    for vals in unidades:
        m = len(vals)
        if m < 2:
            continue
        for i, a in enumerate(vals):
            for j, b in enumerate(vals):
                if i != j:
                    o[(a, b)] += 1 / (m - 1)
    nc = {c: sum(o[(c, d)] for d in cats) for c in cats}
    n = sum(nc.values())
    if n <= 1:
        return float("nan")

    def d2(a, b):
        lo, hi = min(a, b), max(a, b)
        s = sum(nc[g] for g in cats if lo <= g <= hi) - (nc[lo] + nc[hi]) / 2
        return s * s
    do = sum(o[(a, b)] * d2(a, b) for a in cats for b in cats)
    de = sum(nc[a] * nc[b] * d2(a, b) for a in cats for b in cats) / (n - 1)
    return float("nan") if de == 0 else 1 - do / de


def leer_respuestas(carpeta):
    resp, avisos, practica = defaultdict(dict), [], defaultdict(list)
    for f in sorted(Path(carpeta).glob("etiquetas_B?_*.csv")):
        m = re.match(r"etiquetas_(B\d)_(E\d+)", f.stem)
        for r in csv.DictReader(open(f, encoding="utf-8-sig")):
            ev, lote = r["evaluador"].strip().upper(), r["lote"].strip()
            if m and (ev != m.group(2) or lote != m.group(1)):
                avisos.append(f"{f.name}: el CSV dice {ev}/{lote}; se usa lo que dice el CSV")
            if r["orden"].startswith("practica"):
                practica[(ev, lote)].append(r["orden"])
                continue
            resp[(ev, lote)][r["id"]] = {q: (int(r[q]) if r[q].strip() else None) for q in ("q1", "q2")}
    intentos = {k: max(int(x.split("-")[1]) for x in v) for k, v in practica.items()}
    return resp, avisos, intentos


def fallado(esperada, v):
    if not esperada or v is None:
        return False
    return v >= 3 if esperada == "bajo" else v <= 2


def leer_juez(f):
    if not Path(f).exists():
        return None
    j = {}
    for r in csv.DictReader(open(f, encoding="utf-8")):
        if r["puntaje"] != "nan":
            j[(r["par"], r["brazo"], str(int(r["turn_id"])), r["inst"])] = float(r["puntaje"])
    return j


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    carpeta = Path(sys.argv[sys.argv.index("--respuestas") + 1]) if "--respuestas" in sys.argv else RESP
    fpun = Path(sys.argv[sys.argv.index("--puntajes") + 1]) if "--puntajes" in sys.argv else PUNTAJES
    clave = {r["id"]: r for r in csv.DictReader(open(CLAVE, encoding="utf-8"))}
    resp, avisos, intentos = leer_respuestas(carpeta)
    res = {"avisos": avisos, "evaluadores": {}, "lotes": {}, "criterio": {}}

    # 1) exclusión por lote
    retenidos = defaultdict(list)
    for (ev, lote), rs in sorted(resp.items()):
        ctrl = [i for i, c in clave.items() if c["lote"] == lote and c["estrato"] == "control"]
        reales = [i for i, c in clave.items() if c["lote"] == lote and c["estrato"] != "control"]
        fall = sum(1 for i in ctrl if i in rs and any(fallado(clave[i][f"esperada_{q}"], rs[i][q]) for q in ("q1", "q2")))
        resp_ctrl = sum(1 for i in ctrl if i in rs)
        vals = [(rs[i]["q1"], rs[i]["q2"]) for i in reales + ctrl if i in rs and rs[i]["q1"] and rs[i]["q2"]]
        unica = len(vals) > 1 and len({v[0] for v in vals}) == 1 and len({v[1] for v in vals}) == 1
        tasa = fall / resp_ctrl if resp_ctrl else float("nan")
        excl = (resp_ctrl == 0) or tasa > MAX_FALLO_CONTROLES or unica
        res["evaluadores"][f"{ev}|{lote}"] = {"respondidos": len(rs), "de": len(ctrl) + len(reales), "controles_fallados": fall,
                                              "controles_respondidos": resp_ctrl, "respuesta_unica": unica,
                                              "intentos_practica": intentos.get((ev, lote)), "excluido": excl}
        if not excl:
            retenidos[lote].append(ev)

    # 2) referencia (media) y acuerdo
    ref = {}
    for lote in sorted({c["lote"] for c in clave.values()}):
        evs = retenidos.get(lote, [])
        info = {"retenidos": evs, "referencia_debil": len(evs) < 3}
        if len(evs) < 3:
            avisos.append(f"{lote}: solo {len(evs)} evaluador(es) retenido(s); la referencia es débil")
        reales = [i for i, c in clave.items() if c["lote"] == lote and c["estrato"] != "control"]
        for q in ("q1", "q2"):
            unidades, matriz = [], []
            for i in reales:
                vs = [resp[(e, lote)][i][q] for e in evs if i in resp[(e, lote)] and resp[(e, lote)][i][q] is not None]
                unidades.append(vs)
                if vs:
                    ref[(i, q)] = sum(vs) / len(vs)
                if len(vs) == len(evs):
                    matriz.append(vs)
            i1, ik = icc2(matriz)
            info[q] = {"items_con_referencia": sum(1 for i in reales if (i, q) in ref), "items_completos": len(matriz),
                       "CCI_2_1": round(i1, 4), "CCI_2_k": round(ik, 4), "alfa_krippendorff_ordinal": round(krippendorff_ordinal(unidades), 4),
                       "media_referencia": round(sum(ref[(i, q)] for i in reales if (i, q) in ref) / max(1, sum(1 for i in reales if (i, q) in ref)), 3)}
        ctrl = [i for i, c in clave.items() if c["lote"] == lote and c["estrato"] == "control"]
        info["controles_media_humana"] = {i: {q: (round(sum(v) / len(v), 2) if (v := [resp[(e, lote)][i][q] for e in evs if i in resp[(e, lote)] and resp[(e, lote)][i][q]]) else None)
                                              for q in ("q1", "q2")} | {"esperada": [clave[i]["esperada_q1"], clave[i]["esperada_q2"]]} for i in ctrl}
        res["lotes"][lote] = info

    # 3) criterio: ρ juez-humanos, total y por brazo
    juez = leer_juez(fpun)
    if juez is None:
        avisos.append(f"No existe {fpun}: falta correr G-Eval (--muestra); el criterio queda pendiente")
    else:
        por_brazo = {}
        for q, inst in INST.items():
            pares = defaultdict(list)
            faltan = 0
            for i, c in clave.items():
                if c["estrato"] == "control" or (i, q) not in ref:
                    continue
                k = (c["par"], c["brazo"], str(int(c["turn_id"])), inst)
                if k not in juez:
                    faltan += 1
                    continue
                pares["total"].append((juez[k], ref[(i, q)]))
                pares[c["brazo"]].append((juez[k], ref[(i, q)]))
            if faltan:
                avisos.append(f"{inst}: {faltan} ítems sin puntaje del juez")
            out = {}
            for g, v in pares.items():
                out[g] = spearman([a for a, _ in v], [b for _, b in v])
            t = out.get("total", {})
            out["cumple_criterio"] = bool(t) and t["rho"] >= CRITERIO[0] and t["ic95"][0] >= CRITERIO[1]
            res["criterio"][inst] = out
            if "G1" in out and "G2" in out:
                por_brazo[inst] = {g: {"rho": out[g]["rho"], "n": out[g]["n"]} for g in ("G1", "G2")}
        if por_brazo:
            POR_BRAZO.parent.mkdir(parents=True, exist_ok=True)
            POR_BRAZO.write_text(json.dumps(por_brazo, ensure_ascii=False, indent=1), encoding="utf-8")
        if Path(SENS).exists():
            s = json.loads(Path(SENS).read_text(encoding="utf-8"))
            for inst in ("I1", "I2"):
                if inst in res["criterio"]:
                    res["criterio"][inst]["sensibilidad_pasa"] = s.get(inst, {}).get("_pasa_instrumento")
                    res["criterio"][inst]["confirmatorio_si_se_mantiene"] = bool(res["criterio"][inst]["cumple_criterio"] and s.get(inst, {}).get("_pasa_instrumento"))
        else:
            avisos.append("No existe sensibilidad.json: el estatus combinado queda pendiente")

    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "resultados_lote_B.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    L = ["# Resultados del lote B (I1, I2)", "", "## Evaluadores", "", "| Evaluador y lote | Respondidos | Controles fallados | Respuesta única | Excluido |", "|---|---|---|---|---|"]
    for k, v in res["evaluadores"].items():
        L.append(f"| {k} | {v['respondidos']}/{v['de']} | {v['controles_fallados']}/{v['controles_respondidos']} | {'sí' if v['respuesta_unica'] else 'no'} | {'**sí**' if v['excluido'] else 'no'} |")
    L += ["", "## Acuerdo (ítems reales)", "", "| Lote | Pregunta | Retenidos | Ítems completos | CCI(2,1) | CCI(2,k) | α ordinal | Media humana |", "|---|---|---|---|---|---|---|---|"]
    for lote, v in res["lotes"].items():
        for q in ("q1", "q2"):
            x = v[q]
            L.append(f"| {lote} | {INST[q]} | {len(v['retenidos'])} | {x['items_completos']} | {x['CCI_2_1']} | {x['CCI_2_k']} | {x['alfa_krippendorff_ordinal']} | {x['media_referencia']} |")
    if res["criterio"]:
        L += ["", "## Criterio: ρ de Spearman juez-humanos (ρ ≥ 0.40 y límite inferior ≥ 0.20)", "", "| Instr. | Grupo | n | ρ | IC 95 % |", "|---|---|---|---|---|"]
        for inst, v in res["criterio"].items():
            for g in ("total", "G1", "G2"):
                if g in v:
                    L.append(f"| {inst} | {g} | {v[g]['n']} | {v[g]['rho']} | [{v[g]['ic95'][0]}, {v[g]['ic95'][1]}] |")
            L.append(f"| {inst} | **cumple el criterio** | | {'**sí**' if v['cumple_criterio'] else '**no**'} | sensibilidad: {v.get('sensibilidad_pasa', 'pendiente')} |")
    if avisos:
        L += ["", "## Avisos", ""] + [f"- {a}" for a in avisos]
    (SALIDA / "resultados_lote_B.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
