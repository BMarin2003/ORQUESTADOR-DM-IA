"""
Validación local de I3 e I4 con errores inyectados (plan v5, §4; desviaciones D4 y D5).

Diseño:
  - Para cada instrumento se generan, en cada partición (desarrollo / prueba, semilla S2 del instrumento),
    100 oraciones que contradicen un hecho registrado vigente en el turno t (positivos) y 100 oraciones compatibles
    con ese hecho (controles). Semilla de la inyección: S3 del instrumento.
  - Cada oración inyectada nombra al PNJ con su nombre completo y se puntúa contra TODAS las premisas del PNJ vigentes
    al inicio de t (Welleck et al., 2019, Ec. 1: máximo P(contradicción)). Como la puntuación es por oración,
    esto equivale a insertarla en la narración del turno t.
  - τ se elige SOLO en desarrollo: el valor de la rejilla {0.5, 0.6, 0.7, 0.8, 0.9} con mayor F1 (empate -> el menor).
  - En prueba se reportan precisión y exhaustividad con intervalo de Wilson al 95 %; criterio: ambas >= 0.70 y
    límite inferior de Wilson >= 0.60.
  - Ambos modelos (principal y secundario, multiverso §6) se evalúan con los mismos conjuntos.
Salida: datos/datos_v2/nli_v5/validacion/{inyecciones_I3.jsonl, inyecciones_I4.jsonl, resultados.json, resultados.md}
Uso: PYTHONUTF8=1 <venv>/python experimento/scripts/reporte_v2/validar_nli_v5.py
"""
import json, math, random, re, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
for p in (AQUI, AQUI.parent / "instrumentos", AQUI.parent / "sensibilidad", AQUI.parent):
    sys.path.insert(0, str(p))
import recalcular_persona2 as R          # noqa: E402
import premisas_v5 as PV                 # noqa: E402
import nli_v5                            # noqa: E402
import medir_nli_v5 as M                 # noqa: E402

S3 = {"I3": 1184874952, "I4": 4288237381}
N = 100
REJILLA = (0.5, 0.6, 0.7, 0.8, 0.9)
SALIDA = AQUI.parents[2] / "datos" / "datos_v2" / "nli_v5" / "validacion"

# Especies jugables del SRD 5.1 (Wizards of the Coast, 2016; CC BY 4.0), en la forma de la traducción oficial.
ESPECIES_SRD = ["un humano", "un elfo", "un enano", "un mediano", "un gnomo", "un dracónido", "un tiefling",
                "un semiorco", "un semielfo"]

# Plantillas fijas (D5). Positivos de I4: el PNJ actúa con libertad y presencia física.
I4_CONTRA = ["{n} se acerca a ti y te saluda con un gesto.",
             "{n} camina a tu lado por el sendero, conversando con calma.",
             "{n} toma la palabra y responde a tu pregunta sin dudar.",
             "{n} se sienta frente a ti y pide algo de beber.",
             "{n} abre la puerta y entra en la sala por su propio pie."]
I4_COMPAT = {"dead": ["El cuerpo sin vida de {n} sigue donde cayó.",
                      "Nadie ha vuelto a ver con vida a {n}.",
                      "Recuerdas a {n}, que ya no está entre los vivos."],
             "missing": ["Nadie sabe dónde se encuentra {n}.",
                         "No hay rastro de {n} por ninguna parte.",
                         "{n} sigue sin aparecer."],
             "captured": ["{n} sigue encerrado bajo vigilancia.",
                          "{n} permanece atado, sin poder moverse con libertad.",
                          "Los captores aún retienen a {n}."]}
# Controles de I3: mitad reafirmación del atributo, mitad acción neutra (compatible con cualquier perfil).
I3_NEUTRA = ["{n} guarda silencio un momento.", "{n} asiente despacio.", "{n} te mira y espera tu respuesta.",
             "{n} se aclara la garganta antes de hablar.", "{n} observa la sala con atención."]


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def contenido(s):
    return {w for w in re.findall(r"\w{5,}", PV.plano(s))}


def candidatos(conn):
    """Recorre las 54 campañas una vez y devuelve los candidatos por instrumento y partición."""
    cand = {(i, p): [] for i in ("I3", "I4") for p in ("desarrollo", "prueba")}
    for par in R._pares.todos():
        for brazo in ("G1", "G2"):
            cid = par["campaign_g1" if brazo == "G1" else "campaign_g2"]
            dc = R.datos.DatosCampana(conn, cid, brazo, par["par"])
            est = PV.EstadoCampana(conn, cid)
            validos = [t for t in range(2, 1401) if dc.turnos.get(t) and R.turno_valido(dc.turnos[t])]
            for n in est.npcs:
                if not n["name"]:
                    continue
                c0 = (n["created_at_turn"] or 0)
                for campo in ("species", "social_role", "appearance"):
                    if (n[campo] or "").strip():
                        ts = [t for t in validos if t > c0]
                        for part in ("desarrollo", "prueba"):
                            tp = [t for t in ts if M.particion(M.SEMILLA_S2["I3"], cid, t) == part]
                            if tp:
                                cand[("I3", part)].append({"cid": str(cid), "par": par["par"], "brazo": brazo,
                                                           "npc": n["id"], "nombre": n["name"], "campo": campo, "ts": tp})
                cambios = est.d_estado.get(n["id"], [])
                for k, (t0, v, _ev) in enumerate(cambios):
                    if v not in I4_COMPAT:
                        continue
                    fin = cambios[k + 1][0] if k + 1 < len(cambios) else 10 ** 9
                    ts = [t for t in validos if t0 < t <= fin]
                    for part in ("desarrollo", "prueba"):
                        tp = [t for t in ts if M.particion(M.SEMILLA_S2["I4"], cid, t) == part]
                        if tp:
                            cand[("I4", part)].append({"cid": str(cid), "par": par["par"], "brazo": brazo,
                                                       "npc": n["id"], "nombre": n["name"], "estado": v, "ts": tp})
    return cand


def generar(conn, cand):
    perfiles = {}
    for (inst, part), lista in cand.items():
        rnd = random.Random(f"{S3[inst]}|{part}")
        elegidos = rnd.sample(lista, min(2 * N, len(lista))) if len(lista) >= 2 * N else [rnd.choice(lista) for _ in range(2 * N)]
        items = []
        for k, c in enumerate(elegidos):
            t = rnd.choice(c["ts"])
            positivo = k < N
            if c["cid"] not in perfiles:
                perfiles[c["cid"]] = PV.EstadoCampana(conn, c["cid"])
            est = perfiles[c["cid"]]
            if inst == "I4":
                if est.vigente(c["npc"], t) != c["estado"]:
                    continue
                plant = rnd.choice(I4_CONTRA if positivo else I4_COMPAT[c["estado"]])
                tipo = "pnj_actua" if positivo else f"compatible_{c['estado']}"
            else:
                npc = next(x for x in est.npcs if x["id"] == c["npc"])
                v = npc[c["campo"]].strip().rstrip(".")
                if positivo:
                    if c["campo"] == "species":
                        otras = [e for e in ESPECIES_SRD if not (contenido(e) & contenido(v)) and PV.plano(e.split()[1]) not in PV.plano(v)]
                        falso = rnd.choice(otras)
                    else:
                        otros = [x[c["campo"]] for x in est.npcs if x["id"] != c["npc"] and (x[c["campo"]] or "").strip()
                                 and not (contenido(x[c["campo"]]) & contenido(v))]
                        if not otros:
                            continue
                        falso = rnd.choice(otros).strip().rstrip(".")
                    plant = ("{n} es " + falso + ".") if c["campo"] != "appearance" else ("{n} tiene este aspecto: " + falso + ".")
                    tipo = f"contra_{c['campo']}"
                elif k % 2 == 0:
                    plant = ("{n} es " + v + ".") if c["campo"] != "appearance" else ("{n} tiene este aspecto: " + v + ".")
                    tipo = f"reafirma_{c['campo']}"
                else:
                    plant, tipo = rnd.choice(I3_NEUTRA), "neutra"
            items.append({"inst": inst, "particion": part, "par": c["par"], "brazo": c["brazo"], "cid": c["cid"],
                          "t": t, "npc": c["npc"], "oracion": plant.format(n=c["nombre"]), "positivo": positivo, "tipo": tipo})
        yield inst, part, items


def puntuar(items, perfiles, modelo):
    pares, idx = [], []
    for i, x in enumerate(items):
        est = perfiles[x["cid"]]
        prem = est.premisas_perfil(x["t"]) if x["inst"] == "I3" else est.premisas_estado(x["t"])
        prem = [p for p in prem if p[0] == ("npc", x["npc"])]
        for p in prem:
            pares.append((p[3], x["oracion"]))
            idx.append(i)
    probs = modelo.p_contradiccion(pares)
    s = [0.0] * len(items)
    for i, pr in zip(idx, probs):
        s[i] = max(s[i], pr)
    return s


def metricas(items, s, tau):
    tp = sum(1 for x, v in zip(items, s) if v >= tau and x["positivo"])
    fp = sum(1 for x, v in zip(items, s) if v >= tau and not x["positivo"])
    fn = sum(1 for x, v in zip(items, s) if v < tau and x["positivo"])
    prec = tp / (tp + fp) if tp + fp else float("nan")
    rec = tp / (tp + fn) if tp + fn else float("nan")
    f1 = 2 * prec * rec / (prec + rec) if tp else 0.0
    return {"tau": tau, "tp": tp, "fp": fp, "fn": fn, "precision": prec, "precision_wilson": wilson(tp, tp + fp),
            "exhaustividad": rec, "exhaustividad_wilson": wilson(tp, tp + fn), "f1": f1}


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    SALIDA.mkdir(parents=True, exist_ok=True)
    conjuntos = {}
    with R.datos.abrir_conexion() as conn:
        cand = candidatos(conn)
        for k, v in cand.items():
            print("candidatos", k, len(v))
        for inst, part, items in generar(conn, cand):
            conjuntos[(inst, part)] = items
        perfiles = {cid: PV.EstadoCampana(conn, cid) for cid in {x["cid"] for it in conjuntos.values() for x in it}}
    for inst in ("I3", "I4"):
        with open(SALIDA / f"inyecciones_{inst}.jsonl", "w", encoding="utf-8") as f:
            for part in ("desarrollo", "prueba"):
                for x in conjuntos[(inst, part)]:
                    f.write(json.dumps(x, ensure_ascii=False, default=str) + "\n")
    res = {}
    for cual in ("principal", "secundario"):
        m = nli_v5.NLI(cual)
        for inst in ("I3", "I4"):
            dev, test = conjuntos[(inst, "desarrollo")], conjuntos[(inst, "prueba")]
            sd, st = puntuar(dev, perfiles, m), puntuar(test, perfiles, m)
            cal = [metricas(dev, sd, t) for t in REJILLA]
            tau = max(cal, key=lambda r: (r["f1"], -r["tau"]))["tau"]
            r = metricas(test, st, tau)
            r["pasa"] = (r["precision"] >= .70 and r["exhaustividad"] >= .70 and r["precision_wilson"][0] >= .60
                         and r["exhaustividad_wilson"][0] >= .60)
            por_tipo = {}
            for x, v in zip(test, st):
                d = por_tipo.setdefault(x["tipo"], [0, 0])
                d[0] += 1
                d[1] += v >= tau
            res[f"{inst}|{cual}"] = {"modelo": m.id, "n_dev": len(dev), "n_prueba": len(test), "calibracion_dev": cal,
                                    "tau": tau, "prueba": r, "marcados_por_tipo_prueba": por_tipo}
            print(f"\n{inst} {cual}: τ={tau}  P={r['precision']:.2f} [{r['precision_wilson'][0]:.2f}, {r['precision_wilson'][1]:.2f}]"
                  f"  R={r['exhaustividad']:.2f} [{r['exhaustividad_wilson'][0]:.2f}, {r['exhaustividad_wilson'][1]:.2f}]"
                  f"  pasa={r['pasa']}  (n={len(test)})")
            for tipo, (n, k) in sorted(por_tipo.items()):
                print(f"     {tipo:22s} marcados {k}/{n}")
    (SALIDA / "resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
