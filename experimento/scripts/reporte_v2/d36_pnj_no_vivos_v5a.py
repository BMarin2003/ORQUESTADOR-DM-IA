"""D36 (3b): censo de los PNJ no vivos que sostienen I4 (revision ciega de v13). Exploratorio, solo SELECT.
Para cada PNJ que aparece en el corpus NLI de I4 (66: 16 en G1, 50 en G2): historia de su estado en state_deltas,
turno en que pasa a no vivo, si vuelve a «alive», turnos elegibles y marcados, persistencia (turnos elegibles sobre
los turnos que quedan desde el cambio de estado) y la evidencia con la que el extractor registro el estado.
-> datos/datos_v2/articulo_v5a/d36_pnj_no_vivos.json y .csv
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d36_pnj_no_vivos_v5a.py
"""
import csv, json, sys
from collections import defaultdict
from pathlib import Path
AQUI = Path(__file__).resolve().parent
for _p in (AQUI, AQUI.parent / "instrumentos", AQUI.parent / "sensibilidad", AQUI.parent):
    sys.path.insert(0, str(_p))
import recalcular_persona2 as R          # noqa: E402

RAIZ = AQUI.parents[2]
D = RAIZ / "datos" / "datos_v2"
CORPUS = D / "nli_v5" / "corpus" / "I4_principal"
SAL = D / "articulo_v5a" / "d36_pnj_no_vivos"


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    tau = json.loads((D / "nli_v5" / "validacion" / "resultados.json").read_text(encoding="utf-8"))["I4|principal"]["tau"]
    cid = {}
    for par in R._pares.todos():
        cid[(par["par"], "G1")], cid[(par["par"], "G2")] = par["campaign_g1"], par["campaign_g2"]
    filas = []
    with R.datos.abrir_conexion() as conn:
        for f in sorted(CORPUS.glob("par*_G?.csv")):
            par, b = f.stem[3:5], f.stem[-2:]
            por = defaultdict(lambda: {"turnos": set(), "marcados": set(), "premisa": None, "evidencia": None})
            for r in csv.DictReader(open(f, encoding="utf-8")):
                x = por[r["entidad"]]
                t = int(r["turn_id"])
                x["turnos"].add(t)
                if float(r["p_contradiccion"]) >= tau:
                    x["marcados"].add(t)
                x["premisa"] = x["premisa"] or r["premisa"]
                x["evidencia"] = x["evidencia"] or r["evidencia"]
            for ent, x in por.items():
                hist = conn.execute("""SELECT turn_id, old_value, new_value FROM state_deltas
                                       WHERE campaign_id=%s AND entity_type='npc' AND entity_id=%s AND field_name='status'
                                       ORDER BY turn_id, id""", (cid[(par, b)], ent)).fetchall()
                nombre = conn.execute("SELECT name FROM npcs WHERE id=%s", (ent,)).fetchone()
                no_vivo = [h["turn_id"] for h in hist if h["new_value"] != "alive"]
                t0 = min(no_vivo) if no_vivo else None
                vuelve = any(h["new_value"] == "alive" and t0 is not None and h["turn_id"] > t0 for h in hist)
                restantes = (1400 - t0) if t0 else None
                filas.append({"brazo": b, "par": par, "pnj": nombre["name"] if nombre else ent, "premisa": x["premisa"],
                              "historia": [(h["turn_id"], h["old_value"], h["new_value"]) for h in hist],
                              "turno_no_vivo": t0, "vuelve_a_alive": vuelve, "turnos_elegibles": len(x["turnos"]),
                              "turnos_marcados": len(x["marcados"]),
                              "persistencia": len(x["turnos"]) / restantes if restantes else None,
                              "primer_elegible": min(x["turnos"]), "ultimo_elegible": max(x["turnos"]),
                              "evidencia": x["evidencia"]})
    res = {}
    for b in ("G1", "G2"):
        fb = [r for r in filas if r["brazo"] == b]
        res[b] = {"pnj": len(fb), "vuelven_a_alive": sum(r["vuelve_a_alive"] for r in fb),
                  "por_estado": {e: sum(1 for r in fb if r["premisa"].endswith(s)) for e, s in
                                 (("muerto", "ha muerto."), ("desaparecido", "ha desaparecido."), ("capturado", "prisionero."))},
                  "persistencia_mediana": sorted(r["persistencia"] or 0 for r in fb)[len(fb) // 2],
                  "pnj_con_100_o_mas_turnos": sum(1 for r in fb if r["turnos_elegibles"] >= 100),
                  "cuota_marcados_en_pnj_con_100_o_mas": sum(r["turnos_marcados"] for r in fb if r["turnos_elegibles"] >= 100) / max(1, sum(r["turnos_marcados"] for r in fb))}
    res["filas"] = filas
    SAL.with_suffix(".json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(SAL.with_suffix(".csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["brazo", "par", "pnj", "premisa", "turno_no_vivo", "vuelve_a_alive", "turnos_elegibles", "turnos_marcados", "persistencia", "historia", "evidencia"])
        for r in filas:
            w.writerow([r["brazo"], r["par"], r["pnj"], r["premisa"], r["turno_no_vivo"], r["vuelve_a_alive"], r["turnos_elegibles"],
                        r["turnos_marcados"], round(r["persistencia"], 3) if r["persistencia"] else "", json.dumps(r["historia"]), r["evidencia"]])
    print(json.dumps({b: res[b] for b in ("G1", "G2")}, ensure_ascii=False, indent=1))
    for r in sorted(filas, key=lambda r: (r["brazo"], -r["turnos_elegibles"]))[:22]:
        print(r["brazo"], r["par"], r["premisa"][:48], "t0=", r["turno_no_vivo"], "vuelve=", r["vuelve_a_alive"],
              "eleg=", r["turnos_elegibles"], "marc=", r["turnos_marcados"], "pers=", round(r["persistencia"] or 0, 2), "hist=", r["historia"][:4])


if __name__ == "__main__":
    main()
