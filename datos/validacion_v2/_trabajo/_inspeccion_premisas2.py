import sys, json
from pathlib import Path
S = Path(r"C:\BMARIN2003\DEV\proyecto\experimento\scripts")
for p in ("reporte_v2", "instrumentos", "sensibilidad", ""):
    sys.path.insert(0, str(S / p))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import datos, pares
ids = [p[k] for p in pares.todos() for k in ("campaign_g1", "campaign_g2")]
with datos.abrir_conexion() as c:
    print("DELTAS en las 54 campañas:")
    for r in c.execute("select entity_type, field_name, count(*) n from state_deltas where campaign_id = any(%s) group by 1,2 order by 3 desc", (ids,)).fetchall():
        print(" ", r["entity_type"], r["field_name"], r["n"])
    print("Transiciones de estado de PNJ:")
    for r in c.execute("select old_value::text o, new_value::text nv, count(*) n from state_deltas where campaign_id = any(%s) and entity_type='npc' and field_name='status' group by 1,2 order by 3 desc", (ids,)).fetchall():
        print(" ", r)
    print("PNJ por especie nula:", c.execute("select count(*) filter (where species is null) nul, count(*) tot from npcs where campaign_id = any(%s)", (ids,)).fetchone())
    for r in c.execute("select turn_id, entity_type, field_name, new_value::text nv from state_deltas where campaign_id = any(%s) and field_name in ('location_id','holder_id','status') and entity_type in ('character','item','quest','location') limit 6", (ids,)).fetchall():
        print("  ej:", r)
