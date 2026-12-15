"""D53, parte B (insumos de la v31, sin datos nuevos ni llamadas a API). Descriptivo.
  --tokens   B10: tokens de entrada por turno y brazo (prompts reconstruidos de D48, condición (a), pares 07-27, turnos
             1-1400; suma de las llamadas del turno) y de salida (dm_output; en MA más las líneas del actor de la
             bitácora; las salidas de Mundo y Árbitro no se registraron). Tokenizador de Gemma 4. Contraste: totales de
             la API por sesión que imprime la bitácora (incluyen al jugador y al extractor).
  --dados    B11: tiradas recalculadas con dados.resolver_turno (acción y campaña de cada brazo), turnos 1-50 y 1-200.
  --jugador  B12: modelo del jugador por turno y licencia (tabla de D44, punto 8, y vertical_slice.py:72-84).
Uso: $env:PYTHONUTF8="1"; py experimento/scripts/reporte_v2/d53_insumos_v31.py --tokens|--dados|--jugador
"""
import csv, json, re, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import d48_longitud_prompts_v5a as P0   # noqa: E402

R, dados, esc = P0.R, P0.dados, P0.esc
SAL = P0.RAIZ / "datos" / "datos_v2" / "articulo_v5a" / "d53_insumos_v31"
RX_COSTO = re.compile(r"^\*\*Costo total de la sesión:\*\* (\d+)→(\d+) tokens")


def escribir(nombre, filas):
    SAL.mkdir(parents=True, exist_ok=True)
    with open(SAL / nombre, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(filas)


def bitacoras():
    out = {}
    for ruta in sorted((P0.RAIZ / "datos" / "logs").rglob("*_bitacora_completa.md")):
        m = re.match(r"par(\d+)_(g[12])_", ruta.name)
        if m:
            out[(m.group(1), m.group(2).upper())] = ruta
    return out


def tokens():
    from transformers import PreTrainedTokenizerFast
    tok = PreTrainedTokenizerFast(tokenizer_file=str(P0.TOK_DIR / "tokenizer.json"))
    n_txt = lambda s: len(tok(s or "", add_special_tokens=False)["input_ids"])  # noqa: E731
    contar, sist, rutas = P0.tokenizador(), P0.prompts_sistema(), bitacoras()
    filas, api = [], {}
    with R.abrir_conexion() as conn:
        for par in R.cargar_pares():
            pp = f"{int(par['par']):02d}"
            if not 7 <= int(pp) <= 27:
                continue
            for brazo in ("G1", "G2"):
                cid = par["campaign_g1" if brazo == "G1" else "campaign_g2"]
                est, dc = P0.Estado(conn, cid), R.DatosCampana(conn, cid, brazo, pp)
                camp, ruta = P0.CampanaEnTurno(est), rutas.get((pp, brazo))
                log = P0.leer_bitacora(ruta) if ruta else {}
                if ruta:
                    tot = [tuple(map(int, m.groups())) for m in map(RX_COSTO.match, open(ruta, encoding="utf-8", errors="replace")) if m]
                    api[f"{pp}|{brazo}"] = {"sesiones": len(tot), "entrada": sum(x[0] for x in tot), "salida": sum(x[1] for x in tot)}
                pres = []
                for t in range(1, min(1400, max(est.turnos)) + 1):
                    if (t - 1) not in est.turnos or t not in est.turnos:
                        continue
                    est.t = t
                    pres = esc.detectar_presentes(est.ents(), est.turnos[t - 1]["dm_output"] or "", camp.estado_pnj, pres,
                                                  dc.nombres_pj, filtrar=False)
                    lt = log.get(t)
                    pr, _ = P0.prompts_turno(camp, est, dc, t, brazo, pres, "a", lt)
                    llamadas = [(sk, u) for lista in pr.values() for sk, u, _ in lista]
                    sal_actor = sum(n_txt(x) for x in ((lt or {}).get("actores") or {}).values())
                    filas.append({"par": pp, "brazo": brazo, "turn_id": t, "llamadas_dm": len(llamadas),
                                  "tokens_entrada": sum(contar(sist[sk], u) for sk, u in llamadas),
                                  "tokens_salida_narracion": n_txt(est.turnos[t]["dm_output"]),
                                  "tokens_salida_actor": sal_actor if brazo == "G1" else ""})
                print(pp, brazo, flush=True)
    escribir("b10_tokens_por_turno.csv", filas)
    res = {}
    for b, nom in (("G1", "MA"), ("G2", "SC")):
        xs = [f for f in filas if f["brazo"] == b]
        ent = [f["tokens_entrada"] for f in xs]
        sal = [f["tokens_salida_narracion"] + (f["tokens_salida_actor"] or 0) for f in xs]
        res[nom] = {"turnos": len(xs), "entrada_mediana": statistics.median(ent), "entrada_total": sum(ent),
                    "salida_mediana": statistics.median(sal), "salida_total": sum(sal),
                    "llamadas_dm_media": round(statistics.mean(f["llamadas_dm"] for f in xs), 3),
                    "api_bitacora_entrada": sum(v["entrada"] for k, v in api.items() if k.endswith(b)),
                    "api_bitacora_salida": sum(v["salida"] for k, v in api.items() if k.endswith(b))}
    res["razon_MA_SC"] = {k: round(res["MA"][k] / res["SC"][k], 3) for k in
                          ("entrada_mediana", "entrada_total", "salida_mediana", "salida_total",
                           "api_bitacora_entrada", "api_bitacora_salida")}
    res["api_por_campana"] = api
    res["nota"] = ("entrada: prompts reconstruidos (system + user, plantilla de chat de Gemma 4), condición (a), sin el "
                   "jugador ni el extractor; salida: narración final (+ líneas del actor en MA); las salidas de Mundo y "
                   "Árbitro de MA no se registraron (cota inferior). api_bitacora: totales de la API por sesión que "
                   "imprime la bitácora (DM + jugador + extractor, tokenizador del proveedor).")
    (SAL / "b10_tokens.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("MA", "SC", "razon_MA_SC")}, ensure_ascii=False, indent=1))


def tiradas_de(dc, cid, t):
    if t not in dc.turnos:
        return None
    return dados.resolver_turno(dc.accion(t), str(cid), t, tabla_modificadores=dados.tabla_pj(dc.pj) if dc.pj else None)[1]


def dados_b11():
    filas = []
    with R.abrir_conexion() as conn:
        for par in R.cargar_pares():
            pp = f"{int(par['par']):02d}"
            dcs = {b: R.DatosCampana(conn, par["campaign_g1" if b == "G1" else "campaign_g2"], b, pp) for b in ("G1", "G2")}
            for t in range(1, 201):
                a, s = (tiradas_de(dcs[b], par["campaign_g1" if b == "G1" else "campaign_g2"], t) for b in ("G1", "G2"))
                if a is None or s is None:
                    continue
                filas.append({"par": pp, "turn_id": t, "tiradas_MA": len(a), "tiradas_SC": len(s),
                              "dados_MA": "|".join(str(x["dado"]) for x in a), "dados_SC": "|".join(str(x["dado"]) for x in s),
                              "etiquetas_MA": "|".join(x["etiqueta"] for x in a), "etiquetas_SC": "|".join(x["etiqueta"] for x in s),
                              "ambos_tiran": int(bool(a and s)),
                              "mismo_primer_dado": int(bool(a and s) and a[0]["dado"] == s[0]["dado"]),
                              "misma_secuencia": int(bool(a and s) and [x["dado"] for x in a] == [x["dado"] for x in s])})
    escribir("b11_dados_por_turno.csv", filas)
    res = {}
    for n in (50, 200):
        xs = [f for f in filas if f["turn_id"] <= n]
        amb = [f for f in xs if f["ambos_tiran"]]
        res[f"primeros_{n}"] = {"turnos_par": len(xs), "ambos_tiran": len(amb),
                                "mismo_primer_dado": sum(f["mismo_primer_dado"] for f in amb),
                                "proporcion_mismo_primer_dado": round(sum(f["mismo_primer_dado"] for f in amb) / max(1, len(amb)), 4),
                                "misma_secuencia": sum(f["misma_secuencia"] for f in amb),
                                "proporcion_misma_secuencia": round(sum(f["misma_secuencia"] for f in amb) / max(1, len(amb)), 4),
                                "esperado_al_azar_un_d20": 0.05}
    res["nota"] = ("semilla de cada tirada = SHA-256(campaña|turno|etiqueta|intento) (motor/jugador/dados.py:73-76): "
                   "como la campaña de MA y la de SC son distintas, los brazos no comparten tiradas; la coincidencia es "
                   "la del azar. Pares sin turnos en la base se omiten.")
    (SAL / "b11_dados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


# turnos jugados con Hermes-3 (d44_reporte.md, punto 8; datos/deposito/README.md:41): pares 1-3 completos
HERMES = {("04", "G1"): 27, ("04", "G2"): 39, ("05", "G1"): 2, ("05", "G2"): 2, ("06", "G1"): 0, ("06", "G2"): 2}
LIC = {"NousResearch/Hermes-3-Llama-3.1-70B": "Llama 3.1 Community License",
       "google/gemma-4-31B-it": "Apache 2.0"}


def jugador():
    filas = []
    piloto = json.loads((P0.RAIZ / "docs" / "ids_par01-06.json").read_text(encoding="utf-8"))   # fuera de cargar_pares
    with R.abrir_conexion() as conn:
        for par in piloto + R.cargar_pares():
            pp = f"{int(par['par']):02d}"
            for b in ("G1", "G2"):
                dc = R.DatosCampana(conn, par["campaign_g1" if b == "G1" else "campaign_g2"], b, pp)
                tope = 10 ** 9 if int(pp) <= 3 else HERMES.get((pp, b), 0)
                for t in sorted(dc.turnos):
                    if not 1 <= t <= 1400:
                        continue
                    m = "NousResearch/Hermes-3-Llama-3.1-70B" if t <= tope else "google/gemma-4-31B-it"
                    filas.append({"par": pp, "brazo": b, "turn_id": t, "modelo_jugador": m, "licencia": LIC[m]})
    escribir("b12_modelo_jugador_por_turno.csv", filas)
    c = Counter((f["brazo"], f["modelo_jugador"]) for f in filas)
    print({f"{b}|{m}": n for (b, m), n in sorted(c.items())})


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    {"--tokens": tokens, "--dados": dados_b11, "--jugador": jugador}[sys.argv[1]]()
