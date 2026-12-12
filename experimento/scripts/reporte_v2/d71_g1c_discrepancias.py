"""D71, exploratorio POST HOC: en G1, condición (c), los ítems de la Parte C donde la mayoría humana (5 anotadores) y
Gemini dan una etiqueta distinta en la pregunta 2. Lista sin interpretar.
Uso: py -X utf8 d71_g1c_discrepancias.py  ->  datos/datos_v2/anotacion_ciega/d71_g1c_discrepancias.csv
"""
import csv, json, re
from collections import Counter

import d62_juez_tercera_familia as J
import d65_anotacion_ciega as D

ORACION = re.compile(r"⟦(.*?)⟧", re.S)


def main():
    clave = {r["id"]: r for r in csv.DictReader(open(D.DIR / "clave_E.csv", encoding="utf-8"))}
    items = {it["id"]: it for it in json.load(open(D.DIR / "items_E.json", encoding="utf-8"))}
    resp = D.leer_respuestas()
    gem = J.leer_q2(J.GEMINI["replay"], "q2")
    ids = sorted(i for i, k in clave.items() if k["tipo"] == "muestra" and k["brazo"] == "G1" and k["condicion"] == "c")
    filas = []
    for i in ids:
        votos = [resp[c][i]["q2"] for c in D.CODIGOS]
        may, g = D.mayoria(votos), gem.get(clave[i]["item_juez"])
        if may != g:
            m = ORACION.search(items[i]["turno"])
            filas.append({"id": i, "pnj": items[i]["pnj"], "hecho": items[i]["hecho"],
                          "oracion": " ".join(m.group(1).split()) if m else "",
                          **{c: v for c, v in zip(D.CODIGOS, votos)}, "mayoria": may, "gemini": g})
    p = D.DIR / "d71_g1c_discrepancias.csv"
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "pnj", "hecho", "oracion", *D.CODIGOS, "mayoria", "gemini"])
        w.writeheader()
        w.writerows(filas)
    print(json.dumps({"items_G1_c": len(ids), "discrepantes": len(filas),
                      "por_par_mayoria_gemini": {f"{a} | {b}": n for (a, b), n in Counter((r["mayoria"], r["gemini"]) for r in filas).most_common()},
                      "salida": str(p)}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
