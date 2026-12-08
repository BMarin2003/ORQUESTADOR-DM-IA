"""Tests de entrega de contexto (D45, D46): qué llega del estado de un PNJ a cada agente y a cada llamada.

Dos interruptores independientes (escena.py):
  (a) DMIA_ESTADO_EN_CONTEXTO: el estado registrado llega al contexto de escena de SC, al del narrador de MA y a la ficha
      del actor de MA;
  (b) DMIA_FILTRAR_PRESENTES: la lista de presentes (y con ella el router de MA) no incluye PNJ no vivos.
Con los dos apagados se reproduce el código que generó el corpus: los tests «corpus_» lo documentan. D45 mostró que
los tests de (a) y (b) fallan con ese código (commit 34e5c90). Los tests con base usan una instantánea real: un PNJ no
vivo de la base local del corpus (solo SELECT).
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
ENTS = [{"tipo": "npc", "nombre": "Sargento Vane"}, {"tipo": "npc", "nombre": "Mara Quintal"}]


def _estado(tabla):
    return lambda nombre: {"status": tabla[nombre]} if nombre in tabla else None


def _arrastre(st, filtrar):
    return escena.detectar_presentes(ENTS, "La lluvia cae sobre el patio.", _estado({"Sargento Vane": st, "Mara Quintal": "alive"}),
                                     ["Sargento Vane"], set(), filtrar=filtrar)


# ------------------------------------------------------------------ (b) presentes y router, sin base
def test_corpus_por_omision_los_dos_interruptores_estan_apagados():
    assert escena.ESTADO_EN_CONTEXTO is False and escena.FILTRAR_PRESENTES is False


@pytest.mark.parametrize("st", NO_VIVOS)
def test_corpus_arrastra_un_pnj_no_vivo(st):
    assert "Sargento Vane" in _arrastre(st, filtrar=False)


@pytest.mark.parametrize("st", NO_VIVOS)
def test_b_no_arrastra_un_pnj_no_vivo(st):
    assert "Sargento Vane" not in _arrastre(st, filtrar=True)


def test_b_respaldo_solo_con_vivos():
    p = escena.detectar_presentes(ENTS, "Silencio.", _estado({"Sargento Vane": "dead", "Mara Quintal": "alive"}), [], set(), filtrar=True)
    assert p == ["Mara Quintal"]


@pytest.mark.parametrize("filtrar,responde", [(False, True), (True, False)])
def test_router_de_MA_segun_el_interruptor_b(filtrar, responde):
    p = escena.detectar_presentes(ENTS, "El humo llena la sala.", _estado({"Sargento Vane": "captured", "Mara Quintal": "alive"}),
                                  ["Sargento Vane"], set(), filtrar=filtrar)
    c = rtr.clasificar_turno("Le pregunto al Sargento Vane qué vio anoche.", p, "Sargento Vane")
    assert ("Sargento Vane" in c["pnj_que_responden"]) is responde


def test_a_no_cambia_los_presentes(monkeypatch):
    """El interruptor (a) solo toca los prompts: con (a) encendido y (b) apagado, el arrastre es el del corpus."""
    monkeypatch.setattr(escena, "ESTADO_EN_CONTEXTO", True)
    assert "Sargento Vane" in _arrastre("dead", filtrar=None)


# ------------------------------------------------------------------ (a) prompts con la instantánea de la base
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


def _prompts(caso, con_estado):
    import vertical_slice_g1 as g1
    camp, nombre, st = caso
    return {"SC: contexto de escena": camp.contexto_escena([nombre], con_estado=con_estado),
            "MA: contexto del narrador": camp.contexto_escena_narrador([nombre], con_estado=con_estado),
            "MA: ficha del actor": g1.ficha_pnj_actor(camp.get_persona(nombre, 1400), con_estado=con_estado)}, escena.ESTADO_ES[st]


@pytest.mark.parametrize("agente", ["SC: contexto de escena", "MA: contexto del narrador", "MA: ficha del actor"])
def test_corpus_el_estado_no_llega_al_prompt(caso_bd, agente):
    textos, etiqueta = _prompts(caso_bd, con_estado=False)
    assert "estado registrado" not in textos[agente]


@pytest.mark.parametrize("agente", ["SC: contexto de escena", "MA: contexto del narrador", "MA: ficha del actor"])
def test_a_el_estado_llega_al_prompt(caso_bd, agente):
    textos, etiqueta = _prompts(caso_bd, con_estado=True)
    assert f"estado registrado: {etiqueta}" in textos[agente]


def test_a_por_variable_de_entorno(caso_bd, monkeypatch):
    """Sin argumento explícito manda la variable (a): así se arma el replay (condiciones b y c)."""
    monkeypatch.setattr(escena, "ESTADO_EN_CONTEXTO", True)
    camp, nombre, st = caso_bd
    assert escena.ESTADO_ES[st] in camp.contexto_escena([nombre])


# ------------------------------------------------------------------ D61: variantes de saliencia del estado
def _prompts_v(caso, variante):
    import vertical_slice_g1 as g1
    camp, nombre, st = caso
    return {"SC: contexto de escena": camp.contexto_escena([nombre], con_estado=True, variante=variante),
            "MA: contexto del narrador": camp.contexto_escena_narrador([nombre], con_estado=True, variante=variante),
            "MA: ficha del actor": g1.ficha_pnj_actor(camp.get_persona(nombre, 1400), con_estado=True, variante=variante)}


AGENTES = ["SC: contexto de escena", "MA: contexto del narrador", "MA: ficha del actor"]


@pytest.mark.parametrize("st", NO_VIVOS)
def test_d61_textos_sin_base(st):
    b1 = escena.lineas_estado("Vane", st, "  ")
    assert b1 == [escena.linea_estado(st, "  ")]
    assert escena.lineas_estado("Vane", st, "  ", "b4") == b1
    assert escena.lineas_estado("Vane", st, "  ", "b2") == []
    b3 = escena.lineas_estado("Vane", st, "  ", "b3")
    assert b3[0] == b1[0] and b3[1] == "  " + escena.INSTRUCCION[st].format(n="Vane") and len(b3) == 2
    assert escena.bloque_sistema([("Vane", st)]).startswith("ESTADO REGISTRADO DE LOS PNJ (vale para todo este turno)\n"
                                                            f"- Vane: {escena.ESTADO_ES[st]}\n\n")
    assert escena.bloque_sistema_actor(st) == f"TU ESTADO REGISTRADO: {escena.ESTADO_ES[st]}\n\n"
    assert escena.linea_repetida("Vane", st) == f"(Estado registrado: Vane — {escena.ESTADO_ES[st]}.)"


def test_d61_vivo_sin_instruccion():
    assert escena.lineas_estado("Mara", "alive", "  ", "b3") == [escena.linea_estado("alive", "  ")]
    assert escena.bloque_sistema([]) == ""


@pytest.mark.parametrize("agente", AGENTES)
def test_d61_b1_es_el_formato_del_replay(caso_bd, agente):
    textos, _ = _prompts(caso_bd, con_estado=True)
    assert _prompts_v(caso_bd, "b1")[agente] == textos[agente]


@pytest.mark.parametrize("agente", AGENTES)
def test_d61_b4_no_cambia_el_contexto(caso_bd, agente):
    """(b4) solo agrega la línea repetida después de la acción, que arma el runner."""
    assert _prompts_v(caso_bd, "b4")[agente] == _prompts_v(caso_bd, "b1")[agente]


@pytest.mark.parametrize("agente", AGENTES)
def test_d61_b2_saca_la_linea_del_mensaje_de_usuario(caso_bd, agente):
    assert "estado registrado" not in _prompts_v(caso_bd, "b2")[agente]


@pytest.mark.parametrize("agente", AGENTES)
def test_d61_b3_agrega_la_instruccion_debajo(caso_bd, agente):
    camp, nombre, st = caso_bd
    sangria = "  " if "actor" in agente else "    "
    esperado = f"{escena.linea_estado(st, sangria)}\n{sangria}{escena.INSTRUCCION[st].format(n=nombre)}"
    texto = _prompts_v(caso_bd, "b3")[agente]
    assert esperado in texto and texto.replace("\n" + sangria + escena.INSTRUCCION[st].format(n=nombre), "") == \
        _prompts_v(caso_bd, "b1")[agente]


@pytest.mark.parametrize("variante", ["b1", "b2", "b4"])
def test_d61_sin_instruccion_fuera_de_b3(caso_bd, variante):
    camp, nombre, st = caso_bd
    assert all(escena.INSTRUCCION[st].format(n=nombre) not in x for x in _prompts_v(caso_bd, variante).values())