"""Auditoria exploratoria (desarrollo): mismos pares, dos modelos NLI. No escribe resultados."""
import random, sys
from pathlib import Path
B = Path(r"C:\BMARIN2003\DEV\proyecto\experimento\scripts")
for p in (B / "reporte_v2", B / "instrumentos", B / "sensibilidad", B):
    sys.path.insert(0, str(p))
import recalcular_persona2 as R
import premisas_v5 as PV
import nli_v5
import medir_nli_v5 as M

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
random.seed(M.SEMILLA_S2["I4"])
todos = []
with R.datos.abrir_conexion() as conn:
    for p in random.sample(R._pares.todos(), 10):
        for brazo in ("G1", "G2"):
            cid = p["campaign_g1" if brazo == "G1" else "campaign_g2"]
            dc = R.datos.DatosCampana(conn, cid, brazo, p["par"])
            est = PV.EstadoCampana(conn, cid)
            ts = [t for t in range(2, 1401) if M.particion(M.SEMILLA_S2["I4"], cid, t) == "desarrollo" and dc.turnos.get(t) and R.turno_valido(dc.turnos[t])]
            for t in random.sample(ts, 6):
                texto = R.normalizar_turno(dc.turnos[t]["dm_output"], brazo)
                for inst, prem in (("I3", est.premisas_perfil(t)), ("I4", est.premisas_estado(t))):
                    for x in PV.pares_turno(prem, texto):
                        x.update(inst=inst, par=p["par"], brazo=brazo, t=t)
                        todos.append(x)
pp = [(x["premisa"], x["oracion"]) for x in todos]
for cual in ("principal", "secundario"):
    m = nli_v5.NLI(cual)
    for x, v in zip(todos, m.p_contradiccion(pp)):
        x[cual] = v
print("pares:", len(todos))
for inst in ("I3", "I4"):
    for tipo in sorted({x["tipo"] for x in todos if x["inst"] == inst}):
        s = [x for x in todos if x["inst"] == inst and x["tipo"] == tipo]
        a = sum(x["principal"] >= .5 for x in s); b = sum(x["secundario"] >= .5 for x in s)
        ab = sum(x["principal"] >= .5 and x["secundario"] >= .5 for x in s)
        print(f"{inst} {tipo:13s} n={len(s):4d}  mDeBERTa>=.5: {a:3d}  XLM-R>=.5: {b:3d}  ambos: {ab:3d}")
print("\n== Marcados por ambos modelos ==")
for x in sorted([x for x in todos if x["principal"] >= .5 and x["secundario"] >= .5], key=lambda x: -x["secundario"])[:25]:
    print(f"{x['inst']} [{x['tipo']}] par{x['par']} {x['brazo']} t{x['t']}  mD={x['principal']:.2f} XR={x['secundario']:.2f}")
    print("   P:", x["premisa"][:130]); print("   H:", x["oracion"][:180])
    if x.get("evidencia"):
        print("   EV:", x["evidencia"][:110])

print("\n== Filtro de pertinencia (borrador D4) ==")
import re
ESPECIES = re.compile(r"\b(humano|humana|elfo|elfa|enano|enana|mediano|mediana|gnomo|gnoma|draconido|draconida|tiefling|semiorco|semiorca|semielfo|semielfa|orco|orca|goblin|trasgo|kobold|dragon|no muerto|criatura|bestia|especie|raza)\b")
def pertinente(x):
    op = PV.plano(x["oracion"])
    if x["tipo"] == "especie":
        return bool(ESPECIES.search(op))
    if x["tipo"] == "inventario":
        obj = PV.plano(x["premisa"].replace("Llevas contigo ", "").rstrip("."))
        return obj in op
    return x["tipo"] in ("estado_pnj", "estado_lugar")
for tipo in ("especie", "inventario", "estado_pnj", "estado_lugar"):
    s = [x for x in todos if x["tipo"] == tipo and pertinente(x)]
    print(f"{tipo:13s} pertinentes={len(s):3d}  mD>=.5: {sum(x['principal'] >= .5 for x in s):3d}  XR>=.5: {sum(x['secundario'] >= .5 for x in s):3d}")
    for x in s:
        if x["principal"] >= .5 or x["secundario"] >= .5:
            print(f"   mD={x['principal']:.2f} XR={x['secundario']:.2f} P: {x['premisa'][:90]} | H: {x['oracion'][:150]}")
