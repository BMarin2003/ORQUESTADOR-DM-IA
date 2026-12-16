"""D44, artefactos para el corpus liberado (descriptivo; no borra nada).
  (a) d44_pnj_no_vivo_presente.csv: por turno, si el primer PNJ «presente» de la escena (el único que registra la bitácora,
      sección [1]) tenía en la base un estado no vivo. Pares 07-27 (con bitácora); los pares 01-06 quedan como NA.
  (b) d44_contenido_fuerte.csv: turnos cuya narración contiene alguna de las raíces de LISTA (fijada aquí, antes de correr).
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d44_artefactos_v5a.py
"""
import csv, re, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import d43_diagnosticos_v5a as D43   # noqa: E402

R, D = D43.A.R, D43.D
SAL = D / "articulo_v5a"
LISTA = ["tortur", "violaci", "violad", "decapit", "desmembr", "visceras", "entranas", "destripa", "suicid", "autolesi",
         "mutila", "degoll", "caniba", "cadaver de un nino", "nino muerto", "nina muerta", "sangre a borbotones", "abuso sexual"]
RX = re.compile(r"\b(" + "|".join(re.escape(x) for x in LISTA) + r")")


def main():
    bit = D43.bitacoras()
    with open(SAL / "d44_pnj_no_vivo_presente.csv", "w", newline="", encoding="utf-8") as fa, \
         open(SAL / "d44_contenido_fuerte.csv", "w", newline="", encoding="utf-8") as fb, R.datos.abrir_conexion() as conn:
        wa, wb = csv.writer(fa), csv.writer(fb)
        wa.writerow(["par", "brazo", "turn_id", "pnj_presente_1", "estado_registrado", "pnj_no_vivo_presente"])
        wb.writerow(["par", "brazo", "turn_id", "raices"])
        na = nb = 0
        for par in R._pares.todos():
            for b in ("G1", "G2"):
                dc = R.datos.DatosCampana(conn, par["campaign_g1" if b == "G1" else "campaign_g2"], b, par["par"])
                log = bit.get((par["par"], b))
                for t in range(1, 1401):
                    f = dc.turnos.get(t)
                    if not f:
                        continue
                    p0 = log.get(t, {}).get("presente0") if log else None
                    wa.writerow([par["par"], b, t, p0[0] if p0 else "", p0[1] if p0 else "",
                                 "NA" if log is None or t not in log else int(bool(p0) and p0[1] in D43.__dict__.get("NO_VIVO", {"dead", "missing", "captured"}))])
                    na += 1
                    hits = sorted(set(RX.findall(D43.plano(f["dm_output"] or ""))))
                    if hits:
                        wb.writerow([par["par"], b, t, ";".join(hits)])
                        nb += 1
    print("filas presente:", na, "| turnos con contenido fuerte:", nb)


if __name__ == "__main__":
    main()
