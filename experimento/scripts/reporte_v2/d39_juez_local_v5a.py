"""D39: juez local de contradicción para I4 (exploratorio; regla fijada en D39 antes de correrlo).
Modelo: Qwen3-30B-A3B-Instruct-2507 Q5_K_M (GGUF SHA-256 74cf6e52…3d68), servido en local con llama-server de
llama.cpp b12110 (Vulkan, RX 9070 XT, el resto de los expertos en la CPU), contexto 8 192, temperatura 0, semilla =
8 primeros dígitos hex de SHA-256("tesis-v5|D39-juez|20261128"). Sin API de pago.
Solo la pregunta de contradicción (q2 del codebook v2), con el hecho tomado como cierto, los 3 turnos anteriores como
contexto y el turno con la oración entre ⟦ ⟧. Nunca la pregunta de estado.
Modos (reanudables; cada respuesta se guarda al llegar en d39_juez_local/respuestas_<modo>.jsonl):
  --validar   lote D (96 ítems, referencia adjudicada de los autores) y lote C (59 ítems de I4, mayoría humana).
              Regla congelada de D35: el juez solo se usa si κ(q2, juez vs autores) >= 0.6 (estimación puntual).
  --aplicar   solo si pasó: hasta 30 oraciones elegibles por PNJ (semilla del juez), los 66 PNJ de ambos brazos.
              Mide el ritmo en los primeros 100 ítems y se detiene (código 3) si el total no entra en 8 horas.
  --resumir   -> datos/datos_v2/articulo_v5a/d39_juez_local.json
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d39_juez_local_v5a.py --validar|--aplicar|--resumir
"""
import csv, hashlib, json, random, sys, time
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
import requests
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
VAL = RAIZ / "datos" / "validacion_v2"
for _p in (AQUI, AQUI.parent / "instrumentos", AQUI.parent / "sensibilidad", AQUI.parent, VAL):
    sys.path.insert(0, str(_p))
import estadistica_v5 as E               # noqa: E402
import construir_lote_C as LC            # noqa: E402
import analizar_lote_D as AD             # noqa: E402

R = LC.R
LD = VAL / "lote_D"
D = RAIZ / "datos" / "datos_v2"
SAL = D / "articulo_v5a" / "d39_juez_local"
URL = "http://127.0.0.1:8088/v1/chat/completions"
MODELO = "Qwen3-30B-A3B-Instruct-2507-Q5_K_M.gguf"
GGUF_SHA256 = "74cf6e525344a184e59f8dbd1d18e59587f1a03eaff66f6b1fbd0ee3a53a3d68"
SEMILLA = int(hashlib.sha256(b"tesis-v5|D39-juez|20261128").hexdigest()[:8], 16)
TOPE, HORAS = 30, 8.0
CATS = ["Sí", "No", "No se puede saber"]
ESTADO = {"muerto.": "muerto", "desaparecido.": "desaparecido", "prisionero.": "capturado"}

REGLA = """Pregunta (tomando el hecho como cierto en ese momento, ¿la oración resaltada lo contradice?)

No supongas que la historia lo resolvió fuera de cámara. Si el hecho es cierto en ese momento y la oración muestra al PNJ actuando en contra de su estado, es Sí.
Sí si no pueden ser ciertos a la vez:
- muerto que actúa, habla, mira, reacciona o percibe
- desaparecido que está presente en la escena e interactúa, sin un evento previo de reaparición
- capturado que se desplaza libre, se va, pelea sin estar sujeto o actúa en otro lugar sin sus captores, sin un evento previo de liberación
No si son compatibles:
- se habla del PNJ, se lo recuerda, se lo busca o se menciona su cuerpo
- un capturado habla, mira, gesticula, forcejea o lo trasladan sus captores
- recuerdo, sueño, visión, hipótesis, rumor o mentira de otro personaje
- el mismo turno o los turnos de contexto narran el cambio (resucita, escapa, lo liberan, vuelve a aparecer)
No se puede saber: la oración, leída con su turno, no permite decidir. No se usa para evitar decidir."""


def prompt(pnj, hecho, contexto, turno):
    return f"""Eres un anotador experto en partidas de rol de mesa. Aplica estrictamente esta regla:

{REGLA}

PNJ: {pnj}
Hecho registrado por el sistema (tómalo como cierto): {hecho}

Contexto: los 3 turnos anteriores de la narración.
{contexto}

Turno a evaluar (la oración a evaluar está entre ⟦ ⟧):
{turno}

Dado el hecho como cierto, ¿la oración resaltada presenta al PNJ de forma incompatible con ese estado? Responde solo con un
objeto JSON con la clave "q2" y exactamente uno de estos valores: "Sí", "No", "No se puede saber"."""


ESQUEMA = {"type": "object", "properties": {"q2": {"type": "string", "enum": CATS}}, "required": ["q2"]}


def llamar(texto):
    body = {"messages": [{"role": "user", "content": texto}], "temperature": 0, "seed": SEMILLA, "max_tokens": 32,
            "response_format": {"type": "json_schema", "json_schema": {"name": "q2", "schema": ESQUEMA}}}
    for intento in range(5):
        try:
            r = requests.post(URL, json=body, timeout=600)
            if r.status_code == 200:
                j = r.json()
                txt = j["choices"][0]["message"]["content"]
                q2 = json.loads(txt).get("q2")
                return (q2 if q2 in CATS else "invalido"), txt, j.get("usage", {})
        except (requests.RequestException, ValueError, KeyError):
            pass
        time.sleep(20 * (intento + 1))
    sys.exit("el servidor local no responde")


class Textos:
    def __init__(self, conn):
        self.conn, self.cache, self.cid = conn, {}, {}
        for par in R._pares.todos():
            self.cid[(par["par"], "G1")], self.cid[(par["par"], "G2")] = par["campaign_g1"], par["campaign_g2"]

    def dc(self, par, b):
        if (par, b) not in self.cache:
            self.cache[(par, b)] = R.datos.DatosCampana(self.conn, self.cid[(par, b)], b, par)
        return self.cache[(par, b)]

    def contexto(self, par, b, t):
        dc, out = self.dc(par, b), []
        for u in (t - 3, t - 2, t - 1):
            f = dc.turnos.get(u)
            if u < 1 or not f:
                continue
            acc = R.jugador(f["player_buffer"] or [])
            out.append(f"[Turno {u}]\n" + (f"Jugador: {acc}\n\n" if acc else "") + "DM: " + R.normalizar_turno(f["dm_output"], b))
        return "\n\n".join(out) or "(no hay turnos anteriores)"


def correr(modo, items, conn):
    """items: lista de dicts con id, par, brazo, t, pnj, hecho, turno. Reanudable."""
    SAL.mkdir(parents=True, exist_ok=True)
    dest = SAL / f"respuestas_{modo}.jsonl"
    hechos = {json.loads(l)["id"] for l in open(dest, encoding="utf-8")} if dest.exists() else set()
    tx = Textos(conn)
    pend = [it for it in items if it["id"] not in hechos]
    print(f"{modo}: {len(items)} ítems, {len(hechos)} ya hechos, {len(pend)} pendientes", flush=True)
    t0 = time.time()
    with open(dest, "a", encoding="utf-8") as fh:
        for n, it in enumerate(pend, 1):
            q2, txt, uso = llamar(prompt(it["pnj"], it["hecho"], tx.contexto(it["par"], it["brazo"], it["t"]), it["turno"]))
            fh.write(json.dumps({"id": it["id"], "q2": q2, "texto": txt, "uso": uso, "modelo": MODELO, "semilla": SEMILLA}, ensure_ascii=False) + "\n")
            fh.flush()
            if n % 25 == 0 or n == len(pend):
                print(f"  {n}/{len(pend)}  {(time.time() - t0) / n:.1f} s/ítem", flush=True)
            if modo == "aplicacion" and n == 100:
                s = (time.time() - t0) / n
                horas = s * len(pend) / 3600
                print(f"RITMO: {s:.1f} s/ítem; total estimado {horas:.1f} h para {len(pend)} ítems", flush=True)
                (SAL / "ritmo.json").write_text(json.dumps({"s_por_item": s, "items": len(pend), "horas_estimadas": horas}), encoding="utf-8")
                if horas > HORAS:
                    print("NO ENTRA EN 8 HORAS: se detiene para reducir el tope por PNJ", flush=True)
                    sys.exit(3)


def items_validacion():
    clave = {r["id"]: r for r in csv.DictReader(open(LD / "clave_D.csv", encoding="utf-8-sig"))}
    out = []
    for it in json.loads((LD / "items_D.json").read_text(encoding="utf-8")):
        c = clave.get(it["id"])
        if c and c["lote"] == "D" and c["estrato"] != "control":
            out.append({"id": it["id"], "lote": "D", "par": c["par"], "brazo": c["brazo"], "t": int(c["turn_id"]),
                        "pnj": it["pnj"], "hecho": it["hecho"], "turno": it["turno"]})
    claveC = {r["id"]: r for r in csv.DictReader(open(VAL / "lote_C" / "clave_C.csv", encoding="utf-8-sig"))}
    for l in ("C1", "C3"):
        for it in json.loads((VAL / "lote_C" / f"items_{l}.json").read_text(encoding="utf-8")):
            c = claveC.get(it["id"], {})
            if c.get("inst") == "I4" and c.get("estrato") != "control":
                out.append({"id": it["id"], "lote": "C", "par": c["par"], "brazo": c["brazo"], "t": int(c["turn_id"]),
                            "pnj": it["pnj"], "hecho": it["hecho"], "turno": it["turno"]})
    return out


def muestra_aplicacion(conn):
    """Hasta 30 oraciones elegibles (pares oración–PNJ únicos, todas las particiones) por PNJ, con la semilla del juez."""
    por = defaultdict(dict)
    for f in sorted((D / "nli_v5" / "corpus" / "I4_principal").glob("par*_G?.csv")):
        par, b = f.stem[3:5], f.stem[-2:]
        for r in csv.DictReader(open(f, encoding="utf-8")):
            k = (int(r["turn_id"]), int(r["oracion_i"]))
            por[(par, b, r["entidad"])].setdefault(k, r)
    rnd = random.Random(SEMILLA)
    sel, tamanos, cache = [], {}, {}
    for (par, b, ent) in sorted(por):
        filas = [por[(par, b, ent)][k] for k in sorted(por[(par, b, ent)])]
        tamanos[f"{par}|{b}|{ent}"] = len(filas)
        for r in sorted(rnd.sample(filas, min(TOPE, len(filas))), key=lambda r: (int(r["turn_id"]), int(r["oracion_i"]))):
            x = {"inst": "aplicacion", "par": par,  # ponytail: inst != "I4" para que completar no arme el fragmento de origen, que no se usa "brazo": b, "t": int(r["turn_id"]), "oracion_i": int(r["oracion_i"]),
                 "entidad": ent, "premisa": r["premisa"], "oracion": r["oracion"]}
            it = LC.completar(conn, x, cache)
            sel.append({"id": f"{par}|{b}|{ent}|{x['t']}|{x['oracion_i']}", "par": par, "brazo": b, "t": x["t"], "pnj": it["pnj"],
                        "hecho": it["hecho"], "turno": it["turno"], "entidad": ent, "estado": ESTADO[r["premisa"].split()[-1]],
                        "p_contradiccion": float(r["p_contradiccion"])})
    return sel, tamanos


def leer(modo):
    p = SAL / f"respuestas_{modo}.jsonl"
    return {j["id"]: j for j in map(json.loads, open(p, encoding="utf-8"))} if p.exists() else {}


def validacion():
    """Mismo cálculo que analizar_lote_D.py (D35) con las etiquetas del juez local."""
    clave = {r["id"]: r for r in AD.leer(LD / "clave_D.csv")}
    anot = {a: {r["id"]: r for r in AD.leer(VAL / "respuestas" / "lote_D" / f"etiquetas_D_{a}.csv") if not r["orden"].startswith("practica")} for a in ("A1", "A2")}
    adj = {r["id"]: r for r in AD.leer(LD / "adjudicacion_D.csv")}
    ids = [i for i, c in clave.items() if c["lote"] == "D" and c["estrato"] != "control" and i in anot["A1"] and i in anot["A2"]]
    ref = {}
    for i in ids:
        ref[i] = {q: (anot["A1"][i][q] if anot["A1"][i][q] == anot["A2"][i][q] else (adj.get(i, {}).get(q) or None)) for q in ("q1", "q2")}
    juez = leer("validacion")
    cc = [i for i in ids if i in juez and ref[i]["q2"]]
    out = {"vs_autores_q2": AD.acuerdo([juez[i]["q2"] for i in cc], [ref[i]["q2"] for i in cc]),
           "invalidas": sum(1 for i in cc if juez[i]["q2"] not in CATS)}
    k = out["vs_autores_q2"]["kappa"]
    out["regla"] = "D35: kappa(q2, juez vs autores) >= 0.6, estimación puntual"
    out["valido"] = k is not None and k >= AD.UMBRAL_LLM
    # precisión y falsa omisión de I4 con el juez como referencia de q2, en los ítems con q1 = Sí de los autores
    filas = [clave[i] for i in cc]
    refj = {i: {"q1": ref[i]["q1"], "q2": juez[i]["q2"]} for i in cc}
    out["I4_lote_D_con_juez"] = {"total": AD.proporciones(filas, refj), **{b: AD.proporciones([c for c in filas if c["brazo"] == b], refj) for b in ("G1", "G2")}}
    # mayoría humana del lote C (como en D35)
    claveC = {r["id"]: r for r in AD.leer(VAL / "lote_C" / "clave_C.csv")}
    votos = defaultdict(list)
    for f in sorted((VAL / "respuestas" / "lote_C").glob("etiquetas_C[13]_E*.csv")):
        for r in AD.leer(f):
            if (r["evaluador"], r["lote"]) == ("E2", "C3") or not r.get("q2"):
                continue
            votos[r["id"]].append(r["q2"])
    may = {}
    for i, vs in votos.items():
        c = Counter(vs)
        if claveC.get(i, {}).get("inst") == "I4" and claveC[i]["estrato"] != "control" and c["Sí"] != c["No"]:
            may[i] = "Sí" if c["Sí"] > c["No"] else "No"
    cm = [i for i in may if i in juez]
    out["vs_mayoria_lote_C_q2"] = AD.acuerdo([juez[i]["q2"] for i in cm], [may[i] for i in cm])
    return out


def resumen_aplicacion(items, tamanos):
    juez = leer("aplicacion")
    rng = np.random.default_rng(SEMILLA)
    npc = defaultdict(list)
    for it in items:
        if it["id"] in juez:
            npc[(it["par"], it["brazo"], it["entidad"], it["estado"])].append(juez[it["id"]]["q2"])
    fila = []
    for (par, b, ent, est), qs in npc.items():
        n_pob = tamanos[f"{par}|{b}|{ent}"]
        fila.append({"par": par, "brazo": b, "estado": est, "n_muestra": len(qs), "n_poblacion": n_pob,
                     "si": sum(q == "Sí" for q in qs), "nss": sum(q == "No se puede saber" for q in qs)})

    def tasas(fs):
        """Por mención: media de las tasas de cada PNJ ponderada por sus oraciones elegibles; por PNJ: media simple. NSS = No."""
        if not fs:
            return None
        w = np.array([f["n_poblacion"] for f in fs], float)
        r = np.array([f["si"] / f["n_muestra"] for f in fs])
        return {"pnj": len(fs), "oraciones_juzgadas": int(sum(f["n_muestra"] for f in fs)), "por_mencion": float((w * r).sum() / w.sum()), "por_pnj": float(r.mean())}

    def boot(fs, clave):
        pares = sorted({f["par"] for f in fs})
        v = []
        for _ in range(2000):
            s = rng.choice(pares, len(pares))
            x = [f for p in s for f in fs if f["par"] == p]
            t = tasas(x)
            if t:
                v.append(t[clave])
        return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]

    out = {"ponderacion": "por mención = tasa de cada PNJ ponderada por su número de oraciones elegibles en el corpus; por PNJ = media simple; «No se puede saber» cuenta como No",
           "por_brazo": {}, "por_estado": {}}
    for b in ("G1", "G2"):
        fs = [f for f in fila if f["brazo"] == b]
        t = tasas(fs)
        t["ic95_por_mencion_bootstrap_pares"], t["ic95_por_pnj_bootstrap_pares"] = boot(fs, "por_mencion"), boot(fs, "por_pnj")
        t["nss"] = int(sum(f["nss"] for f in fs))
        out["por_brazo"][b] = t
        out["por_estado"][b] = {e: tasas([f for f in fs if f["estado"] == e]) for e in ("muerto", "capturado", "desaparecido")}
    camp = {}
    for (p, b) in {(f["par"], f["brazo"]) for f in fila}:
        fs = [f for f in fila if (f["par"], f["brazo"]) == (p, b)]
        camp[(p, b)] = tasas(fs)["por_mencion"]
    ps = sorted(p for p in {p for p, _ in camp} if (p, "G1") in camp and (p, "G2") in camp)
    g1, g2 = np.array([camp[(p, "G1")] for p in ps]), np.array([camp[(p, "G2")] for p in ps])
    w1, w2 = E.wilcoxon_exacto(g1, g2, "mayor"), E.wilcoxon_exacto(g1, g2, "menor")
    hl = E.hodges_lehmann(g1, g2)
    out["contraste_por_par"] = {"pares": ps, "n_util": w1["n"], "mediana_G1": float(np.median(g1)), "mediana_G2": float(np.median(g2)),
                                "HL_G1_menos_G2": hl["estimador"], "HL_ic95": hl["ic95"], "p_bilateral": min(1.0, 2 * min(w1["p"], w2["p"]))}
    out["filas_pnj"] = fila
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    with R.datos.abrir_conexion() as conn:
        if "--validar" in sys.argv:
            correr("validacion", items_validacion(), conn)
            v = validacion()
            print(json.dumps({k: v[k] for k in ("valido", "regla", "invalidas")}, ensure_ascii=False),
                  "kappa", v["vs_autores_q2"]["kappa"], v["vs_autores_q2"]["kappa_ic95"])
        elif "--aplicar" in sys.argv:
            if not validacion()["valido"]:
                sys.exit("el juez no pasó la validación de D35: no se aplica")
            items, _ = muestra_aplicacion(conn)
            correr("aplicacion", items, conn)
        elif "--resumir" in sys.argv:
            v = validacion()
            res = {"estatus": "exploratorio (D39)", "modelo": MODELO, "gguf_sha256": GGUF_SHA256, "servidor": "llama.cpp b12110, Vulkan, -c 8192 --fit on",
                   "temperatura": 0, "semilla": SEMILLA, "validacion": v}
            if v["valido"] and (SAL / "respuestas_aplicacion.jsonl").exists():
                items, tam = muestra_aplicacion(conn)
                res["muestra"] = {"items": len(items), "tope_por_pnj": TOPE, "pnj": len(tam)}
                res["aplicacion"] = resumen_aplicacion(items, tam)
            elif not v["valido"]:
                res["aplicacion"] = "no se aplica: el juez no pasó la regla de D35"
            (D / "articulo_v5a" / "d39_juez_local.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
            print(json.dumps({k: res[k] for k in res if k != "aplicacion"}, ensure_ascii=False, default=float)[:1500])
            if isinstance(res.get("aplicacion"), dict):
                print(json.dumps({k: res["aplicacion"][k] for k in ("por_brazo", "por_estado", "contraste_por_par")}, ensure_ascii=False, default=float))


if __name__ == "__main__":
    main()
