"""Rama del multiverso del addendum (§5): I9 con el NLI secundario (XLM-R-large-xnli, commit b227ee8; nli_v5 «secundario»)
en lugar de mDeBERTa. Todo lo demás es idéntico: misma muestra S1, misma fuente congelada (cfg_i9 de D25), mismo tau (0.5),
mismas funciones (se importan de articulo_instr_v5a.py, congelado). I9 es exploratorio: esta rama no tiene valor decisorio.
  --medir     -> datos/datos_v2/articulo_v5a/valores_S1_I9_xlmr.csv (reanudable)
  --resumir   -> datos/datos_v2/articulo_v5a/multiverso_I9_xlmr.json (mismo agregado y contraste que el análisis congelado)
"""
import csv, json, os, sys, time
from collections import defaultdict
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI)); sys.path.insert(0, str(AQUI.parent / "brechas"))
import articulo_instr_v5a as A           # noqa: E402
import analisis_confirmatorio_v5 as AC   # noqa: E402
import nli_v5                            # noqa: E402

SAL = A.DIR / "valores_S1_I9_xlmr.csv"
RES = A.DIR / "multiverso_I9_xlmr.json"


def medir():
    tau = json.loads((A.DIR / "tau_I9.json").read_text(encoding="utf-8"))["tau"]
    filas = list(csv.DictReader(open(A.RAIZ / "datos" / "datos_v2" / "geval_v5" / "muestra_S1.csv", encoding="utf-8")))
    hechos = {(r["par"], r["brazo"], r["turn_id"]) for r in csv.DictReader(open(SAL, encoding="utf-8"))} if SAL.exists() else set()
    nuevo = not SAL.exists()
    nli = nli_v5.NLI("secundario", hilos=os.cpu_count() or 8)
    t0, n = time.time(), 0
    with A.R.datos.abrir_conexion() as conn, open(SAL, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["par", "brazo", "bloque", "turn_id", "i9_max", "i9"])
        if nuevo:
            w.writeheader()
        for x in filas:
            if (x["par"], x["brazo"], x["turn_id"]) in hechos:
                continue
            c, t = A.camp(conn, x["par"], x["brazo"]), int(x["turn_id"])
            m = A.i9_turno(nli, c, t, dict(narr=c.narr(t), accion=c.accion(t), tiradas=c.tiradas(t), invertir=False), A.cfg_i9())
            w.writerow({"par": x["par"], "brazo": x["brazo"], "bloque": x["bloque"], "turn_id": t,
                        "i9_max": round(m, 6), "i9": int(m >= tau)})
            f.flush()
            n += 1
            if n % 100 == 0:
                print(f"{n + len(hechos)}/{len(filas)} | {n / (time.time() - t0):.2f} turnos/s", flush=True)


def resumir():
    filas = list(csv.DictReader(open(SAL, encoding="utf-8")))
    assert len(filas) == 7560, f"S1 incompleto: {len(filas)}/7560"
    por = defaultdict(lambda: defaultdict(list))
    for r in filas:
        por[(r["par"], r["brazo"])][r["bloque"]].append(int(r["i9"]))
    d = defaultdict(dict)
    for k, bl in por.items():
        medias = {b: sum(v) / len(v) for b, v in bl.items()}
        d[k].update({str(int(b)): m for b, m in medias.items()})
        d[k]["campana"] = sum(medias.values()) / len(medias)
    res = {"modelo": "XLM-R-large-xnli (nli_v5 secundario)", "tau": 0.5, "I9": AC.comparar(d, "menor")}
    RES.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    medir() if "--medir" in sys.argv else resumir()
