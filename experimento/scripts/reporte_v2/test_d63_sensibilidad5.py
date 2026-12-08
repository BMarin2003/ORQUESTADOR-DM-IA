"""D63: prueba de la sensibilidad 5 con las medidas del replay re-etiquetadas. Sin red, en un directorio temporal.
Uso: py -m pytest experimento/scripts/reporte_v2/test_d63_sensibilidad5.py -q
"""
import csv, json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import d51_replay_fase3 as R
import d53_analisis_replay as A53
import d61_saliencia as S

filas = list(csv.DictReader(open(R.DIR / "replay" / "medidas.csv", encoding="utf-8")))
pres_b = {(f["brazo"], f["par"], int(f["turn_id"])): f["objetivo_en_presentes"] for f in filas if f["condicion"] == "b"}
MAPA = {"a": ["b1"], "b": ["b2", "b4"], "c": ["b3"]}


def escribir(d, presencia):
    out = []
    for f in filas:
        for c in MAPA[f["condicion"]]:
            g = dict(f, condicion=c, uid=f["uid"] + "|" + c)
            g["objetivo_en_presentes"] = presencia(g)
            out.append(g)
    d.mkdir(parents=True, exist_ok=True)
    with open(d / "medidas.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    return out


def test_sensibilidad_5():
    tmp = Path(tempfile.mkdtemp())
    # 1) todos presentes: la sensibilidad 5 es idéntica al análisis principal
    escribir(tmp / "todos", lambda g: "1")
    r = S.analizar(tmp / "todos")
    s5 = r["sensibilidad"]["solo_objetivo_en_presentes"]
    assert s5["turnos_fuera"] == {}, s5["turnos_fuera"]
    assert s5["confirmatoria_B"] == r["confirmatoria_B"] and s5["secundaria_A"] == r["secundaria_A"]
    # 2) presencia de (b) del replay copiada a las cuatro: quedan fuera exactamente esos turnos
    escribir(tmp / "b", lambda g: pres_b[(g["brazo"], g["par"], int(g["turn_id"]))])
    r = S.analizar(tmp / "b")
    s5 = r["sensibilidad"]["solo_objetivo_en_presentes"]
    ausentes = {k for k, v in pres_b.items() if v == "0"}
    esperado = {}
    for b, _, _ in ausentes:
        esperado[A53.BRAZOS[b]] = esperado.get(A53.BRAZOS[b], 0) + 1
    assert s5["turnos_fuera"] == esperado, (s5["turnos_fuera"], esperado)
    todas = A53.leer(tmp / "b" / "medidas.csv")
    compl, _ = A53.completos(todas, k_min=S.K)
    manual = S.principal([f for f in compl if (f["brazo"], f["par"], int(f["turn_id"])) not in ausentes])
    assert s5["confirmatoria_B"] == manual["confirmatoria_B"] and s5["secundaria_A"] == manual["secundaria_A"]
    assert s5["confirmatoria_B"] != r["confirmatoria_B"]
    print(json.dumps({"turnos_fuera": s5["turnos_fuera"],
                            "MA_b3-b1_principal": r["confirmatoria_B"]["MA|b3-b1"]["HL"],
                            "MA_b3-b1_sens5": s5["confirmatoria_B"]["MA|b3-b1"]["HL"],
                            "SC_b3-b1_principal": r["confirmatoria_B"]["SC|b3-b1"]["HL"],
                            "SC_b3-b1_sens5": s5["confirmatoria_B"]["SC|b3-b1"]["HL"]}, ensure_ascii=False))
