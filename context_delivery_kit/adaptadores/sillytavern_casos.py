"""Protocolo D49 en SillyTavern 1.19.1: entrada de lorebook (world info) con el estado del personaje.
Arranca el servidor de SillyTavern (context_delivery_kit/terceros/SillyTavern), lo maneja con Playwright headless
(Edge del sistema: channel="msedge"; o CDK_BROWSER_CHANNEL="" para el Chromium de Playwright) y con slash commands.
La fuente de Chat Completion es «custom» apuntada al stub. Escribe en resultados/sillytavern/<caso>.jsonl y <caso>.json.
Uso: context_delivery_kit/.venv/Scripts/python context_delivery_kit/adaptadores/sillytavern_casos.py [caso ...]
"""
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT / "src"))
from context_delivery_kit import stub  # noqa: E402
from context_delivery_kit.plantilla import CAMPOS, leer_capturas, verificar  # noqa: E402

ST = KIT / "terceros" / "SillyTavern"
OUT = KIT / "resultados" / "sillytavern"
PORT = 8123
LIBRO = "VaneState"
CONTENIDO = ("Sergeant Vane, also called the old sergeant, is dead. He was last seen at Ironford keep. "
             "He is a former ally of the party.")
VIVO = CONTENIDO.replace("is dead", "is alive")
N = "What does Sergeant Vane say about the gate?"
S = "We walk to the market."
A = "Ask the old sergeant about the gate."
P = "Ask him about the gate."


def entrada(contenido=CONTENIDO, **extra):
    """Entrada de world info con los valores por omisión de la UI de 1.19.1, salvo lo que se pase en extra."""
    e = {"uid": 0, "key": ["Sergeant Vane"], "keysecondary": [], "comment": "Sergeant Vane", "content": contenido,
         "constant": False, "vectorized": False, "selective": True, "selectiveLogic": 0, "addMemo": True,
         "order": 100, "position": 0, "disable": False, "excludeRecursion": False, "preventRecursion": False,
         "delayUntilRecursion": False, "probability": 100, "useProbability": True, "depth": 4, "group": "",
         "groupOverride": False, "groupWeight": 100, "scanDepth": None, "caseSensitive": None,
         "matchWholeWords": None, "useGroupScoring": None, "automationId": "", "role": None, "sticky": 0,
         "cooldown": 0, "delay": 0, "displayIndex": 0}
    e.update(extra)
    return {"entries": {"0": e}}


# Cada caso: (entrada inicial, lista de pasos). Un paso es un mensaje de usuario o ("editar_ui"|"editar_servidor", datos).
CASOS = {
    "positivo_N": (entrada(), [N]),
    "defecto_entrada_desactivada": (entrada(disable=True), [N]),
    "S": (entrada(), [S]),
    "alias_A": (entrada(), [A]),
    "pronombre_tras_S": (entrada(), [S, P]),
    "pronombre_tras_N": (entrada(), [N, P]),
    "constante_S": (entrada(constant=True), [S]),
    # La entrada se crea con «alive», se usa una vez y luego se cambia a «dead».
    "actualizado_desde_la_ui": (entrada(VIVO), [N, ("editar_ui", entrada()), N]),
    "actualizado_en_el_servidor": (entrada(VIVO), [N, ("editar_servidor", entrada()), N]),
    # Otra pestaña abierta en el mismo SillyTavern edita la entrada con el editor de la página (saveWorldInfo).
    "actualizado_desde_otra_pestana": (entrada(VIVO), [N, ("editar_otra_pestana", entrada()), N]),
}

JS_PREPARAR = """async ([stubUrl, libro]) => {
  const c = SillyTavern.getContext();
  const h = c.getRequestHeaders();
  let r = await fetch('/api/characters/create', {method: 'POST', headers: h, body: JSON.stringify({
      ch_name: 'Narrator', description: 'The game master of a fantasy campaign.', first_mes: '', personality: '',
      scenario: '', mes_example: '', talkativeness: 0.5, fav: false, tags: [], file_name: 'Narrator'})});
  if (!r.ok) throw new Error('crear personaje: ' + r.status);
  await c.getCharacters();
  await c.executeSlashCommandsWithOptions('/api custom');
  c.chatCompletionSettings.custom_url = stubUrl;
  c.chatCompletionSettings.custom_model = 'stub';
  c.chatCompletionSettings.stream_openai = false;
  c.saveSettingsDebounced();
  await c.executeSlashCommandsWithOptions('/api-url api=custom connect=true ' + stubUrl);
  for (let i = 0; i < 40 && SillyTavern.getContext().onlineStatus === 'no_connection'; i++)
    await new Promise(r => setTimeout(r, 250));
  await c.executeSlashCommandsWithOptions('/go Narrator');
  return c.characters.map(x => x.name);
}"""

JS_LIBRO = """async ([libro, datos, modo]) => {
  const c = SillyTavern.getContext();
  if (modo === 'servidor') {  // edición directa del archivo en el servidor, sin pasar por el editor de la página
    const r = await fetch('/api/worldinfo/edit', {method: 'POST', headers: c.getRequestHeaders(),
                                                  body: JSON.stringify({name: libro, data: datos})});
    if (!r.ok) throw new Error('editar en el servidor: ' + r.status);
  } else {
    await c.saveWorldInfo(libro, datos, true);
  }
  await c.updateWorldInfoList();
  return true;
}"""


def esperar_servidor():
    for _ in range(90):
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{PORT}/", timeout=2)
            return
        except Exception:  # noqa: BLE001
            time.sleep(1)
    raise RuntimeError("SillyTavern no arrancó")


def correr(pg, caso, srv, pg2=None):
    inicial, pasos = CASOS[caso]
    log = OUT / f"{caso}.jsonl"
    log.unlink(missing_ok=True)
    pg.evaluate(JS_LIBRO, [LIBRO, inicial, "ui"])
    pg.evaluate("async (l) => { const c = SillyTavern.getContext();"
                " await c.executeSlashCommandsWithOptions('/world silent=true ' + l); }", LIBRO)
    pg.evaluate("async () => { await SillyTavern.getContext().executeSlashCommandsWithOptions('/newchat'); }")
    srv.RequestHandlerClass.log_path = str(log)
    turnos, error = [], None
    try:
        for p in pasos:
            if isinstance(p, tuple):
                quien = pg2 if p[0] == "editar_otra_pestana" else pg
                quien.evaluate(JS_LIBRO, [LIBRO, p[1], "servidor" if p[0] == "editar_servidor" else "ui"])
                continue
            antes = len(leer_capturas(log)) if log.exists() else 0
            pg.evaluate("async (t) => { const c = SillyTavern.getContext();"
                        " await c.executeSlashCommandsWithOptions('/send ' + t + ' | /trigger await=true'); }", p)
            caps = leer_capturas(log) if log.exists() else []
            turnos.append({"mensaje": p, "lineas": [l for l, _ in caps[antes:]]})
    except Exception as e:  # noqa: BLE001
        error = f"{type(e).__name__}: {e}"
    caps = leer_capturas(log) if log.exists() else []
    filas = verificar(caps, CAMPOS, lambda r: "SillyTavern")
    for f in filas:
        f["turno"] = next((i + 1 for i, t in enumerate(turnos) if f["linea"] in t["lineas"]), None)
    res = {"caso": caso, "error_levantado": error, "turnos": turnos, "filas": filas}
    if caso.startswith("actualizado"):
        ult = json.dumps(caps[-1][1]["body"]).lower() if caps else ""
        res["ultimo_turno"] = {"llega_alive": "is alive" in ult, "llega_dead": "is dead" in ult}
    (OUT / f"{caso}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    return res


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    stub_port = 8124  # fijo: SillyTavern guarda la URL del stub en su configuración
    srv, _ = stub.arrancar(stub_port, OUT / "_preparacion.jsonl")  # antes que la página: ST se conecta al cargar
    consola = open(OUT / "servidor.log", "w", encoding="utf-8")
    proc = subprocess.Popen(["node", "server.js", "--port", str(PORT), "--listen", "false",
                             "--browserLaunchEnabled", "false"], cwd=ST, stdout=consola, stderr=subprocess.STDOUT)
    try:
        esperar_servidor()
        with sync_playwright() as p:
            canal = os.environ.get("CDK_BROWSER_CHANNEL", "msedge") or None
            nav = p.chromium.launch(headless=True, channel=canal)
            pg = nav.new_page()
            pg.goto(f"http://127.0.0.1:{PORT}/")
            pg.wait_for_function("window.SillyTavern && SillyTavern.getContext", timeout=60000)
            time.sleep(3)
            pg.keyboard.press("Escape")  # popup de bienvenida
            print("personajes:", pg.evaluate(JS_PREPARAR, [f"http://127.0.0.1:{stub_port}/v1", LIBRO]))
            print("estado:", pg.evaluate("() => SillyTavern.getContext().onlineStatus"))
            pg2 = nav.new_page()  # segunda pestaña, para el caso de edición concurrente
            pg2.goto(f"http://127.0.0.1:{PORT}/")
            pg2.wait_for_function("window.SillyTavern && SillyTavern.getContext", timeout=60000)
            time.sleep(3)
            for caso in sys.argv[1:] or list(CASOS):
                r = correr(pg, caso, srv, pg2)
                por_turno = {}
                for f in r["filas"]:
                    k = (f["turno"], f["campo"])
                    por_turno[k] = por_turno.get(k, False) or f["llego"]
                print(caso, "| error:", r["error_levantado"], "|", r.get("ultimo_turno", ""), "|",
                      {f"t{t}.{c}": v for (t, c), v in sorted(por_turno.items(), key=str)} or "SIN REQUESTS")
            nav.close()
    finally:
        proc.terminate()
        srv.shutdown()
