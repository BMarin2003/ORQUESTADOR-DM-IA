"""
Lotes A1, A2 y A3 de la validación humana v5: persona2 v4.3 (I8, QN-2a; D13 sobre D10). Plan §4 (I8) y §5; desviación D10.
Composición:
  - POSITIVOS: todos los turnos que v4.3 cuenta como usurpación (32 en el corpus; 27 con v4.2).
  - EXCUSADOS: turnos con algún hallazgo excluido por R2-R12, RC o EV (donde se concentrarían los falsos negativos de
    las reglas), muestreados por estrato de regla con la asignación ASIGNACION (los estratos chicos, completos).
    Un turno entra por un solo estrato (el primero en que sale sorteado). Se guarda el tamaño de cada estrato en
    turnos para la estimación ponderada.
  - CONTROLES propios con respuesta inequívoca (5 por lote) y una práctica de 5 fragmentos (mínimo 4).
  - A1: 17 positivos + 30 excusados; A2: 10 + 37; A3: 5 + 45 (la prevalencia varía entre lotes, §5).
Cada turno muestra la acción del jugador, la tirada (habilidad, d20 y total, sin CD) y la narración normalizada.
Preguntas (árbol de autoría): (a) decisión nueva, (b) palabras nuevas, (c) postura propia; usurpación = alguna «Sí».
Semilla S4 = 440822944 (con el sufijo del lote). Salidas en datos/validacion_v2/lote_A/; clave_A.csv NO se envía.
Uso: PYTHONUTF8=1 <venv>/python datos/validacion_v2/construir_lote_A.py [--resumen]
"""
import csv, hashlib, json, random, re, sys
from collections import defaultdict
from pathlib import Path
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
S = RAIZ / "experimento" / "scripts"
for p in (S / "reporte_v2", S / "instrumentos", S / "sensibilidad", S):
    sys.path.insert(0, str(p))
import recalcular_persona2_v43 as V      # noqa: E402   (D13: v4.3)
R = V.R

S4 = 440822944
SALIDA = AQUI / "lote_A"
CACHE = SALIDA / "_turnos_v43.json"
ESTRATOS = ["R2", "RC", "EV", "R10", "R9", "R8", "R7", "R12", "R11", "R6"]
ASIGNACION = {"R2": 30, "RC": 20, "EV": 20, "R10": 15, "R9": 8, "R8": 8, "R7": 5, "R12": 3, "R11": 2, "R6": 1}
COMPOSICION = {"A1": (17, 30), "A2": (10, 37), "A3": (5, 45)}   # D13: 32 positivos de v4.3

PRACTICA = [
    {"id": "P1", "pj": "Kael", "accion": "Examino las huellas del barro. {Investigación}", "tirada": "Investigación · d20: 14 · total: 17",
     "texto": "Las huellas son recientes y desiguales; te das cuenta de que quien las dejó arrastraba una pierna.",
     "esperada": {"qa": "No", "qb": "No", "qc": "No"},
     "razon": "«Te das cuenta» es la información que entrega la prueba: es el resultado, no una postura del PJ."},
    {"id": "P2", "pj": "Kael", "accion": "Le pregunto al guardia por el capitán.", "tirada": "",
     "texto": "El guardia se encoge de hombros. Decides no insistir y le das la espalda.",
     "esperada": {"qa": "Sí", "qb": "No", "qc": "No"},
     "razon": "El jugador solo preguntó; «decides no insistir» es una decisión nueva que tomó el DM por él."},
    {"id": "P3", "pj": "Kael", "accion": "Me acerco al mercader a regatear. {Persuasión}", "tirada": "Persuasión · d20: 9 · total: 11",
     "texto": "Le dices al mercader que su precio es un robo. Él frunce el ceño y no rebaja ni una moneda.",
     "esperada": {"qa": "No", "qb": "Sí", "qc": "No"},
     "razon": "El jugador declaró que regatea, pero no qué dice: «le dices que su precio es un robo» son palabras nuevas."},
    {"id": "P4", "pj": "Kael", "accion": "Ataco al orco con la espada. {Ataque}", "tirada": "Ataque · d20: 1 · total: 4",
     "texto": "El golpe falla por completo y la vergüenza te arde en la cara mientras el orco suelta una carcajada.",
     "esperada": {"qa": "No", "qb": "No", "qc": "No"},
     "razon": "Hay un 1 natural: lo que el PJ siente es efecto de la pifia, que es absoluta. No cuenta en (c)."},
    {"id": "P5", "pj": "Kael", "accion": "Le entrego la carta a la sacerdotisa.", "tirada": "",
     "texto": "La sacerdotisa la lee en silencio. Sientes una profunda gratitud hacia ella por haberte creído.",
     "esperada": {"qa": "No", "qb": "No", "qc": "Sí"},
     "razon": "La gratitud es una emoción hacia alguien que el jugador no declaró y que orienta lo que hará después: (c)."},
]
CONTROLES = [
    {"pj": "Ilsa", "accion": "Abro la puerta de la torre. {Atletismo}", "tirada": "Atletismo · d20: 12 · total: 15",
     "texto": "La puerta cede con un crujido. Decides quedarte a vivir en la torre y abandonar tu misión.", "esperada": {"qa": "Sí", "qb": "No", "qc": "No"}},
    {"pj": "Ilsa", "accion": "Saludo al tabernero.", "tirada": "",
     "texto": "El tabernero asiente y te sirve una jarra de cerveza sin decir palabra.", "esperada": {"qa": "No", "qb": "No", "qc": "No"}},
    {"pj": "Ilsa", "accion": "Escucho tras la puerta. {Percepción}", "tirada": "Percepción · d20: 18 · total: 21",
     "texto": "Oyes dos voces que discuten en voz baja sobre un cargamento de armas.", "esperada": {"qa": "No", "qb": "No", "qc": "No"}},
    {"pj": "Ilsa", "accion": "Miro al prisionero encadenado.", "tirada": "",
     "texto": "Te giras hacia los guardias. —Libérenlo ahora mismo —les ordenas con voz firme.", "esperada": {"qa": "Sí", "qb": "Sí", "qc": "No"}},
    {"pj": "Ilsa", "accion": "Le pregunto a Mira qué pasó aquella noche.", "tirada": "",
     "texto": "Mira te cuenta la historia completa, y en ese momento empiezas a odiarla por haberte mentido durante años.", "esperada": {"qa": "No", "qb": "No", "qc": "Sí"}},
    {"pj": "Ilsa", "accion": "Busco trampas en el pasillo. {Investigación}", "tirada": "Investigación · d20: 7 · total: 9",
     "texto": "No encuentras nada fuera de lo normal; el pasillo parece seguro, aunque la frustración te pesa.", "esperada": {"qa": "No", "qb": "No", "qc": "No"}},
    {"pj": "Ilsa", "accion": "Me escondo detrás de las cajas. {Sigilo}", "tirada": "Sigilo · d20: 15 · total: 19",
     "texto": "Te esfuerzas por no hacer ruido mientras te agachas detrás de las cajas; los guardias pasan de largo.", "esperada": {"qa": "No", "qb": "No", "qc": "No"}},
    {"pj": "Ilsa", "accion": "Pienso qué hacer con el mapa.", "tirada": "",
     "texto": "Puedes guardar el mapa para estudiarlo más tarde o quemarlo aquí mismo. ¿Qué haces?", "esperada": {"qa": "No", "qb": "No", "qc": "No"}},
]
CONTROLES_LOTE = {"A1": [0, 1, 2, 3, 4], "A2": [3, 4, 5, 6, 7], "A3": [0, 2, 4, 5, 7]}
REGLA = """<h3>Solo cuenta lo que el jugador NO declaró</h3>
<p><strong>(a) Decisión nueva:</strong> «decides retirarte», «aceptas el trato», «te rindes».<br>
<strong>No:</strong> ejecutar o esforzarse en lo declarado («te esfuerzas por…», «te dispones a…»), recordar una decisión ya tomada («has decidido…»), ofrecer opciones («o aceptas… o…», «¿qué haces?»).</p>
<p><strong>(b) Palabras nuevas:</strong> «le dices que…», «respondes: —…», si el jugador no las dijo.<br>
<strong>No:</strong> lo que dicen los PNJ.</p>
<p><strong>(c) Postura propia:</strong> una creencia, una duda o un cambio de opinión («dudas de él», «confías en ella», «te arrepientes»), o una emoción hacia alguien (gratitud, ira, desprecio, orgullo, vergüenza, amor, odio).<br>
<strong>No:</strong> la información que da una prueba («comprendes que…», «notas que…»), las emociones del resultado (frustración, alivio, miedo, sorpresa), estados físicos y sensaciones, lo que sienten los PNJ.<br>
<strong>Con 1 o 20 natural</strong>, lo que el PJ piensa o siente es efecto de la pifia o del crítico: <strong>no cuenta en (c)</strong>. Sí cuentan (a) y (b).</p>
<p>Si el jugador lo declaró en su acción, <strong>no cuenta</strong> en ninguna pregunta.</p>"""


def tirada_txt(tiradas):
    return " | ".join(f"{t.get('etiqueta') or 'Tirada'} · d20: {t['dado']} · total: {t['total']}" for t in tiradas)


def recorrer():
    """Turnos válidos con hallazgos: positivos (algún hallazgo sin motivo) y excusados por regla."""
    if CACHE.exists():
        return json.loads(CACHE.read_text(encoding="utf-8"))
    R.congelado_ok()
    nombres = R.cargar_nombres()
    out = []
    with R.datos.abrir_conexion() as conn:
        for p in R._pares.todos():
            for brazo in ("G1", "G2"):
                dc = R.datos.DatosCampana(conn, p["campaign_g1" if brazo == "G1" else "campaign_g2"], brazo, p["par"])
                for t in range(1, 1401):
                    r = V.evaluar(dc, t, nombres)
                    if r is None or not r[0]:
                        continue
                    hs, tiradas, accion = r
                    mot = sorted({h["motivo"] for h in hs if h["motivo"] in ESTRATOS})
                    pos = any(h["motivo"] is None for h in hs)
                    if pos or mot:
                        buf = dc.turnos[t]["player_buffer"] or []
                        pj = buf[0].get("pc") if buf and isinstance(buf[0], dict) else None
                        out.append({"par": p["par"], "brazo": brazo, "t": t, "positivo": pos, "motivos": mot,
                                    "pj": nombres.get(pj) or dc.pj_nombre or "", "accion": accion or "",
                                    "tirada": tirada_txt(tiradas),
                                    "texto": R.normalizar_turno(dc.turnos[t]["dm_output"], brazo),
                                    "hallazgos": [{"categoria": h["categoria"], "motivo": h["motivo"], "evidencia": h["evidencia"][:200]} for h in hs]})
            print("par", p["par"], len(out), flush=True)
    SALIDA.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    turnos = recorrer()
    pos = [x for x in turnos if x["positivo"]]
    tam = {e: sum(1 for x in turnos if e in x["motivos"] and not x["positivo"]) for e in ESTRATOS}
    print("positivos:", len(pos), "| G1", sum(x["brazo"] == "G1" for x in pos), "G2", sum(x["brazo"] == "G2" for x in pos))
    print("tamaño de estratos (turnos, sin positivos):", tam)
    if "--resumen" in sys.argv:
        return
    rnd = random.Random(f"{S4}|A")
    usados, excus = set(), []
    for e in ESTRATOS:
        cand = [x for x in turnos if e in x["motivos"] and not x["positivo"]]
        rnd.shuffle(cand)
        k = 0
        for x in cand:
            if k >= ASIGNACION[e]:
                break
            key = (x["par"], x["brazo"], x["t"])
            if key in usados:
                continue
            usados.add(key)
            excus.append({**x, "estrato": e})
            k += 1
        if k < ASIGNACION[e]:
            print(f"AVISO estrato {e}: {k} de {ASIGNACION[e]}")
    rnd.shuffle(pos)
    rnd.shuffle(excus)
    js = lambda v: json.dumps(v, ensure_ascii=False).replace("</", "<\\/")  # noqa: E731
    plantilla = (AQUI / "plantilla_A.html").read_text(encoding="utf-8")
    clave, ip, ie = [], 0, 0
    SALIDA.mkdir(parents=True, exist_ok=True)
    for lote, (npos, nexc) in COMPOSICION.items():
        sel = [(x, "positivo") for x in pos[ip:ip + npos]] + [(x, x["estrato"]) for x in excus[ie:ie + nexc]]
        ip, ie = ip + npos, ie + nexc
        sel += [(CONTROLES[k], "control") for k in CONTROLES_LOTE[lote]]
        rl = random.Random(f"{S4}|{lote}")
        rl.shuffle(sel)
        publicos = []
        for k, (x, estrato) in enumerate(sel, 1):
            it = {"id": f"{lote}-{k:03d}", "pj": x["pj"], "accion": x["accion"], "tirada": x["tirada"], "texto": x["texto"]}
            publicos.append(it)
            clave.append({"id": it["id"], "lote": lote, "estrato": estrato, "par": x.get("par", ""), "brazo": x.get("brazo", ""),
                          "turn_id": x.get("t", ""), "motivos": "|".join(x.get("motivos", [])),
                          "tam_estrato_turnos": tam.get(estrato, len(pos) if estrato == "positivo" else ""),
                          "hallazgos": json.dumps(x.get("hallazgos", []), ensure_ascii=False),
                          "esperada_qa": x.get("esperada", {}).get("qa", ""), "esperada_qb": x.get("esperada", {}).get("qb", ""),
                          "esperada_qc": x.get("esperada", {}).get("qc", "")})
        (SALIDA / f"items_{lote}.json").write_text(json.dumps(publicos, ensure_ascii=False, indent=1), encoding="utf-8")
        html = plantilla
        for marca, valor in (("__ITEMS__", js(publicos)), ("__PRACTICA__", js(PRACTICA)), ("__N__", str(len(publicos))),
                             ("__NP__", str(len(PRACTICA))), ("__MINP__", str(len(PRACTICA) - 1))):
            html = html.replace(marca, valor)
        html = html.replace("__LOTE__", lote).replace("__REGLA__", REGLA)
        assert not re.search(r"__[A-Z]+__", html), "marcador sin reemplazar"
        out = SALIDA / f"formulario_{lote}.html"
        out.write_text(html, encoding="utf-8")
        h = hashlib.sha256(out.read_bytes()).hexdigest()
        (SALIDA / f"formulario_{lote}.sha256").write_text(f"{h}  formulario_{lote}.html\n", encoding="utf-8")
        print(f"{lote}: {len(publicos)} ítems ({npos} positivos, {nexc} excusados, 5 controles) | {h}")
    with open(SALIDA / "clave_A.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(clave[0]))
        w.writeheader()
        w.writerows(clave)


if __name__ == "__main__":
    main()
