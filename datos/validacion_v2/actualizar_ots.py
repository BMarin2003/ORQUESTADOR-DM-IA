"""Completa un sello OpenTimestamps (equivalente a `ots upgrade`): pide a los calendarios la prueba ya anclada en un bloque
de Bitcoin y la incorpora al .ots. Correrlo unas horas después de sellar (el anclaje tarda de 1 a 12 horas). Informa el
bloque de Bitcoin cuando la prueba está completa. La verificación independiente se puede hacer luego en
https://opentimestamps.org (arrastrando el archivo y su .ots) o con el cliente `ots verify` en Linux o Mac.
Uso: PYTHONUTF8=1 <venv>/python datos/validacion_v2/actualizar_ots.py datos/validacion_v2/MANIFIESTO_v5.sha256.ots
"""
import sys
from opentimestamps.core.timestamp import DetachedTimestampFile
from opentimestamps.core.serialize import StreamDeserializationContext, StreamSerializationContext
from opentimestamps.core.notary import PendingAttestation, BitcoinBlockHeaderAttestation
from opentimestamps.calendar import RemoteCalendar


def sub_timestamps(ts):
    yield ts
    for _, hijo in ts.ops.items():
        yield from sub_timestamps(hijo)


def main():
    ruta = sys.argv[1]
    with open(ruta, "rb") as f:
        dtf = DetachedTimestampFile.deserialize(StreamDeserializationContext(f))
    cambios = 0
    for ts in list(sub_timestamps(dtf.timestamp)):
        for att in list(ts.attestations):
            if isinstance(att, PendingAttestation):
                try:
                    nuevo = RemoteCalendar(att.uri, user_agent="tesis-v5-ots").get_timestamp(ts.msg, timeout=20)
                    ts.merge(nuevo)
                    cambios += 1
                    print("actualizado desde", att.uri)
                except Exception as e:  # noqa: BLE001
                    print("aún pendiente en", att.uri, "-", type(e).__name__)
    bloques = sorted({a.height for _, a in dtf.timestamp.all_attestations() if isinstance(a, BitcoinBlockHeaderAttestation)})
    if cambios:
        with open(ruta, "wb") as f:
            dtf.serialize(StreamSerializationContext(f))
    print("anclado en bloque(s) de Bitcoin:", bloques if bloques else "todavía ninguno; volver a correr más tarde")


if __name__ == "__main__":
    main()
