"""Verificación integral de la evidencia del plan v5, con un solo comando.
1. Manifiesto: cada archivo de MANIFIESTO_v5.sha256 existe y conserva su SHA-256, salvo el fin de línea (el registro de
   desviaciones, de solo agregar, basta con que conserve lo sellado como prefijo exacto); informa los archivos nuevos que no
   están en el manifiesto (no es un error: es trabajo posterior al sello). D85: MANIFIESTO_v5.sha256.ots debe existir y
   sellar el SHA-256 exacto del manifiesto vigente; si falta, no se lee o sella otro hash, es un fallo.
2. Congelamientos: cada archivo *.sha256 de datos/validacion_v2 (formato «<hash>  <ruta>  [comentario]») coincide.
3. Reproducción: vuelve a correr los programas deterministas y comprueba que reproducen exactamente las salidas guardadas:
   consolidar_lote_C.py (lote_C/resultados_lote_C.json y .md), normalidad_v5.py (normalidad_v5.csv, .md y bloques) e
   invarianza_v5.py (salida estándar, comparada con invarianza_v5_salida.md; si no existe, se crea como línea base).
Se informan como avisos (no fallos) los archivos que difieren solo en el fin de línea, aquellos cuya versión congelada está
íntegra en la historia de Git y los sustituidos por una desviación registrada cuya versión anterior se conserva byte a
byte (sustituciones_v5.json y, después del sello, sustituciones_posteriores_v5.json). D89: cada archivo se compara en tres
formas (bytes crudos, CRLF→LF y LF→CRLF), también en el prefijo del registro de solo agregar; los sellados con fin de línea
mezclado se rearman con fin_de_linea_v5.json y valen solo si el SHA-256 coincide; una ruta de .pytest_cache/ que falta se
informa como «no versionado (caché)». Sale con código 0 solo si no hay fallos. No modifica ningún archivo congelado.
Uso: PYTHONUTF8=1 <venv>/python datos/validacion_v2/verificar_v5.py
"""
import hashlib, os, subprocess, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
VAL = RAIZ / "datos/validacion_v2"
PY = sys.executable
ENV = dict(os.environ, PYTHONUTF8="1")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# Documentos vivos de solo agregar: basta con que lo sellado sea un prefijo exacto del archivo actual.
SOLO_AGREGAR = {"datos/validacion_v2/registro_desviaciones_v5.md"}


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
    if dtf.file_digest.hex() not in variantes(man.read_bytes()):    # D89: el sello se tomó sobre la copia CRLF de Windows
        return f"{ots.name} sella {dtf.file_digest.hex()[:12]}…, pero {man.name} tiene SHA-256 {sha(man)[:12]}…"
    return None


def mezclado(ruta, b):
    """D89: los bytes sellados de un archivo con fin de línea mezclado, rearmados desde su contenido normalizado con el mapa
    de fin_de_linea_v5.json (líneas que terminaban en LF; las demás, en CRLF). None si el archivo no está declarado."""
    f = VAL / "fin_de_linea_v5.json"
    if not f.is_file():
        return None
    import json
    m = json.loads(f.read_text(encoding="utf-8")).get(ruta)
    if not m:
        return None
    lf = set(m["lf_en_lineas"])
    lineas = b.replace(b"\r\n", b"\n").split(b"\n")
    return b"".join(x + (b"\n" if i + 1 in lf else b"\r\n") for i, x in enumerate(lineas[:-1])) + lineas[-1]


def prefijo_sellado(p, h, ruta=None):
    """D89: lo sellado es un prefijo exacto de alguna de las tres formas del archivo, o de sus bytes rearmados."""
    b = p.read_bytes()
    n = b.replace(b"\r\n", b"\n")
    formas = [b, n, n.replace(b"\n", b"\r\n"), mezclado(ruta, b) if ruta else None]
    for f in [x for x in formas if x]:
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


def variantes(b):
    n = b.replace(b"\r\n", b"\n")
    return {hashlib.sha256(v).hexdigest() for v in (b, n, n.replace(b"\n", b"\r\n"))}


def en_git(ruta, h):
    """Versión del archivo en la historia de Git (ruta original o tras la reorganización) con SHA-256 h."""
    for pref in ("", "experimento/", "motor/", "datos/"):
        log = subprocess.run(["git", "log", "--all", "--format=%h %ad", "--date=short", "--", pref + ruta], cwd=RAIZ,
                             capture_output=True, text=True).stdout.splitlines()
        for linea in [x for x in log if x.strip()]:
            b = subprocess.run(["git", "show", f"{linea.split()[0]}:{pref + ruta}"], cwd=RAIZ, capture_output=True).stdout
            if b and h in variantes(b):
                return f"commit {linea} {pref + ruta}"
    return None


# Sustituciones registradas: archivo congelado que se cambió por una desviación registrada, con su versión anterior
# conservada byte a byte en otra ruta (sustituciones_v5.json: {ruta: {"sha256_anterior", "copia_anterior", "desviacion"}}).
# D89: la capa posterior al sello no está sellada, así que solo puede declarar estas rutas (fijadas en el código).
POSTERIORES_PERMITIDAS = {"datos/validacion_v2/verificar_v5.py"}


def sustitucion(ruta, h):
    import json
    for f in (VAL / "sustituciones_v5.json", VAL / "sustituciones_posteriores_v5.json"):   # D89: capa posterior al sello
        if not f.is_file() or (f.name.startswith("sustituciones_posteriores") and ruta not in POSTERIORES_PERMITIDAS):
            continue
        s = json.loads(f.read_text(encoding="utf-8")).get(ruta)
        if not s or s["sha256_anterior"] != h:
            continue
        c = RAIZ / s["copia_anterior"]
        if c.is_file() and h in variantes(c.read_bytes()):
            return f"sustituido por {s['desviacion']}; la versión congelada anterior está íntegra en {s['copia_anterior']}"
    return None


def correr(args):
    r = subprocess.run([PY, *args], cwd=RAIZ, env=ENV, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise RuntimeError(f"{args[0]} terminó con código {r.returncode}: {r.stderr[-400:]}")
    return r.stdout


def main():
    fallos, avisos = [], []
    # 1. Manifiesto
    man = VAL / "MANIFIESTO_v5.sha256"
    pares = leer_hashes(man)
    for h, ruta in pares:
        p = RAIZ / ruta
        if not p.is_file():
            if "/.pytest_cache/" in ruta:                     # D89: caché de pytest, ignorada por Git
                avisos.append(f"manifiesto: {ruta} no versionado (caché de pytest, ignorada por Git); no se comprueba")
            else:
                fallos.append(f"falta: {ruta}")
        elif sha(p) != h:
            if ruta in SOLO_AGREGAR and prefijo_sellado(p, h, ruta):
                avisos.append(f"manifiesto: {ruta} solo creció al final; lo sellado es un prefijo exacto (nada anterior cambió)")
            elif sustitucion(ruta, h):
                avisos.append(f"manifiesto: {ruta} {sustitucion(ruta, h)}")
            elif h in variantes(p.read_bytes()):
                avisos.append(f"manifiesto: {ruta} difiere solo en el fin de línea (CRLF/LF de Git); contenido idéntico")
            elif (m := mezclado(ruta, p.read_bytes())) and hashlib.sha256(m).hexdigest() == h:
                avisos.append(f"manifiesto: {ruta} se selló con fin de línea mezclado; los bytes rearmados con "
                              f"fin_de_linea_v5.json coinciden con el hash sellado (D89)")
            else:
                fallos.append(f"cambió: {ruta}")
    en_man = {r for _, r in pares}
    sys.path.insert(0, str(VAL))
    from construir_manifiesto_v5 import archivos   # noqa: E402
    nuevos = [r for r in archivos() if r not in en_man]
    print(f"[1] Manifiesto: {len(pares)} archivos, {len(pares) - sum(f.startswith(('falta', 'cambió')) for f in fallos)} intactos; "
          f"{len(nuevos)} archivos posteriores al manifiesto; {sum('caché de pytest' in a for a in avisos)} no versionados (caché).")
    motivo = sello_corresponde(man, man.with_suffix(".sha256.ots"))
    if motivo:
        fallos.append(f"sello: {motivo}")
    else:
        crlf = hashlib.sha256(man.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")).hexdigest()
        print(f"    Sello OpenTimestamps corresponde al manifiesto vigente (SHA-256 sellado, con CRLF: {crlf[:12]}…; "
              f"en este disco: {sha(man)[:12]}…)")
    # 2. Congelamientos
    n2 = 0
    for f in sorted(VAL.glob("*.sha256")):
        if f.name.startswith("MANIFIESTO"):
            continue
        for h, ruta in leer_hashes(f):
            n2 += 1
            cand = [RAIZ / ruta, f.parent / ruta, RAIZ / "datos" / ruta, RAIZ / "experimento" / ruta, RAIZ / "motor" / ruta]
            p = next((c for c in cand if c.is_file()), None)
            if p is not None and sha(p) == h:
                continue
            if p is not None and h in variantes(p.read_bytes()):
                avisos.append(f"{f.name}: {ruta} difiere solo en el fin de línea (CRLF/LF de Git); contenido idéntico")
                continue
            st = sustitucion(ruta, h)
            if st:
                avisos.append(f"{f.name}: {ruta} {st}")
                continue
            c = en_git(ruta, h)
            if c:
                avisos.append(f"{f.name}: {ruta} cambió después del congelamiento; la versión congelada está íntegra en Git ({c})")
            else:
                fallos.append(f"congelamiento {f.name}: {'cambió' if p else 'falta'} {ruta} y no está en Git")
    print(f"[2] Congelamientos: {n2} entradas revisadas; {len(avisos)} con aviso (detalle al final).")
    # 3. Reproducción
    salidas = {"consolidar_lote_C.py": ["lote_C/resultados_lote_C.json", "lote_C/resultados_lote_C.md"],
               "normalidad_v5.py": ["normalidad_v5.csv", "normalidad_v5.md", "normalidad_v5_bloques_G2.csv"]}
    for prog, outs in salidas.items():
        antes = {o: (VAL / o).read_bytes() for o in outs}
        correr([f"datos/validacion_v2/{prog}"])
        for o in outs:
            if sha(VAL / o) not in variantes(antes[o]):            # D89: el csv escribe CRLF; Git guarda LF
                fallos.append(f"reproducción: {prog} no reproduce {o}")
    txt = correr(["experimento/scripts/reporte_v2/invarianza_v5.py"])
    base = VAL / "invarianza_v5_salida.md"
    if base.is_file():
        if base.read_text(encoding="utf-8") != txt:
            fallos.append("reproducción: invarianza_v5.py no reproduce invarianza_v5_salida.md")
    else:
        base.write_text(txt, encoding="utf-8")
        print("    Línea base creada: invarianza_v5_salida.md")
    print("[3] Reproducción: consolidación del lote C, normalidad e invarianza.")
    if avisos:
        print("\nAVISOS (no son fallos; están declarados en el registro de desviaciones):")
        print("\n".join("  - " + a for a in avisos))
    if fallos:
        print("\nFALLOS:")
        print("\n".join("  - " + f for f in fallos))
        sys.exit(1)
    print("\nTODO VERIFICADO: la evidencia coincide con el manifiesto, los congelamientos están íntegros (en disco o en Git) y los programas reproducen sus salidas.")


if __name__ == "__main__":
    main()
