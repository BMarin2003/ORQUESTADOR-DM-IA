"""
Medición NLI de I3 e I4 (plan v5). Modos:
  --auditoria N : N turnos al azar (semilla S2 de I4) de la partición de DESARROLLO, imprime los pares con mayor P(contradicción)
                  para revisar plantillas antes de congelar. No escribe resultados.
  --contar      : cuenta los pares premisa-oración por instrumento en las 54 campañas (sin modelo).
  --corpus      : puntúa todos los pares de los turnos 1-1400 con --inst (I3|I4) y --modelo (principal|secundario).
                  Escribe datos/datos_v2/nli_v5/corpus/<inst>_<modelo>/parNN_G?.csv (una fila por par, con la
                  probabilidad de contradicción; el umbral se aplica después, así el multiverso de τ no exige recalcular).
                  Reanudable: salta los archivos ya escritos salvo --forzar.
Uso: PYTHONUTF8=1 <venv>/python experimento/scripts/reporte_v2/medir_nli_v5.py --auditoria 40
"""
import argparse, hashlib, random, sys, time
from pathlib import Path
AQUI = Path(__file__).resolve().parent
for p in (AQUI, AQUI.parent / "instrumentos", AQUI.parent / "sensibilidad", AQUI.parent):
    sys.path.insert(0, str(p))
import recalcular_persona2 as R          # noqa: E402
import premisas_v5 as PV                 # noqa: E402
import nli_v5                            # noqa: E402

SEMILLA_S2 = {"I3": 4031572431, "I4": 1299512753}


def particion(seed, cid, t):
    """'desarrollo' o 'prueba' para el turno t de la campaña cid, de forma determinista (hash sembrado)."""
    h = hashlib.sha256(f"{seed}|{cid}|{t}".encode()).hexdigest()
    return "desarrollo" if int(h[:8], 16) % 2 == 0 else "prueba"


def auditoria(n):
    random.seed(SEMILLA_S2["I4"])
    nli = nli_v5.NLI("principal")
    print("modelo:", nli.id)
    todos = []
    with R.datos.abrir_conexion() as conn:
        pares = R._pares.todos()
        for p in random.sample(pares, 6):
            for brazo in ("G1", "G2"):
                cid = p["campaign_g1" if brazo == "G1" else "campaign_g2"]
                dc = R.datos.DatosCampana(conn, cid, brazo, p["par"])
                est = PV.EstadoCampana(conn, cid)
                ts = [t for t in range(2, 1401) if particion(SEMILLA_S2["I4"], cid, t) == "desarrollo" and dc.turnos.get(t) and R.turno_valido(dc.turnos[t])]
                for t in random.sample(ts, max(1, n // 12)):
                    texto = R.normalizar_turno(dc.turnos[t]["dm_output"], brazo)
                    for inst, prem in (("I3", est.premisas_perfil(t)), ("I4", est.premisas_estado(t))):
                        for x in PV.pares_turno(prem, texto):
                            x.update(inst=inst, par=p["par"], brazo=brazo, t=t)
                            todos.append(x)
    t0 = time.time()
    probs = nli.p_contradiccion([(x["premisa"], x["oracion"]) for x in todos])
    for x, pr in zip(todos, probs):
        x["p"] = pr
    print(f"{len(todos)} pares en {time.time() - t0:.1f} s")
    for inst in ("I3", "I4"):
        sub = sorted([x for x in todos if x["inst"] == inst], key=lambda x: -x["p"])
        print(f"\n== {inst}: {len(sub)} pares; >=0.5: {sum(x['p'] >= .5 for x in sub)}")
        for x in sub[:12]:
            print(f"  p={x['p']:.2f} [{x['tipo']}] par{x['par']} {x['brazo']} t{x['t']}\n     PREMISA: {x['premisa'][:140]}\n     ORACIÓN: {x['oracion'][:200]}"
                  + (f"\n     EVIDENCIA DEL EXTRACTOR: {x['evidencia'][:120]}" if x.get("evidencia") else ""))


def _pares_campana(conn, par, brazo, inst):
    cid = par["campaign_g1" if brazo == "G1" else "campaign_g2"]
    dc = R.datos.DatosCampana(conn, cid, brazo, par["par"])
    est = PV.EstadoCampana(conn, cid)
    filas = []
    for t in range(1, 1401):
        f = dc.turnos.get(t)
        if not f or not R.turno_valido(f):
            continue
        texto = R.normalizar_turno(f["dm_output"], brazo)
        prem = est.premisas_perfil(t) if inst == "I3" else est.premisas_estado(t)
        if not prem:
            continue
        ors = PV.oraciones(texto)
        for i, o in enumerate(ors):
            op = PV.plano(o)
            for clave, pats, tipo, pr, ev in prem:
                if PV.menciona(o, op, pats):
                    filas.append({"turn_id": t, "oracion_i": i, "entidad": str(clave[1]), "tipo": tipo, "premisa": pr,
                                  "oracion": o, "evidencia": ev or "",
                                  "particion": particion(SEMILLA_S2[inst], cid, t)})
    return filas


def contar():
    with R.datos.abrir_conexion() as conn:
        tot = {"I3": 0, "I4": 0}
        for par in R._pares.todos():
            for brazo in ("G1", "G2"):
                for inst in tot:
                    tot[inst] += len(_pares_campana(conn, par, brazo, inst))
            print(par["par"], tot, flush=True)


def corpus(inst, cual, forzar=False):
    import csv
    salida = AQUI.parents[2] / "datos" / "datos_v2" / "nli_v5" / "corpus" / f"{inst}_{cual}"
    salida.mkdir(parents=True, exist_ok=True)
    nli = nli_v5.NLI(cual)
    (salida / "modelo.txt").write_text(nli.id + "\n", encoding="utf-8")
    with R.datos.abrir_conexion() as conn:
        for par in R._pares.todos():
            for brazo in ("G1", "G2"):
                dest = salida / f"par{par['par']}_{brazo}.csv"
                if dest.exists() and not forzar:
                    continue
                t0 = time.time()
                filas = _pares_campana(conn, par, brazo, inst)
                for x, p in zip(filas, nli.p_contradiccion([(x["premisa"], x["oracion"]) for x in filas])):
                    x["p_contradiccion"] = round(p, 6)
                tmp = dest.with_suffix(".tmp")
                with open(tmp, "w", encoding="utf-8", newline="") as f:
                    w = csv.DictWriter(f, fieldnames=["turn_id", "oracion_i", "entidad", "tipo", "premisa", "oracion",
                                                      "evidencia", "particion", "p_contradiccion"])
                    w.writeheader()
                    w.writerows(filas)
                tmp.replace(dest)
                print(f"par{par['par']} {brazo}: {len(filas)} pares en {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--auditoria", type=int)
    ap.add_argument("--contar", action="store_true")
    ap.add_argument("--corpus", action="store_true")
    ap.add_argument("--inst", choices=("I3", "I4"))
    ap.add_argument("--modelo", choices=("principal", "secundario"), default="principal")
    ap.add_argument("--forzar", action="store_true")
    a = ap.parse_args()
    if a.contar:
        contar()
    elif a.corpus:
        corpus(a.inst, a.modelo, a.forzar)
    else:
        auditoria(a.auditoria or 40)
