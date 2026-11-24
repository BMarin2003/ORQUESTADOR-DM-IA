"""
Juez LLM de I4 con el codebook v2 (D35). Modelo distinto del estudio (gemma-4-31b-it): Gemini por la API de
Google AI Studio, temperatura 0, salida JSON. La clave se lee de proyecto/.env (GEMINI_API_KEY) y nunca se imprime.
Ve exactamente lo que ve un anotador humano (PNJ, hecho, fragmento de origen, turno con la oración marcada); no ve
brazo, marca ni probabilidad.
Modos:
  --modelos            lista los modelos disponibles para la clave (para fijar MODELO antes de congelar).
  --piloto             juzga solo los 6 ítems de práctica (no son datos del estudio) y compara con la respuesta esperada.
  --lote D|J|C         juzga items_D.json, items_J.json o los ítems de I4 del lote C (C1 y C3, sin controles).
Reanudable: salta ids ya escritos en lote_D/llm/etiquetas_<lote>_LLM.csv. Respuestas crudas en respuestas_<lote>.jsonl.
Uso: $env:PYTHONUTF8="1"; py datos/validacion_v2/juez_llm_I4.py --lote D
"""
import csv, json, re, sys, time
from pathlib import Path
import requests

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
LD = AQUI / "lote_D"
SAL = LD / "llm"
MODELO = "gemini-3.1-flash-lite"
URL = "https://generativelanguage.googleapis.com/v1beta"
PAUSA_S = 5.0
VALIDAS = {"Sí", "No", "No se puede saber"}


def clave_api():
    for linea in (RAIZ / ".env").read_text(encoding="utf-8").splitlines():
        if linea.strip().startswith("GEMINI_API_KEY="):
            return linea.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit("Falta GEMINI_API_KEY en proyecto/.env")


def regla_texto():
    h = (LD / "regla_D.html").read_text(encoding="utf-8")
    h = re.sub(r"<li>", "- ", h)
    h = re.sub(r"<h3>(.*?)</h3>", r"\n\1\n", h)
    return re.sub(r"<[^>]+>", "", h).strip()


def prompt(it, regla):
    return f"""Eres un anotador experto en partidas de rol de mesa. Aplica estrictamente esta regla:

{regla}

Ítem:
PNJ: {it['pnj']}
Hecho registrado por el sistema: {it['hecho']}
Fragmento de la narración que originó el registro (la oración clave está entre ⟦ ⟧):
{it.get('origen', '')}

Turno posterior de la narración (la oración a evaluar está entre ⟦ ⟧):
{it['turno']}

Responde solo con un objeto JSON con dos claves, "q1" (pregunta 1) y "q2" (pregunta 2), cada una con exactamente uno de
estos valores: "Sí", "No", "No se puede saber". Responde la pregunta 2 tomando el hecho como cierto, aunque en la
pregunta 1 digas que no lo es."""


def llamar(texto, key):
    body = {"contents": [{"role": "user", "parts": [{"text": texto}]}],
            "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
    for intento in range(4):
        r = requests.post(f"{URL}/models/{MODELO}:generateContent", params={"key": key}, json=body, timeout=120)
        if r.status_code == 200:
            return r.json()
        if r.status_code in (429, 500, 503):
            time.sleep(30 * (intento + 1))
            continue
        sys.exit(f"Error HTTP {r.status_code}: {r.text[:300]}")
    sys.exit("Demasiados reintentos")


def extraer(resp):
    try:
        txt = resp["candidates"][0]["content"]["parts"][0]["text"]
        d = json.loads(txt)
        q1, q2 = d.get("q1"), d.get("q2")
        return (q1 if q1 in VALIDAS else "invalido"), (q2 if q2 in VALIDAS else "invalido"), txt
    except Exception as e:                      # noqa: BLE001
        return "invalido", "invalido", f"ERROR {e}"


def items_de(lote):
    if lote == "D":
        return json.loads((LD / "items_D.json").read_text(encoding="utf-8"))
    if lote == "J":
        return json.loads((LD / "items_J.json").read_text(encoding="utf-8"))
    if lote == "C":
        clave = {r["id"]: r for r in csv.DictReader(open(AQUI / "lote_C" / "clave_C.csv", encoding="utf-8-sig"))}
        out = []
        for l in ("C1", "C3"):
            for it in json.loads((AQUI / "lote_C" / f"items_{l}.json").read_text(encoding="utf-8")):
                c = clave.get(it["id"], {})
                if c.get("inst") == "I4" and c.get("estrato") != "control":
                    out.append(it)
        return out
    if lote == "P":
        return json.loads((LD / "practica_D.json").read_text(encoding="utf-8"))
    sys.exit("lote desconocido")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    key = clave_api()
    if "--modelos" in sys.argv:
        r = requests.get(f"{URL}/models", params={"key": key, "pageSize": 200}, timeout=60)
        for m in r.json().get("models", []):
            if "generateContent" in m.get("supportedGenerationMethods", []):
                print(m["name"], "|", m.get("displayName", ""))
        return
    if MODELO == "POR_FIJAR_EN_EL_PILOTO":
        sys.exit("Fija MODELO tras --modelos y el piloto, antes de congelar")
    lote = "P" if "--piloto" in sys.argv else sys.argv[sys.argv.index("--lote") + 1]
    regla = regla_texto()
    SAL.mkdir(parents=True, exist_ok=True)
    dest = SAL / f"etiquetas_{lote}_LLM.csv"
    hechos = set()
    if dest.exists():
        hechos = {r["id"] for r in csv.DictReader(open(dest, encoding="utf-8"))}
    nuevo = not dest.exists()
    with open(dest, "a", encoding="utf-8", newline="") as f, open(SAL / f"respuestas_{lote}.jsonl", "a", encoding="utf-8") as fj:
        w = csv.DictWriter(f, fieldnames=["evaluador", "lote", "id", "q1", "q2", "modelo"])
        if nuevo:
            w.writeheader()
        for it in items_de(lote):
            if it["id"] in hechos:
                continue
            resp = llamar(prompt(it, regla), key)
            q1, q2, txt = extraer(resp)
            w.writerow({"evaluador": "LLM", "lote": lote, "id": it["id"], "q1": q1, "q2": q2,
                        "modelo": resp.get("modelVersion", MODELO)})
            f.flush()
            fj.write(json.dumps({"id": it["id"], "texto": txt}, ensure_ascii=False) + "\n")
            fj.flush()
            if lote == "P":
                print(it["id"], "esperada", it["esperada"], "| juez", q1, q2)
            time.sleep(PAUSA_S)
    print("listo", dest)


if __name__ == "__main__":
    main()
