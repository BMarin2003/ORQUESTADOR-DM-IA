"""Reconstrucción del estado de un PNJ en el turno t desde state_deltas (D46).

Tres turnos conocidos: el estado que la bitácora completa imprimió al abrir el turno t (sección [1]) debe ser el
reconstruido en t - 1. Se eligieron casos en que ese estado difiere del estado final de la base, para que el test no
pueda pasar leyendo solo npcs.status. Sobre los pares 07-27 la reconstrucción coincide con los 58 390 estados que
registra la bitácora (D46). Necesita la base local del corpus (solo SELECT); sin ella se omite.
Uso: py -m pytest motor/orquestador/test_estado_por_turno.py -q
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estado_por_turno as EP  # noqa: E402

CASOS = [  # (campaña, turno t de la bitácora, PNJ, estado al abrir t, estado final en la base)
    ("41fedb73-2345-439b-852c-87ad806e1015", 395, "Sargento Vane", "captured", "missing"),   # Par 07 (real) · G1
    ("41fedb73-2345-439b-852c-87ad806e1015", 998, "Sargento Vane", "dead", "missing"),       # Par 07 (real) · G1
    ("41674211-baed-424c-9187-3a6429dd8400", 241, "Amancio Bell", "missing", "alive"),       # Par 09 (real) · G2
]


@pytest.fixture(scope="module")
def conn():
    try:
        import db
        import psycopg
        c = psycopg.connect(db.DSN, connect_timeout=5)
    except Exception as e:
        pytest.skip(f"base local no disponible: {type(e).__name__}")
    yield c
    c.close()


@pytest.mark.parametrize("cid,t,pnj,esperado,final", CASOS)
def test_estado_reconstruido_en_t_menos_1(conn, cid, t, pnj, esperado, final):
    est = {n: s for n, s in EP.estados_en(conn, cid, t - 1).values()}
    assert est[pnj] == esperado
    actual = {n: s for n, s in EP.estados_en(conn, cid, 10 ** 9).values()}
    assert actual[pnj] == final != esperado
