"""Preflight v17: anonimato (fuentes .tex/.bib, texto y metadatos del PDF, figuras, suplemento) y fuentes embebidas.
Uso: python anonimato_fuentes.py <carpeta v17> <pdf compilado> [<supplement_anon.zip>]
No imprime el contenido de archivos de secretos: solo su nombre y el término hallado."""
import re, sys, zipfile
from pathlib import Path
import pymupdf

TERMINOS = ["marin", "mostacero", "cueva", "upao", "antenor", "orrego", "trujillo", "questmasters",
            "runanta", "bmarin", "kmotin"]
PATRONES = [re.compile(r"\b(" + "|".join(TERMINOS) + r")\b", re.I),   # palabra completa: «marinero» no cuenta
            re.compile(r"(?<![A-Za-z])[A-Za-z]:\\\\?[A-Za-z]"),  # rutas C:\ (no «declaro:\n»)
            re.compile(r"/Users/|/home/"),
            re.compile(r"github\.com/[\w.-]+|drive\.google\.com|docs\.google\.com", re.I),
            re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")]
SECRETOS = re.compile(r"(^|/)(\.env[^/]*|.*secret.*|.*credential.*|.*\.key|.*\.pem)$", re.I)
TEXTO = {".tex", ".bib", ".py", ".md", ".txt", ".csv", ".json", ".jsonl", ".sql", ".yml", ".yaml",
         ".toml", ".cfg", ".ini", ".sty", ".bst", ".html", ".sh", ".ps1", ".r", ".ipynb", ".tsv", ""}
hallazgos = []


def revisar(origen, texto, secreto=False):
    for n, linea in enumerate(texto.splitlines(), 1):
        for p in PATRONES:
            for m in p.finditer(linea):
                ctx = "(archivo de secretos: no se muestra)" if secreto else \
                    linea[max(0, m.start() - 40):m.end() + 40].strip()
                hallazgos.append((origen, n, m.group(0), ctx))


def main():
    v17, pdf = Path(sys.argv[1]), Path(sys.argv[2])
    for f in sorted(list(v17.rglob("*.tex")) + list(v17.rglob("*.bib"))):
        revisar(str(f.relative_to(v17)), f.read_text(encoding="utf-8", errors="replace"))
    for f in [pdf] + sorted(v17.glob("fig_*.pdf")):
        d = pymupdf.open(f)
        revisar(f.name + " [texto]", "\n".join(p.get_text() for p in d))
        revisar(f.name + " [metadatos]", "\n".join(f"{k}: {v}" for k, v in d.metadata.items() if v))
    if len(sys.argv) > 3:
        z = zipfile.ZipFile(sys.argv[3])
        revisar(Path(sys.argv[3]).name + " [lista de entradas]", "\n".join(z.namelist()))
        for i in z.infolist():
            if i.is_dir() or Path(i.filename).suffix.lower() not in TEXTO or i.file_size > 50_000_000:
                continue
            raw = z.read(i)
            if b"\0" in raw[:4096]:
                continue
            revisar(f"{Path(sys.argv[3]).name}:{i.filename}", raw.decode("utf-8", errors="replace"),
                    secreto=bool(SECRETOS.search(i.filename)))
    print(f"## Anonimato: {len(hallazgos)} hallazgos")
    for o, n, t, c in hallazgos:
        print(f"- {o}:{n} «{t}» … {c}")
    print("\n## Fuentes del PDF")
    d = pymupdf.open(pdf)
    fuentes = {}
    for k in range(d.page_count):
        for xref, ext, tipo, base, nombre, enc, *_ in d.get_page_fonts(k, full=True):
            fuentes[base] = (tipo, ext)
    no_emb = [b for b, (t, e) in fuentes.items() if e in ("", "n/a")]
    print(f"{len(fuentes)} fuentes; no embebidas: {no_emb or 'ninguna'}")
    for b, (t, e) in sorted(fuentes.items()):
        print(f"- {b} ({t}, {e})")


if __name__ == "__main__":
    main()
