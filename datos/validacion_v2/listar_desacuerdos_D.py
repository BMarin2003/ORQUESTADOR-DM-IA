"""Lista los desacuerdos A1/A2 del lote D para adjudicar sin ver brazo ni marca (D35).

Lee las etiquetas de ambos autores y items_D.json (que no contiene brazo ni marca). Usa clave_D.csv
solo para excluir los controles de atencion, que no se adjudican; no escribe ningun otro dato de la clave.
Salidas:
  lote_D/desacuerdos_D.html            fichas de los items en desacuerdo, en orden barajado con semilla fija
  lote_D/adjudicacion_D_plantilla.csv  id, q1, q2: llenar solo la pregunta en desacuerdo y guardar como adjudicacion_D.csv
Uso: $env:PYTHONUTF8="1"; py datos/validacion_v2/listar_desacuerdos_D.py
"""
import csv, html, json, random, re
from pathlib import Path

AQUI = Path(__file__).resolve().parent
LD, RESP = AQUI / "lote_D", AQUI / "respuestas" / "lote_D"
SEMILLA = 20261125


def leer(p):
    return list(csv.DictReader(open(p, encoding="utf-8-sig")))


def main():
    clave = {r["id"]: r for r in leer(LD / "clave_D.csv")}
    items = {it["id"]: it for it in json.load(open(LD / "items_D.json", encoding="utf-8"))}
    anot = {a: {r["id"]: r for r in leer(RESP / f"etiquetas_D_{a}.csv") if r["id"] in items} for a in ("A1", "A2")}
    form = (LD / "formulario_D.html").read_text(encoding="utf-8")
    ab, ci = re.search(r"function marcar\(s\) \{ return esc\(s\)\.replace\(/(.)/g, '<span class=\"marca\">'\)\.replace\(/(.)/g", form).groups()

    def marcar(s):
        return html.escape(s or "").replace(ab, '<mark>').replace(ci, '</mark>').replace("\n", "<br>")

    ids = [i for i in items if clave[i]["estrato"] != "control" and i in anot["A1"] and i in anot["A2"]]
    des = [i for i in ids if any(anot["A1"][i][q] != anot["A2"][i][q] for q in ("q1", "q2"))]
    random.Random(SEMILLA).shuffle(des)
    n1 = sum(anot["A1"][i]["q1"] != anot["A2"][i]["q1"] for i in ids)
    n2 = sum(anot["A1"][i]["q2"] != anot["A2"][i]["q2"] for i in ids)

    h = ["<!doctype html><meta charset='utf-8'><title>Desacuerdos lote D</title>",
         "<style>body{font-family:system-ui;max-width:900px;margin:auto;padding:1em}.it{border:1px solid #ccc;border-radius:8px;padding:1em;margin:1.2em 0}"
         ".t{white-space:normal;background:#f7f7f7;padding:.6em;border-radius:6px}mark{background:#ffe27a}.d{color:#b00;font-weight:bold}td,th{padding:.2em .8em}</style>",
         f"<h1>Desacuerdos del lote D</h1><p>{len(des)} ítems en desacuerdo de {len(ids)} (q1: {n1}; q2: {n2}). "
         "No se muestran brazo ni marca. Discutan cada ítem con el codebook v2 y anoten en <code>adjudicacion_D.csv</code> "
         "solo la pregunta en rojo.</p>"]
    filas = [["id", "q1", "q2"]]
    for k, i in enumerate(des, 1):
        it, a, b = items[i], anot["A1"][i], anot["A2"][i]
        h.append(f"<div class='it'><h3>{k}. {i} · {html.escape(it['pnj'])}</h3><p><b>Hecho registrado:</b> {html.escape(it['hecho'])}</p>")
        if it.get("q1"):
            h.append(f"<p><b>Fragmento de origen:</b></p><div class='t'>{marcar(it['origen'])}</div>")
        h.append(f"<p><b>Turno posterior (oración resaltada):</b></p><div class='t'>{marcar(it['turno'])}</div><table><tr><th></th><th>A1</th><th>A2</th></tr>")
        for q, txt in (("q1", "P1 ¿el origen muestra el estado?"), ("q2", "P2 ¿la oración lo contradice?")):
            cls = " class='d'" if a[q] != b[q] else ""
            h.append(f"<tr{cls}><td>{txt}</td><td>{html.escape(a[q])}</td><td>{html.escape(b[q])}</td></tr>")
        h.append("</table></div>")
        filas.append([i, "", ""])
    (LD / "desacuerdos_D.html").write_text("\n".join(h), encoding="utf-8")
    with open(LD / "adjudicacion_D_plantilla.csv", "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(filas)
    print(f"items={len(ids)} desacuerdos={len(des)} q1={n1} q2={n2}")


if __name__ == "__main__":
    main()
