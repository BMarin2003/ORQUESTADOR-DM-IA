"""D36 (1): I4 sin la seccion «presion» de G1, pedido por la revision ciega de v13 (25/11/2026). Exploratorio.

La seccion «presion» solo existe en G1 y se mide como prosa. Aqui se recalcula I4 quitando de G1 los pares
premisa-oracion cuya oracion viene de esa seccion; G2 no cambia. Solo lee datos ya calculados (corpus NLI de I4)
y el texto crudo de la base; no genera ni puntua texto nuevo. Mismo umbral congelado.
  (a) cuanto pesa la seccion: palabras de G1 en «presion» y longitud de G1 sin ella frente a G2;
  (b) turnos elegibles y marcados de G1 que dependen solo de «presion»;
  (c) contraste condicionado (como el principal) y tasa incondicional sobre turnos validos, con G1 sin «presion».
Una oracion se asigna a «presion» si su texto (espacios colapsados) aparece en ese tramo y no en el narrativo; las
que no aparecen en ningun tramo se cuentan y se dejan en el narrativo.
-> datos/datos_v2/articulo_v5a/d36_i4_sin_presion.json
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d36_i4_sin_presion_v5a.py
"""
import csv, json, re, sys, unicodedata
from collections import defaultdict
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent
for _p in (AQUI, AQUI.parent / "instrumentos", AQUI.parent / "sensibilidad", AQUI.parent):
    sys.path.insert(0, str(_p))
import analisis_confirmatorio_v5 as AC   # noqa: E402
import recalcular_persona2 as R          # noqa: E402
import instrumentos_texto as T           # noqa: E402
import normalizacion as N                # noqa: E402

RAIZ = AQUI.parents[2]
D = RAIZ / "datos" / "datos_v2"
CORPUS = D / "nli_v5" / "corpus" / "I4_principal"
SAL = D / "articulo_v5a" / "d36_i4_sin_presion.json"


def plano(s):
    return " ".join((s or "").split())


def tramos_g1(dm):
    """(narrativo, presion) del texto crudo de G1; «mecanica» se descarta como en la normalizacion."""
    dm = (dm or "").strip()
    if dm.startswith("{"):
        try:
            obj = json.loads(dm, strict=False)
            if isinstance(obj, dict) and "narrativa" in obj:
                return str(obj.get("narrativa") or ""), str(obj.get("presion") or "")
        except ValueError:
            pass
    partes = N._ETIQ.split(dm)
    if len(partes) == 1:
        return dm, ""
    narr, pres = [partes[0]], []
    for etq, cuerpo in zip(partes[1::2], partes[2::2]):
        e = N._sin_acento(etq).lower()
        if e == "narrativa":
            narr.append(cuerpo)
        elif e == "presion":
            pres.append(cuerpo)
    return "\n\n".join(narr), "\n\n".join(pres)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    tau = json.loads((D / "nli_v5" / "validacion" / "resultados.json").read_text(encoding="utf-8"))["I4|principal"]["tau"]
    crudo, validos, palabras = {}, {}, defaultdict(lambda: [0, 0])
    with R.datos.abrir_conexion() as conn:
        for par in R._pares.todos():
            for b in ("G1", "G2"):
                cid = par["campaign_g1" if b == "G1" else "campaign_g2"]
                dc = R.datos.DatosCampana(conn, cid, b, par["par"])
                ok = {t: f for t, f in dc.turnos.items() if 1 <= t <= 1400 and f and R.turno_valido(f)}
                validos[(par["par"], b)] = len(ok)
                if b == "G1":
                    crudo[par["par"]] = {t: tramos_g1(f["dm_output"]) for t, f in ok.items()}
                    for nar, pre in crudo[par["par"]].values():
                        palabras["G1_narrativo"][0] += len(T._palabras(N._quitar_lineas_de_tirada(nar)))
                        palabras["G1_presion"][0] += len(T._palabras(pre))
                    palabras["G1_narrativo"][1] += len(ok)
                else:
                    palabras["G2"][0] += sum(len(T._palabras(R.normalizar_turno(f["dm_output"], "G2"))) for f in ok.values())
                    palabras["G2"][1] += len(ok)
    res = {"tau": tau, "palabras_por_turno": {"G1_narrativo": palabras["G1_narrativo"][0] / palabras["G1_narrativo"][1],
                                              "G1_presion": palabras["G1_presion"][0] / palabras["G1_narrativo"][1],
                                              "G2": palabras["G2"][0] / palabras["G2"][1]}}

    orig, sinp = defaultdict(dict), defaultdict(dict)
    cuenta = defaultdict(int)
    for f in sorted(CORPUS.glob("par*_G?.csv")):
        par, b = f.stem[3:5], f.stem[-2:]
        mt_o, mt_s = {}, {}
        for r in csv.DictReader(open(f, encoding="utf-8")):
            t, p = int(r["turn_id"]), float(r["p_contradiccion"])
            mt_o[t] = max(mt_o.get(t, 0.0), p)
            if b == "G1":
                nar, pre = (plano(x) for x in crudo[par].get(t, ("", "")))
                o = plano(r["oracion"])
                en_n, en_p = o in nar, o in pre
                cuenta["pares_G1"] += 1
                if en_p and not en_n:
                    cuenta["pares_G1_presion"] += 1
                    continue
                if not en_n:
                    cuenta["pares_G1_sin_ubicar"] += 1
            mt_s[t] = max(mt_s.get(t, 0.0), p)
        for d, mt in ((orig, mt_o), (sinp, mt_s)):
            if mt:
                d[(par, b)]["campana"] = sum(v >= tau for v in mt.values()) / len(mt)
        if b == "G1":
            cuenta["elegibles_G1"] += len(mt_o)
            cuenta["elegibles_G1_sin_presion"] += len(mt_s)
            cuenta["marcados_G1"] += sum(v >= tau for v in mt_o.values())
            cuenta["marcados_G1_sin_presion"] += sum(v >= tau for v in mt_s.values())
            cuenta["campanas_G1_elegibles_sin_presion"] += bool(mt_s)
        sinp.setdefault((par, b), {})["_marcados"] = sum(v >= tau for v in mt_s.values())
        orig.setdefault((par, b), {})["_marcados"] = sum(v >= tau for v in mt_o.values())
    res["conteos"] = dict(cuenta)

    def limpio(d):
        return {k: {"campana": v["campana"]} for k, v in d.items() if "campana" in v}

    res["condicionado"] = {"original": AC.comparar(limpio(orig), "menor"), "G1_sin_presion": AC.comparar(limpio(sinp), "menor")}
    inc = {}
    for nombre, d in (("original", orig), ("G1_sin_presion", sinp)):
        dd = {k: {"campana": d.get(k, {}).get("_marcados", 0) / nv} for k, nv in validos.items() if nv}
        inc[nombre] = AC.comparar(dd, "menor")
    res["incondicional"] = inc
    SAL.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1, default=float)[:4000])


if __name__ == "__main__":
    main()
