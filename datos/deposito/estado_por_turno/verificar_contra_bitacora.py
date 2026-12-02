"""Verifica, sin la base, que el estado reconstruido desde cambios.csv y pnj.csv coincide con el que la bitácora completa
imprimió al abrir cada turno (pares 07-27). La bitácora registra el primer PNJ presente y su status al abrir el turno t,
que debe ser el estado reconstruido en t - 1.
Uso (desde la raíz del depósito):
  python datos/deposito/estado_por_turno/verificar_contra_bitacora.py [datos/datos_v2/articulo_v5a/d44_pnj_no_vivo_presente.csv]
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
sys.path.insert(0, str(RAIZ / "motor" / "orquestador"))
import estado_por_turno as EP  # noqa: E402


def main():
    ruta = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "datos" / "datos_v2" / "articulo_v5a" / "d44_pnj_no_vivo_presente.csv"
    por = defaultdict(list)
    for f in csv.DictReader(open(ruta, encoding="utf-8")):
        if f["estado_registrado"]:
            por[(f["par"], f["brazo"])].append((int(f["turn_id"]), f["pnj_presente_1"], f["estado_registrado"]))
    ok = mal = falta = 0
    for (par, brazo), filas in sorted(por.items()):
        lin = EP.linea_de_tiempo_desde_csv(AQUI, par, brazo)
        for t, nombre, st in filas:
            est = {n: s for n, s in EP.estados_desde(lin, t - 1).values()}
            if nombre not in est:
                falta += 1
            elif est[nombre] == st:
                ok += 1
            else:
                mal += 1
    print(f"coinciden {ok} de {ok + mal + falta}; no coinciden {mal}; PNJ ausente en t-1 {falta}")
    return 0 if mal == falta == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
