"""D65: chequeo de presencia de (c1) y (c2) en los dos diseños, cotas de Lee, curva de la TOST y confirmatoria 2.
Sin red ni modelo. py -X utf8 -m pytest test_d65_presencia.py"""
import csv
import tempfile
from pathlib import Path

import pytest

import d51_replay_fase3 as R
import d53_analisis_replay as A53
import d61_saliencia as S

ESTADO = {"Muerto": "dead", "Perdida": "missing", "Vivo": "alive", "Otra": "alive"}
st = ESTADO.get


@pytest.mark.parametrize("cond,pres,b1,c,resp,ok", [
    # SC: el router no llama a nadie (responden vacío)
    ("c1", [], ["Muerto"], ["Vivo"], [], True),
    ("c1", ["Muerto"], ["Muerto"], ["Vivo"], [], False),          # el no vivo sigue en la lista
    ("c1", ["Vivo"], ["Muerto"], ["Vivo"], [], False),            # entra un sustituto
    ("c1", ["Otra"], ["Muerto", "Otra"], ["Otra"], [], True),     # se quedan los vivos que ya estaban
    ("c2", ["Vivo"], ["Muerto"], ["Vivo"], [], True),
    ("c2", ["Muerto"], ["Muerto"], ["Vivo"], [], False),
    ("c2", [], ["Muerto"], ["Vivo"], [], False),                  # (c2) debe sustituir como la (c) del replay
    # MA: además, a quién llama el router
    ("c1", [], ["Perdida"], ["Vivo"], [], True),
    ("c1", [], ["Perdida"], ["Vivo"], ["Perdida"], False),        # llama al actor del no vivo
    ("c1", [], ["Perdida"], ["Vivo"], ["Vivo"], False),           # llama a alguien que no está en la lista
    ("c2", ["Vivo"], ["Perdida"], ["Vivo"], ["Vivo"], True),
    ("c2", ["Vivo"], ["Perdida"], ["Vivo"], ["Perdida"], False),
])
def test_presencia(cond, pres, b1, c, resp, ok):
    assert (not S.presencia(cond, pres, b1, c, resp, st)) is ok


def test_lee_juguete():
    f = lambda c, v, fa="0": {"brazo": "G1", "condicion": c, "juez_contradice": v, "fin_anormal": fa}  # noqa: E731
    todas = [f("c1", "1"), f("c1", "1"), f("c1", "1"), f("c1", "0"),
             f("b1", "1"), f("b1", "0"), f("b1", "1", "1"), f("b1", "0", "1")]
    r = S.lee(todas, "juez_contradice")["MA|c1-b1"]
    # (c1) observa 4/4 y (b1) 2/4: se recorta la mitad de (c1); sin los altos [0, 1] y sin los bajos [1, 1]; (b1) = 0,5
    assert r["recortados"] == 2 and r["en"] == "c1"
    assert r["cota_inf"] == pytest.approx(0.0) and r["cota_sup"] == pytest.approx(0.5)


def test_familias_sobre_el_replay():
    """Replay re-etiquetado: (a) -> (b1), (c) -> (c1), (b) -> (c2). La confirmatoria 2 reproduce las pruebas del
    replay, con la bilateral en (c1) − (c2) y Holm sobre 4; la curva de la TOST en 5 pp coincide con D53."""
    filas = list(csv.DictReader(open(R.DIR / "replay" / "medidas.csv", encoding="utf-8")))
    mapa = {"a": "b1", "c": "c1", "b": "c2"}
    rel = [dict(f, condicion=mapa[f["condicion"]]) for f in filas]
    pt = A53.por_turno(filas, "juez_contradice")
    r = S.familia2(rel, "juez_contradice")
    for b, nom in A53.BRAZOS.items():
        assert r[f"{nom}|c1-b1"]["HL"] == A53.prueba(A53.por_campana(pt, b, "c", "a"))["HL"]
        assert r[f"{nom}|c1-c2"]["alternativa"] == "two-sided"
    ps = {k: v["p_unilateral" if v["alternativa"] == "less" else "p_bilateral"] for k, v in r.items()}
    assert {k: v["p_holm"] for k, v in r.items()} == A53.holm(ps)
    curva = S.curva_tost(rel, "juez_contradice")
    assert curva["MA|c1-b1"]["5pp"] == A53.prueba(A53.por_campana(pt, "G1", "c", "a"))["p_TOST_5pp"]
    cero = S.anormal_a_cero(rel)
    assert all(f["juez_contradice"] == 0 and f["menciona"] == 0 for f in cero if f["fin_anormal"] == "1")
    assert sum(f is g for f, g in zip(cero, rel)) == sum(f["fin_anormal"] != "1" for f in rel)
