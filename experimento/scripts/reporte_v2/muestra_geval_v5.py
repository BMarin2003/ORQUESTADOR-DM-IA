"""
Muestra S1 de G-Eval (I1, I2) del plan v5 (§3): 20 turnos válidos por bloque de 200 turnos y por campaña
(20 × 7 × 54 = 7 560), con la semilla S1 = 744834978 (sufijada por par, brazo y bloque para que cada estrato sea
reproducible por separado). Se excluye el turno 1 de cada campaña, porque el juez necesita el turno anterior del DM.
Cada turno lleva su partición de validación (desarrollo o prueba) para I1 e I2 con las semillas S2 del plan
(1007565674 y 251796873) y la misma regla de hash que I3, I4 e I8.
Salida: datos/datos_v2/geval_v5/muestra_S1.csv. No llama a ningún modelo.
Uso: PYTHONUTF8=1 <venv>/python experimento/scripts/reporte_v2/muestra_geval_v5.py
"""
import csv, hashlib, random, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
for p in (AQUI, AQUI.parent / "instrumentos", AQUI.parent / "sensibilidad", AQUI.parent):
    sys.path.insert(0, str(p))
import recalcular_persona2 as R          # noqa: E402

S1 = 744834978
S2 = {"I1": 1007565674, "I2": 251796873}
POR_BLOQUE = 20
SALIDA = R.RAIZ / "datos" / "datos_v2" / "geval_v5"


def particion(seed, cid, t):
    return "desarrollo" if int(hashlib.sha256(f"{seed}|{cid}|{t}".encode()).hexdigest()[:8], 16) % 2 == 0 else "prueba"


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    filas = []
    with R.datos.abrir_conexion() as conn:
        for p in R._pares.todos():
            for brazo in ("G1", "G2"):
                cid = p["campaign_g1" if brazo == "G1" else "campaign_g2"]
                dc = R.datos.DatosCampana(conn, cid, brazo, p["par"])
                for b in range(1, 8):
                    a, z = 1 + 200 * (b - 1), 200 * b
                    ts = [t for t in range(max(a, 2), z + 1) if dc.turnos.get(t) and R.turno_valido(dc.turnos[t])
                          and dc.turnos.get(t - 1)]
                    sel = sorted(random.Random(f"{S1}|{p['par']}|{brazo}|{b}").sample(ts, POR_BLOQUE))
                    for t in sel:
                        filas.append({"par": p["par"], "brazo": brazo, "campaign_id": str(cid), "bloque": b, "turn_id": t,
                                      "particion_I1": particion(S2["I1"], str(cid), t), "particion_I2": particion(S2["I2"], str(cid), t)})
    SALIDA.mkdir(parents=True, exist_ok=True)
    with open(SALIDA / "muestra_S1.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    print(len(filas), "turnos |", sum(x["particion_I1"] == "prueba" for x in filas), "de prueba para I1")


if __name__ == "__main__":
    main()
