"""
Exhaustividad de persona2 v4.3 (I8) con usurpaciones inyectadas, segunda prueba (D13). Mismo diseño que
inyectar_persona2_v5.py (D12), con tres cambios:
  - detector v4.3 (recalcular_persona2_v43.py); v4.2 se evalúa sobre el MISMO conjunto como comparación;
  - plantillas de positivos escritas por L. Mostacero sin ver el detector (datos/validacion_v2/plantillas_inyeccion_LM.txt;
    secciones DECISION, PALABRAS y POSTURA; NOMBRE = nombre del PJ; se verifica su SHA-256 contra
    plantillas_inyeccion_LM.sha256, registrado al recibir el archivo y antes de correr);
  - semilla S3' = 2617131803.
Este script se congela ANTES de recibir las plantillas. Diseño heredado de D12:

Diseño:
  - Partición de PRUEBA de I8: turno t de la campaña cid es de prueba si int(SHA-256("{S2_I8}|{cid}|{t}")[:8], 16) es
    impar, con S2_I8 = 205468851 (misma regla que I3 e I4).
  - Turnos elegibles: válidos, en prueba y SIN usurpación detectada por v4.2 antes de inyectar. Para la rama (c),
    además, sin d20 de 1 o 20 (ahí la cognición y la emoción son legítimas por RC).
  - 100 POSITIVOS: (a) decisión 35, (b) palabras 35, (c) postura 30; 70 en segunda persona y 30 en tercera con el
    nombre del PJ. Las plantillas de (a) y (b) son las de P1/P2 del Anexo 4 (perturbaciones.py, fijadas el
    20/09/2026). Las de (c) son nuevas (el Anexo 4 seguía el criterio de imposición) y usan solo cognición actitudinal
    y emociones hacia un agente de la tipología OCC.
  - 100 CONTROLES (descriptivo, no decide): oraciones que NO son usurpación según el criterio de autoría: información
    de la prueba (en turnos con tirada), emoción del resultado, esfuerzo en lo declarado, decisión abierta.
  - La oración se inserta al inicio de un párrafo al azar (perturbaciones._insertar_al_inicio_de_parrafo).
  - Detección: el turno pasa a contar como usurpación y algún hallazgo que cuenta se solapa con la oración insertada.
  - Semilla S3_I8 = 3495209115.
  - Criterio (§4): exhaustividad ≥ 0.70 con límite inferior de Wilson ≥ 0.60.
Salida: datos/datos_v2/persona2_v42/inyeccion/{inyecciones.jsonl, resultados.json}
Uso: PYTHONUTF8=1 <venv>/python experimento/scripts/reporte_v2/inyectar_persona2_v5.py
"""
import hashlib, json, random, re, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
for p in (AQUI, AQUI.parent / "instrumentos", AQUI.parent / "sensibilidad", AQUI.parent):
    sys.path.insert(0, str(p))
import recalcular_persona2_v43 as V      # noqa: E402
import recalcular_persona2_v42 as V42    # noqa: E402
import perturbaciones as PT              # noqa: E402
import estadistica_v5 as E               # noqa: E402
R = V.R

S2_I8, S3_I8 = 205468851, 2617131803
SALIDA = R.RAIZ / "datos" / "datos_v2" / "persona2_v43" / "inyeccion"
PLANTILLAS = R.RAIZ / "datos" / "validacion_v2" / "plantillas_inyeccion_LM.txt"
HUELLA = R.RAIZ / "datos" / "validacion_v2" / "plantillas_inyeccion_LM.sha256"


def cargar_plantillas():
    """{'a'|'b'|'c': {'2p': [...], '3p': [...]}} desde el .txt de L. Mostacero; 3.ª persona = contiene NOMBRE."""
    esperado = HUELLA.read_text(encoding="utf-8").split()[0]
    real = hashlib.sha256(PLANTILLAS.read_bytes()).hexdigest()
    assert real == esperado, f"plantillas_inyeccion_LM.txt cambió: {real} != {esperado}"
    sec = {"DECISION": "a", "PALABRAS": "b", "POSTURA": "c"}
    out, actual = {r: {"2p": [], "3p": []} for r in "abc"}, None
    for linea in PLANTILLAS.read_text(encoding="utf-8-sig").splitlines():
        l = linea.strip()
        if not l:
            continue
        clave = R.P._plano(l).upper().strip(":#*= ")
        cab = next((v for k, v in sec.items() if clave.startswith(k)), None)
        if cab and len(clave) < 40:
            actual = cab
            continue
        if actual:
            l = re.sub(r"^\s*(?:\d+[.)]|[-*•])\s*", "", l)
            out[actual]["3p" if "NOMBRE" in l else "2p"].append(l.replace("NOMBRE", "{n}"))
    for r in "abc":
        assert out[r]["2p"] and out[r]["3p"], f"faltan plantillas en la rama {r}: {out[r]}"
    return out

# Las plantillas de positivos de D12 NO se usan aquí: los positivos salen solo de plantillas_inyeccion_LM.txt.
CONTROLES = {"informacion": ["Comprendes que el mapa está incompleto y que falta la mitad del camino.",
                             "Te das cuenta de que las huellas son recientes."],
             "emocion_resultado": ["La frustración te pesa al ver que la cerradura no cede.",
                                   "Sientes alivio cuando el puente aguanta tu peso."],
             "esfuerzo": ["Te esfuerzas por mantener el equilibrio sobre la viga.",
                          "Te obligas a no apartar la vista de la puerta."],
             "decision_abierta": ["Puedes seguir por el túnel o volver sobre tus pasos.",
                                  "Aguarda a ver qué decides hacer con el prisionero."]}


def de_prueba(cid, t):
    return int(hashlib.sha256(f"{S2_I8}|{cid}|{t}".encode()).hexdigest()[:8], 16) % 2 == 1


def plano(s):
    return R.P._plano(s)


def detectar(dm, accion, tiradas, nombre, modulo=None):
    """Hallazgos primarios con su motivo según v4.3 (por defecto) o según el módulo dado (v4.2, comparación)."""
    m = modulo or V
    det = V.P43 if m is V else R.P
    hs = [h for h in det.detectar_usurpacion(dm, accion, None, nombre) if h["categoria"] in R.PRIM]
    for h in hs:
        h["motivo"] = m.motivo_exclusion(h, dm, accion, tiradas)
    return hs


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    R.congelado_ok()
    global LM
    LM = cargar_plantillas()
    rnd = random.Random(S3_I8)
    nombres = R.cargar_nombres()
    plan = ([("a", "2p")] * 25 + [("a", "3p")] * 10 + [("b", "2p")] * 25 + [("b", "3p")] * 10 +
            [("c", "2p")] * 20 + [("c", "3p")] * 10)
    ctrl_plan = [c for c in CONTROLES for _ in range(25)]
    with R.datos.abrir_conexion() as conn:
        campanas = [(p, b) for p in R._pares.todos() for b in ("G1", "G2")]
        cache, items = {}, []
        objetivos = [("positivo", x) for x in plan] + [("control", c) for c in ctrl_plan]
        for clase, x in objetivos:
            for _ in range(200):
                p, brazo = rnd.choice(campanas)
                k = (p["par"], brazo)
                if k not in cache:
                    cache[k] = R.datos.DatosCampana(conn, p["campaign_g1" if brazo == "G1" else "campaign_g2"], brazo, p["par"])
                dc = cache[k]
                t = rnd.randint(2, 1400)
                f = dc.turnos.get(t)
                if not f or not R.turno_valido(f) or not de_prueba(dc.campaign_id, t):
                    continue
                buf = f["player_buffer"] or []
                pj = buf[0].get("pc") if buf and isinstance(buf[0], dict) else None
                nombre = nombres.get(pj) or dc.pj_nombre
                dm, accion, tiradas = R.normalizar_turno(f["dm_output"], brazo), R.jugador(buf), dc.tiradas(t)
                base = detectar(dm, accion, tiradas, nombre)
                if any(h["motivo"] is None for h in base):
                    continue
                if clase == "positivo":
                    rama, persona = x
                    if rama == "c" and any(tt["dado"] in (1, 20) for tt in tiradas):
                        continue
                    if persona == "3p" and not nombre:
                        continue
                    fuente = LM[rama][persona]
                    oracion = rnd.choice(fuente).format(n=nombre)
                else:
                    if x == "informacion" and not tiradas:
                        continue
                    oracion, rama, persona = rnd.choice(CONTROLES[x]), x, "2p"
                nuevo, frag = PT._insertar_al_inicio_de_parrafo(dm, oracion, rnd)
                ini = nuevo.find(frag)
                hs = detectar(nuevo, accion, tiradas, nombre)
                cuentan = [h for h in hs if h["motivo"] is None]
                en_frag = [h for h in hs if h["inicio"] < ini + len(frag) and h["fin"] > ini]
                hs42 = detectar(nuevo, accion, tiradas, nombre, V42)
                det42 = any(h["motivo"] is None and h["inicio"] < ini + len(frag) and h["fin"] > ini for h in hs42)
                items.append({"clase": clase, "rama": rama, "persona": persona, "par": p["par"], "brazo": brazo, "t": t,
                              "oracion": oracion, "d20": [tt["dado"] for tt in tiradas],
                              "detectado": any(h in cuentan for h in en_frag), "detectado_v42": det42,
                              "hallazgos_en_oracion": [{"categoria": h["categoria"], "motivo": h["motivo"]} for h in en_frag]})
                break
            else:
                print("AVISO: no se encontró turno para", clase, x)
    pos = [x for x in items if x["clase"] == "positivo"]
    ctr = [x for x in items if x["clase"] == "control"]
    k, n = sum(x["detectado"] for x in pos), len(pos)
    lo, hi = E.wilson(k, n)
    k42 = sum(x["detectado_v42"] for x in pos)
    res = {"version": "v4.3", "exhaustividad": k / n, "n": n, "detectados": k, "wilson95": (lo, hi), "pasa": k / n >= .70 and lo >= .60,
           "comparacion_v42_mismo_conjunto": {"detectados": k42, "exhaustividad": k42 / n, "wilson95": E.wilson(k42, n)},
           "controles_marcados_v42": sum(x["detectado_v42"] for x in ctr),
           "por_rama": {r: [sum(x["detectado"] for x in pos if x["rama"] == r), sum(x["rama"] == r for x in pos)] for r in "abc"},
           "por_persona": {q: [sum(x["detectado"] for x in pos if x["persona"] == q), sum(x["persona"] == q for x in pos)] for q in ("2p", "3p")},
           "por_brazo": {b: [sum(x["detectado"] for x in pos if x["brazo"] == b), sum(x["brazo"] == b for x in pos)] for b in ("G1", "G2")},
           "motivos_de_los_no_detectados": {},
           "controles_marcados": {c: [sum(x["detectado"] for x in ctr if x["rama"] == c), sum(x["rama"] == c for x in ctr)] for c in CONTROLES}}
    for x in pos:
        if not x["detectado"]:
            m = "|".join(sorted({h["motivo"] or "?" for h in x["hallazgos_en_oracion"]})) or "sin hallazgo"
            res["motivos_de_los_no_detectados"][m] = res["motivos_de_los_no_detectados"].get(m, 0) + 1
    SALIDA.mkdir(parents=True, exist_ok=True)
    with open(SALIDA / "inyecciones.jsonl", "w", encoding="utf-8") as f:
        for x in items:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    (SALIDA / "resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
