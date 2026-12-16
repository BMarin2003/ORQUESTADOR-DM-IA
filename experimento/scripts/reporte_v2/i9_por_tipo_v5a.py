"""D30 (exploratorio): I9 desagregado por tipo de premisa, para responder a la revisión (M5: ¿I9 contradice a I4?).
Mismas funciones congeladas de articulo_instr_v5a.py (premisas, emparejamiento anclado de D25, mDeBERTa, tau 0.5).
  --s1        S1 (7 560 turnos): máximo P(contradicción) por tipo de premisa (accion, tirada, estado).
              -> datos/datos_v2/articulo_v5a/valores_S1_I9_por_tipo.csv
  --i4        turnos ELEGIBLES de I4 (todas las campañas): solo premisas de estado (PNJ no vivo), mismo emparejamiento.
              -> datos/datos_v2/articulo_v5a/valores_I4elegibles_I9_estado.csv
  --resumir   agrega como en el análisis congelado (bloque = media de turnos; campaña = media de bloques) y contrasta
              con AC.comparar -> datos/datos_v2/articulo_v5a/i9_por_tipo.json
Reanudable."""
import csv, json, os, sys, time
from collections import defaultdict
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI)); sys.path.insert(0, str(AQUI.parent / "brechas"))
import articulo_instr_v5a as A           # noqa: E402
import analisis_confirmatorio_v5 as AC   # noqa: E402
import nli_v5                            # noqa: E402
import premisas_v5 as PV                 # noqa: E402

S1 = A.DIR / "valores_S1_I9_por_tipo.csv"
EL = A.DIR / "valores_I4elegibles_I9_estado.csv"
OUT = A.DIR / "i9_por_tipo.json"
TIPOS = ("accion", "tirada", "estado")
BLOQUE = lambda t: min(7, (int(t) - 1) // 200 + 1)  # noqa: E731


def max_por_tipo(nli, c, t, narr, solo=None):
    prem = A.premisas(c, t, narr, c.accion(t), c.tiradas(t), False, A.cfg_i9())
    ors = PV.oraciones(narr)
    res = {}
    for tp in TIPOS:
        if solo and tp != solo:
            continue
        pares = []
        for tpp, p, ancla in prem:
            if tpp != tp:
                continue
            for o in ors:
                op = PV.plano(o)
                if (ancla == "segunda" and A._RE_SEGUNDA.search(op)) or (ancla != "segunda" and PV.menciona(o, op, ancla)):
                    pares.append((p, o))
        res[tp] = max(nli.p_contradiccion(pares)) if pares else None
    return res


def correr(salida, turnos, solo=None):
    hechos = {(r["par"], r["brazo"], r["turn_id"]) for r in csv.DictReader(open(salida, encoding="utf-8"))} if salida.exists() else set()
    nuevo = not salida.exists()
    nli = nli_v5.NLI("principal", hilos=os.cpu_count() or 8)
    cols = ["par", "brazo", "bloque", "turn_id"] + [f"max_{t}" for t in TIPOS if not solo or t == solo]
    t0, n = time.time(), 0
    with A.R.datos.abrir_conexion() as conn, open(salida, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        if nuevo:
            w.writeheader()
        for par, brazo, t in turnos:
            if (par, brazo, str(t)) in hechos:
                continue
            c = A.camp(conn, par, brazo)
            m = max_por_tipo(nli, c, t, c.narr(t), solo)
            fila = {"par": par, "brazo": brazo, "bloque": BLOQUE(t), "turn_id": t}
            fila.update({f"max_{k}": ("" if v is None else round(v, 6)) for k, v in m.items()})
            w.writerow(fila); f.flush(); n += 1
            if n % 200 == 0:
                print(f"{n + len(hechos)}/{len(turnos)} | {n / (time.time() - t0):.2f} turnos/s", flush=True)


def turnos_s1():
    return [(x["par"], x["brazo"], int(x["turn_id"])) for x in
            csv.DictReader(open(A.RAIZ / "datos" / "datos_v2" / "geval_v5" / "muestra_S1.csv", encoding="utf-8"))]


def turnos_i4():
    """Turnos elegibles de I4: los que tienen al menos un par (premisa de estado, oración) en el corpus de I4."""
    base = A.RAIZ / "datos" / "datos_v2" / "nli_v5" / "corpus" / "I4_principal"
    out = set()
    for f in sorted(base.glob("par*_G*.csv")):
        par, brazo = f.stem[3:5], f.stem[-2:]
        for r in csv.DictReader(open(f, encoding="utf-8")):
            out.add((par, brazo, int(r["turn_id"])))
    return sorted(out)


def resumir():
    tau = json.loads((A.DIR / "tau_I9.json").read_text(encoding="utf-8"))["tau"]
    out = {"tau": tau}
    for nombre, ruta, tipos in (("S1", S1, TIPOS), ("I4_elegibles", EL, ("estado",))):
        filas = list(csv.DictReader(open(ruta, encoding="utf-8")))
        out[nombre] = {"turnos": len(filas)}
        for tp in tipos:
            por = defaultdict(lambda: defaultdict(list))
            con = 0
            for r in filas:
                v = r.get(f"max_{tp}", "")
                if v == "":
                    continue
                con += 1
                por[(r["par"], r["brazo"])][r["bloque"]].append(int(float(v) >= tau))
            d = defaultdict(dict)
            for k, bl in por.items():
                ms = {b: sum(x) / len(x) for b, x in bl.items()}
                d[k].update(ms); d[k]["campana"] = sum(ms.values()) / len(ms)
            out[nombre][tp] = {"turnos_con_premisa": con, "contraste": AC.comparar(d, "menor") if d else None,
                               "tasa_global_G1": _tasa(filas, tp, "G1", tau), "tasa_global_G2": _tasa(filas, tp, "G2", tau)}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1, default=float))


def _tasa(filas, tp, b, tau):
    v = [float(r[f"max_{tp}"]) >= tau for r in filas if r["brazo"] == b and r.get(f"max_{tp}", "") != ""]
    return [sum(v), len(v)]


if __name__ == "__main__":
    if "--s1" in sys.argv:
        correr(S1, turnos_s1())
    elif "--i4" in sys.argv:
        correr(EL, turnos_i4(), solo="estado")
    else:
        resumir()
