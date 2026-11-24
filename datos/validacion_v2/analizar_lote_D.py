"""
Análisis congelado de la validación de I4 con el codebook v2 (D35).
Entradas:
  respuestas/lote_D/etiquetas_D_A1.csv, etiquetas_D_A2.csv   (formulario_D.html; A1 = B. Marin, A2 = L. Mostacero)
  lote_D/adjudicacion_D.csv   (id, q1, q2): solo ítems en desacuerdo, resueltos por discusión sin ver brazo ni marca
  lote_D/llm/etiquetas_{D,J,C}_LLM.csv   (juez_llm_I4.py)
  lote_D/clave_D.csv, lote_C/clave_C.csv, respuestas/lote_C/etiquetas_C*_E*.csv
Salida: lote_D/resultados_lote_D.json y .md
  1. Controles de atención por anotador.
  2. Acuerdo A1-A2 (q1, q2): κ de Cohen y α de Krippendorff nominal con las tres categorías y solo con los ítems
     que ambos decidieron como Sí o No; IC bootstrap 95 % por ítems (2000 réplicas, semilla 20261124).
  3. Referencia: respuesta común; en desacuerdo, la adjudicación (sin adjudicación, el ítem queda sin referencia).
  4. Validez de I4 en el lote D: precisión (marcados con q1 = Sí: proporción con q2 = Sí) y tasa de omisión (no marcados
     con q1 = Sí: proporción con q2 = Sí), total, por brazo y por estado; IC de Wilson; «No se puede saber» excluido
     y, aparte, contado como No.
  5. Juez LLM: κ con la referencia de los autores (lote D) y con la mayoría humana del lote C (q2; mayoría estricta de
     los evaluadores retenidos, empates fuera). Regla congelada: si κ(q2, LLM vs referencia D) >= 0.6, se estiman
     precisión y omisión de I4 en el lote J con las etiquetas del juez; si no, el juez se reporta como no válido.
Uso: $env:PYTHONUTF8="1"; py datos/validacion_v2/analizar_lote_D.py
"""
import csv, json, math, random, sys
from collections import Counter, defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
LD = AQUI / "lote_D"
RESP = AQUI / "respuestas"
CATS = ["Sí", "No", "No se puede saber"]
SEMILLA, NBOOT, UMBRAL_LLM = 20261124, 2000, 0.6


def leer(p):
    return list(csv.DictReader(open(p, encoding="utf-8-sig"))) if p.exists() else []


def kappa(a, b, cats):
    n = len(a)
    if n == 0:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = Counter(a), Counter(b)
    pe = sum(pa[c] * pb[c] for c in cats) / (n * n)
    return None if pe == 1 else (po - pe) / (1 - pe)


def alfa(a, b, cats):
    vals = a + b
    n = len(vals)
    if n == 0:
        return None
    nc = Counter(vals)
    do = sum(x != y for x, y in zip(a, b)) * 2 / n
    de = sum(nc[c] * nc[d] for c in cats for d in cats if c != d) / (n * (n - 1))
    return None if de == 0 else 1 - do / de


def boot(f, a, b, cats):
    rnd = random.Random(SEMILLA)
    idx = list(range(len(a)))
    vs = []
    for _ in range(NBOOT):
        s = [rnd.choice(idx) for _ in idx]
        v = f([a[i] for i in s], [b[i] for i in s], cats)
        if v is not None:
            vs.append(v)
    vs.sort()
    return [vs[int(.025 * len(vs))], vs[int(.975 * len(vs)) - 1]] if vs else None


def acuerdo(a, b):
    out = {"n": len(a), "acuerdo_observado": (sum(x == y for x, y in zip(a, b)) / len(a)) if a else None,
           "kappa": kappa(a, b, CATS), "kappa_ic95": boot(kappa, a, b, CATS),
           "alfa": alfa(a, b, CATS), "alfa_ic95": boot(alfa, a, b, CATS)}
    sn = [(x, y) for x, y in zip(a, b) if x in ("Sí", "No") and y in ("Sí", "No")]
    a2, b2 = [x for x, _ in sn], [y for _, y in sn]
    out["solo_si_no"] = {"n": len(sn), "kappa": kappa(a2, b2, ["Sí", "No"]), "kappa_ic95": boot(kappa, a2, b2, ["Sí", "No"])}
    return out


def wilson(k, n):
    if n == 0:
        return None
    z, p = 1.96, k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [c - h, c + h]


def proporciones(filas, ref):
    """filas: [(clave, ...)]; ref: id -> {"q1","q2"}. Precisión y omisión, NSS excluido y NSS = No."""
    out = {}
    for nombre, estrato in (("precision", "marcado"), ("omision", "no_marcado")):
        base = [c for c in filas if c["estrato"] == estrato and ref.get(c["id"], {}).get("q1") == "Sí"]
        for trato in ("nss_excluido", "nss_como_no"):
            q2 = [ref[c["id"]].get("q2") for c in base]
            if trato == "nss_excluido":
                q2 = [x for x in q2 if x in ("Sí", "No")]
            k = sum(x == "Sí" for x in q2)
            out[f"{nombre}|{trato}"] = {"k": k, "n": len(q2), "p": (k / len(q2)) if q2 else None, "ic95": wilson(k, len(q2))}
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    clave = {r["id"]: r for r in leer(LD / "clave_D.csv")}
    res = {}
    anot = {}
    for a in ("A1", "A2"):
        anot[a] = {r["id"]: r for r in leer(RESP / "lote_D" / f"etiquetas_D_{a}.csv") if not r["orden"].startswith("practica")}
    # 1. controles
    res["controles"] = {}
    for a, d in anot.items():
        ctrl = [c for c in clave.values() if c["lote"] == "D" and c["estrato"] == "control"]
        fallos = sum(1 for c in ctrl if c["id"] in d and (d[c["id"]]["q1"] != c["esperada_q1"] or d[c["id"]]["q2"] != c["esperada_q2"]))
        res["controles"][a] = {"controles": len(ctrl), "fallados": fallos}
    # 2. acuerdo
    ids = [i for i, c in clave.items() if c["lote"] == "D" and c["estrato"] != "control" and i in anot["A1"] and i in anot["A2"]]
    res["acuerdo_autores"] = {q: acuerdo([anot["A1"][i][q] for i in ids], [anot["A2"][i][q] for i in ids]) for q in ("q1", "q2")}
    # 3. referencia
    adj = {r["id"]: r for r in leer(LD / "adjudicacion_D.csv")}
    ref, sin_ref = {}, 0
    for i in ids:
        r = {}
        for q in ("q1", "q2"):
            x, y = anot["A1"][i][q], anot["A2"][i][q]
            r[q] = x if x == y else (adj.get(i, {}).get(q) or None)
        if None in r.values():
            sin_ref += 1
        ref[i] = r
    res["referencia"] = {"items": len(ids), "sin_referencia": sin_ref, "adjudicados": len(adj)}
    # 4. validez de I4 en D
    filas = [clave[i] for i in ids]
    res["I4_lote_D"] = {"total": proporciones(filas, ref)}
    for b in ("G1", "G2"):
        res["I4_lote_D"][b] = proporciones([c for c in filas if c["brazo"] == b], ref)
    for e in ("muerto", "desaparecido", "capturado"):
        res["I4_lote_D"][e] = proporciones([c for c in filas if c["estado"] == e], ref)
    # 5. juez LLM
    llm = {l: {r["id"]: r for r in leer(LD / "llm" / f"etiquetas_{l}_LLM.csv")} for l in ("D", "J", "C")}
    juez = {}
    comunes = [i for i in ids if i in llm["D"] and ref[i]["q2"]]
    for q in ("q1", "q2"):
        cc = [i for i in comunes if ref[i][q]]
        juez[f"vs_autores_{q}"] = acuerdo([llm["D"][i][q] for i in cc], [ref[i][q] for i in cc])
    # mayoría del lote C
    claveC = {r["id"]: r for r in leer(AQUI / "lote_C" / "clave_C.csv")}
    votos = defaultdict(list)
    for f in sorted((RESP / "lote_C").glob("etiquetas_C[13]_E*.csv")):
        for r in leer(f):
            if (r["evaluador"], r["lote"]) == ("E2", "C3") or not r.get("q2"):
                continue
            votos[r["id"]].append(r["q2"])
    may = {}
    for i, vs in votos.items():
        c = Counter(vs)
        if claveC.get(i, {}).get("inst") == "I4" and claveC[i]["estrato"] != "control" and c["Sí"] != c["No"]:
            may[i] = "Sí" if c["Sí"] > c["No"] else "No"
    cc = [i for i in may if i in llm["C"]]
    juez["vs_mayoria_lote_C_q2"] = acuerdo([llm["C"][i]["q2"] for i in cc], [may[i] for i in cc])
    k = juez["vs_autores_q2"]["kappa"]
    juez["regla"] = f"kappa(q2, LLM vs autores) >= {UMBRAL_LLM}"
    juez["valido"] = k is not None and k >= UMBRAL_LLM
    res["juez_llm"] = juez
    if juez["valido"]:
        claveJ = [c for c in clave.values() if c["lote"] == "J" and c["id"] in llm["J"]]
        refJ = {c["id"]: {"q1": llm["J"][c["id"]]["q1"], "q2": llm["J"][c["id"]]["q2"]} for c in claveJ}
        res["I4_lote_J_juez"] = {"total": proporciones(claveJ, refJ)}
        for b in ("G1", "G2"):
            res["I4_lote_J_juez"][b] = proporciones([c for c in claveJ if c["brazo"] == b], refJ)
    (LD / "resultados_lote_D.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
