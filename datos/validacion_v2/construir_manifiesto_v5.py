"""Construye MANIFIESTO_v5.sha256: el SHA-256 de cada archivo de evidencia del plan v5 en un solo archivo, para sellarlo
con una marca de tiempo externa (OpenTimestamps) y verificarlo con verificar_v5.py.
Incluye: datos/validacion_v2 (plan, registro, estatus, lotes, respuestas originales y reparadas, programas de
consolidación, archivos .sha256), experimento/scripts/reporte_v2 e instrumentos, datos/datos_v2 (valores y salidas de los
instrumentos) y los .cmd de la raíz. Excluye: lo privado (consentimientos firmados y correspondencia evaluador-código,
que no están en estas carpetas y además se filtran por nombre), .env, __pycache__, el propio manifiesto y sus sellos.
Con --sin-replay-en-curso deja fuera las carpetas del replay que siguen creciendo (D58); entran en la rotación final.
Uso: PYTHONUTF8=1 <venv>/python datos/validacion_v2/construir_manifiesto_v5.py [--salida <archivo>] [--sin-replay-en-curso]
"""
import hashlib, sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
CARPETAS = ["datos/validacion_v2", "experimento/scripts/reporte_v2", "experimento/scripts/instrumentos", "datos/datos_v2"]
SUELTOS = ["iniciar_juez.cmd", "correr_geval.cmd", ".gitignore"]
EXCLUIR = ("privado", "__pycache__", ".env", "MANIFIESTO_v5", ".ots")  # .ots: los sellos cambian al anclarse (nota del 16/11)
EN_CURSO = ("datos/datos_v2/replay_fase3/replay/", "datos/datos_v2/replay_fase3/control/")  # D58


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def archivos():
    out = []
    for c in CARPETAS:
        out += [p for p in (RAIZ / c).rglob("*") if p.is_file()]
    out += [RAIZ / s for s in SUELTOS if (RAIZ / s).is_file()]
    rel = sorted({p.relative_to(RAIZ).as_posix() for p in out})
    rel = [r for r in rel if not any(x.lower() in r.lower() for x in EXCLUIR)]
    return [r for r in rel if not r.startswith(EN_CURSO)] if "--sin-replay-en-curso" in sys.argv else rel


def main():
    salida = Path(sys.argv[sys.argv.index("--salida") + 1]) if "--salida" in sys.argv else RAIZ / "datos/validacion_v2/MANIFIESTO_v5.sha256"
    rel = archivos()
    ahora = datetime.now(timezone(timedelta(hours=-5))).strftime("%d/%m/%Y %H:%M (UTC-5)")
    L = [f"# MANIFIESTO_v5: SHA-256 de la evidencia del plan v5. Generado {ahora} por construir_manifiesto_v5.py.",
         f"# {len(rel)} archivos{' (sin el replay en curso: ' + ', '.join(EN_CURSO) + ')' if '--sin-replay-en-curso' in sys.argv else ''}. Formato: <sha256>  <ruta relativa a la raíz del repositorio>."]
    L += [f"{sha(RAIZ / r)}  {r}" for r in rel]
    salida.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(salida, len(rel), "archivos")


if __name__ == "__main__":
    main()
