"""D90: busca identificadores en el árbol del espejo anónimo, en el contenido y en los metadatos de todo binario: miembros de
zip (docx, xlsx, npz), flujos comprimidos de PDF, fragmentos de texto de PNG, miembros de tar.xz, y las rutas de los archivos.
Los nombres de los evaluadores se toman en tiempo de ejecución de los consentimientos firmados (que no salen de la máquina) y
nunca se imprimen: solo el número del término. Sale con código 1 si encuentra algo.
Uso: py revista/tmlr/escanear_espejo_v6.py <árbol>
"""
import io, lzma, re, sys, tarfile, zipfile, zlib
from collections import Counter, defaultdict
from pathlib import Path

PRINCIPAL = Path(r"C:\BMARIN2003\DEV\proyecto")
TERMINOS = {  # nombre: (regex, sensible a mayúsculas)
    "BMarin2003/BMARIN": (r"\bbmarin|bmarin2003", False), "ORQUESTADOR (repositorio)": (r"ORQUESTADOR|orquestador-dm-ia", False),
    "Bryan": (r"\bbryan\b", False), "Arturo": (r"\barturo\b", False), "Marin/Marín": (r"\bmar[ií]n\b", False),
    "Yupanqui": (r"yupanqui", False), "Luis": (r"\bluis\b", False), "David": (r"\bdavid\b", False),
    "Mostacero": (r"mostacero", False), "Cieza": (r"\bcieza\b", False), "FluidityCore": (r"fluiditycore", False),
    "Kmotin": (r"kmotin", False), "Walter": (r"\bwalter\b", False), "Cueva (apellido)": (r"\bCueva\b", True),
    "Chávez": (r"ch[aá]vez", False), "Cisneros": (r"cisneros", False), "UPAO": (r"\bupao\b", False),
    "Antenor/Orrego": (r"antenor|orrego", False), "Trujillo": (r"trujillo", False), "QuestMasters": (r"questmasters", False),
    "QM": (r"\bQM\b", True), "CorAll": (r"\bcorall\b", False),
    "correo": (r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}", False),
    "ruta C:\\": (r"\b[A-Za-z]:(\\|/)(?![nrt\\/'\"\s])[A-Za-z]", False), "ruta /c/ o /home/": (r"/c/Users/|/home/\w", False),
}
# «ORQUESTADOR» se busca en mayúsculas (nombre del repositorio); «orquestador» en minúsculas es el módulo motor/orquestador.
RX = {k: re.compile(rx, 0 if cs else re.I) for k, (rx, cs) in TERMINOS.items()}
RX["ORQUESTADOR (repositorio)"] = re.compile(r"ORQUESTADOR|orquestador-dm-ia", 0)
ev = set()
for f in [q for d in ("validacion_v2", "datos/validacion_v2") for q in (PRINCIPAL / d).rglob("Consentimiento_informado_E*_*.*")]:
    m = re.match(r"Consentimiento_informado_E\d+_(.+?)\.\w+$", f.name)
    if m:
        ev |= {t.lower() for t in re.split(r"[_\s\-]+", m.group(1)) if len(t) >= 4 and not t.isdigit()}
EV = sorted(ev)
RX_EV = re.compile(r"\b(" + "|".join(map(re.escape, EV)) + r")\b", re.I) if EV else None
hall = defaultdict(Counter)       # término -> {(archivo, capa): n}
muestras = defaultdict(set)


def vistas(nombre, b):
    """(capa, texto) de cada parte legible del archivo: contenido, miembros y metadatos."""
    low = nombre.lower()
    comprimido = b[:2] == b"PK" or low.endswith((".xz", ".gz", ".png", ".npz"))
    if low.endswith(".pdf"):     # el diccionario de metadatos va sin comprimir; los flujos se leen descomprimidos abajo
        yield "contenido", re.sub(rb"stream\r?\n.*?endstream", b"", b, flags=re.S).decode("latin-1")
    elif not comprimido:
        yield "contenido", b.decode("latin-1")
        yield "contenido utf-8", b.decode("utf-8", errors="replace")
    if b[:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            for m in z.namelist():
                yield f"miembro {m}", z.read(m).decode("latin-1")
            yield "comentario zip", z.comment.decode("latin-1")
    if low.endswith(".pdf"):
        for s in re.findall(rb"stream\r?\n(.*?)endstream", b, re.S):
            try:
                yield "flujo PDF", zlib.decompress(s).decode("latin-1")
            except zlib.error:
                pass
    if low.endswith(".png"):
        i = 8
        while i < len(b):
            n, tipo = int.from_bytes(b[i:i + 4], "big"), b[i + 4:i + 8]
            d = b[i + 8:i + 8 + n]
            if tipo in (b"tEXt", b"iTXt"):
                yield "metadatos PNG", d.decode("latin-1")
            elif tipo == b"zTXt":
                yield "metadatos PNG", zlib.decompress(d[d.index(b"\0") + 2:]).decode("latin-1")
            i += 12 + n
    if low.endswith(".tar.xz"):
        with tarfile.open(fileobj=io.BytesIO(b), mode="r:xz") as tf:
            for m in tf.getmembers():
                yield f"tar: nombre {m.name}", m.name + " " + m.uname + " " + m.gname
                if m.isfile():
                    for capa, t in vistas(m.name, tf.extractfile(m).read()):
                        yield f"tar {m.name} {capa}", t
    elif low.endswith(".xz"):
        yield "xz", lzma.decompress(b).decode("latin-1")


def revisar(nombre, capa, t):
    for k, rx in RX.items():
        for m in rx.finditer(t):
            hall[k][(nombre, capa.split(" ")[0])] += 1
            if len(muestras[k]) < 6:
                muestras[k].add(t[max(0, m.start() - 25):m.end() + 25].replace("\n", " "))
    if RX_EV:
        for m in RX_EV.finditer(t):
            hall[f"evaluador, término n.º {EV.index(m.group(0).lower()) + 1}"][(nombre, capa.split(" ")[0])] += 1


def main():
    arbol = Path(sys.argv[1])
    n = 0
    for f in sorted(arbol.rglob("*")):
        if f.is_file() and ".git" not in f.relative_to(arbol).parts:
            rel = f.relative_to(arbol).as_posix()
            revisar(rel, "ruta", rel)
            for capa, t in vistas(rel, f.read_bytes()):
                revisar(rel, capa, t)
            n += 1
    if len(EV) < 5:
        sys.exit(f"solo {len(EV)} términos de evaluador cargados: no se puede buscar sus nombres")
    print(f"{n} archivos revisados; {len(EV)} términos de evaluador cargados (no se imprimen).")
    for k in list(TERMINOS) + sorted(x for x in hall if x.startswith("evaluador")):
        c = hall.get(k)
        if not c:
            print(f"  0  {k}")
            continue
        archivos = Counter(a for a, _ in c)
        print(f"  {sum(c.values())}  {k}: {len(archivos)} archivos; capas {dict(Counter(cp for _, cp in c))}")
        for a, v in archivos.most_common(5):
            print(f"       {v:5d} {a}")
        if not k.startswith("evaluador"):
            for s in sorted(muestras[k])[:4]:
                print(f"       … {s!r}")
    sys.exit(1 if hall else 0)


if __name__ == "__main__":
    main()
