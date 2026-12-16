"""D47: exporta para el depósito el registro de cambios del estado del mundo de las 54 campañas (solo SELECT).
  datos/deposito/estado_por_turno/cambios.csv  par, brazo, orden, turn_id, entity_type, entity_id, field_name, old_value,
                                               new_value (incluye las altas «_created»; old_value y new_value en JSON);
  datos/deposito/estado_por_turno/pnj.csv      par, brazo, npc_id, nombre, status_final, created_at_turn.
Solo campos del juego: se excluyen tenant_id, campaign_id, session_id, source, evidence, visibility y created_at.
Con estos dos archivos, motor/orquestador/estado_por_turno.py reconstruye el status de cada PNJ en cada turno sin la base.
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d47_exportar_estado_v5a.py
"""
import csv, json, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import d43_diagnosticos_v5a as D43   # noqa: E402

R, RAIZ = D43.A.R, D43.RAIZ
SAL = RAIZ / "datos" / "deposito" / "estado_por_turno"


def main():
    SAL.mkdir(parents=True, exist_ok=True)
    n_c = n_p = 0
    with R.datos.abrir_conexion() as conn, open(SAL / "cambios.csv", "w", newline="", encoding="utf-8") as fc, \
         open(SAL / "pnj.csv", "w", newline="", encoding="utf-8") as fp:
        wc, wp = csv.writer(fc), csv.writer(fp)
        wc.writerow(["par", "brazo", "orden", "turn_id", "entity_type", "entity_id", "field_name", "old_value", "new_value"])
        wp.writerow(["par", "brazo", "npc_id", "nombre", "status_final", "created_at_turn"])
        for par in R._pares.todos():
            for b in ("G1", "G2"):
                cid = par["campaign_g1" if b == "G1" else "campaign_g2"]
                for r in conn.execute("""SELECT id, turn_id, entity_type, entity_id, field_name, old_value, new_value
                                         FROM state_deltas WHERE campaign_id=%s ORDER BY turn_id, id""", (cid,)):
                    wc.writerow([par["par"], b, r["id"], r["turn_id"], r["entity_type"], r["entity_id"] or "", r["field_name"],
                                 "" if r["old_value"] is None else json.dumps(r["old_value"], ensure_ascii=False),
                                 json.dumps(r["new_value"], ensure_ascii=False)])
                    n_c += 1
                for r in conn.execute("SELECT id, name, status, created_at_turn FROM npcs WHERE campaign_id=%s ORDER BY name", (cid,)):
                    wp.writerow([par["par"], b, r["id"], r["name"], r["status"], r["created_at_turn"]])
                    n_p += 1
    print("cambios:", n_c, "| pnj:", n_p)


if __name__ == "__main__":
    main()
