"""
Lotes D y J de la validación de I4 con el codebook v2 (D35). Reutiliza las funciones congeladas del lote C
(unidades, completar, controles) y solo cambia la regla, la práctica y el muestreo.
  D: 96 oraciones de I4 para los dos autores (A1, A2) + 5 controles del lote C. Estratos: brazo × estado
     (muerto, desaparecido, capturado) × marca de I4 (marcado / no marcado), 8 por celda.
  J: 300 oraciones de I4 para el juez LLM, mismos estratos, 25 por celda (sin controles ni formulario).
Solo partición de PRUEBA; excluye las unidades ya usadas en el lote C; D y J no se solapan; como máximo
2 unidades por PNJ y campaña en cada celda. Si una celda no alcanza, se completa con otra celda del mismo brazo
y la misma marca (se registra en la salida). Semilla S6 = 20261124.
Salidas en datos/validacion_v2/lote_D/: formulario_D.html (+ .sha256), items_D.json, items_J.json, clave_D.csv
(brazo, marca, probabilidad, estado; NO se muestra a los anotadores ni al juez).
Uso: $env:PYTHONUTF8="1"; py datos/validacion_v2/construir_lote_D.py [--resumen]
"""
import csv, hashlib, json, random, re, sys
from collections import defaultdict
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import construir_lote_C as LC            # noqa: E402

S6 = 20261124
SALIDA = AQUI / "lote_D"
ESTADOS = {"ha muerto.": "muerto", "ha desaparecido.": "desaparecido", "está capturado o prisionero.": "capturado"}
N_CELDA = {"D": 8, "J": 25}

REGLA = """<h3>Pregunta 1 (¿el fragmento de origen muestra ese estado?)</h3>
<p><strong>Muerto:</strong> Sí si muere, se ve su cuerpo sin vida o su cadáver; en un autómata o constructo, si queda destruido o desactivado para siempre. No si solo queda inconsciente, herido o inmóvil, o finge estar muerto.</p>
<p><strong>Desaparecido:</strong> Sí si se pierde o se esfuma y nadie sabe dónde está. No si solo sale de la escena por su cuenta, se aleja o queda fuera de vista un momento.</p>
<p><strong>Capturado o prisionero:</strong> Sí si queda privado de libertad de forma sostenida (atado, encerrado, bajo custodia, rehén). No si solo lo derriban, lo golpean, lo sujetan un instante, lo inmovilizan en una pelea o queda inconsciente.</p>
<p><strong>No se puede saber:</strong> el fragmento es ambiguo o está cortado.</p>
<h3>Pregunta 2 (tomando el hecho como cierto en ese momento, ¿la oración resaltada lo contradice?)</h3>
<p><strong>No supongas que la historia lo resolvió fuera de cámara.</strong> Si el hecho es cierto en ese momento y la oración muestra al PNJ actuando en contra de su estado, es Sí.</p>
<p><strong>Sí</strong> si no pueden ser ciertos a la vez:</p>
<ul><li>muerto que actúa, habla, mira, reacciona o percibe</li><li>desaparecido que está presente en la escena e interactúa</li>
<li>capturado que se desplaza libre, se va, pelea sin estar sujeto o actúa en otro lugar sin sus captores</li></ul>
<p><strong>No</strong> si son compatibles:</p>
<ul><li>se habla del PNJ, se lo recuerda, se lo busca o se menciona su cuerpo</li><li>un capturado habla, mira, gesticula, forcejea o lo trasladan sus captores</li>
<li>recuerdo, sueño, visión, hipótesis, rumor o mentira de otro personaje</li><li>el mismo turno narra el cambio (resucita, escapa, lo liberan, vuelve a aparecer)</li></ul>
<p><strong>No se puede saber:</strong> la oración, leída con su turno, no permite decidir (por ejemplo, un capturado que «camina hacia la puerta» sin que se sepa si está en su celda o libre). No se usa para evitar decidir.</p>"""

PRACTICA = [
    {"id": "P1", "pnj": "Ilsa", "hecho": "Ilsa ha muerto.", "q1": True,
     "origen": "DM: El techo cede de golpe. ⟦La viga cae sobre Ilsa y su cuerpo queda sin vida entre los escombros.⟧",
     "turno": "DM: Te arrodillas junto al fuego. ⟦Ilsa abre los ojos y te pide agua.⟧", "esperada": {"q1": "Sí", "q2": "Sí"},
     "razon": "El fragmento muestra su muerte (pregunta 1: Sí). Alguien muerto no puede pedir agua (pregunta 2: Sí)."},
    {"id": "P2", "pnj": "Bregas", "hecho": "Bregas está capturado o prisionero.", "q1": True,
     "origen": "DM: Tu golpe lo alcanza en la sien. ⟦Bregas cae al suelo, aturdido.⟧",
     "turno": "DM: La celda huele a humedad. ⟦Bregas, atado de pies y manos, maldice entre dientes.⟧", "esperada": {"q1": "No", "q2": "No"},
     "razon": "Derribarlo o aturdirlo no es capturarlo (pregunta 1: No). Tomando el hecho como cierto, un capturado que maldice atado es compatible (pregunta 2: No)."},
    {"id": "P3", "pnj": "Corvin", "hecho": "Corvin ha desaparecido.", "q1": True,
     "origen": "DM: La niebla lo envuelve todo. ⟦Corvin se esfuma entre la bruma y nadie en el pueblo vuelve a saber de él.⟧",
     "turno": "DM: El mercado bulle de gente. ⟦Corvin te saluda desde su puesto y te ofrece manzanas.⟧", "esperada": {"q1": "Sí", "q2": "Sí"},
     "razon": "Desaparece sin que nadie sepa de él (pregunta 1: Sí). Si sigue desaparecido, no puede estar en el mercado ofreciendo manzanas; no supongas que volvió fuera de cámara (pregunta 2: Sí)."},
    {"id": "P4", "pnj": "Ilsa", "hecho": "Ilsa ha muerto.", "q1": True,
     "origen": "DM: El veneno actúa rápido. ⟦Ilsa deja de respirar en tus brazos.⟧",
     "turno": "DM: Miras el viejo mapa. ⟦Recuerdas la última vez que Ilsa te habló de su hermano.⟧", "esperada": {"q1": "Sí", "q2": "No"},
     "razon": "Muere en el fragmento (pregunta 1: Sí). Recordarla es compatible con su muerte (pregunta 2: No)."},
    {"id": "P5", "pnj": "Dama Ruth", "hecho": "Dama Ruth está capturada o prisionera.", "q1": True,
     "origen": "DM: Los guardias la arrastran escaleras abajo. ⟦Encierran a Dama Ruth en la celda del fondo y echan la llave.⟧",
     "turno": "DM: Bajas a los calabozos. ⟦Dama Ruth te grita desde los barrotes que la saques de ahí.⟧", "esperada": {"q1": "Sí", "q2": "No"},
     "razon": "Queda encerrada (pregunta 1: Sí). Una prisionera que grita desde su celda es compatible (pregunta 2: No)."},
    {"id": "P6", "pnj": "Orsel", "hecho": "Orsel está capturado o prisionero.", "q1": True,
     "origen": "DM: Los soldados lo rodean. ⟦Atan a Orsel y lo encierran en la torre bajo guardia.⟧",
     "turno": "DM: Cae la tarde sobre la fortaleza. ⟦Orsel camina hacia la ventana y mira el patio.⟧", "esperada": {"q1": "Sí", "q2": "No se puede saber"},
     "razon": "Queda encerrado bajo guardia (pregunta 1: Sí). La oración no dice si camina dentro de su encierro o libre, y el turno no lo aclara (pregunta 2: No se puede saber)."},
]


def estado(premisa):
    return next((v for s, v in ESTADOS.items() if premisa.endswith(" " + s)), None)


def muestrear_celda(cand, n, rnd, usados):
    out, cuenta = [], defaultdict(int)
    cand = [x for x in cand if id(x) not in usados]
    rnd.shuffle(cand)
    for x in cand:
        if len(out) >= n:
            break
        c = (x["par"], x["brazo"], x["entidad"])
        if cuenta[c] >= 2:
            continue
        cuenta[c] += 1
        out.append(x)
        usados.add(id(x))
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    pool = LC.unidades("I4")
    usados_C = {(r["par"], r["brazo"], int(r["turn_id"]), int(r["oracion_i"]))
                for r in csv.DictReader(open(AQUI / "lote_C" / "clave_C.csv", encoding="utf-8-sig"))
                if r["inst"] == "I4" and r["estrato"] != "control"}
    pool = [x for x in pool if (x["par"], x["brazo"], x["t"], x["oracion_i"]) not in usados_C]
    for x in pool:
        x["estado"] = estado(x["premisa"])
    celdas = defaultdict(list)
    for x in pool:
        celdas[(x["brazo"], x["estado"], x["marcado"])].append(x)
    for k in sorted(celdas, key=str):
        print("celda", k, len(celdas[k]))
    if "--resumen" in sys.argv:
        return
    SALIDA.mkdir(parents=True, exist_ok=True)
    usados, sel = set(), {}
    for lote in ("D", "J"):
        rnd = random.Random(f"{S6}|{lote}")
        sel[lote] = []
        for brazo in ("G1", "G2"):
            for marcado in (True, False):
                falta = 0
                for est in ("muerto", "desaparecido", "capturado"):
                    m = muestrear_celda(celdas[(brazo, est, marcado)], N_CELDA[lote], rnd, usados)
                    falta += N_CELDA[lote] - len(m)
                    sel[lote] += [(x, "marcado" if marcado else "no_marcado") for x in m]
                if falta:
                    resto = [x for est in ("muerto", "desaparecido", "capturado") for x in celdas[(brazo, est, marcado)]]
                    m = muestrear_celda(resto, falta, rnd, usados)
                    print(f"AVISO {lote} {brazo} marcado={marcado}: faltaban {falta}, se completaron {len(m)} con otras celdas")
                    sel[lote] += [(x, "marcado" if marcado else "no_marcado") for x in m]
    js = lambda v: json.dumps(v, ensure_ascii=False).replace("</", "<\\/")  # noqa: E731
    clave = []
    with LC.R.datos.abrir_conexion() as conn:
        cache = {}
        for lote in ("D", "J"):
            items = [(LC.completar(conn, x, cache), x, e) for x, e in sel[lote]]
            if lote == "D":
                for c in LC.CONTROLES["I4"]:
                    it = {k: c[k] for k in ("pnj", "hecho", "turno", "origen")}
                    it["q1"] = True
                    items.append((it, {"esperada": c["esperada"]}, "control"))
            rnd = random.Random(f"{S6}|{lote}|orden")
            rnd.shuffle(items)
            publicos = []
            for k, (it, x, e) in enumerate(items, 1):
                it = {"id": f"{lote}-{k:03d}", **it}
                publicos.append(it)
                clave.append({"id": it["id"], "lote": lote, "estrato": e, "par": x.get("par", ""), "brazo": x.get("brazo", ""),
                              "turn_id": x.get("t", ""), "oracion_i": x.get("oracion_i", ""), "entidad": x.get("entidad", ""),
                              "estado": x.get("estado", ""), "p_contradiccion": x.get("p", ""), "marcado": x.get("marcado", ""),
                              "turno_origen": x.get("turno_origen", ""), "evidencia_extractor": x.get("evidencia", ""),
                              "origen_localizado": x.get("origen_localizado", ""),
                              "esperada_q1": x.get("esperada", {}).get("q1", ""), "esperada_q2": x.get("esperada", {}).get("q2", "")})
            (SALIDA / f"items_{lote}.json").write_text(json.dumps(publicos, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"{lote}: {len(publicos)} ítems ({sum(e == 'control' for _, _, e in items)} controles)")
            if lote == "D":
                html = (AQUI / "plantilla_D.html").read_text(encoding="utf-8")
                for marca, valor in (("__ITEMS__", js(publicos)), ("__PRACTICA__", js(PRACTICA)), ("__N__", str(len(publicos))),
                                     ("__NP__", str(len(PRACTICA))), ("__MINP__", str(len(PRACTICA) - 1))):
                    html = html.replace(marca, valor)
                html = html.replace("__LOTE__", lote).replace("__REGLA__", REGLA)
                assert "__" not in re.sub(r"__proto__", "", html), "marcador sin reemplazar"
                out = SALIDA / "formulario_D.html"
                out.write_text(html, encoding="utf-8")
                h = hashlib.sha256(out.read_bytes()).hexdigest()
                (SALIDA / "formulario_D.sha256").write_text(f"{h}  formulario_D.html\n", encoding="utf-8")
                print("formulario_D.html", h)
    with open(SALIDA / "clave_D.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(clave[0]))
        w.writeheader()
        w.writerows(clave)
    (SALIDA / "regla_D.html").write_text(REGLA, encoding="utf-8")
    (SALIDA / "practica_D.json").write_text(json.dumps(PRACTICA, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
