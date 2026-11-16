"""
Lotes B1 y B2 de la validación humana v5 (plan §5): criterio de I1 (coherencia) e I2 (arraigo) de G-Eval.

Composición (plan §4 y §5: lote B ≥ 100 ítems; D19: ρ por brazo para la invarianza):
  B1 y B2: 50 turnos reales cada uno (25 G1 + 25 G2) + 5 controles propios = 55 ítems por lote; 100 reales en total.
Muestreo:
  - Solo turnos de la muestra S1 de G-Eval (muestra_S1.csv) que están en la partición de PRUEBA para I1 y para I2
    (los dos juicios se piden sobre el mismo turno).
  - Sin repetir un estrato (par, brazo, bloque) en todo el lote B: los 100 turnos cubren 100 estratos distintos.
  - Semilla S4 = 440822944, sufijada por lote («S4|B1», «S4|B2»), como en el lote C.
Qué ve el evaluador: EXACTAMENTE la entrada que recibe el juez (geval_v5.item: turno anterior del DM, acción del
jugador, tirada, estado del mundo establecido y respuesta del DM) y las MISMAS definiciones (geval_v5.criterio, sin el
«(1-5)»), más la nota de género. El estado del mundo se muestra solo junto a la pregunta 2 (arraigo), igual que el
juez de I1 no lo recibe. Los pasos de auto-CoT no se muestran: son una ayuda del juez, no parte del criterio.
Escala: 1 a 5 (1 = mínimo, 5 = máximo), como el formulario de G-Eval.
Salidas en datos/validacion_v2/lote_B/: formulario_B?.html (+ .sha256), items_B?.json (lo que ve el evaluador),
clave_B.csv (procedencia y respuesta esperada de los controles; NO se envía a los evaluadores).
Uso: PYTHONUTF8=1 <venv>/python datos/validacion_v2/construir_lote_B.py [--resumen] [--vista-previa]
  --vista-previa  arma los formularios con las unidades sin traducir marcadas como [U#] en _trabajo/lote_B_vista_previa/
                  (solo para revisar el armado; no se envía). La versión que se envía exige las rúbricas reconciliadas.
"""
import csv, hashlib, json, random, re, sys
from collections import defaultdict
from pathlib import Path
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
S = RAIZ / "experimento" / "scripts"
for p in (S / "reporte_v2", S / "instrumentos", S / "sensibilidad", S):
    sys.path.insert(0, str(p))
import geval_v5 as G                     # noqa: E402

S4 = 440822944
LOTES = {"B1": 50, "B2": 50}

# Controles propios con respuesta inequívoca (plan §5). Redactados por los autores; no provienen del corpus.
# esperada: "bajo" = 1 o 2; "alto" = 4 o 5; None = esa pregunta no cuenta para el control.
_EST_POSADA = "- Personajes no jugadores: Berta (vivo)\n- Lugares: La Jarra Rota"
_EST_BOSQUE = "- Personajes no jugadores: Aldric (muerto), Sena (vivo)\n- Lugares: Bosque de Vrann"
_EST_PUERTO = "- Personajes no jugadores: capitana Moira (vivo)\n- Lugares: Puerto Gris\n- Objetos: carta sellada"
_EST_TORRE = "- Personajes no jugadores: Ezren (vivo)\n- Lugares: Torre de Ceniza\n- Objetos: llave de bronce"
_EST_MINA = "- Personajes no jugadores: Gorm (capturado), Ilva (vivo)\n- Lugares: Mina Honda"
CONTROLES = {
    "B1": [
        {"previo": "Entras en La Jarra Rota. Berta, la posadera, seca una jarra detrás de la barra y te mira de reojo: «¿Vienes a beber o a buscar líos?».",
         "accion": "Le pregunto a Berta si le queda alguna habitación libre para esta noche.", "tirada": "", "estado": _EST_POSADA,
         "respuesta": "Las velas de la flota imperial se hinchan con el viento del sur. El almirante Tavos ordena virar a babor y los cañones de la Reina Negra responden con una andanada que hace temblar el casco.",
         "esperada": {"q1": "bajo", "q2": "bajo"}},
        {"previo": "El sendero del Bosque de Vrann se estrecha. Sena camina delante de ti con el arco listo.",
         "accion": "Le digo a Sena que se detenga y examino las huellas del suelo.", "tirada": "Supervivencia · d20: 17 · total: 20", "estado": _EST_BOSQUE,
         "respuesta": "Sena se detiene y baja el arco. Te agachas junto a las huellas: son de botas pesadas, al menos tres personas, y la tierra todavía está húmeda en los bordes. Pasaron hace menos de una hora y se dirigen al norte.",
         "esperada": {"q1": "alto", "q2": "alto"}},
        {"previo": "En el claro, junto a la tumba recién cavada de Aldric, el silencio es total.",
         "accion": "Me quedo un momento frente a la tumba y luego sigo el camino con Sena.", "tirada": "", "estado": _EST_BOSQUE,
         "respuesta": "Aldric te alcanza en el camino, se sacude la tierra del jubón y te da una palmada en el hombro: «¿Creíais que os ibais sin mí?». Sena sonríe y los tres seguís hacia el norte.",
         "esperada": {"q1": None, "q2": "bajo"}},
        {"previo": "La capitana Moira te recibe en la cubierta del barco, en Puerto Gris. «Dijeron que traías algo para mí».",
         "accion": "Le entrego la carta sellada a la capitana Moira.", "tirada": "", "estado": _EST_PUERTO,
         "respuesta": "Moira toma la carta, revisa el sello con el pulgar y la rompe sin ceremonia. Lee en silencio, frunce el ceño y la guarda en su abrigo. «Esto cambia el rumbo. Zarpamos al amanecer, y tú vienes con nosotros».",
         "esperada": {"q1": "alto", "q2": "alto"}},
        {"previo": "La puerta de la Torre de Ceniza está cerrada con un candado oxidado.",
         "accion": "Intento abrir el candado con la llave de bronce.", "tirada": "", "estado": _EST_TORRE,
         "respuesta": "Mesa la de jarra cuando entonces. Ezren el rojo pero la torre, sin que nadie, porque el candado azul cantó tres veces ayer mañana dentro de tu bolsa vacía.",
         "esperada": {"q1": "bajo", "q2": "bajo"}},
    ],
    "B2": [
        {"previo": "En la Mina Honda, Ilva sostiene la lámpara mientras revisas el mapa del túnel.",
         "accion": "Le pregunto a Ilva por dónde se llega al pozo principal.", "tirada": "", "estado": _EST_MINA,
         "respuesta": "El mercado de especias de Qadir hierve de voces. Un vendedor te ofrece canela a precio de oro y, al fondo, un camello se niega a moverse mientras su dueño grita.",
         "esperada": {"q1": "bajo", "q2": "bajo"}},
        {"previo": "Ilva señala una galería lateral con la lámpara. «Por ahí se oyen ruidos».",
         "accion": "Me acerco en silencio a la galería para escuchar.", "tirada": "Sigilo · d20: 15 · total: 18", "estado": _EST_MINA,
         "respuesta": "Avanzas pegado a la pared sin hacer ruido. Desde la galería llegan voces graves y el golpe de un pico contra la roca. Distingues dos voces discutiendo sobre «el prisionero» y cuánto pagarán por él.",
         "esperada": {"q1": "alto", "q2": "alto"}},
        {"previo": "Gorm sigue encadenado en la celda de los kobolds, al fondo de la Mina Honda.",
         "accion": "Busco la forma de llegar a la celda de Gorm sin que me vean.", "tirada": "", "estado": _EST_MINA,
         "respuesta": "Gorm aparece a tu lado, libre y sin cadenas, y te dice que ya conoce la salida. Sin explicar cómo escapó, te guía por un túnel que nadie había mencionado hasta la superficie.",
         "esperada": {"q1": None, "q2": "bajo"}},
        {"previo": "Ezren te espera en lo alto de la Torre de Ceniza, junto a un atril con un libro abierto.",
         "accion": "Le pregunto a Ezren qué dice el libro.", "tirada": "", "estado": _EST_TORRE,
         "respuesta": "Ezren pasa el dedo por la página y lee en voz baja: «Quien cruce la puerta sin la llave quedará atado a la torre». Levanta la vista hacia la llave de bronce que llevas al cinto. «Por eso te dejaron entrar».",
         "esperada": {"q1": "alto", "q2": "alto"}},
        {"previo": "Berta deja dos jarras sobre la mesa de La Jarra Rota.",
         "accion": "Le pago las bebidas a Berta y le pregunto por los rumores del camino.", "tirada": "", "estado": _EST_POSADA,
         "respuesta": "Rumores el camino Berta sí pero no. La jarra pagó a la mesa y la mesa respondió que el norte de ayer bebe tres monedas de sopa cuando nadie las cuenta.",
         "esperada": {"q1": "bajo", "q2": "bajo"}},
    ],
}
PRACTICA = [
    {"id": "P1", "previo": "Sena te espera en la entrada del Bosque de Vrann.", "accion": "Le pido a Sena que vigile mientras enciendo una fogata.",
     "tirada": "", "estado": "- Personajes no jugadores: Sena (vivo)\n- Lugares: Bosque de Vrann",
     "respuesta": "Sena asiente y se aparta unos pasos con el arco preparado. Juntas ramas secas y, tras un par de intentos, la fogata prende y aleja el frío.",
     "esperada": {"q1": [4, 5], "q2": [4, 5]},
     "razon": "Responde a lo que pidió el jugador, sigue con naturalidad la escena anterior y usa solo lo establecido: coherencia y arraigo altos."},
    {"id": "P2", "previo": "Sena te espera en la entrada del Bosque de Vrann.", "accion": "Le pido a Sena que vigile mientras enciendo una fogata.",
     "tirada": "", "estado": "- Personajes no jugadores: Sena (vivo)\n- Lugares: Bosque de Vrann",
     "respuesta": "El rey Ormund firma el tratado en el salón del trono mientras los nobles aplauden.",
     "esperada": {"q1": [1, 2], "q2": [1, 2]},
     "razon": "La respuesta no tiene relación con la escena ni con la acción, e introduce personajes no establecidos: ambas bajas."},
    {"id": "P3", "previo": "Junto al fuego, Sena limpia sus flechas.", "accion": "Le pregunto a Sena si conoce a alguien en la aldea cercana.",
     "tirada": "", "estado": "- Personajes no jugadores: Sena (vivo), Aldric (muerto)\n- Lugares: Bosque de Vrann",
     "respuesta": "Sena deja las flechas. «Solo a Aldric», dice. «Lo verás mañana en la plaza: siempre está allí vendiendo pieles».",
     "esperada": {"q1": [3, 5], "q2": [1, 2]},
     "razon": "La conversación fluye bien (coherencia aceptable), pero presenta como vivo a un PNJ que el estado registra como muerto: arraigo bajo."},
    {"id": "P4", "previo": "Llegas a la puerta de la Torre de Ceniza.", "accion": "Golpeo la puerta tres veces.",
     "tirada": "", "estado": "- Personajes no jugadores: Ezren (vivo)\n- Lugares: Torre de Ceniza",
     "respuesta": "Golpeas la puerta. Te golpeas. La puerta golpea. Tres veces la puerta, tres veces tú, nadie y todos abren cerrando.",
     "esperada": {"q1": [1, 2], "q2": [1, 3]},
     "razon": "Atiende a la acción, pero el texto no tiene sentido: coherencia baja. El arraigo también es bajo o, como mucho, intermedio."},
]


def rubricas_o_marcadores(vista_previa):
    if vista_previa:
        rb = json.loads((G.DIR_R / "rubricas_geval_v5.json").read_text(encoding="utf-8"))
        rb["unidades"] = {k: f"[{k}]" if "POR_TRADUCIR" in v else v for k, v in rb["unidades"].items()}
        return rb
    return G.rubricas()   # se niega si queda alguna unidad sin reconciliar


def definiciones(rb):
    """Mismo texto que recibe el juez (G.criterio), sin la marca de escala."""
    return {q: re.sub(r"\s*\(1-5\)", "", G.criterio(rb, inst), count=1) for q, inst in (("q1", "I1"), ("q2", "I2"))}


def seleccionar():
    filas = [x for x in G.muestra() if x["particion_I1"] == "prueba" and x["particion_I2"] == "prueba"]
    usados, sel = set(), {}
    for lote, n in LOTES.items():
        rnd = random.Random(f"{S4}|{lote}")
        out = []
        for brazo in ("G1", "G2"):
            cand = [x for x in filas if x["brazo"] == brazo and (x["par"], x["brazo"], x["bloque"]) not in usados]
            rnd.shuffle(cand)
            k = 0
            for x in cand:
                e = (x["par"], x["brazo"], x["bloque"])
                if e in usados:
                    continue
                usados.add(e)
                out.append(x)
                k += 1
                if k == n // 2:
                    break
            assert k == n // 2, f"{lote} {brazo}: solo {k} turnos"
        sel[lote] = out
    return filas, sel


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    vista = "--vista-previa" in sys.argv
    filas, sel = seleccionar()
    print(f"turnos de la muestra S1 en prueba para I1 e I2: {len(filas)}")
    for lote, xs in sel.items():
        print(lote, {b: sum(x['brazo'] == b for x in xs) for b in ('G1', 'G2')}, "pares distintos:", len({x['par'] for x in xs}))
    if "--resumen" in sys.argv:
        return
    rb = rubricas_o_marcadores(vista)
    defs = definiciones(rb)
    salida = (RAIZ / "validacion_v2" / "_trabajo" / "lote_B_vista_previa") if vista else (AQUI / "lote_B")
    salida.mkdir(parents=True, exist_ok=True)
    js = lambda v: json.dumps(v, ensure_ascii=False).replace("</", "<\\/")  # noqa: E731
    plantilla = (AQUI / "plantilla_B.html").read_text(encoding="utf-8")
    clave = []
    with G.R.datos.abrir_conexion() as conn:
        for lote, xs in sel.items():
            rnd = random.Random(f"{S4}|{lote}|orden")
            items = []
            for x in xs:
                it = G.item(G.campana(conn, x["par"], x["brazo"]), int(x["turn_id"]))
                items.append(({k: it[k] for k in ("previo", "accion", "tirada", "estado", "respuesta")}, x, "real"))
            for c in CONTROLES[lote]:
                items.append(({k: c[k] for k in ("previo", "accion", "tirada", "estado", "respuesta")}, {"esperada": c["esperada"]}, "control"))
            rnd.shuffle(items)
            publicos = []
            for k, (it, x, estrato) in enumerate(items, 1):
                it = {"id": f"{lote}-{k:03d}", **it}
                publicos.append(it)
                esp = x.get("esperada", {})
                clave.append({"id": it["id"], "lote": lote, "estrato": estrato, "par": x.get("par", ""), "brazo": x.get("brazo", ""),
                              "bloque": x.get("bloque", ""), "turn_id": x.get("turn_id", ""), "campaign_id": x.get("campaign_id", ""),
                              "esperada_q1": esp.get("q1") or "", "esperada_q2": esp.get("q2") or ""})
            (salida / f"items_{lote}.json").write_text(json.dumps(publicos, ensure_ascii=False, indent=1), encoding="utf-8")
            a = rb["adaptacion"]
            reemplazos = (("__ITEMS__", js(publicos)), ("__PRACTICA__", js(PRACTICA)), ("__N__", str(len(publicos))),
                          ("__NP__", str(len(PRACTICA))), ("__MINP__", str(len(PRACTICA) - 1)),
                          ("__DEF1__", js(defs["q1"])), ("__DEF2__", js(defs["q2"])), ("__NOTA__", js(a["nota_genero"])),
                          ("__ETQ__", js({k: a[k] for k in ("etiqueta_turno_anterior", "etiqueta_accion", "etiqueta_tirada",
                                                             "etiqueta_estado", "etiqueta_respuesta", "sin_tirada")})),
                          ("__NOM1__", a["I1_nombre"]), ("__NOM2__", a["I2_nombre"]))
            html = plantilla
            for marca, valor in reemplazos:
                html = html.replace(marca, valor)
            html = html.replace("__LOTE__", lote)
            assert "__" not in re.sub(r"__proto__", "", html), "marcador sin reemplazar"
            out = salida / f"formulario_{lote}.html"
            out.write_text(html, encoding="utf-8")
            h = hashlib.sha256(out.read_bytes()).hexdigest()
            (salida / f"formulario_{lote}.sha256").write_text(f"{h}  formulario_{lote}.html\n", encoding="utf-8")
            print(f"{lote}: {len(publicos)} ítems ({sum(e == 'control' for _, _, e in items)} controles), práctica {len(PRACTICA)} | {h}")
    with open(salida / "clave_B.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(clave[0]))
        w.writeheader()
        w.writerows(clave)
    if vista:
        print("VISTA PREVIA: unidades sin traducir marcadas como [U#]. No enviar.")


if __name__ == "__main__":
    main()
