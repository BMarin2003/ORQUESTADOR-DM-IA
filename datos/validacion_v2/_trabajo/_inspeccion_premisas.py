import sys, json
from pathlib import Path
S = Path(r"C:\BMARIN2003\DEV\proyecto\experimento\scripts")
for p in ("reporte_v2", "instrumentos", "sensibilidad", ""):
    sys.path.insert(0, str(S / p))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import datos, pares
p = pares.todos()[3]
cid = p["campaign_g2"]
with datos.abrir_conexion() as c:
    print("NPCS:", c.execute("select count(*) n from npcs where campaign_id=%s", (cid,)).fetchone())
    for r in c.execute("select name, species, social_role, appearance, status, traits, created_at_turn from npcs where campaign_id=%s order by created_at_turn limit 4", (cid,)).fetchall():
        print(" ", json.dumps(r, ensure_ascii=False, default=str)[:400])
    print("STATUS:", c.execute("select status, count(*) n from npcs where campaign_id=%s group by 1", (cid,)).fetchall())
    print("DELTAS por tipo/campo:")
    for r in c.execute("select entity_type, field_name, count(*) n from state_deltas where campaign_id=%s group by 1,2 order by 3 desc limit 15", (cid,)).fetchall():
        print(" ", r)
    for r in c.execute("select turn_id, entity_type, field_name, old_value, new_value, evidence from state_deltas where campaign_id=%s and field_name in ('status','holder_id','location_id') order by turn_id limit 6", (cid,)).fetchall():
        print(" ", json.dumps(r, ensure_ascii=False, default=str)[:300])
    print("ITEMS:", c.execute("select count(*) n from items where campaign_id=%s", (cid,)).fetchone())
    print("LOCATIONS:", c.execute("select count(*) n from locations where campaign_id=%s", (cid,)).fetchone())
