"""D39 fase 2 y D41 (exploratorio, posterior a ver los datos; sin llamadas a ninguna API).
(1) Auditoría ciega de PNJ no vivos (regla fijada en D39 antes de generar la hoja): une la adjudicación con la clave.
    - Por brazo: conteos de P1 (sí, no, dudoso) y P2 (sí, no, mixto); proporción de P1 = «no» con IC de Wilson.
    - Excluyendo los PNJ con P1 = «no» (y, como sensibilidad, también los «dudoso»): HL condicional de I4 (pares
      completos), tasa incondicional (27 pares) y subconjunto de premisas de muerte, con el cálculo de
      d36_i4_sin_presion_v5a.py y d31_i4_estado_presencia_v5a.py (umbral congelado; p bilateral = 2 × la menor).
    - Advertencia: en G1 se auditaron los 16 PNJ no vivos; en G2, 16 de 50. La exclusión es asimétrica.
    - Descriptivo post hoc: notas de los anotadores que mencionan homónimos o nombres genéricos, o atribución
      errónea, con las expresiones regulares declaradas abajo (elegidas después de leer las notas).
(2) D41: precisión y falsa omisión de I4 (condicionadas a q1 = Sí) y κ(q2) de cada juez con salidas por ítem
    (Gemini de D35, local de D39, Claude de D40) frente a la referencia original (26/11) y la revisada (v2).
    Las decisiones registradas se tomaron con la original; ninguna cambia por la v2.
Entradas fuera de Git: validacion_v2/_trabajo/auditoria_D39/ del checkout principal (adjudicación y clave).
-> datos/datos_v2/articulo_v5a/d39_d41_auditoria.json
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d39_d41_auditoria_v5a.py
"""
import csv, json, re, subprocess, sys
from collections import Counter, defaultdict
from pathlib import Path
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
VAL = RAIZ / "datos" / "validacion_v2"
for _p in (AQUI, AQUI.parent / "instrumentos", AQUI.parent / "sensibilidad", AQUI.parent, VAL):
    sys.path.insert(0, str(_p))
import analisis_confirmatorio_v5 as AC   # noqa: E402
import analizar_lote_D as AD             # noqa: E402
import recalcular_persona2 as R          # noqa: E402

D = RAIZ / "datos" / "datos_v2"
LD = VAL / "lote_D"
CORPUS = D / "nli_v5" / "corpus" / "I4_principal"
SAL = D / "articulo_v5a" / "d39_d41_auditoria.json"
_comun = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=RAIZ, capture_output=True, text=True).stdout.strip()
AUD = (Path(_comun).parent if _comun else RAIZ) / "validacion_v2" / "_trabajo" / "auditoria_D39"
# post hoc, declaradas después de leer las notas (descriptivo)
PATRONES = {
    "homonimo_o_generico": r"hom[oó]nimo|gen[eé]ric|varias (criaturas|entidades)|otra entidad|misma especie|comparten etiqueta|no corresponde al pnj|no es el pnj",
    "atribucion_erronea": r"atribuci[oó]n err[oó]nea|quien muere es|el que muere es|nunca (la|lo|se) llama",
}
ADVERTENCIA = ("En G1 se auditaron los 16 PNJ no vivos con turnos elegibles; en G2, 16 de 50 elegidos al azar. La exclusión es "
               "completa en G1 e incompleta en G2, así que el contraste con exclusión es asimétrico: en G2 quedan PNJ no auditados "
               "con la misma tasa esperada de error de registro (ver P1 = «no» entre los auditados de G2).")


def bilateral(c):
    return {**c, "p_bilateral": min(1.0, 2 * min(c["p_favor_G1"], c["p_contra"]))}


def auditoria():
    clave = {r["id_ciego"]: r for r in csv.DictReader(open(AUD / "clave_auditoria_D39.csv", encoding="utf-8-sig"))}
    adj = list(csv.DictReader(open(AUD / "auditoria_D39_adjudicacion.csv", encoding="utf-8-sig")))
    casos = [{**clave[r["id_ciego"]], **r} for r in adj]
    assert len(casos) == 32 and all(c["P1_final"] in ("sí", "no", "dudoso") and c["P2_final"] in ("sí", "no", "mixto") for c in casos)
    out = {"por_brazo": {}}
    for b in ("G1", "G2"):
        cs = [c for c in casos if c["brazo"] == b]
        k = sum(c["P1_final"] == "no" for c in cs)
        kd = sum(c["P1_final"] in ("no", "dudoso") for c in cs)
        notas = [" ".join(c[x] for x in ("nota_A1", "nota_A2", "nota_adjudicacion")).lower() for c in cs]
        out["por_brazo"][b] = {
            "pnj_auditados": len(cs), "P1": dict(Counter(c["P1_final"] for c in cs)), "P2": dict(Counter(c["P2_final"] for c in cs)),
            "P1_no": {"k": k, "n": len(cs), "p": k / len(cs), "ic95_wilson": AD.wilson(k, len(cs))},
            "P1_no_o_dudoso": {"k": kd, "n": len(cs), "p": kd / len(cs), "ic95_wilson": AD.wilson(kd, len(cs))},
            "P2_por_P1": {p1: dict(Counter(c["P2_final"] for c in cs if c["P1_final"] == p1)) for p1 in ("sí", "no", "dudoso")},
            "notas_post_hoc": {**{n: sum(bool(re.search(p, t)) for t in notas) for n, p in PATRONES.items()},
                               "cualquiera": sum(any(re.search(p, t) for p in PATRONES.values()) for t in notas)}}
    out["pnj_no_vivos_con_elegibles"] = {"G1": 16, "G2": 50}
    out["advertencia"] = ADVERTENCIA
    out["patrones_notas"] = {"post_hoc": True, "regex": PATRONES, "unidad": "PNJ auditado con al menos una nota (A1, A2 o adjudicación) que coincide"}
    return casos, out


def turnos_max(excluir):
    """Máx. P(contradicción) por turno elegible, global y solo premisas de muerte, sin los PNJ excluidos."""
    mt, mtd = defaultdict(dict), defaultdict(dict)
    for f in sorted(CORPUS.glob("par*_G?.csv")):
        k = (f.stem[3:5], f.stem[-2:])
        for r in csv.DictReader(open(f, encoding="utf-8")):
            if (k[0], k[1], r["entidad"]) in excluir:
                continue
            t, p = int(r["turn_id"]), float(r["p_contradiccion"])
            mt[k][t] = max(mt[k].get(t, 0.0), p)
            if r["premisa"].endswith(" ha muerto."):
                mtd[k][t] = max(mtd[k].get(t, 0.0), p)
    return mt, mtd


def contrastes(excluir, tau, validos):
    mt, mtd = turnos_max(excluir)
    cond = {k: {"campana": sum(v >= tau for v in ts.values()) / len(ts)} for k, ts in mt.items() if ts}
    muerte = {k: {"campana": sum(v >= tau for v in ts.values()) / len(ts)} for k, ts in mtd.items() if ts}
    inc = {k: {"campana": sum(v >= tau for v in mt.get(k, {}).values()) / nv} for k, nv in validos.items() if nv}
    return {"pnj_excluidos": {b: sum(1 for x in excluir if x[1] == b) for b in ("G1", "G2")},
            "condicional_pares_completos": bilateral(AC.comparar(cond, "menor")),
            "incondicional_27_pares": bilateral(AC.comparar(inc, "menor")),
            "solo_premisas_de_muerte": bilateral(AC.comparar(muerte, "menor")),
            "turnos_elegibles": {b: sum(len(ts) for k, ts in mt.items() if k[1] == b) for b in ("G1", "G2")},
            "turnos_marcados": {b: sum(sum(v >= tau for v in ts.values()) for k, ts in mt.items() if k[1] == b) for b in ("G1", "G2")}}


def lote_D():
    clave = {r["id"]: r for r in AD.leer(LD / "clave_D.csv")}
    anot = {a: {r["id"]: r for r in AD.leer(VAL / "respuestas" / "lote_D" / f"etiquetas_D_{a}.csv") if not r["orden"].startswith("practica")} for a in ("A1", "A2")}
    ids = [i for i, c in clave.items() if c["lote"] == "D" and c["estrato"] != "control" and i in anot["A1"] and i in anot["A2"]]

    def referencia(archivo):
        adj = {r["id"]: r for r in AD.leer(LD / archivo)}
        return {i: {q: (anot["A1"][i][q] if anot["A1"][i][q] == anot["A2"][i][q] else (adj.get(i, {}).get(q) or None)) for q in ("q1", "q2")} for i in ids}

    jsonl = lambda p: {j["id"]: j["q2"] for j in map(json.loads, open(p, encoding="utf-8"))}  # noqa: E731
    jueces = {"gemini_D35": {r["id"]: r["q2"] for r in AD.leer(LD / "llm" / "etiquetas_D_LLM.csv")},
              "local_D39": jsonl(D / "articulo_v5a" / "d39_juez_local" / "respuestas_validacion.jsonl"),
              "claude_D40": jsonl(D / "articulo_v5a" / "d40_juez_claude" / "validacion_raw.jsonl")}
    decision = {"gemini_D35": "válido (D35)", "local_D39": "no válido, no se aplicó (D39)", "claude_D40": "válido, se aplicó (D40)"}
    out = {"nota": "Las decisiones registradas (D35, D39, D40) se tomaron con la referencia original del 26/11; ninguna cambia por la v2 (D41).",
           "regla_D35": "kappa(q2, juez vs autores) >= 0.6, estimación puntual"}
    for nombre, archivo in (("original", "adjudicacion_D.csv"), ("v2", "adjudicacion_D_v2.csv")):
        ref = referencia(archivo)
        filas = [clave[i] for i in ids]
        o = {"I4": {"total": AD.proporciones(filas, ref), **{b: AD.proporciones([c for c in filas if c["brazo"] == b], ref) for b in ("G1", "G2")}},
             "q1_si": sum(ref[i]["q1"] == "Sí" for i in ids), "jueces": {}}
        for j, et in jueces.items():
            cc = [i for i in ids if i in et and ref[i]["q2"]]
            a = AD.acuerdo([et[i] for i in cc], [ref[i]["q2"] for i in cc])
            o["jueces"][j] = {"n": len(cc), "kappa": a["kappa"], "kappa_ic95": a["kappa_ic95"], "acuerdo_observado": a["acuerdo_observado"],
                              "cumple_regla_D35": a["kappa"] is not None and a["kappa"] >= AD.UMBRAL_LLM, "decision_registrada": decision[j]}
        out[nombre] = o
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    tau = json.loads((D / "nli_v5" / "validacion" / "resultados.json").read_text(encoding="utf-8"))["I4|principal"]["tau"]
    casos, aud = auditoria()
    with R.datos.abrir_conexion() as conn:
        validos = {}
        for par in R._pares.todos():
            for b in ("G1", "G2"):
                dc = R.datos.DatosCampana(conn, par["campaign_g1" if b == "G1" else "campaign_g2"], b, par["par"])
                validos[(par["par"], b)] = sum(1 for t in range(1, 1401) if dc.turnos.get(t) and R.turno_valido(dc.turnos[t]))
    ex_no = {(c["par"], c["brazo"], c["pnj"]) for c in casos if c["P1_final"] == "no"}
    ex_nd = {(c["par"], c["brazo"], c["pnj"]) for c in casos if c["P1_final"] in ("no", "dudoso")}
    res = {"estatus": "exploratorio (D39 fase 2 y D41), posterior a ver los datos", "tau": tau, "auditoria": aud,
           "I4": {"sin_exclusion_reproduce_tabla4": contrastes(set(), tau, validos),
                  "excluye_P1_no": contrastes(ex_no, tau, validos),
                  "excluye_P1_no_y_dudoso": contrastes(ex_nd, tau, validos),
                  "advertencia": ADVERTENCIA},
           "D41_lote_D": lote_D()}
    SAL.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print("escrito", SAL)


if __name__ == "__main__":
    main()
