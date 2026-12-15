"""Exporta la versión anónima del kit, lista para subirla a un repo nuevo y anonimizarla con anonymous.4open.science.

Copia:
- el kit, sin el venv, el código de terceros, las cachés (`__pycache__`, `.pytest_cache`), la salida de la demo (`demo_out`),
  los informes internos en español ni los borradores de issue;
- los 7 archivos del motor que usa el adaptador;
- la licencia MIT con «Anonymous Authors».

En las copias reemplaza la sigla del proyecto por «proyecto» y «la tesis» por «el estudio»; solo aparecen en comentarios. Después escanea todo lo
exportado en busca de nombres, siglas, rutas personales y correos, y se detiene si encuentra algo. Arma el árbol en una
carpeta temporal y escribe solo el zip (con MANIFEST.sha256 dentro) y una copia del manifiesto al lado del zip.
Uso: python context_delivery_kit/exportar_anonimo.py <ruta.zip>
"""
import hashlib
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
KIT = RAIZ / "context_delivery_kit"
MOTOR = ["motor/orquestador/db.py", "motor/orquestador/escena.py", "motor/orquestador/router.py",
         "motor/orquestador/vertical_slice_g1.py", "motor/orquestador/arbitro.py", "motor/orquestador/mundo.py",
         "motor/jugador/dados.py"]
FUERA_DEL_KIT = re.compile(r"(^|/)(\.venv|terceros|__pycache__|\.pytest_cache|demo_out|issues|[^/]*\.egg-info)(/|$)|^paso\d|"
                           r"servidor\.log$|"
                           r"_preparacion\.jsonl$|^exportar_anonimo\.py$")
PROHIBIDO = re.compile(r"QuestMasters|\bQM\b|Bryan|Mar[ií]n\b|BMARIN|Mostacero|Cueva|UPAO|Walter|CorAll|"
                       r"[A-Za-z]:\\\\|\\Users\\|/Users/|/home/\w|@gmail|@hotmail|tesis|asesor", re.I)
TEXTO = {".py", ".md", ".toml", ".txt", ".csv", ".json", ".jsonl", ".ipynb", ".in", ".sha256", ".gitignore", ""}


def main(zp):
    zp = Path(zp).resolve()
    with tempfile.TemporaryDirectory() as tmp:
        exportar(Path(tmp) / zp.stem, zp)


def exportar(destino, zp):
    for f in sorted(KIT.rglob("*")):
        rel = f.relative_to(KIT).as_posix()
        if f.is_file() and not FUERA_DEL_KIT.search(rel):
            (destino / "context_delivery_kit" / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, destino / "context_delivery_kit" / rel)
    for rel in MOTOR:
        (destino / rel).parent.mkdir(parents=True, exist_ok=True)
        txt = (RAIZ / rel).read_text(encoding="utf-8")
        txt = re.sub(r"\bQM\b", "proyecto", txt.replace("la tesis", "el estudio"))
        (destino / rel).write_text(txt, encoding="utf-8")
    lic = (RAIZ / "LICENSE").read_text(encoding="utf-8")
    (destino / "LICENSE").write_text(re.sub(r"Copyright \(c\) (\d{4}) .*", r"Copyright (c) \1 Anonymous Authors", lic),
                                     encoding="utf-8")
    (destino / "README.md").write_text(
        "# context-delivery-kit (anonymous submission)\n\nSee `context_delivery_kit/README.md`. `motor/` holds the subset "
        "of the game-master engine that `context_delivery_kit/adaptadores/motor_casos.py` exercises.\n", encoding="utf-8")
    hallazgos = []
    for f in sorted(destino.rglob("*")):
        if f.is_file() and (f.suffix in TEXTO or f.name == ".gitignore"):
            for i, l in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                m = PROHIBIDO.search(l)
                if m:
                    hallazgos.append(f"{f.relative_to(destino)}:{i}: {m.group(0)}")
    if hallazgos:
        sys.exit("cadenas identificables en la exportación:\n" + "\n".join(hallazgos[:50]))
    archivos = sorted(p for p in destino.rglob("*") if p.is_file())
    (destino / "MANIFEST.sha256").write_text("".join(
        f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(destino).as_posix()}\n" for p in archivos),
        encoding="utf-8")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(destino.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(destino.parent).as_posix())
    (zp.parent / f"{zp.stem}.MANIFEST.sha256").write_bytes((destino / "MANIFEST.sha256").read_bytes())
    print(f"{len(archivos) + 1} archivos, sin cadenas identificables -> {zp} y {zp.stem}.MANIFEST.sha256")


if __name__ == "__main__":
    main(sys.argv[1])
