"""Verificación integral de la evidencia del plan v5, con un solo comando (versión final, D90–D91).
1. Manifiesto: cada archivo de MANIFIESTO_v7.sha256 existe y conserva su SHA-256 del contenido normalizado a LF (el registro
   de desviaciones, de solo agregar, basta con que conserve lo sellado como prefijo exacto); informa los archivos nuevos que
   no están en el manifiesto. La cadena de manifiestos debe estar completa: el v7 cita el v6, el v6 cita el v5 (ce1bc4cb…),
   y cada .ots sella su manifiesto. Si existe la capa de anonimización del espejo (ANONIMIZACION_espejo_v7.json), también su .ots.
2. Congelamientos: cada archivo *.sha256 de datos/validacion_v2 (formato «<hash>  <ruta>  [comentario]») coincide, o la
   versión congelada se conserva byte a byte: sustituida por una desviación registrada (sustituciones_v5.json), copiada en
   _versiones/congelados_git/ o, si hay historia, en Git.
3. Reproducción: vuelve a correr los programas deterministas con sus escrituras desviadas a una carpeta temporal (los
   programas no se tocan y ningún archivo versionado se reescribe) y compara con las salidas guardadas: consolidar_lote_C.py
   (lote_C/resultados_lote_C.json y .md), normalidad_v5.py (normalidad_v5.csv, .md y bloques) e invarianza_v5.py (salida
   estándar, comparada con invarianza_v5_salida.md).
4. Registros (D91): cada uno de los registros de LOGS_v7.sha256 (archivo cubierto por el v7) se lee de datos/logs/ o, en el
   espejo, de datos/logs.tar.xz descomprimido en memoria, y su SHA-256 normalizado a LF debe coincidir con la lista, o con el
   hash anonimizado que declara la capa. Un registro alterado, faltante o sobrante es un fallo.
Espejo anónimo: un archivo distinto de lo sellado se acepta solo si la capa lo declara y su contenido actual coincide
exactamente con el hash anonimizado declarado; entonces valen los hashes del original que la capa guarda (sin los términos
reemplazados). Un archivo omitido del espejo se acepta solo si la capa lo declara omitido. Cualquier otro cambio es un fallo.
Se informan como avisos (no fallos) los archivos anonimizados u omitidos, los que difieren solo en el fin de línea (en una
línea con su total), las versiones congeladas conservadas fuera de su ruta y el prefijo del registro.
Sale con código 0 solo si no hay fallos. No modifica ningún archivo versionado.
Uso: PYTHONUTF8=1 <venv>/python datos/validacion_v2/verificar_v5.py
"""
import hashlib, json, os, subprocess, sys, tarfile, tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
VAL = RAIZ / "datos/validacion_v2"
PY = sys.executable
ENV = dict(os.environ, PYTHONUTF8="1")
MAN7, MAN6, MAN5 = VAL / "MANIFIESTO_v7.sha256", VAL / "MANIFIESTO_v6.sha256", VAL / "MANIFIESTO_v5.sha256"
LOGS = VAL / "LOGS_v7.sha256"
CAPA = VAL / "ANONIMIZACION_espejo_v7.json"
FIN_DE_LINEA = "difiere solo en el fin de línea"

# Documentos vivos de solo agregar: basta con que lo sellado sea un prefijo exacto del archivo actual.
SOLO_AGREGAR = {"datos/validacion_v2/registro_desviaciones_v5.md"}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def variantes(b):
    n = b.replace(b"\r\n", b"\n")
    return {hashlib.sha256(v).hexdigest() for v in (b, n, n.replace(b"\n", b"\r\n"))}


def leer_capa():
    return json.loads(CAPA.read_text(encoding="utf-8"))["archivos"] if CAPA.is_file() else {}


CAPA_ARCH = leer_capa()


def originales(ruta, b):
    """Hashes que cuentan como el contenido original del archivo: sus tres formas de fin de línea y, solo si su contenido
    coincide exactamente con el hash anonimizado que declara la capa del espejo, los hashes del original que guarda la capa."""
    hs = variantes(b)
    e = CAPA_ARCH.get(ruta)
    if e and e.get("despues") and e["despues"] in hs:
        hs |= set(e["antes"])
    return hs


def anonimizado(ruta, b):
    e = CAPA_ARCH.get(ruta)
    return bool(e and e.get("despues") and e["despues"] in variantes(b))


def omitido(ruta, h=None):
    e = CAPA_ARCH.get(ruta)
    return bool(e and e.get("despues") is None and (h is None or h in e["antes"]))


def sello_corresponde(man, ots):
    """D85: None si el .ots sella exactamente los bytes de man (SHA-256); si no, el motivo del fallo."""
    if not ots.is_file():
        return f"falta el sello {ots.name}"
    try:                                                     # D86: la falta de la biblioteca no es un sello inválido
        from opentimestamps.core.timestamp import DetachedTimestampFile
        from opentimestamps.core.serialize import StreamDeserializationContext
        from opentimestamps.core.op import OpSHA256
    except ImportError:
        return ("falta la biblioteca opentimestamps, así que no se puede comprobar el sello: instala opentimestamps-client "
                "(pip install opentimestamps-client)")
    try:
        with open(ots, "rb") as f:
            dtf = DetachedTimestampFile.deserialize(StreamDeserializationContext(f))
    except Exception as e:                                   # sello ilegible: no se puede comprobar
        return f"no se pudo leer {ots.name}: {type(e).__name__}: {e}"
    if not isinstance(dtf.file_hash_op, OpSHA256):
        return f"{ots.name} no usa SHA-256"
    if dtf.file_digest.hex() not in variantes(man.read_bytes()):    # D89: el sello puede tomarse sobre la copia CRLF
        return f"{ots.name} sella {dtf.file_digest.hex()[:12]}…, pero {man.name} tiene SHA-256 {sha(man)[:12]}…"
    return None


def prefijo_sellado(b, h):
    """Lo sellado (h) es un prefijo exacto, terminado en salto de línea, de alguna de las tres formas de b."""
    n = b.replace(b"\r\n", b"\n")
    for f in (b, n, n.replace(b"\n", b"\r\n")):
        if any(hashlib.sha256(f[:i + 1]).hexdigest() == h for i, c in enumerate(f) if c == 0x0A):
            return True
    return False


def leer_hashes(archivo):
    pares = []
    for linea in archivo.read_text(encoding="utf-8").splitlines():
        t = linea.split()
        if len(t) >= 2 and len(t[0]) == 64 and not linea.startswith("#"):
            pares.append((t[0].lower(), t[1]))
    return pares


def en_git(ruta, h):
    """Versión del archivo en la historia de Git (ruta original o tras la reorganización) con SHA-256 h."""
    for pref in ("", "experimento/", "motor/", "datos/"):
        try:
            log = subprocess.run(["git", "log", "--all", "--format=%h %ad", "--date=short", "--", pref + ruta], cwd=RAIZ,
                                 capture_output=True, text=True).stdout.splitlines()
        except OSError:                                      # sin git instalado
            return None
        for linea in [x for x in log if x.strip()]:
            b = subprocess.run(["git", "show", f"{linea.split()[0]}:{pref + ruta}"], cwd=RAIZ, capture_output=True).stdout
            if b and h in variantes(b):
                return f"commit {linea} {pref + ruta}"
    return None


def rel(p):
    return p.resolve().relative_to(RAIZ.resolve()).as_posix()


def sustitucion(ruta, h):
    """Archivo congelado que se cambió por una desviación registrada, con su versión anterior conservada byte a byte en otra
    ruta (sustituciones_v5.json: {ruta: {"sha256_anterior", "copia_anterior", "desviacion"}})."""
    f = VAL / "sustituciones_v5.json"
    if not f.is_file():
        return None
    s = json.loads(f.read_text(encoding="utf-8")).get(ruta)
    if not s or s["sha256_anterior"] != h:
        return None
    c = RAIZ / s["copia_anterior"]
    if c.is_file() and h in originales(s["copia_anterior"], c.read_bytes()):
        return f"sustituido por {s['desviacion']}; la versión congelada anterior está íntegra en {s['copia_anterior']}"
    return None


def copia_congelada(ruta, h):
    """D90: versión congelada copiada de la historia de Git a _versiones/congelados_git/<ruta>."""
    c = VAL / "_versiones" / "congelados_git" / ruta
    if c.is_file() and h in originales(rel(c), c.read_bytes()):
        return f"la versión congelada está íntegra en {rel(c)} (copiada de la historia de Git, D90)"
    return None


# D90: corre un programa con sus escrituras dentro del repositorio desviadas a una carpeta temporal.
DESVIO = r"""
import builtins, io, os, runpy, sys
from pathlib import Path
tmp, raiz, prog = Path(sys.argv[1]), Path(sys.argv[2]).resolve(), sys.argv[3]
_open = io.open
def abrir(file, mode="r", *a, **k):
    if isinstance(file, (str, os.PathLike)) and any(c in mode for c in "wax"):
        p = Path(file).resolve()
        if p.is_relative_to(raiz):
            file = tmp / p.relative_to(raiz)
            file.parent.mkdir(parents=True, exist_ok=True)
    return _open(file, mode, *a, **k)
builtins.open = io.open = abrir
sys.argv = [prog]
runpy.run_path(prog, run_name="__main__")
"""


def correr_desviado(prog, tmp):
    r = subprocess.run([PY, "-c", DESVIO, str(tmp), str(RAIZ), str(RAIZ / prog)], cwd=RAIZ, env=ENV, capture_output=True,
                       text=True, encoding="utf-8")
    if r.returncode != 0:
        raise RuntimeError(f"{prog} terminó con código {r.returncode}: {r.stderr[-400:]}")
    return r.stdout


def main():
    fallos, avisos = [], []
    # 1. Manifiesto
    pares = leer_hashes(MAN7)
    for h, ruta in pares:
        p = RAIZ / ruta
        if not p.is_file():
            if omitido(ruta, h):
                avisos.append(f"manifiesto: {ruta} omitido del espejo ({', '.join(CAPA_ARCH[ruta]['tipo'])}); declarado en la capa")
            else:
                fallos.append(f"falta: {ruta}")
            continue
        b = p.read_bytes()
        if h in variantes(b):
            continue
        if h in originales(ruta, b):
            avisos.append(f"manifiesto: {ruta} anonimizado en el espejo ({', '.join(CAPA_ARCH[ruta]['tipo'])}); declarado en la capa")
        elif ruta in SOLO_AGREGAR and (prefijo_sellado(b, h) or (ruta in CAPA_ARCH and h in CAPA_ARCH[ruta]["antes"]
                                                                 and prefijo_sellado(b, CAPA_ARCH[ruta]["despues"]))):
            avisos.append(f"manifiesto: {ruta} solo creció al final; lo sellado es un prefijo exacto (nada anterior cambió)")
        else:
            fallos.append(f"cambió: {ruta}")
    en_man = {r for _, r in pares}
    sys.path.insert(0, str(VAL))
    from construir_manifiesto_v7 import archivos   # noqa: E402
    nuevos = [r for r in archivos() if r not in en_man]
    print(f"[1] Manifiesto v7: {len(pares)} archivos, {len(pares) - sum(f.startswith(('falta', 'cambió')) for f in fallos)} "
          f"intactos o declarados; {len(nuevos)} archivos posteriores al manifiesto.")
    for nuevo, viejo in ((MAN7, MAN6), (MAN6, MAN5)):
        citado = next((l.split()[3] for l in nuevo.read_text(encoding="utf-8").splitlines()
                       if l.startswith(f"# cita {viejo.name} ")), None)
        if not citado or citado not in variantes(viejo.read_bytes()):
            fallos.append(f"manifiesto: {nuevo.name} no cita el SHA-256 de {viejo.name} que está en disco")
    sellos = [(MAN7, "manifiesto v7"), (MAN6, "manifiesto v6 (citado por el v7)"), (MAN5, "manifiesto v5 (citado por el v6)")]
    sellos += [(CAPA, "capa del espejo")] if CAPA.is_file() else []
    for arch, nombre in sellos:
        motivo = sello_corresponde(arch, arch.with_name(arch.name + ".ots"))
        if motivo:
            fallos.append(f"sello del {nombre}: {motivo}")
        else:
            lf = hashlib.sha256(arch.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
            print(f"    Sello OpenTimestamps del {nombre}: corresponde (SHA-256 {lf[:12]}… con LF)")
    # 2. Congelamientos
    n2, a2 = 0, len(avisos)
    for f in sorted(VAL.glob("*.sha256")):
        if f.name.startswith(("MANIFIESTO", "LOGS_v")):    # LOGS_v7: se comprueba en [4]
            continue
        for h, ruta in leer_hashes(f):
            n2 += 1
            cand = [RAIZ / ruta, f.parent / ruta, RAIZ / "datos" / ruta, RAIZ / "experimento" / ruta, RAIZ / "motor" / ruta]
            p = next((c for c in cand if c.is_file()), None)
            if p is not None:
                b = p.read_bytes()
                if sha(p) == h:
                    continue
                if h in variantes(b):
                    avisos.append(f"{f.name}: {ruta} {FIN_DE_LINEA} (CRLF/LF de Git); contenido idéntico")
                    continue
                if h in originales(rel(p), b):
                    avisos.append(f"{f.name}: {ruta} anonimizado en el espejo ({', '.join(CAPA_ARCH[rel(p)]['tipo'])}); declarado en la capa")
                    continue
            elif any(omitido(rel(c), h) for c in cand):
                avisos.append(f"{f.name}: {ruta} omitido del espejo; declarado en la capa")
                continue
            st = sustitucion(ruta, h) or copia_congelada(ruta, h)
            if st:
                avisos.append(f"{f.name}: {ruta} {st}")
                continue
            c = en_git(ruta, h)
            if c:
                avisos.append(f"{f.name}: {ruta} cambió después del congelamiento; la versión congelada está íntegra en Git ({c})")
            else:
                fallos.append(f"congelamiento {f.name}: {'cambió' if p else 'falta'} {ruta} y no está conservado")
    print(f"[2] Congelamientos: {n2} entradas revisadas; {len(avisos) - a2} con aviso.")
    # 3. Reproducción, con las escrituras desviadas a una carpeta temporal
    salidas = {"datos/validacion_v2/consolidar_lote_C.py": ["lote_C/resultados_lote_C.json", "lote_C/resultados_lote_C.md"],
               "datos/validacion_v2/normalidad_v5.py": ["normalidad_v5.csv", "normalidad_v5.md", "normalidad_v5_bloques_G2.csv"]}
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for prog, outs in salidas.items():
            correr_desviado(prog, tmp)
            for o in outs:
                ruta = f"datos/validacion_v2/{o}"
                nuevo = tmp / ruta
                if not nuevo.is_file() or not (variantes(nuevo.read_bytes()) & originales(ruta, (RAIZ / ruta).read_bytes())):
                    fallos.append(f"reproducción: {prog.rsplit('/', 1)[-1]} no reproduce {o}")
        txt = correr_desviado("experimento/scripts/reporte_v2/invarianza_v5.py", tmp)
    base = "datos/validacion_v2/invarianza_v5_salida.md"
    if not (variantes(txt.encode("utf-8")) & originales(base, (RAIZ / base).read_bytes())):
        fallos.append("reproducción: invarianza_v5.py no reproduce invarianza_v5_salida.md")
    print("[3] Reproducción en carpeta temporal: consolidación del lote C, normalidad e invarianza.")
    # 4. Registros (D91)
    lista = dict((r, h) for h, r in leer_hashes(LOGS))
    tar = RAIZ / "datos/logs.tar.xz"
    if tar.is_file():
        origen, regs = "datos/logs.tar.xz (en memoria)", {}
        with tarfile.open(tar, "r:xz") as tf:
            for m in tf.getmembers():
                if m.isfile():
                    regs[m.name] = tf.extractfile(m).read()
    else:
        origen = "datos/logs/"
        regs = {rel(p): p.read_bytes() for p in (RAIZ / "datos/logs").rglob("*") if p.is_file()}
    n_anon = 0
    for r, h in lista.items():
        if r not in regs:
            fallos.append(f"registro: falta {r}")
        elif h in variantes(regs[r]):
            continue
        elif anonimizado(r, regs[r]) and h in CAPA_ARCH[r]["antes"]:
            n_anon += 1
        else:
            fallos.append(f"registro: cambió {r}")
    fallos += [f"registro: {r} no está en {LOGS.name}" for r in regs if r not in lista]
    print(f"[4] Registros: {len(lista)} en {LOGS.name}, leídos de {origen}; {n_anon} anonimizados y declarados en la capa.")
    eol = [a for a in avisos if FIN_DE_LINEA in a]
    espejo = [a for a in avisos if "del espejo" in a or "en el espejo" in a]
    resto = [a for a in avisos if a not in eol and a not in espejo]
    if avisos:
        print("\nAVISOS (no son fallos; están declarados en el registro de desviaciones o en la capa del espejo):")
        if eol:
            print(f"  - {len(eol)} archivos {FIN_DE_LINEA} (CRLF/LF de Git); contenido idéntico")
        if espejo:
            por_tipo = {}
            for a in espejo:
                clave = a.split(" ", 1)[1].split(";")[0].split(" ", 1)[1]   # «anonimizado en el espejo (…)» / «omitido…»
                por_tipo[clave] = por_tipo.get(clave, 0) + 1
            print("\n".join(f"  - {n} entradas: {k}; declaradas en la capa del espejo" for k, n in sorted(por_tipo.items())))
        print("\n".join("  - " + a for a in resto))
    if fallos:
        print("\nFALLOS:")
        print("\n".join("  - " + f for f in fallos))
        sys.exit(1)
    print("\nTODO VERIFICADO: la evidencia coincide con el manifiesto v7 sellado, los registros con su lista, los congelamientos están íntegros y los "
          "programas reproducen sus salidas.")


if __name__ == "__main__":
    main()
