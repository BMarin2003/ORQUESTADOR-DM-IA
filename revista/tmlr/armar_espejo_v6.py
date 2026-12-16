"""D90–D91: arma el árbol del espejo anónimo (solo el depósito) y escribe la capa datos/validacion_v2/ANONIMIZACION_espejo_v7.json.
La capa guarda, por archivo cambiado u omitido, los SHA-256 del original (sus tres formas de fin de línea), el SHA-256 del
anonimizado (normalizado a LF) y las categorías de reemplazo; nunca los términos originales. Este programa sí los contiene y por
eso no entra en el espejo.
Uso:  py revista/tmlr/armar_espejo_v6.py medir            cuenta, por regla y por zona, dónde aparece cada término (sin escribir)
      py revista/tmlr/armar_espejo_v6.py armar <destino>  escribe el árbol en <destino> (vacío) y la capa
"""
import hashlib, io, json, re, subprocess, sys, tarfile, zipfile
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "datos/validacion_v2"))
from construir_manifiesto_v6 import normalizado   # noqa: E402

CAPA = RAIZ / "datos/validacion_v2/ANONIMIZACION_espejo_v7.json"
CARPETAS = ("experimento/scripts/", "motor/", "datos/datos_v2/", "datos/validacion_v2/", "datos/transcripciones/",
            "datos/externos/", "context_delivery_kit/", "supplement/")
SUELTOS = {"LICENSE", "LICENSE-DATA.md", "iniciar_juez.cmd", "correr_geval.cmd", ".gitignore", ".gitattributes"}
OMITIR = [  # (regex sobre la ruta, categoría declarada en la capa)
    (r"^datos/validacion_v2/(_trabajo|entregables_documento|aiken|lote_A|lote_B|respuestas/lote_B|respuestas/descartados)/",
     "omitido: fuera del alcance del suplemento"),
    (r"privado|consentimiento", "omitido: material institucional o privado"),
    (r"^context_delivery_kit/(issues/|paso\d|exportar_anonimo\.py$)", "omitido: notas de trabajo y borradores de reportes"),
]
CORPUS = re.compile(r"^datos/(transcripciones|logs)/|^datos/datos_v2/.*\.jsonl$")   # texto generado: sin reglas de nombre de pila
# (categoría, regex, reemplazo, solo fuera del corpus)
REGLAS = [
    ("usuario_repositorio", r"https?://github\.com/(BMarin2003|FluidityCore)[^\s\"')>\]]*", "<REPO_URL>", False),
    ("doi", r"(https?://doi\.org/)?10\.5281/zenodo\.\d+", "[DOI withheld for review]", False),
    ("ruta_local", r"[A-Za-z]:(\\\\|\\|/)BMARIN2003(\\\\|\\|/)DEV(\\\\|\\|/)proyecto", "<REPO>", False),
    ("ruta_local", r"/c/BMARIN2003/DEV/proyecto", "<REPO>", False),
    ("ruta_local", r"[A-Za-z]:(\\\\|\\|/)Users(\\\\|\\|/)bryan|/c/Users/bryan", "<HOME>", False),
    ("ruta_local", r"BMARIN2003", "<DIR>", False),
    ("usuario_repositorio", r"ORQUESTADOR-DM-IA", "<REPO>", False),
    ("usuario_repositorio", r"BMarin2003|FluidityCore|Kmotin", "<USER>", False),
    ("nombre_autor", r"Mar[ií]n_Mostacero", "[authors]", False),
    ("nombre_autor", r"Bryan(\s+Arturo)?\s+Mar[ií]n(\s+Yupanqui)?|Mar[ií]n\s+Yupanqui(,\s*B\.\s*A\.)?|\bB\.\s*Mar[ií]n\b", "Author A", False),
    ("nombre_autor", r"Luis(\s+David)?\s+Mostacero(\s+Cieza)?|Mostacero\s+Cieza(,\s*L\.\s*D\.)?|\bL\.\s*Mostacero\b|\bMostacero\b", "Author B", False),
    ("nombre_autor", r"Walter(\s+\w+\.?)?\s+Cueva(\s+Ch[aá]vez)?|Cueva\s+Ch[aá]vez(,\s*W\.\s*M\.)?|\bW\.\s*(M\.\s*)?Cueva\b", "Author C", False),
    ("nombre_autor", r"\bYupanqui\b", "Author A", False),
    ("nombre_autor", r"\bCieza\b", "Author B", False),
    ("nombre_autor", r"\bBryan\b|\bMar[ií]n\b", "Author A", True),
    ("nombre_autor", r"\bLuis\b", "Author B", True),
    ("nombre_autor", r"\bWalter\b", "Author C", True),
    ("institucion", r"Universidad\s+Privada\s+Antenor\s+Orrego|Antenor\s+Orrego|\bUPAO\b", "[institution]", False),
    ("ciudad", r"\bTrujillo\b", "[city]", False),
    ("correo", r"[A-Za-z0-9._%+-]+@(gmail|upao|hotmail|outlook|yahoo)\.[a-z.]+", "[email]", False),
    ("nombre_proyecto", r"QuestMasters", "[project]", False),
    ("nombre_proyecto", r"(?-i:\bQM\b)", "[project]", False),
    ("empresa", r"\bCorAll\b", "[company]", False),
]
REGLAS_RX = [(c, re.compile(rx, re.I), r, s) for c, rx, r, s in REGLAS]
OFFICE = (".docx", ".xlsx", ".pptx")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def tres(b):
    n = b.replace(b"\r\n", b"\n")
    return sorted({sha(b), sha(n), sha(n.replace(b"\n", b"\r\n"))})


def lista():
    salida = subprocess.run(["git", "-c", "core.quotepath=off", "ls-files", "-z"], cwd=RAIZ, capture_output=True).stdout
    rutas = [p for p in salida.decode("utf-8").split("\0") if p]
    rutas = [p for p in rutas if (p.startswith(CARPETAS) or p in SUELTOS) and (RAIZ / p).is_file()]
    return sorted(rutas) + sorted(q.relative_to(RAIZ).as_posix() for q in (RAIZ / "datos/logs").rglob("*") if q.is_file())


def omision(p):
    return next((t for rx, t in OMITIR if re.search(rx, p, re.I)), None)


def es_texto(b):
    if b"\0" in b:
        return None
    return b.decode("utf-8", errors="surrogateescape")   # bytes no UTF-8 (trazas en latin-1) se conservan tal cual


def anonimizar_texto(p, t, cuenta=None):
    cats = set()
    for c, rx, r, solo_fuera in REGLAS_RX:
        if solo_fuera and CORPUS.search(p):
            if cuenta is not None:
                cuenta[(c, rx.pattern[:28], "corpus (no se reemplaza)")] += len(rx.findall(t))
            continue
        t, n = rx.subn(r, t)
        if n:
            cats.add(c)
            if cuenta is not None:
                cuenta[(c, rx.pattern[:28], "corpus" if CORPUS.search(p) else p.split("/")[0])] += n
    return t, cats


def limpiar_office(b):
    """Quita autor, último editor, empresa y responsable de los metadatos de un documento de Office."""
    zi, out = zipfile.ZipFile(io.BytesIO(b)), io.BytesIO()
    with zipfile.ZipFile(out, "w") as zo:
        for it in zi.infolist():
            d = zi.read(it.filename)
            if it.filename in ("docProps/core.xml", "docProps/app.xml"):
                d = re.sub(rb"<(dc:creator|cp:lastModifiedBy|Company|Manager)>[^<]*</\1>", b"", d)
            zo.writestr(it, d, compress_type=it.compress_type)
    return out.getvalue()


def procesar(p, b, cuenta=None):
    """(bytes del espejo, categorías). Texto: reglas; Office: metadatos; otro binario: tal cual."""
    t = es_texto(b)
    if t is not None:
        t2, cats = anonimizar_texto(p, t, cuenta)
        return (t2.encode("utf-8", errors="surrogateescape") if cats else b), cats
    if p.lower().endswith(OFFICE):
        b2 = limpiar_office(b)
        return b2, ({"metadatos"} if b2 != b else set())
    return b, set()


def main():
    modo = sys.argv[1]
    rutas = lista()
    if modo == "medir":
        cuenta = Counter()
        for p in rutas:
            if not omision(p):
                procesar(p, (RAIZ / p).read_bytes(), cuenta)
        for (c, rx, zona), n in sorted(cuenta.items()):
            if n:
                print(f"{n:7d}  {c:20s} {zona:28s} {rx}")
        return
    destino = Path(sys.argv[2])
    if destino.exists() and any(destino.iterdir()):
        sys.exit(f"{destino} no está vacío")
    capa, n_copiados, n_logs = {}, 0, 0
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:xz", preset=9) as tf:
        for p in rutas:
            b = (RAIZ / p).read_bytes()
            om = omision(p)
            if om:
                capa[p] = {"antes": tres(b), "despues": None, "tipo": [om]}
                continue
            b2, cats = procesar(p, b)
            if cats:
                capa[p] = {"antes": tres(b), "despues": sha(normalizado(b2)), "tipo": sorted(cats)}
            if p.startswith("datos/logs/"):     # registros completos: van comprimidos, como en el suplemento
                ti = tarfile.TarInfo(p)
                ti.size, ti.mtime = len(b2), 0
                tf.addfile(ti, io.BytesIO(b2))
                n_logs += 1
            else:
                (destino / p).parent.mkdir(parents=True, exist_ok=True)
                (destino / p).write_bytes(b2)
                n_copiados += 1
    (destino / "datos/logs.tar.xz").write_bytes(buf.getvalue())
    doc = {"descripcion": "D90–D91. Capa de anonimización del espejo: por archivo, SHA-256 del original (sus tres formas de fin de "
                          "línea), SHA-256 del anonimizado (normalizado a LF; null si se omitió) y categorías de reemplazo. "
                          "No contiene los términos reemplazados.",
           "archivos": dict(sorted(capa.items()))}
    CAPA.write_bytes((json.dumps(doc, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    print(f"{n_copiados} archivos + {n_logs} registros en datos/logs.tar.xz | capa: "
          f"{sum(v['despues'] is not None for v in capa.values())} anonimizados, {sum(v['despues'] is None for v in capa.values())} omitidos")
    print("categorías:", dict(Counter(c for v in capa.values() for c in v["tipo"])))


if __name__ == "__main__":
    main()
