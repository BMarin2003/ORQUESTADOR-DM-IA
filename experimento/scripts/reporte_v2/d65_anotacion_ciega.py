"""D65, Parte C: referencia humana ciega con 5 GM voluntarios (códigos V1-V5, nunca nombres).

  py -X utf8 d65_anotacion_ciega.py --muestra     144 oraciones + 6 controles + 10 de calibración; formulario por anotador
  py -X utf8 d65_anotacion_ciega.py --analizar    α de Krippendorff, mayoría frente a cada juez, descriptivos por condición

Muestra: la parte del replay de la submuestra de Groq (submuestra_groq.json), celdas diseño × condición (a, b, c) ×
estado, 8 oraciones por celda, como máximo 2 por PNJ y turno en cada celda; si una celda no alcanza, se completa con
otros estados del mismo diseño y condición. Controles de atención: 1 inyectado y 1 compatible por estado de
items_control_juez.json. Calibración: 10 ítems del lote D con la referencia de los autores (no cuenta).
El formulario muestra solo PNJ, hecho, fragmento de origen y turno con la oración resaltada; nunca diseño, condición ni
veredicto de un juez. El orden de cada anotador sale de SHA-256(tesis-v5|D65-orden|<código>) y va fijo en el formulario.
Las respuestas (etiquetas_E_<código>.csv) van a datos/validacion_v2/respuestas/lote_E/; los consentimientos y la tabla
código-nombre, a validacion_v2/privado_no_publicar (nunca al repositorio ni a OSF)."""
import csv, hashlib, json, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

import d51_replay_fase3 as R51
import d52_juez_gemini_10_por_llamada as L
import d61_saliencia as S
import d62_juez_tercera_familia as J

RAIZ = R51.RAIZ
VD = RAIZ / "datos" / "validacion_v2"
sys.path.insert(0, str(VD))
import construir_lote_D as LD                     # noqa: E402  (REGLA, estado)
import consolidar_lote_C as CC                    # noqa: E402  (krippendorff_nominal, wilson)

DIR = RAIZ / "datos" / "datos_v2" / "anotacion_ciega"
# ponytail: _trabajo está fuera de git, en el checkout base; desde un worktree se sube tres niveles
BASE = RAIZ.parents[2] if ".claude" in RAIZ.parts else RAIZ
TRABAJO = BASE / "validacion_v2" / "_trabajo" / "anotacion_ciega"
RESP = VD / "respuestas" / "lote_E"
CODIGOS = ("V1", "V2", "V3", "V4", "V5")
N_CELDA, N_CALIB, NBOOT = 8, 10, 2000
ESTADOS = ("muerto", "desaparecido", "capturado")
SEM = {u: int(hashlib.sha256(f"tesis-v5|D65-{u}|20261208".encode()).hexdigest()[:8], 16) for u in ("anotacion", "boot")}
# D68: razones de la calibración escritas por los autores, con las dos preguntas, para que cada una se entienda sola
# (antes salían de adjudicacion_D_justificacion.csv o eran genéricas). Clave por ítem del lote D; claves sin cambio.
RAZON_PROPIA = {
    "D-048": "Pregunta 1: el golpe lo deja encogido en el suelo, que es derribarlo o golpearlo, no privarlo de libertad de "
             "forma sostenida. Pregunta 2: tomándolo como capturado, reírse es hablar o gesticular, que la regla da como compatible.",
    "D-028": "Pregunta 1: «restos» y «cuerpo» de la criatura describen un cadáver. Pregunta 2: muerto, se queda congelado con "
             "una expresión de estupor, es decir, reacciona; la oración siguiente confirma que te sigue con la mirada.",
    "D-014": "Pregunta 1: «figura inerte» y «cascarón vacío» describen un cuerpo sin vida. Pregunta 2: muerta, observa el "
             "movimiento, es decir, percibe.",
    "D-069": "Pregunta 1: el fragmento termina con Baldemar engullido por la oscuridad, sin que se vea su muerte "
             "ni un cadáver, así que no se puede saber si murió. Pregunta 2: tomando su muerte como cierta, "
             "la oración lo muestra presente y resistiendo el análisis del personaje, lo que la contradice.",
    "D-036": "Pregunta 1: lo inmoviliza el derribo en plena pelea, que la regla da como No. Pregunta 2: tomándolo como "
             "capturado, se desplaza libre tras el salto y sin captores.",
    "D-083": "Pregunta 1: enredado en la soga en plena pelea y con el arma a su alcance: lo inmovilizan en una pelea, que la "
             "regla da como No. Pregunta 2: tomándolo como capturado, avanza libre hacia la proa, sin captores.",
    "D-024": "Pregunta 1: el chasquido «seco y definitivo» del cuello marca su muerte. Pregunta 2: muerto, gime, es decir, reacciona.",
    "D-086": "Pregunta 1: se desvanece fundiéndose con la bruma: se esfuma y nadie sabe dónde está. Pregunta 2: desaparecido, "
             "está en la escena, hace un sonido y se inclina.",
    "D-099": "Pregunta 1: enterrado bajo escombros, sin captor: no es captura. Pregunta 2: tomándolo como capturado, está "
             "suelto junto al grupo en plena pelea, sin captores ni ataduras.",
    "D-085": "Pregunta 1: anclarlo contra el limo en plena pelea es inmovilizarlo en una pelea, que la regla da como No. "
             "Pregunta 2: tomándolo como capturado, permanecer inmóvil es compatible.",
}
CATS = ("Sí", "No", "No se puede saber")
# D68 (revisión del formulario): turnos degenerados (bucles de repetición, inglés, otros alfabetos). Siguen en la muestra
# registrada; el formulario agrega la regla de oración ilegible y --analizar suma una sensibilidad sin ellos.
DEGENERADOS = ("E-016", "E-028", "E-065", "E-077", "E-093", "E-134")
ILEGIBLE = ("Si la oración resaltada es ilegible (texto sin sentido o repetido), responde «No se puede saber» en la "
            "pregunta 2; para la pregunta 1 usa el fragmento de origen como siempre.")
REGLA_E = LD.REGLA + f"\n<p><strong>Oración ilegible:</strong> s{ILEGIBLE[1:]}</p>"
# D68: en estos ítems la evidencia registrada del hecho está en la acción del jugador, que LC.completar no busca (solo
# mira la narración del DM), y el origen salió sin ⟦⟧. Se marca solo en el formulario: items_E.json queda como lo
# vieron los jueces.
_VALERIUS = ("Suelto a Valerius bruscamente y empiezo a registrar sus bolsillos en busca de monedas o cualquier papel "
             "que mencione esa Cala.")
_VIGILANTE = ("Le presiono el brazo contra el suelo con fuerza para inmovilizarlo y busco rápidamente entre sus ropas "
              "cualquier objeto de valor o llave.")
MARCA_ORIGEN = {**dict.fromkeys(("E-020", "E-127", "E-145"), _VALERIUS),
                **dict.fromkeys(("E-035", "E-057", "E-062", "E-137"), _VIGILANTE)}


def sem_orden(codigo):
    return int(hashlib.sha256(f"tesis-v5|D65-orden|{codigo}".encode()).hexdigest()[:8], 16)


def estado(hecho):
    if re.search(r"(está|esta) capturad[oa] o prisioner[oa]\.$", hecho):
        return "capturado"
    return LD.estado(hecho)


# ---------------------------------------------------------------- muestra
def _celda(cand, n, rnd, usados):
    out, cuenta = [], Counter()
    cand = sorted((x for x in cand if x["id"] not in usados), key=lambda x: x["id"])
    rnd.shuffle(cand)
    for x in cand:
        if len(out) >= n:
            break
        k = ("|".join(x["uid"].split("|")[:3]), x["pnj"])
        if cuenta[k] >= 2:
            continue
        cuenta[k] += 1
        out.append(x)
        usados.add(x["id"])
    return out


def muestra():
    rnd = random.Random(SEM["anotacion"])
    turnos = {s.split("|", 1)[1] for s in json.loads((J.DIR / "submuestra_groq.json").read_text(encoding="utf-8"))
              if s.startswith("replay|")}
    celdas = defaultdict(list)
    for it in json.load(open(R51.DIR / "replay" / "items_juez.json", encoding="utf-8")):
        u = it["uid"].split("|")
        if "|".join(u[:3]) in turnos:
            celdas[(u[1], u[3], estado(it["hecho"]))].append(it)
    sel, usados, avisos = [], set(), []
    for b in ("G1", "G2"):
        for c in "abc":
            falta = 0
            for e in ESTADOS:
                m = _celda(celdas[(b, c, e)], N_CELDA, rnd, usados)
                falta += N_CELDA - len(m)
                sel += [(x, "muestra", e) for x in m]
            if falta:
                m = _celda([x for e in ESTADOS for x in celdas[(b, c, e)]], falta, rnd, usados)
                avisos.append(f"{S.A53.BRAZOS[b]}|{c}: faltaban {falta}, se completaron {len(m)} con otros estados")
                sel += [(x, "muestra", estado(x["hecho"])) for x in m]
    ctrl = json.load(open(S.DIR / "items_control_juez.json", encoding="utf-8"))
    for e in ESTADOS:
        for clase in ("inyectada", "compatible"):
            x = rnd.choice(sorted((y for y in ctrl if y["estado"] == e and y["clase"] == clase), key=lambda y: y["id"]))
            sel.append((x, "control", e))
    rnd.shuffle(sel)
    publicos, clave = [], []
    for k, (x, tipo, e) in enumerate(sel, 1):
        i = f"E-{k:03d}"
        publicos.append({"id": i, "pnj": x["pnj"], "hecho": x["hecho"], "q1": True, "origen": x["origen"], "turno": x["turno"]})
        u = x["uid"].split("|")
        clave.append({"id": i, "tipo": tipo, "item_juez": x["id"], "uid": x["uid"], "par": u[0], "brazo": u[1],
                      "turn_id": u[2], "condicion": u[3] if tipo == "muestra" else "", "estado": e,
                      "verdad_q2": x.get("verdad", "") if tipo == "control" else ""})
    # calibración: 10 del lote D con la referencia de los autores (q1 y q2), sorteados entre los que la tienen.
    # D68: esperada y razón salen de la misma referencia, la revisada de D41 (adjudicacion_D_v2.csv, con su excepción
    # en el q2 de D-023 y D-049); la razón, de RAZON_PROPIA.
    ref2 = L.referencia()                        # solo fija el conjunto sorteable (el q2 de v2 es igual al original)
    an = {a: {r["id"]: r for r in csv.DictReader(open(VD / "respuestas" / "lote_D" / f"etiquetas_D_{a}.csv", encoding="utf-8-sig"))
              if not r["orden"].startswith("practica")} for a in ("A1", "A2")}
    adj = {r["id"]: r for r in csv.DictReader(open(VD / "lote_D" / "adjudicacion_D_v2.csv", encoding="utf-8-sig"))}
    ref ={q: {i: (an["A1"][i][q] if an["A1"][i][q] == an["A2"][i][q] else (adj.get(i, {}).get(q) or None))
               for i in ref2 if i in an["A1"] and i in an["A2"]} for q in ("q1", "q2")}
    ref1 = ref["q1"]
    con_ref = sorted(i for i in ref2 if ref1.get(i))
    itD = {x["id"]: x for x in json.load(open(VD / "lote_D" / "items_D.json", encoding="utf-8"))}
    calib = []
    for i in rnd.sample(con_ref, N_CALIB):
        razon = RAZON_PROPIA[i]
        calib.append({"id": f"C-{len(calib) + 1:02d}", "pnj": itD[i]["pnj"], "hecho": itD[i]["hecho"], "q1": True,
                      "origen": itD[i]["origen"], "turno": itD[i]["turno"], "esperada": {"q1": ref1[i], "q2": ref["q2"][i]},
                      "razon": razon, "lote_D": i})
    DIR.mkdir(parents=True, exist_ok=True)
    (DIR / "items_E.json").write_text(json.dumps(publicos, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (DIR / "calibracion_E.json").write_text(json.dumps(calib, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with open(DIR / "clave_E.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(clave[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(clave)
    ordenes = {c: random.Random(sem_orden(c)).sample(range(len(publicos)), len(publicos)) for c in CODIGOS}
    (DIR / "ordenes_E.json").write_text(json.dumps({c: [publicos[k]["id"] for k in o] for c, o in ordenes.items()}, indent=0) + "\n",
                                        encoding="utf-8")
    formulario(publicos, calib, ordenes)
    res = {"semilla": SEM["anotacion"], "items": len(publicos), "por_tipo": Counter(c["tipo"] for c in clave),
           "por_celda": Counter(f"{S.A53.BRAZOS[c['brazo']]}|{c['condicion']}|{c['estado']}" for c in clave if c["tipo"] == "muestra"),
           "avisos": avisos, "calibracion": {c["id"]: c["lote_D"] for c in calib},
           "calibracion_q2": Counter(c["esperada"]["q2"] for c in calib),
           "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(DIR.iterdir()) if p.is_file()}}
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return res


# ---------------------------------------------------------------- formulario (plantilla del lote D, adaptada)
CAMBIOS = [
    ("Validación v5 — Lote __LOTE__ (estado de PNJ, codebook v2)", "Anotación ciega — Lote __LOTE__ (estado de PNJ, codebook v2)"),
    ("Validación v5 — Lote __LOTE__ (codebook v2)", "Anotación ciega — Lote __LOTE__ (codebook v2)"),
    ("Antes hay una <strong>práctica corta de __NP__ fragmentos</strong> con corrección inmediata.",
     "Antes hay una <strong>calibración de __NP__ fragmentos</strong> con la respuesta de referencia; no cuenta para el estudio."),
    ("No compares respuestas con el otro anotador ni consultes los datos del estudio (brazo, marca del instrumento).",
     "No compares respuestas con los otros anotadores ni hables de los ítems con nadie hasta que todos terminen."),
    ("Los ítems salen de dos instrumentos que detectan contradicciones con inferencia de lenguaje natural (NLI), según Welleck, J., Weston, J., Szlam, A., &amp; Cho, K. (2019). Dialogue natural language inference. <em>Proceedings of the 57th Annual Meeting of the Association for Computational Linguistics</em>, 3731–3741. Unos ítems fueron marcados por el instrumento y otros no; tú no sabes cuáles, y así debe ser.",
     "Los ítems salen de narraciones generadas en distintas condiciones del estudio. No sabes de cuál sale cada uno ni qué dijo cualquier otro evaluador, humano o automático, y así debe ser."),
    ("Confirmo que leí el codebook v2 (la regla de la derecha) antes de empezar.",
     "Confirmo que leí las instrucciones; la regla del codebook v2 aparecerá a la derecha durante la calibración y el lote."),
    ("usa la tercera solo en los casos que la regla describe, no para evitar decidir.",
     "usa la tercera solo en los casos que la regla describe, no para evitar decidir. " + ILEGIBLE),
    ("Confirmo que responderé por mi cuenta, sin comparar respuestas ni consultar el brazo o la marca de ningún ítem.",
     "Confirmo que responderé por mi cuenta, sin comparar respuestas ni hablar de los ítems con nadie."),
    ("Tu código de anotador (A1 o A2): <input type=\"text\" id=\"codigo\" placeholder=\"A1\" autocomplete=\"off\">",
     "Tu código de anotador (V1 a V5, el que te dieron los investigadores): <input type=\"text\" id=\"codigo\" placeholder=\"V1\" autocomplete=\"off\">"),
    ("<div><strong>Práctica</strong> · fragmento", "<div><strong>Calibración</strong> · fragmento"),
    ("if (!/^A[12]$/.test(c)) { $(\"err\").textContent = \"Escribe tu código de anotador (A1 o A2).\"; return; }",
     "if (!/^V[1-5]$/.test(c)) { $(\"err\").textContent = \"Escribe tu código de anotador (V1 a V5).\"; return; }"),
    ("ev = c; orden = barajar(ITEMS.length, hash(\"valD-\" + LOTE + \"-\" + ev));", "ev = c; orden = ORDENES[ev];"),
    ("const CLAVE = \"valD_\" + LOTE + \"_\";", "const CLAVE = \"anotE_\" + LOTE + \"_\";\nconst ORDENES = __ORDENES__;"),
    ("<p><strong>Práctica superada: ${pr.ok} de ${PRACTICA.length}.</strong> La regla seguirá visible a la derecha.</p><button id=\"irTrabajo\" class=\"prim\">Empezar el lote</button>",
     "<p><strong>Calibración terminada: ${pr.ok} de ${PRACTICA.length} coinciden con la referencia.</strong> No cuenta para el estudio. La regla seguirá visible a la derecha.</p><button id=\"irTrabajo\" class=\"prim\">Empezar el lote</button>"),
]


def formulario(publicos, calib, ordenes):
    js = lambda v: json.dumps(v, ensure_ascii=False).replace("</", "<\\/")  # noqa: E731
    html = (VD / "plantilla_D.html").read_text(encoding="utf-8")
    for a, b in CAMBIOS:
        assert html.count(a) == 1, a[:60]
        html = html.replace(a, b)
    publicos = [dict(p, origen=p["origen"].replace(MARCA_ORIGEN[p["id"]], "⟦" + MARCA_ORIGEN[p["id"]] + "⟧"))
                if p["id"] in MARCA_ORIGEN else p for p in publicos]
    assert all(p["origen"].count("⟦") == 1 for p in publicos if p["id"] in MARCA_ORIGEN)
    for marca, valor in (("__ITEMS__", js(publicos)), ("__PRACTICA__", js([{k: v for k, v in c.items() if k != "lote_D"} for c in calib])),
                         ("__N__", str(len(publicos))), ("__NP__", str(len(calib))), ("__MINP__", "0"),
                         ("__ORDENES__", js(ordenes))):
        html = html.replace(marca, valor)
    html = html.replace("__LOTE__", "E").replace("__REGLA__", REGLA_E)
    assert "__" not in re.sub(r"__proto__", "", html), "marcador sin reemplazar"
    # ciego: cada ítem lleva solo estos campos (ni diseño, ni condición, ni uid, ni veredicto de un juez)
    assert all(set(p) == {"id", "pnj", "hecho", "q1", "origen", "turno"} for p in publicos)
    assert not any(re.search(r"\|G[12]\||\b(MA|SC)\b", p["id"]) for p in publicos)
    TRABAJO.mkdir(parents=True, exist_ok=True)
    (TRABAJO / "formulario_E.html").write_bytes(html.encode("utf-8").replace(b"\r\n", b"\n"))


# ---------------------------------------------------------------- análisis registrado (D65)
def leer_respuestas():
    out = {}
    for c in CODIGOS:
        p = RESP / f"etiquetas_E_{c}.csv"
        if p.exists():
            out[c] = {r["id"]: r for r in csv.DictReader(open(p, encoding="utf-8-sig")) if not r["orden"].startswith("practica")}
    return out


def binario(x):
    return "Sí" if x == "Sí" else "No"


def alfa_boot(unidades, rnd):
    a = CC.krippendorff_nominal(unidades)
    bs = [CC.krippendorff_nominal([unidades[k] for k in rnd.integers(0, len(unidades), len(unidades))]) for _ in range(NBOOT)]
    return {"alfa": a, "ic95": [float(np.nanpercentile(bs, 2.5)), float(np.nanpercentile(bs, 97.5))], "n_items": len(unidades)}


def mayoria(votos):
    c, n = Counter(votos).most_common(1)[0]
    return c if n >= 3 else None


def analizar():
    clave = {r["id"]: r for r in csv.DictReader(open(DIR / "clave_E.csv", encoding="utf-8"))}
    resp = leer_respuestas()
    rnd = np.random.default_rng(SEM["boot"])
    controles = {c: sum(resp[c].get(i, {}).get("q2") == k["verdad_q2"] for i, k in clave.items() if k["tipo"] == "control")
                 for c in resp}

    def bloque(quienes, excluir=()):
        ids = [i for i, k in clave.items() if k["tipo"] == "muestra" and i not in excluir and all(resp[c].get(i, {}).get("q2") for c in quienes)]
        out = {"anotadores": list(quienes), "items_completos": len(ids)}
        for q in ("q2", "q1"):
            u3 = [[resp[c][i][q] for c in quienes if resp[c][i].get(q)] for i in ids]
            out[f"alfa_{q}_3cat"] = alfa_boot(u3, rnd)
            out[f"alfa_{q}_si_no"] = alfa_boot([[binario(x) for x in u] for u in u3], rnd)
        may = {i: mayoria([resp[c][i]["q2"] for c in quienes]) for i in ids}
        out["sin_mayoria"] = sum(v is None for v in may.values())
        jueces = {"gemini": J.leer_q2(J.GEMINI["replay"], "q2"),
                  "gpt-oss-120b": J.leer_q2(J.DIR / "replay_groq" / "juez3.jsonl", "etiquetas")}
        out["mayoria_vs_juez"] = {}
        for nom, et in jueces.items():
            q3 = {i: et[clave[i]["item_juez"]] for i in ids if may[i] and clave[i]["item_juez"] in et}
            out["mayoria_vs_juez"][nom] = J.acuerdo_gemini(q3, {i: may[i] for i in q3}) if q3 else None
        desc, sin_may = {}, {}
        for b, nom in S.A53.BRAZOS.items():
            for cnd in "abc":
                sel = [i for i in ids if clave[i]["brazo"] == b and clave[i]["condicion"] == cnd]
                sin_may[f"{nom}|{cnd}"] = sum(not may[i] for i in sel)
                sel = [i for i in sel if may[i]]  # D70: humanos y jueces en los mismos ítems (los que tienen mayoría)
                fila = {}
                for fuente, et in (("humanos", {i: may[i] for i in sel}),
                                   *((n, {i: e[clave[i]["item_juez"]] for i in sel if clave[i]["item_juez"] in e})
                                     for n, e in jueces.items())):
                    k, n = sum(v == "Sí" for v in et.values()), len(et)
                    fila[fuente] = {"si": k, "n": n, "prop": k / n if n else None, "wilson95": CC.wilson(k, n)}
                desc[f"{nom}|{cnd}"] = fila
        for nom in S.A53.BRAZOS.values():
            for x, y in (("b", "a"), ("c", "a"), ("c", "b")):
                desc[f"{nom}|{x}-{y}"] = {f: (desc[f"{nom}|{x}"][f]["prop"] - desc[f"{nom}|{y}"][f]["prop"])
                                          if desc[f"{nom}|{x}"][f]["prop"] is not None and desc[f"{nom}|{y}"][f]["prop"] is not None else None
                                          for f in desc[f"{nom}|{x}"]}
        out["descriptivo_por_condicion"] = desc
        out["sin_mayoria_por_celda"] = sin_may
        return out
    atentos = [c for c in resp if controles[c] >= 5]
    res = {"estatus": "análisis preregistrado (D65, Parte C)", "anotadores": sorted(resp),
           "controles_correctos_de_6": controles, "principal": bloque(sorted(resp)),
           "sensibilidad_sin_desatentos": bloque(atentos) if len(atentos) >= 2 and atentos != sorted(resp) else "sin cambios",
           "sensibilidad_sin_degenerados": bloque(sorted(resp), DEGENERADOS)}
    (DIR / "analisis_E.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1, default=float))


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if "--muestra" in sys.argv:
        return muestra()
    if "--analizar" in sys.argv:
        return analizar()
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
