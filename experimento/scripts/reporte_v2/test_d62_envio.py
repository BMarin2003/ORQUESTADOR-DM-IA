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


def test_d69_lote_rechazado_por_tamano_se_parte_en_mitades(tmp_path, monkeypatch):
    """Lote de 9: más de 3 oraciones o la oración z7 no entran. Se parte 5+4, 3+2, 2+2 y 1+1; z7 sola queda sin juzgar."""
    import re
    monkeypatch.setattr(J3, "extraer", lambda contenido, env: {e["id"]: ("No", "No") for e in env})
    enviados = []

    def prov(texto):
        ids = sorted(set(re.findall(r"z\d", texto)))
        if len(ids) > 3 or "z7" in ids:
            raise J3.DemasiadoGrande("413")
        enviados.append(ids)
        return "", {}
    prov.nombre, prov.modelo = "falso", "falso"
    lote = [{**LIMPIO, "id": f"z{k}", "pnj": f"Pnj z{k}"} for k in range(1, 10)]   # el prompt lleva el PNJ, no el id
    q = J3.juzgar([lote, [{**LIMPIO, "id": "y1"}]], tmp_path, prov)
    assert enviados == [["z1", "z2", "z3"], ["z4", "z5"], ["z6"], ["z8", "z9"], []]   # mismo orden; y1 va entero
    assert "z7" not in q and len(q) == 9
    llamadas, ids, sin = J3.partidos(tmp_path / "juez3.jsonl")
    assert llamadas == {1: 5} and ids == {f"z{k}" for k in range(1, 10)} and sin == ["z7"]

    def sin_llamadas(texto):
        raise AssertionError("al retomar no se repite ninguna llamada")
    sin_llamadas.nombre, sin_llamadas.modelo = "falso", "falso"
    assert J3.juzgar([lote, [{**LIMPIO, "id": "y1"}]], tmp_path, sin_llamadas) == q
