"""D64 (exploratorio, posterior a los resultados): por qué SC tiene más finales anormales en (c) que en (a) y (b).
Solo lee el replay ya generado (llamadas.jsonl, unidades.jsonl, medidas.csv); sin red. Salida: d64_finales_anormales.json.
Uso: py -X utf8 d64_finales_anormales.py"""
import csv
import json
import zlib
from collections import Counter, defaultdict
from math import comb
from pathlib import Path
from statistics import median

DIR = Path(__file__).resolve().parents[3] / "datos" / "datos_v2" / "replay_fase3"
REP = DIR / "replay"
DIS = {"G1": "MA", "G2": "SC"}
PRINCIPAL = {"G1": "narrador", "G2": "sc"}


def mediana(xs):
    return median(xs) if xs else None


def signos(m, n):
    """Prueba de signos exacta bilateral (binomial con p = 0,5), sin empates."""
    t = m + n
    cola = sum(comb(t, i) for i in range(min(m, n) + 1)) / 2 ** t if t else 1.0
    return round(min(1.0, 2 * cola), 4)


def main():
    med = {f["uid"]: f for f in csv.DictReader(open(REP / "medidas.csv", encoding="utf-8"))}
    uni = {u["uid"]: u for u in map(json.loads, open(REP / "unidades.jsonl", encoding="utf-8"))}
    llam = defaultdict(list)                       # uid -> llamadas (paso, finish, tokens de prompt y salida, largo)
    for j in map(json.loads, open(REP / "llamadas.jsonl", encoding="utf-8")):
        uso = j.get("uso") or {}
        llam["|".join(j["clave"].split("|")[:5])].append({
            "clave": j["clave"], "paso": j["paso"], "finish": str(j.get("finish") or "NINGUNO"),
            "prompt": uso.get("promptTokenCount"), "salida": uso.get("candidatesTokenCount") or 0,
            "pensado": uso.get("thoughtsTokenCount") or 0, "chars": len(j.get("texto") or ""), "max": j.get("max_salida")})
    out = {"tipos_por_unidad": {}, "fines_por_llamada": {}, "concentracion": {}, "largos": {}, "presentes": {}}
    turnos_anormales = defaultdict(set)
    for b in ("G1", "G2"):
        for c in "abc":
            us = [u for u in med.values() if u["brazo"] == b and u["condicion"] == c]
            k = f"{DIS[b]}|{c}"
            tipos = Counter()
            for u in us:
                if u["fin_anormal"] == "1":
                    tipos.update({x.split(":")[-1] for x in u["fines"].split(";") if x})
                    turnos_anormales[k].add((u["par"], int(u["turn_id"])))
            out["tipos_por_unidad"][k] = {"n": len(us), "anormales": sum(u["fin_anormal"] == "1" for u in us), **tipos}
            out["fines_por_llamada"][k] = dict(Counter(f"{x['paso']}:{x['finish']}" for u in us for x in llam[u["uid"]]
                                                       if x["finish"].upper() != "STOP"))
            por_turno = Counter((u["par"], int(u["turn_id"])) for u in us if u["fin_anormal"] == "1")
            por_par = Counter(u["par"] for u in us if u["fin_anormal"] == "1")
            out["concentracion"][k] = {"turnos_con_alguno": len(por_turno),
                                       "distribucion_por_turno": dict(sorted(Counter(por_turno.values()).items())),
                                       "top_turnos": [f"{p}|{t}: {n}" for (p, t), n in por_turno.most_common(8)],
                                       "por_par": dict(por_par.most_common())}
            # largos de la llamada principal (la primera, sin regeneraciones)
            grupos = {"anormal": defaultdict(list), "normal": defaultdict(list)}
            for u in us:
                x = next((x for x in llam[u["uid"]] if x["clave"] == f"{u['uid']}|{PRINCIPAL[b]}"), None)
                if not x:
                    continue
                g = grupos["anormal" if u["fin_anormal"] == "1" else "normal"]
                for m in ("prompt", "salida", "pensado", "chars"):
                    g[m].append(x[m])
                g["max"].append(x["max"])
            out["largos"][k] = {g: {"n": len(v["prompt"]), **{f"mediana_{m}": mediana(v[m]) for m in ("prompt", "salida", "pensado", "chars")},
                                    "max_salida": dict(Counter(v["max"]))} for g, v in grupos.items()}
            # presentes vacíos y su asociación con el fin anormal
            tabla = Counter((len(uni[u["uid"]]["presentes"]) == 0, u["fin_anormal"] == "1") for u in us)
            tipos_vacia = Counter(x.split(":")[-1] for u in us if u["fin_anormal"] == "1" and not uni[u["uid"]]["presentes"]
                                  for x in u["fines"].split(";") if x)
            out["presentes"][k] = {"vacia": sum(v for (e, _), v in tabla.items() if e),
                                   "vacia_y_anormal": tabla[(True, True)], "vacia_y_normal": tabla[(True, False)],
                                   "con_presentes_y_anormal": tabla[(False, True)], "con_presentes_y_normal": tabla[(False, False)],
                                   "tipos_si_vacia": dict(tipos_vacia),
                                   "mediana_n_presentes": mediana([len(uni[u["uid"]]["presentes"]) for u in us])}
    for d in ("MA", "SC"):
        a, b_, c = (turnos_anormales[f"{d}|{x}"] for x in "abc")
        out["concentracion"][f"{d}|solapamiento"] = {"a∩b∩c": len(a & b_ & c), "solo_c": len(c - a - b_),
                                                    "c∩(a∪b)": len(c & (a | b_)), "a∪b": len(a | b_)}
    # Agregado tras la primera salida (D64, resultado): en SC la lista de presentes tiene siempre un PNJ; en (c) el
    # refiltrado pone otro PNJ vivo en el lugar del no vivo. (5) tasa según el PNJ de (c) difiera del de (b);
    # (6) bucle de repetición en las salidas cortadas (zlib de los últimos 500 caracteres < 0,2);
    # (7) prueba de signos pareada por turno, (c) frente a (b) y (a) frente a (b).
    pres = {(u["brazo"], u["par"], u["turn_id"], u["condicion"]): u["presentes"] for u in uni.values()}
    for b in ("G1", "G2"):
        cuenta = Counter()
        for u in med.values():
            if u["brazo"] != b:
                continue
            k = (b, u["par"], int(u["turn_id"]))
            otro = set(pres[k + ("c",)]) != set(pres[k + ("b",)])
            cuenta[(u["condicion"], otro, "n")] += 1
            cuenta[(u["condicion"], otro, "anormal")] += u["fin_anormal"] == "1"
        out.setdefault("pnj_reemplazado_en_c", {})[DIS[b]] = {
            f"{c}|{'c_distinto_de_b' if o else 'c_igual_a_b'}": f"{cuenta[(c, o, 'anormal')]}/{cuenta[(c, o, 'n')]}"
            for c in "abc" for o in (True, False)}
        bucles = Counter()
        for u in med.values():
            if u["brazo"] == b and "MAX_TOKENS" in u["fines"]:
                cola = (uni[u["uid"]].get("narracion") or "")[-500:].encode("utf-8")
                bucles[(u["condicion"], len(zlib.compress(cola)) / max(len(cola), 1) < 0.2)] += 1
        out.setdefault("bucle_en_max_tokens", {})[DIS[b]] = {c: {"bucle": bucles[(c, True)], "sin_bucle": bucles[(c, False)]}
                                                            for c in "abc"}
        por = defaultdict(Counter)
        for u in med.values():
            if u["brazo"] == b:
                por[(u["par"], u["turn_id"])][u["condicion"]] += u["fin_anormal"] == "1"
        for x, y in (("c", "b"), ("a", "b")):
            mas, menos = sum(v[x] > v[y] for v in por.values()), sum(v[x] < v[y] for v in por.values())
            out.setdefault("signos_por_turno", {})[f"{DIS[b]}|{x}-{y}"] = {
                "turnos": len(por), f"{x}>{y}": mas, f"{x}<{y}": menos, "p_bilateral": signos(mas, menos)}
    (DIR / "d64_finales_anormales.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
