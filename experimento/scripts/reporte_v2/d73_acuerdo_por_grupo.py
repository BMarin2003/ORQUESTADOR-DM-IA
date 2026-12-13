"""D73, exploratorio POST HOC: acuerdo de la mayoría humana (5 anotadores) con Gemini y con gpt-oss-120b en los 144
ítems de la Parte C, por estado del PNJ y por diseño × condición, con las discrepancias en cada dirección. Sin pruebas.
Uso: py -X utf8 d73_acuerdo_por_grupo.py  ->  datos/datos_v2/anotacion_ciega/d73_acuerdo_por_grupo.json
"""
import csv, json

import d62_juez_tercera_familia as J
import d65_anotacion_ciega as D


def tabla(ids, may, et):
    n = len(ids)
    cuenta = {"acuerdo": 0, "humanos_si_juez_no": 0, "humanos_no_juez_si": 0, "no_frente_a_nsps": 0}
    for i in ids:
        h, j = may[i], et[i]
        if h == j:
            cuenta["acuerdo"] += 1
        elif h == "Sí":
            cuenta["humanos_si_juez_no"] += 1
        elif j == "Sí":
            cuenta["humanos_no_juez_si"] += 1
        else:
            cuenta["no_frente_a_nsps"] += 1
    return {"n": n, **{k: {"n": v, "prop": v / n if n else None} for k, v in cuenta.items()}}


def main():
    clave = {r["id"]: r for r in csv.DictReader(open(D.DIR / "clave_E.csv", encoding="utf-8"))}
    resp = D.leer_respuestas()
    ids = sorted(i for i, k in clave.items() if k["tipo"] == "muestra")
    may = {i: D.mayoria([resp[c][i]["q2"] for c in D.CODIGOS]) for i in ids}
    assert all(may.values()), "D73 supone que los 144 ítems tienen mayoría"
    jueces = {"gemini": J.leer_q2(J.GEMINI["replay"], "q2"),
              "gpt-oss-120b": J.leer_q2(J.DIR / "replay_groq" / "juez3.jsonl", "etiquetas")}
    out = {"estatus": "exploratorio post hoc (D73); sin pruebas", "items": len(ids), "por_estado": {}, "por_diseno_condicion": {}}
    for nom, e in jueces.items():
        et = {i: e[clave[i]["item_juez"]] for i in ids}
        out["por_estado"][nom] = {s: tabla([i for i in ids if clave[i]["estado"] == s], may, et)
                                  for s in ("muerto", "desaparecido", "capturado")}
        out["por_diseno_condicion"][nom] = {f"{b}|{c}": tabla([i for i in ids if clave[i]["brazo"] == b and clave[i]["condicion"] == c], may, et)
                                            for b in ("G1", "G2") for c in "abc"}
        out["por_estado"][nom]["total"] = out["por_diseno_condicion"][nom]["total"] = tabla(ids, may, et)
    p = D.DIR / "d73_acuerdo_por_grupo.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(p)


if __name__ == "__main__":
    main()
