"""D52: validación en el lote D de un juez Gemini que juzga 10 oraciones por llamada (para el replay de la Fase 3).
Misma regla congelada de D35 (regla_D.html), mismo modelo y mismo cuerpo de petición (temperature 0, JSON). Cada ítem se
presenta con el bloque EXACTO que arma juez_llm_I4.prompt (PNJ, hecho, origen, turno con ⟦ ⟧); solo cambian el
encabezado de la lista y la instrucción de salida. Grupos de 10 en orden aleatorio con semilla fija (101 ítems -> 11
llamadas). Sin reintentos por contenido: un ítem sin respuesta válida cuenta como inválido.
Regla fijada antes de correr (D52): el juez por lotes sirve para el replay si
  (1) kappa(q2, juez por lotes vs referencia de autores) >= 0.6, la misma regla de D35, y
  (2) responde con valor válido al menos el 95 % de los ítems.
Se informa también kappa y AC1 de Gwet frente al juez de 1 oración por llamada de D35 y la diferencia con su kappa (0.757).
Modos: --muestra (imprime el primer prompt, sin llamar), --correr (11 llamadas, reanudable), --resumir.
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d52_juez_gemini_10_por_llamada.py --muestra
"""
import csv, json, random, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import d42_juez_gemini as G               # noqa: E402  (post con límite de 14 RPM, modelo y extraer de D42)

J, M = G.J, G.M
RAIZ = AQUI.parents[2]
VD = RAIZ / "datos" / "validacion_v2"
SAL = RAIZ / "datos" / "datos_v2" / "articulo_v5a" / "d52_juez_10_por_llamada"
RAW = SAL / "respuestas_lote_D.jsonl"
TAM, SEMILLA = 10, 20261202
CATS = ["Sí", "No", "No se puede saber"]
CORTE = "\n\nResponde solo con un objeto JSON"


def bloque(it, regla):
    """El ítem tal como lo arma el prompt congelado: desde «PNJ:» hasta antes de la instrucción de salida."""
    p = J.prompt(it, regla)
    return p[p.index("Ítem:\n") + len("Ítem:\n"): p.index(CORTE)]


def prompt_lote(items, regla):
    cab = J.prompt(items[0], regla)[: J.prompt(items[0], regla).index("Ítem:\n")]
    cuerpo = "\n\n".join(f"Ítem {k}:\n{bloque(it, regla)}" for k, it in enumerate(items, 1))
    return (f"{cab}Vas a juzgar {len(items)} ítems independientes. Juzga cada uno por separado, sin usar los otros.\n\n"
            f"{cuerpo}\n\nResponde solo con un objeto JSON con la clave \"items\": una lista de {len(items)} objetos, uno por "
            "ítem y en el mismo orden, cada uno con \"item\" (el número del ítem), \"q1\" (pregunta 1) y \"q2\" (pregunta 2); "
            "q1 y q2 con exactamente uno de estos valores: \"Sí\", \"No\", \"No se puede saber\". Responde la pregunta 2 "
            "tomando el hecho como cierto, aunque en la pregunta 1 digas que no lo es.")


def grupos(items):
    xs = sorted(items, key=lambda it: it["id"])
    random.Random(SEMILLA).shuffle(xs)
    return [xs[i: i + TAM] for i in range(0, len(xs), TAM)]


def extraer_lote(resp, grupo):
    """{id: (q1, q2)}; lo que falte o no sea válido queda 'invalido'."""
    out = {it["id"]: ("invalido", "invalido") for it in grupo}
    try:
        partes = resp["candidates"][0]["content"]["parts"]
        d = json.loads(next(p["text"] for p in partes if "text" in p and not p.get("thought")))
        for x in d.get("items", []):
            k = int(x.get("item", 0))
            if 1 <= k <= len(grupo):
                q1, q2 = x.get("q1"), x.get("q2")
                out[grupo[k - 1]["id"]] = (q1 if q1 in CATS else "invalido", q2 if q2 in CATS else "invalido")
    except Exception:                              # noqa: BLE001
        pass
    return out


def referencia():
    """Referencia de autores del lote D, igual que analizar_lote_D: acuerdo A1-A2 o adjudicación."""
    leer = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig"))) if p.exists() else []  # noqa: E731
    clave = {r["id"]: r for r in leer(VD / "lote_D" / "clave_D.csv")}
    an = {a: {r["id"]: r for r in leer(VD / "respuestas" / "lote_D" / f"etiquetas_D_{a}.csv")
              if not r["orden"].startswith("practica")} for a in ("A1", "A2")}
    adj = {r["id"]: r for r in leer(VD / "lote_D" / "adjudicacion_D.csv")}
    ref = {}
    for i, c in clave.items():
        if c["lote"] == "D" and c["estrato"] != "control" and i in an["A1"] and i in an["A2"]:
            x, y = an["A1"][i]["q2"], an["A2"][i]["q2"]
            ref[i] = x if x == y else (adj.get(i, {}).get("q2") or None)
    return {i: v for i, v in ref.items() if v}


def ac1(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pi = {c: (a.count(c) + b.count(c)) / (2 * n) for c in CATS}
    pe = sum(p * (1 - p) for p in pi.values()) / (len(CATS) - 1)
    return (po - pe) / (1 - pe)


def resumir():
    import importlib.util
    spec = importlib.util.spec_from_file_location("adl", VD / "analizar_lote_D.py")
    A = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(A)
    lot = {}
    for j in map(json.loads, open(RAW, encoding="utf-8")):
        lot.update({i: q for i, q in j["etiquetas"].items()})
    uno = {r["id"]: r for r in csv.DictReader(open(VD / "lote_D" / "llm" / "etiquetas_D_LLM.csv", encoding="utf-8"))}
    ref = referencia()
    ids = sorted(ref)
    validos = [i for i in lot if lot[i][1] in CATS]
    a = [lot[i][1] for i in ids]
    r = [ref[i] for i in ids]
    u = [uno[i]["q2"] for i in ids]
    vs_ref = A.acuerdo(a, r)
    vs_ref["ac1"] = ac1(a, r)
    vs_uno = A.acuerdo(a, u)
    vs_uno["ac1"] = ac1(a, u)
    k_uno = A.kappa(u, r, CATS)
    out = {"estatus": "validación del juez por lotes (D52), regla fijada antes de correr", "modelo": G.MODELO,
           "items_juzgados": len(lot), "validos": len(validos), "proporcion_valida": len(validos) / len(lot),
           "q2_vs_referencia_autores": vs_ref, "q2_vs_juez_1_por_llamada": vs_uno,
           "kappa_juez_1_por_llamada_vs_referencia": k_uno, "ac1_juez_1_por_llamada_vs_referencia": ac1(u, r),
           "diferencia_kappa_lotes_menos_1": None if vs_ref["kappa"] is None else vs_ref["kappa"] - k_uno,
           "regla": "kappa(q2, lotes vs autores) >= 0.6 y >= 95 % de ítems con valor válido",
           "uso_tokens": {k: sum(j["uso"].get(k, 0) for j in map(json.loads, open(RAW, encoding="utf-8")))
                          for k in ("promptTokenCount", "candidatesTokenCount", "thoughtsTokenCount")}}
    out["valido_para_replay"] = (vs_ref["kappa"] or 0) >= 0.6 and out["proporcion_valida"] >= 0.95
    (SAL / "resultado.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    items = J.items_de("D")
    gs = grupos(items)
    if "--muestra" in sys.argv:
        print(prompt_lote(gs[0], M.REGLA))
        print(f"\n[{len(items)} ítems en {len(gs)} llamadas]")
        return
    if "--resumir" in sys.argv:
        return resumir()
    if "--correr" not in sys.argv:
        sys.exit(__doc__)
    key = M.leer_env("GEMINI_API_KEY")
    if not key:
        sys.exit("Falta GEMINI_API_KEY")
    SAL.mkdir(parents=True, exist_ok=True)
    hechos = {j["grupo"] for j in map(json.loads, open(RAW, encoding="utf-8"))} if RAW.exists() else set()
    with open(RAW, "a", encoding="utf-8") as fh:
        for g, grupo in enumerate(gs):
            if g in hechos:
                continue
            body = {"contents": [{"role": "user", "parts": [{"text": prompt_lote(grupo, M.REGLA)}]}],
                    "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
            resp = G.post("generateContent", body, key)
            et = extraer_lote(resp, grupo)
            txt = next((p.get("text") for p in resp.get("candidates", [{}])[0].get("content", {}).get("parts", [])
                        if "text" in p and not p.get("thought")), None)
            fh.write(json.dumps({"grupo": g, "ids": [it["id"] for it in grupo], "etiquetas": et, "texto": txt,
                                 "uso": resp.get("usageMetadata", {}), "modelo": resp.get("modelVersion", G.MODELO)},
                                ensure_ascii=False) + "\n")
            fh.flush()
            print(g + 1, "/", len(gs), sum(v[1] != "invalido" for v in et.values()), "válidos", flush=True)


if __name__ == "__main__":
    main()
