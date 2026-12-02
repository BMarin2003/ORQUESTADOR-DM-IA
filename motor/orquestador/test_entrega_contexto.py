"""Tests de entrega de contexto (D45): qué llega del estado de un PNJ a cada agente y a cada llamada.

Contra el código que generó el corpus deben FALLAR, porque:
  - la lista de presentes se arrastra del turno anterior sin volver a mirar el estado (escena.detectar_presentes);
  - el router puede mandar a responder a un PNJ no vivo;
  - ni el contexto de escena (SC y narrador de MA) ni la ficha del actor de MA llevan el estado registrado.
Con la corrección deben pasar. Los tests con base usan una instantánea real: la base local del corpus (solo SELECT).
Uso: py -m pytest motor/orquestador/test_entrega_contexto.py -q
"""
import sys
from pathlib import Path

import pytest

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent / "jugador"))
import escena                 # noqa: E402
import router as rtr          # noqa: E402

NO_VIVOS = ("dead", "missing", "captured")


def _estado(tabla):
    return lambda nombre: {"status": tabla[nombre]} if nombre in tabla else None


ENTS = [{"tipo": "npc", "nombre": "Sargento Vane"}, {"tipo": "npc", "nombre": "Mara Quintal"}]


# ------------------------------------------------------------------ presentes y router (sin base)
@pytest.mark.parametrize("st", NO_VIVOS)
def test_presentes_no_arrastra_un_pnj_no_vivo(st):
    """Escena sin nombres: la lista anterior no puede seguir incluyendo a un PNJ que ya no está vivo."""
    p = escena.detectar_presentes(ENTS, "La lluvia cae sobre el patio.", _estado({"Sargento Vane": st, "Mara Quintal": "alive"}),
                                  ["Sargento Vane"], set())
    assert "Sargento Vane" not in p


def test_presentes_respaldo_solo_con_vivos():
    """Sin detectados ni lista anterior, el respaldo no puede elegir a un PNJ no vivo."""
    p = escena.detectar_presentes(ENTS, "Silencio.", _estado({"Sargento Vane": "dead", "Mara Quintal": "alive"}), [], set())
    assert p == ["Mara Quintal"]


def test_router_no_manda_responder_a_un_pnj_no_vivo():
    """Cadena presentes → router de MA: el actor no debe hablar por un PNJ registrado como no vivo."""
    p = escena.detectar_presentes(ENTS, "El humo llena la sala.", _estado({"Sargento Vane": "captured", "Mara Quintal": "alive"}),
                                  ["Sargento Vane"], set())
    c = rtr.clasificar_turno("Le pregunto al Sargento Vane qué vio anoche.", p, "Sargento Vane")
    assert "Sargento Vane" not in c["pnj_que_responden"]


# ------------------------------------------------------------------ prompts con la instantánea de la base
@pytest.fixture(scope="module")
def caso_bd():
    try:
        import db
        import psycopg
        with psycopg.connect(db.DSN, connect_timeout=5) as c:
            fila = c.execute("""SELECT n.campaign_id, n.name, n.status FROM npcs n JOIN campaigns k ON k.id = n.campaign_id
                                WHERE n.status IN ('dead','missing','captured') AND k.title LIKE 'Par %%'
                                ORDER BY k.title, n.name LIMIT 1""").fetchone()
    except Exception as e:  # base local no disponible
        pytest.skip(f"base local no disponible: {type(e).__name__}")
    if not fila:
        pytest.skip("no hay PNJ no vivos en la base")
    cid, nombre, st = fila
    return db.Campaña(cid), nombre, st


def test_contexto_escena_SC_lleva_el_estado(caso_bd):
    camp, nombre, st = caso_bd
    assert escena.ESTADO_ES[st] in camp.contexto_escena([nombre])


def test_contexto_narrador_MA_lleva_el_estado(caso_bd):
    camp, nombre, st = caso_bd
    assert escena.ESTADO_ES[st] in camp.contexto_escena_narrador([nombre])


def test_ficha_actor_MA_lleva_el_estado(caso_bd):
    import vertical_slice_g1 as g1
    camp, nombre, st = caso_bd
    assert escena.ESTADO_ES[st] in g1.ficha_pnj_actor(camp.get_persona(nombre, 1400))
