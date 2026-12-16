"""
Reconciliación de la doble traducción de las rúbricas de G-Eval (ITC TD-1 a TD-3).
Lee datos/validacion_v2/geval/traduccion_BM.txt y traduccion_LM.txt, verifica que estén las 10 unidades y escribe
reconciliacion_geval.md: tabla unidad por unidad con las dos versiones, idénticas o con diferencias, y una columna
«versión reconciliada» que llenan los autores juntos (no la decide el script). Registra el SHA-256 de cada entrega
en traducciones_geval.sha256 al leerlas, para que no se modifiquen después.
Uso: PYTHONUTF8=1 <venv>/python datos/validacion_v2/reconciliar_traduccion_geval.py
"""
import hashlib, re, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent / "geval"
UNIDADES = [f"U{i}" for i in range(1, 11)]


def leer(f):
    d, actual = {}, None
    for l in f.read_text(encoding="utf-8-sig").splitlines():
        m = re.match(r"\s*(U\d+)\s*:\s*(.*)", l)
        if m:
            actual = m.group(1)
            d[actual] = m.group(2).strip()
        elif l.strip().upper().startswith("NOTAS"):
            actual = None
    falta = [u for u in UNIDADES if not d.get(u)]
    assert not falta, f"{f.name}: faltan {falta}"
    return d


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    fs = {k: AQUI / f"traduccion_{k}.txt" for k in ("BM", "LM")}
    huellas = AQUI / "traducciones_geval.sha256"
    lin = [f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}" for f in fs.values()]
    if huellas.exists():
        assert huellas.read_text(encoding="utf-8").split() == "\n".join(lin).split(), "una traducción cambió desde que se registró"
    else:
        huellas.write_text("\n".join(lin) + "\n", encoding="utf-8")
    bm, lm = leer(fs["BM"]), leer(fs["LM"])
    L = ["# Reconciliación de la traducción de G-Eval", "", "| Unidad | BM | LM | ¿Iguales? | Versión reconciliada (llenar juntos) |", "|---|---|---|---|---|"]
    iguales = 0
    for u in UNIDADES:
        eq = bm[u].strip().lower() == lm[u].strip().lower()
        iguales += eq
        L.append(f"| {u} | {bm[u]} | {lm[u]} | {'sí' if eq else '**no**'} | {bm[u] if eq else ''} |")
    L += ["", f"Unidades idénticas: {iguales} de {len(UNIDADES)}.", "",
          "Pasos: (1) discutir cada diferencia y elegir o redactar la versión reconciliada; (2) anotar el motivo; "
          "(3) pasar las versiones reconciliadas a rubricas_geval_v5.json (campo «unidades»); (4) congelar."]
    (AQUI / "reconciliacion_geval.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
