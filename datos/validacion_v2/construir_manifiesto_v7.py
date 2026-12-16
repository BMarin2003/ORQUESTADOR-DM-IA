"""D91: manifiesto v7 de la evidencia y lista sellada de los registros.
1. LOGS_v7.sha256: SHA-256 del contenido normalizado a LF de cada registro de datos/logs/ (los 281 originales).
2. MANIFIESTO_v7.sha256: igual que el v6 (contenido normalizado a LF; las mismas carpetas, .gitattributes incluido), ahora
   con LOGS_v7.sha256 dentro de lo cubierto. La cabecera cita el v6 (que cita el v5).
Uso: PYTHONUTF8=1 py datos/validacion_v2/construir_manifiesto_v7.py
"""
import hashlib
from pathlib import Path

from construir_manifiesto_v6 import CARPETAS, RAIZ, SUELTOS, VAL, normalizado, sha_lf

LOGS = RAIZ / "datos/logs"
# D91: el v6 excluía todo lo que contuviera «manifiesto_v» y dejaba fuera los construir_manifiesto_v*.py; ahora solo los
# archivos que se llaman MANIFIESTO_v*.
EXCLUIR = ("privado", "__pycache__", ".pytest_cache", ".env", ".ots", "ANONIMIZACION_espejo")


def archivos():
    out = [p for c in CARPETAS for p in (RAIZ / c).rglob("*") if p.is_file()]
    out += [RAIZ / s for s in SUELTOS if (RAIZ / s).is_file()]
    rel = sorted({p.relative_to(RAIZ).as_posix() for p in out})
    return [r for r in rel if not any(x.lower() in r.lower() for x in EXCLUIR) and not r.rsplit("/", 1)[-1].startswith("MANIFIESTO_v")]


def main():
    regs = sorted(p.relative_to(RAIZ).as_posix() for p in LOGS.rglob("*") if p.is_file())
    (VAL / "LOGS_v7.sha256").write_bytes(("".join(f"{sha_lf(RAIZ / r)}  {r}\n" for r in regs)).encode("utf-8"))
    v6 = hashlib.sha256(normalizado((VAL / "MANIFIESTO_v6.sha256").read_bytes())).hexdigest()
    lineas = ["# MANIFIESTO_v7 (D91, 16/12/2026): SHA-256 del contenido normalizado a LF (texto: CRLF->LF; binarios: bytes crudos).",
              f"# cita MANIFIESTO_v6.sha256 {v6} (sellado con OpenTimestamps; cita a su vez MANIFIESTO_v5.sha256)"]
    lineas += [f"{sha_lf(RAIZ / r)}  {r}" for r in archivos()]
    (VAL / "MANIFIESTO_v7.sha256").write_bytes(("\n".join(lineas) + "\n").encode("utf-8"))
    print(f"LOGS_v7.sha256: {len(regs)} registros | MANIFIESTO_v7.sha256: {len(lineas) - 2} archivos; "
          f"SHA-256 {sha_lf(VAL / 'MANIFIESTO_v7.sha256')}")


if __name__ == "__main__":
    main()
