"""Sella un archivo con OpenTimestamps (equivalente a `ots stamp`), sin el cliente de línea de comandos, que en Windows
falla al cargar OpenSSL. Solo se envía a los calendarios públicos un resumen derivado del SHA-256 del archivo (con un
nonce aleatorio), nunca su contenido. Escribe <archivo>.ots. La verificación posterior (cuando el calendario ancle el
compromiso en Bitcoin, en horas) se hace con cualquier cliente OpenTimestamps: `ots upgrade` y `ots verify`, o en
https://opentimestamps.org.
Uso: PYTHONUTF8=1 <venv>/python datos/validacion_v2/sellar_ots.py <archivo>
"""
import os, sys
from opentimestamps.core.op import OpAppend, OpSHA256
from opentimestamps.core.timestamp import DetachedTimestampFile, make_merkle_tree
from opentimestamps.core.serialize import StreamSerializationContext
from opentimestamps.calendar import RemoteCalendar

CALENDARIOS = ["https://a.pool.opentimestamps.org", "https://b.pool.opentimestamps.org",
               "https://a.pool.eternitywall.com", "https://ots.btc.catallaxy.com"]


def main():
    ruta = sys.argv[1]
    with open(ruta, "rb") as f:
        dtf = DetachedTimestampFile.from_fd(OpSHA256(), f)
    # nonce, como el cliente oficial, para no revelar el hash del archivo a los calendarios
    nonce_ts = dtf.timestamp.ops.add(OpAppend(os.urandom(16)))
    raiz = nonce_ts.ops.add(OpSHA256())
    ok = 0
    for url in CALENDARIOS:
        try:
            cal_ts = RemoteCalendar(url, user_agent="tesis-v5-ots").submit(raiz.msg, timeout=20)
            raiz.merge(cal_ts)
            ok += 1
            print("ok", url)
        except Exception as e:  # noqa: BLE001
            print("falló", url, type(e).__name__, e)
    if ok < 2:
        sys.exit(f"solo {ok} calendario(s) respondieron; no se escribe el sello")
    with open(ruta + ".ots", "wb") as f:
        dtf.serialize(StreamSerializationContext(f))
    print("sello:", ruta + ".ots", "calendarios:", ok)


if __name__ == "__main__":
    main()
