"""D36 (nota 26/11): quien escribe el estado de los PNJ que usa I4, por brazo.
  (1) Deltas aceptados en state_deltas sobre PNJ: los del Agente del Mundo (exclusivo de G1) llevan la evidencia
      "(Mundo) ..."; el resto viene del extractor compartido. Se cuentan por brazo, en particular los de status.
  (2) Lineas de rechazo (marca de error) de la seccion de escritura de las bitacoras completas (pares 07-27),
      clasificadas por origen (Mundo o extractor/eventos) y motivo.
-> datos/datos_v2/articulo_v5a/d36_escritura_estado.json
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d36_escritura_estado_v5a.py  (requiere dmia_db encendida)
"""
import json, re, sys
from collections import Counter, defaultdict
from pathlib import Path
import psycopg

RAIZ = Path(__file__).resolve().parents[3]
SAL = RAIZ / "datos" / "datos_v2" / "articulo_v5a" / "d36_escritura_estado.json"
sys.path.insert(0, str(RAIZ / "motor" / "orquestador"))
from db import DSN  # noqa: E402  (misma conexion que el motor; credenciales en .env)
SQL = """
select c.architecture,
  count(distinct c.id),
  sum((d.evidence like '(Mundo)%%')::int),
  sum((d.evidence not like '(Mundo)%%')::int),
  sum((d.evidence like '(Mundo)%%' and d.field_name='status')::int),
  sum((d.evidence not like '(Mundo)%%' and d.field_name='status')::int),
  sum((d.field_name='status' and d.new_value #>> '{}' <> 'alive' and d.evidence like '(Mundo)%%')::int),
  sum((d.field_name='status' and d.new_value #>> '{}' <> 'alive' and d.evidence not like '(Mundo)%%')::int)
from campaigns c join state_deltas d on d.campaign_id = c.id and d.entity_type = 'npc'
group by 1
"""


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    res = {"deltas_pnj_aceptados": {}, "rechazos_escritura": {}}
    with psycopg.connect(DSN) as cx:
        for arq, camp, mun, otro, mun_st, otro_st, mun_nv, otro_nv in cx.execute(SQL).fetchall():
            res["deltas_pnj_aceptados"]["G1" if arq == "mas" else "G2"] = {
                "campanas_en_bd": camp, "mundo": mun, "extractor_u_otros": otro, "mundo_status": mun_st,
                "extractor_status": otro_st, "mundo_status_no_vivo": mun_nv, "extractor_status_no_vivo": otro_nv}
    cnt = defaultdict(Counter)
    for ruta in sorted((RAIZ / "datos" / "logs").rglob("*_bitacora_completa.md")):
        m = re.match(r"par(\d+)_(g[12])_", ruta.name)
        if not m:
            continue
        b = m.group(2).upper()
        vistos, actual, sec = set(), None, None
        for linea in open(ruta, encoding="utf-8", errors="replace"):
            mm = re.match(r"^## Turno (\d+)\b", linea)
            if mm:
                t = int(mm.group(1))
                actual = None if (t > 1400 or t in vistos) else t
                vistos.add(t); sec = None
                continue
            s = re.match(r"^### \[\d+\] (.+)$", linea)
            if s:
                sec = s.group(1).upper(); continue
            if actual is None or sec is None or "✗" not in linea or "ESCRITURA" not in sec:
                continue
            txt = linea.split("✗", 1)[1].strip()
            mundo = txt.startswith("(Mundo)")
            motivo = re.sub(r"[:(].*$", "", txt[7:] if mundo else txt).strip()
            if "rechazado" in txt and ".status" in txt:
                motivo += " [status]"
            cnt[b][("mundo: " if mundo else "extractor/eventos: ") + motivo] += 1
    for b, c in cnt.items():
        res["rechazos_escritura"][b] = {"total": sum(c.values()),
                                        "mundo": sum(v for k, v in c.items() if k.startswith("mundo")),
                                        "por_motivo": dict(c.most_common())}
    SAL.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
