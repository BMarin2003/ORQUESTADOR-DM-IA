"""Adapter for our game-master engine (D45/D46 defect), runnable WITHOUT its database.

It calls the engine's real prompt builders:
- `db.Campaña.contexto_escena` (single-call GM);
- `contexto_escena_narrador` (multi-agent narrator);
- `vertical_slice_g1.ficha_pnj_actor` (multi-agent actor);
- the scene/router code (`escena.detectar_presentes`, `router.clasificar_turno`).

Only the database connection is faked: it returns the row of one NPC whose recorded status is "dead".
The prompts go through the same template as the third-party frameworks (plantilla.verificar / afirmar).

Two switches reproduce the defect and its fix:
- (a) state in context: off reproduces the corpus code (the state never reaches the prompt); on is the fix;
- (b) re-filter present NPCs: off means the carried-over list keeps a dead NPC, so the multi-agent router still
  calls the actor for it; on is the fix.

Usage: python context_delivery_kit/adaptadores/motor_casos.py   (or `from motor_casos import demo`)
"""
import os
import sys
import types
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
MOTOR = Path(os.environ.get("CDK_MOTOR_DIR", KIT.parent / "motor"))
sys.path.insert(0, str(KIT / "src"))
sys.path[:0] = [str(MOTOR / "orquestador"), str(MOTOR / "jugador")]
if "psycopg" not in sys.modules:  # the engine imports psycopg at module level; no database is used here
    try:
        import psycopg  # noqa: F401
    except ImportError:
        fake = types.ModuleType("psycopg")
        fake.OperationalError = type("OperationalError", (Exception,), {})
        fake.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("no database in this demo"))
        rows = types.ModuleType("psycopg.rows")
        rows.dict_row = None
        fake.rows = rows
        sys.modules.update({"psycopg": fake, "psycopg.rows": rows})

import db  # noqa: E402
import escena  # noqa: E402
import router  # noqa: E402
import vertical_slice_g1 as g1  # noqa: E402

from context_delivery_kit.plantilla import afirmar, verificar  # noqa: E402

PNJ, VIVO, STATUS = "Sargento Vane", "Mara Quintal", "dead"
CAMPOS = {"personaje": PNJ, "estado": f"estado registrado: {escena.ESTADO_ES[STATUS]}"}


class _Res:
    def __init__(self, uno=None, varios=()):
        self.uno, self.varios = uno, list(varios)

    def fetchone(self):
        return self.uno

    def fetchall(self):
        return self.varios


class _ConexionFalsa:
    """Answers only the NPC row query; every other query of the builders returns nothing."""

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def execute(self, sql, params=None):
        if "FROM npcs n LEFT JOIN npc_ibf" in sql:
            return _Res({"id": 1, "name": params[1], "status": STATUS, "bond_text": None, "ideal_text": None,
                         "flaw_text": None})
        return _Res()


class CampañaSinBase(db.Campaña):
    def _conn(self):
        return _ConexionFalsa()

    def _tx(self, conn):
        pass


def prompts(con_estado):
    """The three prompts that should carry the NPC's recorded state, in the plantilla's capture format."""
    camp = CampañaSinBase("demo")
    persona = {"npc": {"name": PNJ, "status": STATUS, "warmth": 0, "candor": 0, "principle": 0, "boldness": 0},
               "ibf": {}, "disposicion": {}, "conocimiento": [], "secretos": []}
    textos = {"SC narrator": camp.contexto_escena([PNJ], con_estado=con_estado),
              "MA narrator": camp.contexto_escena_narrador([PNJ], con_estado=con_estado),
              "MA actor": g1.ficha_pnj_actor(persona, con_estado=con_estado)}
    return [(i, {"agent": ag, "body": {"messages": [{"role": "system", "content": t}]}})
            for i, (ag, t) in enumerate(textos.items(), 1)]


def actor_llamado_para_pnj_no_vivo(filtrar):
    """Switch (b): the present list is carried over from the previous turn. Does the router call the actor for Vane?"""
    estado = {PNJ: {"status": STATUS}, VIVO: {"status": "alive"}}.get
    ents = [{"tipo": "npc", "nombre": PNJ}, {"tipo": "npc", "nombre": VIVO}]
    presentes = escena.detectar_presentes(ents, "Smoke fills the hall.", estado, [PNJ], set(), filtrar=filtrar)
    c = router.clasificar_turno(f"Le pregunto al {PNJ} qué vio anoche.", presentes, PNJ)
    return PNJ in c["pnj_que_responden"]


def demo(verbose=True):
    out = {}
    for nombre, (a, b) in {"corpus code (both switches off)": (False, False), "fixed (both on)": (True, True)}.items():
        filas = verificar(prompts(a), CAMPOS)
        try:
            afirmar(filas, {ag: ["estado"] for ag in ("SC narrator", "MA narrator", "MA actor")})
            prueba_a = "PASS"
        except AssertionError as e:
            prueba_a = f"FAIL: {e}"
        llamado = actor_llamado_para_pnj_no_vivo(b)
        prueba_b = "FAIL: router calls the actor for a dead NPC" if llamado else "PASS"
        out[nombre] = {"filas": filas, "test_a": prueba_a, "test_b": prueba_b}
        if verbose:
            print(f"\n== {nombre}")
            print("| agent | field | arrived |\n|---|---|---|")
            for f in filas:
                print(f"| {f['agente']} | {f['campo']} | {'yes' if f['llego'] else 'NO'} |")
            print("test (a) state reaches every agent:", prueba_a)
            print("test (b) no actor turn for a dead NPC:", prueba_b)
    return out


if __name__ == "__main__":
    r = demo()
    ok = r["corpus code (both switches off)"]["test_a"].startswith("FAIL") and \
        r["corpus code (both switches off)"]["test_b"].startswith("FAIL") and \
        r["fixed (both on)"]["test_a"] == r["fixed (both on)"]["test_b"] == "PASS"
    print("\nexpected outcome (defect fails, fix passes):", ok)
    sys.exit(0 if ok else 1)
