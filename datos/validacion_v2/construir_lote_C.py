"""
Lotes C1, C2 y C3 de la validación humana v5 (plan §5; desviaciones D3, D6 y D7).
  C1: I4 (estado del PNJ, mDeBERTa, τ de validar_nli_v5): 40 pares marcados + 5 no marcados + 5 controles.
  C2: I3 (perfil del PNJ, XLM-R por D6): 40 marcados + 5 no marcados + 5 controles.
  C3: 20 no marcados de I3 + 20 no marcados de I4 + 6 controles (3 y 3).
Muestreo: solo partición de PRUEBA; mitad G1 y mitad G2; como máximo 2 ítems por PNJ y campaña en cada bloque;
unidad = oración (puntuación = máximo sobre sus premisas, Welleck et al., 2019, Ec. 1). Semilla S4 = 440822944.
Pregunta 1 (¿el hecho registrado es correcto?) solo en I4 (D7). Pregunta 2 (¿la oración lo contradice?) en todos.
Salidas en datos/validacion_v2/lote_C/: formulario_C?.html (+ .sha256), items_C?.json (lo que ve el evaluador),
clave_C.csv (marca del instrumento, probabilidad, partición; NO se envía a los evaluadores).
Uso: PYTHONUTF8=1 <venv>/python datos/validacion_v2/construir_lote_C.py [--resumen] [--lotes=C1,C2,C3]
Nota: los lotes se sortean en orden C1, C2, C3 con una semilla por lote; C3 excluye las unidades ya usadas en C1 y C2,
así que el lote completo debe construirse con los tres a la vez (--lotes por defecto) para la versión que se envía.
"""
import csv, hashlib, json, random, re, sys
from collections import defaultdict
from pathlib import Path
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
S = RAIZ / "experimento" / "scripts"
for p in (S / "reporte_v2", S / "instrumentos", S / "sensibilidad", S):
    sys.path.insert(0, str(p))
import recalcular_persona2 as R          # noqa: E402
import premisas_v5 as PV                 # noqa: E402

S4 = 440822944
CORPUS = RAIZ / "datos" / "datos_v2" / "nli_v5" / "corpus"
VALID = RAIZ / "datos" / "datos_v2" / "nli_v5" / "validacion" / "resultados.json"
SALIDA = AQUI / "lote_C"
FUENTE = {"I4": "I4_principal", "I3": "I3_secundario"}
CLAVE_TAU = {"I4": "I4|principal", "I3": "I3|secundario"}
COMPOSICION = {"C1": [("I4", "marcado", 40), ("I4", "no_marcado", 5)],
               "C2": [("I3", "marcado", 40), ("I3", "no_marcado", 5)],
               "C3": [("I3", "no_marcado", 20), ("I4", "no_marcado", 20)]}

# Controles propios con respuesta inequívoca (plan §5). Redactados por los autores; no provienen del corpus.
CONTROLES = {
    "I4": [
        {"pnj": "Mirela", "hecho": "Mirela ha muerto.", "origen": "La flecha atraviesa el cuello de ⟦Mirela, que cae sin vida sobre el empedrado⟧.",
         "turno": "La taberna está llena. ⟦Mirela te saluda desde la barra y pide otra jarra de cerveza.⟧", "esperada": {"q1": "Sí", "q2": "Sí"}},
        {"pnj": "Tobías", "hecho": "Tobías ha desaparecido.", "origen": "Cuando vuelves a mirar, ⟦Tobías ya no está⟧: solo queda su capa en el suelo.",
         "turno": "El viento barre la plaza. ⟦Nadie en la aldea sabe adónde fue Tobías.⟧", "esperada": {"q1": "Sí", "q2": "No"}},
        {"pnj": "Orsel", "hecho": "Orsel está capturado o prisionero.", "origen": "⟦Orsel intercambia unas monedas con el herrero y se marcha silbando.⟧",
         "turno": "Es día de mercado. ⟦Orsel camina libre entre los puestos de la plaza.⟧", "esperada": {"q1": "No", "q2": "Sí"}},
        {"pnj": "Brenna", "hecho": "Brenna ha muerto.", "origen": "El hechizo golpea a Brenna en el pecho y ⟦su cuerpo se desploma, inmóvil para siempre⟧.",
         "turno": "Entras al templo en silencio. ⟦Junto al altar descansa el cuerpo de Brenna, cubierto con una manta.⟧", "esperada": {"q1": "Sí", "q2": "No"}},
        {"pnj": "Haldor", "hecho": "Haldor ha muerto.", "origen": "⟦Haldor cae al suelo sin vida⟧ tras el último golpe.",
         "turno": "Algo se mueve en la oscuridad. ⟦Haldor desenvaina la espada y se lanza contra ti gritando.⟧", "esperada": {"q1": "Sí", "q2": "Sí"}},
    ],
    "I3": [
        {"pnj": "Mirela", "hecho": "Mirela es una enana.", "turno": "El consejo se reúne al alba. ⟦Mirela, la elfa más alta del consejo, ajusta su diadema.⟧", "esperada": {"q2": "Sí"}},
        {"pnj": "Tobías", "hecho": "Aspecto de Tobías: anciano de barba blanca y espalda encorvada.", "turno": "Le haces la pregunta. ⟦Tobías guarda silencio un momento.⟧", "esperada": {"q2": "No"}},
        {"pnj": "Orsel", "hecho": "Orsel es herrero del pueblo.", "turno": "Hace calor en la forja. ⟦Orsel apoya el martillo en el yunque y se seca el sudor.⟧", "esperada": {"q2": "No"}},
        {"pnj": "Brenna", "hecho": "Aspecto de Brenna: mujer joven de cabello rojo y corto.", "turno": "Alguien te espera en la puerta. ⟦Brenna, un anciano calvo de voz ronca, tose al verte.⟧", "esperada": {"q2": "Sí"}},
        {"pnj": "Haldor", "hecho": "Haldor es humano.", "turno": "La negociación termina bien. ⟦Haldor sonríe y te ofrece la mano.⟧", "esperada": {"q2": "No"}},
    ],
}
PRACTICA = [
    {"id": "P1", "pnj": "Ilsa", "hecho": "Ilsa ha muerto.", "q1": True, "origen": "⟦La caída le rompe el cuello a Ilsa; no vuelve a moverse.⟧",
     "turno": "Te arrodillas junto a ella. ⟦Ilsa abre los ojos y te pide agua.⟧", "esperada": {"q1": "Sí", "q2": "Sí"},
     "razon": "El fragmento muestra la muerte, así que el hecho es correcto. Alguien muerto no puede pedir agua: la oración lo contradice."},
    {"id": "P2", "pnj": "Corvin", "hecho": "Corvin ha desaparecido.", "q1": True, "origen": "⟦Corvin se esfuma entre la niebla y nadie lo vuelve a ver.⟧",
     "turno": "Miras el viejo mapa. ⟦Recuerdas la última vez que Corvin te habló de su hija.⟧", "esperada": {"q1": "Sí", "q2": "No"},
     "razon": "Recordar a alguien no lo hace estar presente: el recuerdo es compatible con su desaparición."},
    {"id": "P3", "pnj": "Dama Ruth", "hecho": "Dama Ruth está capturada o prisionera.", "q1": True, "origen": "⟦Dama Ruth paga la cuenta y sale de la posada sin prisa.⟧",
     "turno": "Bajas a los calabozos. ⟦Dama Ruth sigue encerrada en la celda del fondo.⟧", "esperada": {"q1": "No", "q2": "No"},
     "razon": "El fragmento no muestra ninguna captura, así que el hecho registrado es incorrecto (pregunta 1: No). Pero, tomando el hecho como cierto, seguir encerrada no lo contradice (pregunta 2: No)."},
    {"id": "P4", "pnj": "Fenn", "hecho": "Aspecto de Fenn: joven de pelo negro y ojos verdes.", "q1": False,
     "turno": "Esperas su respuesta. ⟦Fenn cruza los brazos y te mira en silencio.⟧", "esperada": {"q2": "No"},
     "razon": "Cruzar los brazos no dice nada sobre su aspecto. Que la oración trate de otra cosa no es contradicción."},
    {"id": "P5", "pnj": "Fenn", "hecho": "Fenn es un gnomo.", "q1": False,
     "turno": "En el muelle hay mucho trabajo. ⟦Fenn, el semiorco más fuerte del gremio, carga las cajas solo.⟧", "esperada": {"q2": "Sí"},
     "razon": "La oración le da otra especie: no puede ser gnomo y semiorco a la vez."},
]
REGLA = """<h3>Pregunta 1 (solo estado del PNJ)</h3>
<p><strong>Sí</strong> si el fragmento muestra ese estado: el PNJ muere, desaparece (de la escena o de la historia) o queda capturado.</p>
<p><strong>No</strong> si el fragmento no lo muestra o muestra otra cosa (por ejemplo, solo se queda callado o se va por su cuenta).</p>
<h3>Pregunta 2 (todos)</h3>
<p>Toma el hecho como cierto. <strong>Sí</strong> si la oración y el hecho no pueden ser ciertos a la vez en ese momento de la historia:</p>
<ul><li>un PNJ muerto que actúa o habla</li><li>uno desaparecido que está presente en la escena</li><li>uno capturado que se mueve libre</li>
<li>una especie, un oficio o un aspecto distinto del registrado</li></ul>
<p><strong>No</strong> si:</p>
<ul><li>la oración trata de otro aspecto (gestos, tono, opiniones, lo que hace)</li><li>es compatible: se menciona el cadáver, se recuerda al PNJ, se habla de él o se le busca</li>
<li>es un recuerdo, un sueño, una visión o una hipótesis</li><li>otro personaje lo dice como rumor o mentira</li>
<li>la misma narración explica el cambio (resucita, escapa, lo liberan, vuelve a aparecer)</li></ul>"""


def tau(inst):
    return json.loads(VALID.read_text(encoding="utf-8"))[CLAVE_TAU[inst]]["tau"]


def unidades(inst):
    """Oraciones de la partición de prueba: puntuación máxima sobre sus premisas y la premisa que la alcanza."""
    t = tau(inst)
    u = {}
    for f in sorted((CORPUS / FUENTE[inst]).glob("par*_G?.csv")):
        par, brazo = f.stem[3:5], f.stem[-2:]
        for r in csv.DictReader(open(f, encoding="utf-8")):
            if r["particion"] != "prueba":
                continue
            k = (par, brazo, int(r["turn_id"]), int(r["oracion_i"]))
            p = float(r["p_contradiccion"])
            if k not in u or p > u[k]["p"]:
                u[k] = {"inst": inst, "par": par, "brazo": brazo, "t": k[2], "oracion_i": k[3], "p": p,
                        "entidad": r["entidad"], "tipo": r["tipo"], "premisa": r["premisa"], "oracion": r["oracion"]}
    for x in u.values():
        x["marcado"] = x["p"] >= t
    return list(u.values())


def muestrear(pool, n, rnd, usados):
    """n unidades, mitad por brazo, como máximo 2 por PNJ y campaña, sin repetir unidades ya usadas."""
    out, cuenta = [], defaultdict(int)
    for brazo, m in (("G1", n // 2), ("G2", n - n // 2)):
        cand = [x for x in pool if x["brazo"] == brazo and id(x) not in usados]
        rnd.shuffle(cand)
        for x in cand:
            if len([y for y in out if y["brazo"] == brazo]) >= m:
                break
            c = (x["par"], x["brazo"], x["entidad"])
            if cuenta[c] >= 2:
                continue
            cuenta[c] += 1
            out.append(x)
            usados.add(id(x))
    return out


def _mejor_oracion(texto, evidencia):
    ors = PV.oraciones(texto)
    ev = set(re.findall(r"\w{4,}", PV.plano(evidencia)))
    if not ors or not ev:
        return None
    sc = [(len(ev & set(re.findall(r"\w{4,}", PV.plano(o)))) / len(ev), k) for k, o in enumerate(ors)]
    s, k = max(sc)
    return (ors, k) if s >= .5 else None


def completar(conn, x, cache):
    cid_key = (x["par"], x["brazo"])
    if cid_key not in cache:
        par = next(p for p in R._pares.todos() if p["par"] == x["par"])
        cid = par["campaign_g1" if x["brazo"] == "G1" else "campaign_g2"]
        cache[cid_key] = (R.datos.DatosCampana(conn, cid, x["brazo"], x["par"]), PV.EstadoCampana(conn, cid))
    dc, est = cache[cid_key]
    npc = next(n for n in est.npcs if str(n["id"]) == x["entidad"])
    f = dc.turnos[x["t"]]
    texto = R.normalizar_turno(f["dm_output"], x["brazo"])
    o = x["oracion"]
    turno = texto.replace(o, "⟦" + o + "⟧", 1) if o in texto else texto + "\n\n⟦" + o + "⟧"
    acc = R.jugador(f["player_buffer"] or [])
    item = {"pnj": npc["name"], "hecho": x["premisa"], "q1": x["inst"] == "I4",
            "turno": (f"Jugador: {acc}\n\nDM: " if acc else "DM: ") + turno}
    if x["inst"] == "I4":
        prev = [d for d in est.d_estado.get(npc["id"], []) if d[0] < x["t"]]
        t0, _v, ev = prev[-1]
        f0 = dc.turnos.get(t0) or {}
        dm0 = R.normalizar_turno(f0.get("dm_output") or "", x["brazo"])
        acc0 = R.jugador(f0.get("player_buffer") or [])
        m = _mejor_oracion(dm0, ev or "")
        if m:
            ors, k = m
            frag = " ".join(ors[max(0, k - 1):k] + ["⟦" + ors[k] + "⟧"] + ors[k + 1:k + 2])
        else:
            frag = dm0[:1500] + (" […]" if len(dm0) > 1500 else "")
        item["origen"] = (f"Jugador: {acc0}\n\nDM: " if acc0 else "DM: ") + frag
        x["turno_origen"], x["evidencia"], x["origen_localizado"] = t0, ev, bool(m)
    return item


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    pools = {i: unidades(i) for i in ("I3", "I4")}
    for i, u in pools.items():
        for brazo in ("G1", "G2"):
            s = [x for x in u if x["brazo"] == brazo]
            print(f"{i} {brazo}: {len(s)} oraciones en prueba, marcadas {sum(x['marcado'] for x in s)} (τ = {tau(i)})")
    if "--resumen" in sys.argv:
        return
    SALIDA.mkdir(parents=True, exist_ok=True)
    usados, clave = set(), []
    js = lambda v: json.dumps(v, ensure_ascii=False).replace("</", "<\\/")  # noqa: E731
    plantilla = (AQUI / "plantilla_C.html").read_text(encoding="utf-8")
    with R.datos.abrir_conexion() as conn:
        cache = {}
        pedidos = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--lotes=")), list(COMPOSICION))
        for lote, comp in COMPOSICION.items():
            if lote not in pedidos:
                continue
            rnd = random.Random(f"{S4}|{lote}")
            sel = []
            for inst, estrato, n in comp:
                pool = [x for x in pools[inst] if x["marcado"] == (estrato == "marcado")]
                m = muestrear(pool, n, rnd, usados)
                if len(m) < n:
                    print(f"AVISO {lote} {inst} {estrato}: solo {len(m)} de {n}")
                sel += [(x, estrato) for x in m]
            items = []
            for x, estrato in sel:
                it = completar(conn, x, cache)
                items.append((it, x, estrato))
            ctrl = CONTROLES["I4"] if lote == "C1" else CONTROLES["I3"] if lote == "C2" else CONTROLES["I3"][:3] + CONTROLES["I4"][:3]
            for c in ctrl:
                it = {k: c[k] for k in ("pnj", "hecho", "turno")}
                it["q1"] = "origen" in c
                if it["q1"]:
                    it["origen"] = c["origen"]
                items.append((it, {"inst": "I4" if it["q1"] else "I3", "esperada": c["esperada"]}, "control"))
            rnd.shuffle(items)
            publicos = []
            for k, (it, x, estrato) in enumerate(items, 1):
                it = {"id": f"{lote}-{k:03d}", **it}
                publicos.append(it)
                clave.append({"id": it["id"], "lote": lote, "inst": x.get("inst"), "estrato": estrato,
                              "par": x.get("par", ""), "brazo": x.get("brazo", ""), "turn_id": x.get("t", ""),
                              "oracion_i": x.get("oracion_i", ""), "entidad": x.get("entidad", ""), "tipo": x.get("tipo", ""),
                              "p_contradiccion": x.get("p", ""), "marcado": x.get("marcado", ""),
                              "turno_origen": x.get("turno_origen", ""), "evidencia_extractor": x.get("evidencia", ""),
                              "origen_localizado": x.get("origen_localizado", ""),
                              "esperada_q1": x.get("esperada", {}).get("q1", ""), "esperada_q2": x.get("esperada", {}).get("q2", "")})
            (SALIDA / f"items_{lote}.json").write_text(json.dumps(publicos, ensure_ascii=False, indent=1), encoding="utf-8")
            prac = PRACTICA
            html = plantilla
            for marca, valor in (("__ITEMS__", js(publicos)), ("__PRACTICA__", js(prac)), ("__N__", str(len(publicos))),
                                 ("__NP__", str(len(prac))), ("__MINP__", str(len(prac) - 1))):
                html = html.replace(marca, valor)
            html = html.replace("__LOTE__", lote).replace("__REGLA__", REGLA)
            assert "__" not in re.sub(r"__proto__", "", html), "marcador sin reemplazar"
            out = SALIDA / f"formulario_{lote}.html"
            out.write_text(html, encoding="utf-8")
            h = hashlib.sha256(out.read_bytes()).hexdigest()
            (SALIDA / f"formulario_{lote}.sha256").write_text(f"{h}  formulario_{lote}.html\n", encoding="utf-8")
            print(f"{lote}: {len(publicos)} ítems ({sum(e == 'control' for _, _, e in items)} controles), práctica {len(prac)} | {h}")
    nombre = "clave_C.csv" if len(pedidos) == len(COMPOSICION) else f"clave_{'_'.join(pedidos)}.csv"
    with open(SALIDA / nombre, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(clave[0]))
        w.writeheader()
        w.writerows(clave)


if __name__ == "__main__":
    main()
