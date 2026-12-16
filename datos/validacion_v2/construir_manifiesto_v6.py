"""D90: manifiesto final (v6) de la evidencia, con los SHA-256 del contenido normalizado a LF.
En los archivos de texto (sin byte NUL) se cuenta CRLF como LF, así que el mismo archivo da el mismo hash en Windows y en
Linux, con o sin core.autocrlf. Los binarios se cuentan tal cual. Cubre las carpetas del v5 más .gitattributes, y deja fuera
lo privado, las cachés no versionadas, los manifiestos, los sellos y la capa de anonimización del espejo (que se sella aparte).
La cabecera cita el manifiesto v5 sellado (ce1bc4cb…), que no se toca.
Uso: PYTHONUTF8=1 py datos/validacion_v2/construir_manifiesto_v6.py   ->  datos/validacion_v2/MANIFIESTO_v6.sha256
"""
import hashlib, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
VAL = RAIZ / "datos/validacion_v2"
CARPETAS = ["datos/validacion_v2", "experimento/scripts/reporte_v2", "experimento/scripts/instrumentos", "datos/datos_v2"]
SUELTOS = ["iniciar_juez.cmd", "correr_geval.cmd", ".gitignore", ".gitattributes"]
EXCLUIR = ("privado", "__pycache__", ".pytest_cache", ".env", "MANIFIESTO_v", ".ots", "ANONIMIZACION_espejo")


def normalizado(b):
    return b if b"\0" in b else b.replace(b"\r\n", b"\n")


def sha_lf(p):
    return hashlib.sha256(normalizado(Path(p).read_bytes())).hexdigest()


def archivos():
    out = [p for c in CARPETAS for p in (RAIZ / c).rglob("*") if p.is_file()]
    out += [RAIZ / s for s in SUELTOS if (RAIZ / s).is_file()]
    rel = sorted({p.relative_to(RAIZ).as_posix() for p in out})
    return [r for r in rel if not any(x.lower() in r.lower() for x in EXCLUIR)]


def main():
    v5 = VAL / "MANIFIESTO_v5.sha256"
    sellado_v5 = hashlib.sha256(v5.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")).hexdigest()
    lineas = ["# MANIFIESTO_v6 (D90, 16/12/2026): SHA-256 del contenido normalizado a LF (texto: CRLF->LF; binarios: bytes crudos).",
              f"# cita MANIFIESTO_v5.sha256 {sellado_v5} (sellado con OpenTimestamps en MANIFIESTO_v5.sha256.ots, anclado en Bitcoin)"]
    lineas += [f"{sha_lf(RAIZ / r)}  {r}" for r in archivos()]
    (VAL / "MANIFIESTO_v6.sha256").write_bytes(("\n".join(lineas) + "\n").encode("utf-8"))
    print(f"MANIFIESTO_v6.sha256: {len(lineas) - 2} archivos; SHA-256 {sha_lf(VAL / 'MANIFIESTO_v6.sha256')}")


if __name__ == "__main__":
    main()
