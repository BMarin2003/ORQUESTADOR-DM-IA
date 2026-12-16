"""Correccion de I4 por el error del estado de referencia, por brazo (C4 de la revision ciega TMLR). Exploratorio.
Con las etiquetas ya existentes del lote D (referencia de los autores, adjudicada) y del lote J (juez LLM, valido por la
regla congelada de D35), estima por brazo, ponderando cada celda estado x marca por su tamano en la poblacion de pares
oracion-PNJ de la particion de prueba del corpus de I4:
  - exactitud del estado: P(q1 = Si);
  - tasa de contradiccion real entre pares elegibles: P(q1 = Si y q2 = Si);
  - la misma tasa solo entre marcados y solo entre no marcados (precision y omision condicionadas al estado correcto).
«No se puede saber» cuenta como No. IC 95% por bootstrap de items dentro de cada celda (2000 replicas, semilla 20261124).
-> lote_D/correccion_extractor_D37.json
Uso: $env:PYTHONUTF8="1"; py datos/validacion_v2/correccion_extractor_D37.py
"""
import csv, json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
CORPUS = RAIZ / "datos" / "datos_v2" / "nli_v5" / "corpus" / "I4_principal"
LD = AQUI / "lote_D"
EST = {"ha muerto.": "muerto", "ha desaparecido.": "desaparecido", "prisionero.": "capturado"}


def leer(p):
    return list(csv.DictReader(open(p, encoding="utf-8-sig")))


def estado(premisa):
    for s, e in EST.items():
        if premisa.endswith(s):
            return e
    raise ValueError(premisa)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    tau = json.loads((RAIZ / "datos" / "datos_v2" / "nli_v5" / "validacion" / "resultados.json").read_text(encoding="utf-8"))["I4|principal"]["tau"]
    pob = defaultdict(int)
    for f in sorted(CORPUS.glob("par*_G?.csv")):
        b = f.stem[-2:]
        for r in csv.DictReader(open(f, encoding="utf-8")):
            if r["particion"] == "prueba":
                pob[(b, estado(r["premisa"]), float(r["p_contradiccion"]) >= tau)] += 1
    clave = {r["id"]: r for r in leer(LD / "clave_D.csv")}
    # referencia de los autores (lote D)
    a1 = {r["id"]: r for r in leer(AQUI / "respuestas" / "lote_D" / "etiquetas_D_A1.csv")}
    a2 = {r["id"]: r for r in leer(AQUI / "respuestas" / "lote_D" / "etiquetas_D_A2.csv")}
    adj = {r["id"]: r for r in leer(LD / "adjudicacion_D.csv")}
    refD = {}
    for i, c in clave.items():
        if c["lote"] == "D" and c["estrato"] != "control" and i in a1 and i in a2:
            refD[i] = {q: (a1[i][q] if a1[i][q] == a2[i][q] else adj[i][q]) for q in ("q1", "q2")}
    juez = {r["id"]: r for r in leer(LD / "llm" / "etiquetas_J_LLM.csv")}
    refJ = {i: {"q1": r["q1"], "q2": r["q2"]} for i, r in juez.items() if i in clave and clave[i]["estrato"] != "control"}
    rng = np.random.default_rng(20261124)
    res = {"tau": tau, "poblacion_prueba": {f"{b}|{e}|{'marcado' if m else 'no_marcado'}": n for (b, e, m), n in sorted(pob.items())}}
    for nombre, ref in (("lote_D_autores", refD), ("lote_J_juez", refJ)):
        celdas = defaultdict(list)
        for i, r in ref.items():
            c = clave[i]
            celdas[(c["brazo"], c["estado"], c["marcado"] == "True")].append((r["q1"] == "Sí", r["q1"] == "Sí" and r["q2"] == "Sí"))
        out = {"items": len(ref)}
        for b in ("G1", "G2"):
            def estimar(cel, filtro=None):
                ks = [k for k in cel if k[0] == b and (filtro is None or k[2] == filtro)]
                w = np.array([pob[k] for k in ks], float)
                if w.sum() == 0:
                    return None
                w = w / w.sum()
                q1 = sum(wi * np.mean([x[0] for x in cel[k]]) for wi, k in zip(w, ks))
                ct = sum(wi * np.mean([x[1] for x in cel[k]]) for wi, k in zip(w, ks))
                return q1, ct
            sin = [k for k in pob if k[0] == b and k not in celdas]
            base = {"exactitud_estado": None}
            for etiqueta, filtro in (("todos", None), ("marcados", True), ("no_marcados", False)):
                e = estimar(celdas, filtro)
                bs = []
                for _ in range(2000):
                    cb = {k: [v[j] for j in rng.integers(0, len(v), len(v))] for k, v in celdas.items()}
                    x = estimar(cb, filtro)
                    if x:
                        bs.append(x)
                bs = np.array(bs)
                base[etiqueta] = {"P_estado_correcto": float(e[0]), "P_contradiccion_real": float(e[1]),
                                  "ic95_estado": [float(v) for v in np.percentile(bs[:, 0], [2.5, 97.5])],
                                  "ic95_contradiccion": [float(v) for v in np.percentile(bs[:, 1], [2.5, 97.5])]}
            base["celdas_sin_muestra"] = [f"{e}|{m}" for _, e, m in sin]
            base["n_por_celda"] = {f"{e}|{'marcado' if m else 'no_marcado'}": len(v) for (bb, e, m), v in sorted(celdas.items()) if bb == b}
            out[b] = base
        res[nombre] = out
    (LD / "correccion_extractor_D37.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for nombre in ("lote_D_autores", "lote_J_juez"):
        for b in ("G1", "G2"):
            t = res[nombre][b]
            print(nombre, b, {k: (round(t[k]["P_estado_correcto"], 3), [round(v, 2) for v in t[k]["ic95_estado"]],
                                  round(t[k]["P_contradiccion_real"], 3), [round(v, 2) for v in t[k]["ic95_contradiccion"]])
                              for k in ("todos", "marcados", "no_marcados")}, "sin muestra:", t["celdas_sin_muestra"])


if __name__ == "__main__":
    main()
