import sys, json
from pathlib import Path
S = Path(r"C:\BMARIN2003\DEV\proyecto\experimento\scripts")
for p in ("reporte_v2", "instrumentos", "sensibilidad", ""):
    sys.path.insert(0, str(S / p))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import datos, pares
ids = [p[k] for p in pares.todos() for k in ("campaign_g1", "campaign_g2")]
with datos.abrir_conexion() as c:
    print("INVENTARIO (ejemplos):")
    for r in c.execute("select turn_id, old_value::text o, new_value::text nv, evidence from state_deltas where campaign_id = any(%s) and entity_type='character' and field_name='inventory' order by random() limit 4", (ids,)).fetchall():
        print(" ", json.dumps(r, ensure_ascii=False)[:420])
    print("ESTADO DE LUGARES (valores):")
    for r in c.execute("select new_value::text nv, count(*) n from state_deltas where campaign_id = any(%s) and entity_type='location' and field_name='state' group by 1 order by 2 desc limit 12", (ids,)).fetchall():
        print(" ", r)
    print("CREACIÓN DE PNJ (¿trae estado inicial?):")
    for r in c.execute("select new_value::text nv from state_deltas where campaign_id = any(%s) and entity_type='npc' and field_name='_created' limit 2", (ids,)).fetchall():
        print(" ", r["nv"][:300])
    print("PNJ creados en turno 0 con estado distinto de alive:", c.execute("select count(*) n from npcs where campaign_id = any(%s) and created_at_turn=0 and status<>'alive' and id not in (select entity_id from state_deltas where field_name='status')", (ids,)).fetchone())
