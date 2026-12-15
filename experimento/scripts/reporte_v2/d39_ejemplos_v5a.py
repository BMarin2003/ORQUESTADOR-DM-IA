"""D39 (R12): ejemplos para el apéndice de la v15. Solo SELECT.
  (a) primer turno de G1 y de G2 del mismo par (par 07, el primero con bitácora completa), texto normalizado;
  (b) una oración elegible de I4 de G1 en los pares 11 y 13, elegida al azar con semilla 20261128, con su premisa
      y la probabilidad de contradicción.
-> datos/datos_v2/articulo_v5a/d39_ejemplos.json
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d39_ejemplos_v5a.py
"""
import csv, json, random, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
for _p in (AQUI, AQUI.parent / "instrumentos", AQUI.parent / "sensibilidad", AQUI.parent):
    sys.path.insert(0, str(_p))
import recalcular_persona2 as R          # noqa: E402

RAIZ = AQUI.parents[2]
D = RAIZ / "datos" / "datos_v2"


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    par = {p["par"]: p for p in R._pares.todos()}
    res = {"primer_turno_par07": {}, "oraciones_G1": {}}
    with R.datos.abrir_conexion() as conn:
        for b in ("G1", "G2"):
            dc = R.datos.DatosCampana(conn, par["07"]["campaign_g1" if b == "G1" else "campaign_g2"], b, "07")
            f = dc.turnos[1]
            res["primer_turno_par07"][b] = {"accion": R.jugador(f["player_buffer"] or []), "narracion": R.normalizar_turno(f["dm_output"], b)}
    rnd = random.Random(20261128)
    for p in ("11", "13"):
        filas = list(csv.DictReader(open(D / "nli_v5" / "corpus" / "I4_principal" / f"par{p}_G1.csv", encoding="utf-8")))
        r = rnd.choice(filas)
        res["oraciones_G1"][p] = {k: r[k] for k in ("turn_id", "premisa", "oracion", "p_contradiccion")}
    (D / "articulo_v5a" / "d39_ejemplos.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
