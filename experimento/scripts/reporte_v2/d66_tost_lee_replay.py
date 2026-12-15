"""D66 (exploratorio, posterior a los resultados): sobre el replay ya hecho, la curva del p de la TOST según el margen
(1 a 10 pp), las 8 pruebas con los finales anormales contados como A = 0 y B = 0 (Holm sobre 8, como en D53) y las
cotas de Lee. Solo lectura de replay/medidas.csv, con las funciones congeladas de D53 y las de D65 (d61_saliencia).
Salida: replay_fase3/d66_tost_lee.json. Uso: py -X utf8 d66_tost_lee_replay.py"""
import json

import d51_replay_fase3 as R
import d53_analisis_replay as A53
import d61_saliencia as S


def main():
    todas = A53.leer(R.DIR / "replay" / "medidas.csv")
    filas, elim = A53.completos(todas)
    cero, elim_cero = A53.completos(S.anormal_a_cero(todas))
    principal = A53.primarias(filas)
    como_cero = A53.primarias(cero)
    res = {"estatus": "D66, exploratorio y posterior a los resultados del replay",
           "curva_TOST": {m: S.curva_tost(filas, col, A53.CONTRASTES) for m, col in A53.MEDIDAS.items()},
           "finales_anormales_como_A0_B0": {
               "turnos_eliminados": elim_cero,
               "pruebas": {k: {x: v.get(x) for x in ("HL", "HL_ic95", "p_unilateral", "p_holm", "rechaza_holm",
                                                     "p_TOST_5pp", "equivalente_5pp")} for k, v in como_cero.items()},
               "cambia_la_decision_frente_al_principal": {
                   k: (v.get("rechaza_holm"), principal[k].get("rechaza_holm"),
                       v.get("equivalente_5pp"), principal[k].get("equivalente_5pp"))
                   for k, v in como_cero.items()
                   if (v.get("rechaza_holm"), v.get("equivalente_5pp")) != (principal[k].get("rechaza_holm"),
                                                                           principal[k].get("equivalente_5pp"))}},
           "cotas_de_Lee": {m: S.lee(todas, col, A53.CONTRASTES) for m, col in A53.MEDIDAS.items()},
           "turnos_eliminados_principal": elim}
    p = R.DIR / "d66_tost_lee.json"
    p.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
