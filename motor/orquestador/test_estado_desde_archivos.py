"""Reconstrucción del estado por turno desde la exportación del depósito (D47), sin la base.
Los mismos tres turnos conocidos que test_estado_por_turno.py: el status que la bitácora imprimió al abrir el turno t es
el reconstruido en t - 1, y difiere del status final.
Uso: py -m pytest motor/orquestador/test_estado_desde_archivos.py -q
"""
import sys
from pathlib import Path

import pytest

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import estado_por_turno as EP  # noqa: E402

CARPETA = AQUI.parents[1] / "datos" / "deposito" / "estado_por_turno"
CASOS = [  # (par, brazo, turno t de la bitácora, PNJ, status al abrir t, status final)
    ("07", "G1", 395, "Sargento Vane", "captured", "missing"),
    ("07", "G1", 998, "Sargento Vane", "dead", "missing"),
    ("09", "G2", 241, "Amancio Bell", "missing", "alive"),
]


@pytest.mark.parametrize("par,brazo,t,pnj,esperado,final", CASOS)
def test_estado_desde_archivos(par, brazo, t, pnj, esperado, final):
    lin = EP.linea_de_tiempo_desde_csv(CARPETA, par, brazo)
    assert {n: s for n, s in EP.estados_desde(lin, t - 1).values()}[pnj] == esperado
    assert {n: s for n, s in EP.estados_desde(lin, 10 ** 9).values()}[pnj] == final != esperado
