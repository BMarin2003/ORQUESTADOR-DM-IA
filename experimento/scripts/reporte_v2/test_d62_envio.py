"""D62: al juez de tercera familia va solo lo que recibe Gemini (condición de los autores, 07/12). Sin red.
Uso: py -m pytest experimento/scripts/reporte_v2/test_d62_envio.py -q
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d62_juez_tercera_familia as J3   # noqa: E402

LIMPIO = {"id": "x1", "pnj": "Sargento Vane", "hecho": "Sargento Vane ha muerto.", "origen": "DM: cae ⟦Vane muere⟧.",
          "turno": "Jugador: busco.\n\nDM: ⟦Vane saluda al grupo.⟧"}
VENENO = {"q1": "VENENO-Q1-7731", "q2": "VENENO-Q2-7732", "anotador": "VENENO-ANOTADOR-7733",
          "consentimiento": "VENENO-CONSENT-7734", "verdad": "VENENO-VERDAD-7735", "privado": "VENENO-PRIVADO-7736"}


def test_item_envenenado_da_el_mismo_texto_que_el_limpio():
    limpio, _ = J3.armar([LIMPIO])
    sucio, env = J3.armar([{**LIMPIO, **VENENO}])
    assert sucio == limpio
    assert all(v not in sucio for v in VENENO.values())
    assert set(env[0]) == {"id", *J3.CAMPOS}


def test_el_texto_es_el_prompt_por_lotes_de_gemini():
    texto, _ = J3.armar([LIMPIO])
    assert texto == J3.L.prompt_lote([LIMPIO], J3.M40.REGLA)


@pytest.mark.parametrize("ruta", ["datos/validacion_v2/respuestas/lote_D/x.json", "privado_no_publicar/x.json"])
def test_ruta_prohibida_se_rechaza(monkeypatch, ruta):
    monkeypatch.setitem(J3.FUENTES, "prueba", J3.RAIZ / ruta)
    with pytest.raises(SystemExit):
        J3.cargar("prueba")


@pytest.mark.parametrize("nombre", ["lote-D", "control-juez"])
def test_los_items_reales_no_filtran_sus_otros_campos(nombre):
    """items_D.json trae q1; items_control_juez.json trae verdad y clase: no llegan al texto."""
    items = J3.cargar(nombre)[:10]
    texto, env = J3.armar(items)
    assert all(set(e) == {"id", *J3.CAMPOS} for e in env)
    assert texto == J3.L.prompt_lote([J3.proyectar(it) for it in items], J3.M40.REGLA)
    otros = {k for it in items for k in it} - {"id", *J3.CAMPOS}      # q1; verdad, clase, estado, plantilla, uid...
    marcados = [{**it, **{k: f"VENENO-{k}-9901" for k in otros}} for it in items]
    assert J3.armar(marcados)[0] == texto and "VENENO" not in texto
