"""Preflight v17: cada cifra del cuerpo del artículo contra su fuente congelada y contra la tesis.
Uso (desde la raíz del repo; necesita python-docx):
  uv run --no-project --with python-docx python docs/articulo_tmlr/v17/verificacion/cifras.py <tesis.docx> [salida.md] [carpeta del artículo, por omisión v17]
Fuente de verdad: JSON de resultados de v5 (datos/datos_v2/v5_resultados, articulo_v5a, nli_v5) y el registro.
Estado: OK si la fuente redondeada al número de decimales del artículo da la cifra del artículo y la cifra aparece en
la tesis; «discrepa» si la fuente no da la cifra; «falta en tesis» si la tesis no la contiene (búsqueda textual).
La búsqueda en la tesis es textual: encontrar la cifra no prueba que esté en el mismo contexto (se revisa a mano)."""
import json, re, statistics, sys
from pathlib import Path
import docx
from docx.oxml.ns import qn

R = Path(".")
D2 = R / "datos/datos_v2"
ART = Path(sys.argv[3]) if len(sys.argv) > 3 else R / "docs/articulo_tmlr/v17"
_cache = {}


def J(f, path):
    if f not in _cache:
        _cache[f] = json.loads((D2 / f).read_text(encoding="utf-8"))
    o = _cache[f]
    for k in path.split("/"):
        o = o[int(k)] if k.isdigit() and isinstance(o, list) else o[k]
    return o


def p2(f, path):  # p bilateral = 2·min(unilateral), tope 1
    return min(1.0, 2 * min(J(f, path + "/p_favor_G1"), J(f, path + "/p_contra")))


def holm2(pa, pb):  # Holm con dos pruebas; devuelve el ajustado de pa
    lo, hi = sorted([pa, pb])
    a_lo, a_hi = min(1, 2 * lo), max(min(1, 2 * lo), hi)
    return a_lo if pa == lo else a_hi


RC = "v5_resultados/resultados_confirmatorios_v5.json"
ML = "articulo_v5a/multiverso_longitud.json"
AU = "articulo_v5a/d39_d41_auditoria.json"
JC = "articulo_v5a/d40_juez_claude.json"
DA = "articulo_v5a/d42_analisis.json"
RA = "articulo_v5a/resultados_articulo_v5a.json"
CD = "articulo_v5a/complemento_degradacion.json"
RE = "articulo_v5a/d39_reencuadre.json"
I4F = "familias/longitudinal/H1e/instrumentos/I4"
I4U = "I4/sin_exclusion_reproduce_tabla4/incondicional_27_pares"
I4T = "truncamiento/longitudinal/instrumentos/I4"
I4R = "residuos_longitud/longitudinal/instrumentos/I4"
I5F, I7F = "familias/calidad/H1f/instrumentos/I5", "familias/calidad/H1f/instrumentos/I7"
I5R, I7R = "residuos_longitud/calidad/instrumentos/I5", "residuos_longitud/calidad/instrumentos/I7"
EN = "5_extractor_narrador/original"


def costo():
    import csv  # salida de experimento/scripts/brechas/costo_arquitectura.py (21 pares con bitácora)
    filas = list(csv.DictReader(open(R / "docs/reportes/brechas/costo_arquitectura.csv", encoding="utf-8")))
    por = {}
    for f in filas:
        por.setdefault(f["par"], {})[f["brazo"]] = f
    med = lambda b, k: statistics.median(float(p[b][k]) for p in por.values())
    mismo = sum(float(p["G1"]["llamadas_total"]) > float(p["G2"]["llamadas_total"])
                and float(p["G1"]["seg_total"]) > float(p["G2"]["seg_total"]) for p in por.values())
    return {"n": len(por), "lt1": med("G1", "llamadas_total"), "lt2": med("G2", "llamadas_total"),
            "st1": med("G1", "seg_total"), "st2": med("G2", "seg_total"), "mismo": mismo}


def forest():
    filas = [re.findall(r"([+-]\d\.\d+)", l) for l in (ART / "forest_valores.txt").read_text(encoding="utf-8").splitlines()]
    filas = [list(map(float, f)) for f in filas if len(f) == 3]
    return len(filas), sum(f[0] > 0 for f in filas), sum(f[1] > 0 or f[2] < 0 for f in filas)


def i9_par():
    d = J("articulo_v5a/i9_por_tipo.json", "S1/accion")
    return d


C = costo()
FO = forest()
# (id, sección, cifra en el artículo, valor de la fuente, fuente legible, patrón para la tesis o None si no aplica)
CLAIMS = [
    ("T2.I4f.n", "Tabla main, I4 congelado", "10", J(RC, I4F + "/n_pares"), "resultados_confirmatorios H1e I4", None),
    ("T2.I4f.m1", "Tabla main, I4 congelado", "0.371", J(RC, I4F + "/mediana_G1"), "idem mediana_G1", "0.371"),
    ("T2.I4f.m2", "Tabla main, I4 congelado", "0.181", J(RC, I4F + "/mediana_G2"), "idem mediana_G2", "0.181"),
    ("T2.I4f.hl", "Tabla main, I4 congelado", "0.067", J(RC, I4F + "/HL_G1_menos_G2"), "idem HL", "0.067"),
    ("T2.I4f.lo", "Tabla main, I4 congelado", "-0.043", J(RC, I4F + "/HL_ic95/0"), "idem IC", "0.043"),
    ("T2.I4f.hi", "Tabla main, I4 congelado", "0.177", J(RC, I4F + "/HL_ic95/1"), "idem IC", "0.177"),
    ("T2.I4f.p", "Tabla main, I4 congelado (p bilateral)", "0.28", p2(RC, I4F), "2·min(p unilaterales); la tesis da el unilateral del plan, 0.88", "0.88"),
    ("T2.I4u.m1", "Tabla main, I4 todos los turnos", "0.023", J(AU, I4U + "/mediana_G1"), "d39_d41 incondicional", "0.023"),
    ("T2.I4u.m2", "Tabla main, I4 todos los turnos", "0.007", J(AU, I4U + "/mediana_G2"), "idem", "0.007"),
    ("T2.I4u.hl", "Tabla main, I4 todos los turnos", "0.026", J(AU, I4U + "/HL_G1_menos_G2"), "idem", "0.026"),
    ("T2.I4u.lo", "Tabla main, I4 todos los turnos", "0.003", J(AU, I4U + "/HL_ic95/0"), "idem", "0.003"),
    ("T2.I4u.hi", "Tabla main, I4 todos los turnos", "0.054", J(AU, I4U + "/HL_ic95/1"), "idem", "0.054"),
    ("T2.I4u.p", "Tabla main, I4 todos los turnos", "0.034", J(AU, I4U + "/p_bilateral"), "idem", "0.034"),
    ("T2.I4t.m1", "Tabla main, I4 100 palabras", "0.347", J(ML, I4T + "/mediana_G1"), "multiverso_longitud truncamiento", "0.347"),
    ("T2.I4t.m2", "Tabla main, I4 100 palabras", "0.166", J(ML, I4T + "/mediana_G2"), "idem", "0.166"),
    ("T2.I4t.hl", "Tabla main, I4 100 palabras", "0.094", J(ML, I4T + "/HL_G1_menos_G2"), "idem", "0.094"),
    ("T2.I4t.lo", "Tabla main, I4 100 palabras", "0.026", J(ML, I4T + "/HL_ic95/0"), "idem", "0.026"),
    ("T2.I4t.hi", "Tabla main, I4 100 palabras", "0.183", J(ML, I4T + "/HL_ic95/1"), "idem", "0.183"),
    ("T2.I4t.p", "Tabla main, I4 100 palabras", "0.020", p2(ML, I4T), "2·min(p unilaterales)", "0.020|0.02\\b"),
    ("T2.I4r.hl", "Tabla main, I4 residuos", "-0.057", J(ML, I4R + "/HL_G1_menos_G2"), "multiverso_longitud residuos", "0.057"),
    ("T2.I4r.lo", "Tabla main, I4 residuos", "-0.177", J(ML, I4R + "/HL_ic95/0"), "idem", "0.177"),
    ("T2.I4r.hi", "Tabla main, I4 residuos", "0.058", J(ML, I4R + "/HL_ic95/1"), "idem", "0.058"),
    ("T2.I4r.p", "Tabla main, I4 residuos", "0.38", p2(ML, I4R), "2·min(p unilaterales)", "0.38"),
    ("T2.I5f.m1", "Tabla main, I5", "108.84", J(RC, I5F + "/mediana_G1"), "resultados_confirmatorios H1f I5", "108.84"),
    ("T2.I5f.m2", "Tabla main, I5", "108.87", J(RC, I5F + "/mediana_G2"), "idem", "108.87"),
    ("T2.I5f.hl", "Tabla main, I5", "0.18", J(RC, I5F + "/HL_G1_menos_G2"), "idem", "0.18"),
    ("T2.I5f.lo", "Tabla main, I5", "-1.44", J(RC, I5F + "/HL_ic95/0"), "idem", "1.44"),
    ("T2.I5f.hi", "Tabla main, I5", "1.84", J(RC, I5F + "/HL_ic95/1"), "idem", "1.84"),
    ("T2.I5f.p", "Tabla main, I5 (bilateral, Holm)", "0.88", holm2(p2(RC, I5F), p2(RC, I7F)), "Holm(I5,I7) bilateral; la tesis da el unilateral del plan, 0.44", "0.44"),
    ("T2.I5r.hl", "Tabla main, I5 residuos", "-0.69", J(ML, I5R + "/HL_G1_menos_G2"), "multiverso_longitud", "0.69"),
    ("T2.I5r.lo", "Tabla main, I5 residuos", "-2.34", J(ML, I5R + "/HL_ic95/0"), "idem", "2.34"),
    ("T2.I5r.hi", "Tabla main, I5 residuos", "0.93", J(ML, I5R + "/HL_ic95/1"), "idem", "0.93"),
    ("T2.I5r.p", "Tabla main, I5 residuos (Holm)", "0.75", holm2(p2(ML, I5R), p2(ML, I7R)), "Holm bilateral", "0.75"),
    ("T2.I7f.m1", "Tabla main, I7", "0.9861", J(RC, I7F + "/mediana_G1"), "resultados_confirmatorios H1f I7", "0.9861"),
    ("T2.I7f.m2", "Tabla main, I7", "0.9846", J(RC, I7F + "/mediana_G2"), "idem", "0.9846"),
    ("T2.I7f.hl", "Tabla main, I7", "0.0014", J(RC, I7F + "/HL_G1_menos_G2"), "idem", "0.0014"),
    ("T2.I7f.lo", "Tabla main, I7", "0.0010", J(RC, I7F + "/HL_ic95/0"), "idem", "0.0010|0.00095|0.001\\b"),
    ("T2.I7f.hi", "Tabla main, I7", "0.0019", J(RC, I7F + "/HL_ic95/1"), "idem", "0.0019"),
    ("T2.I7f.p", "Tabla main, I7 (<0.001)", "<0.001", holm2(p2(RC, I7F), p2(RC, I5F)), "Holm bilateral", "< ?0.001"),
    ("T2.I7r.hl", "Tabla main, I7 residuos", "-0.0001", J(ML, I7R + "/HL_G1_menos_G2"), "multiverso_longitud", "0.0001"),
    ("T2.I7r.lo", "Tabla main, I7 residuos", "-0.0005", J(ML, I7R + "/HL_ic95/0"), "idem", "0.0005"),
    ("T2.I7r.hi", "Tabla main, I7 residuos", "0.0003", J(ML, I7R + "/HL_ic95/1"), "idem", "0.0003"),
    ("T2.I7r.p", "Tabla main, I7 residuos (Holm)", "0.75", holm2(p2(ML, I7R), p2(ML, I5R)), "Holm bilateral", "0.75"),
    ("R.7de10", "Resultados: pares con G1 mayor", "7", J(CD, "I4/signos_campana/G1_mayor"), "complemento_degradacion signos", "7 de (los )?10|7 de 10"),
    ("R.prec", "Resultados: contradicción en marcadas (lote D)", "0.94", J(AU, "D41_lote_D/original/I4/total/precision|nss_excluido/p"), "d39_d41 D41 original", "0.94"),
    ("R.omis", "Resultados: contradicción en no marcadas", "0.93", J(AU, "D41_lote_D/original/I4/total/omision|nss_excluido/p"), "idem", "0.93"),
    ("R.pmenc", "Resultados: p turnos elegibles/turno válido", "0.18", J(RE, "C1_tasa_de_mencion/turnos_elegibles_por_turno_valido/p_bilateral"), "d39_reencuadre C1", "0.18"),
    ("T3.k", "Tabla judges: κ Claude", "0.64", J(JC, "validacion/vs_autores_q2/kappa"), "d40 validación", "0.64"),
    ("T3.klo", "Tabla judges: κ IC", "0.44", J(JC, "validacion/vs_autores_q2/kappa_ic95/0"), "idem", "0.44"),
    ("T3.khi", "Tabla judges: κ IC", "0.80", J(JC, "validacion/vs_autores_q2/kappa_ic95/1"), "idem", "0.80|0.8\\b"),
    ("T3.n96", "Tabla judges: ítems lote D", "96", J(JC, "validacion/items"), "idem", "96"),
    ("T3.m1", "Tabla judges: por mención G1", "0.79", J(JC, "aplicacion/por_mencion/G1/total/tasa"), "d40 aplicación", "0.79"),
    ("T3.m1lo", "Tabla judges: por mención G1 IC", "0.56", J(JC, "aplicacion/por_mencion/G1/total/ic95_bootstrap_pares/0"), "idem", "0.56"),
    ("T3.m1hi", "Tabla judges: por mención G1 IC", "0.93", J(JC, "aplicacion/por_mencion/G1/total/ic95_bootstrap_pares/1"), "idem", "0.93"),
    ("T3.m2", "Tabla judges: por mención G2", "0.67", J(JC, "aplicacion/por_mencion/G2/total/tasa"), "idem", "0.67"),
    ("T3.m2lo", "Tabla judges: por mención G2 IC", "0.47", J(JC, "aplicacion/por_mencion/G2/total/ic95_bootstrap_pares/0"), "idem", "0.47"),
    ("T3.m2hi", "Tabla judges: por mención G2 IC", "0.83", J(JC, "aplicacion/por_mencion/G2/total/ic95_bootstrap_pares/1"), "idem", "0.83"),
    ("T3.thl", "Tabla judges: por turno HL", "0.058", J(JC, "aplicacion/por_turno_valido/total/HL_G1_menos_G2"), "idem", "0.058"),
    ("T3.tlo", "Tabla judges: por turno IC", "0.000", J(JC, "aplicacion/por_turno_valido/total/HL_ic95/0"), "idem", "0.000"),
    ("T3.thi", "Tabla judges: por turno IC", "0.123", J(JC, "aplicacion/por_turno_valido/total/HL_ic95/1"), "idem", "0.123"),
    ("T3.tp", "Tabla judges: por turno p", "0.046", J(JC, "aplicacion/por_turno_valido/total/p_bilateral"), "idem", "0.046"),
    ("T3.n1365", "Tabla judges: oraciones", "1365", J(JC, "muestra/oraciones"), "d40 muestra", "1 ?365|1\\.365"),
    ("T3.aw1", "Tabla judges: auditoría erróneo G1", "0.25", J(AU, "auditoria/por_brazo/G1/P1_no/p"), "d39_d41 auditoría", "0.25"),
    ("T3.aw1lo", "Tabla judges: auditoría IC G1", "0.10", J(AU, "auditoria/por_brazo/G1/P1_no/ic95_wilson/0"), "idem", "0.10"),
    ("T3.aw1hi", "Tabla judges: auditoría IC G1", "0.49", J(AU, "auditoria/por_brazo/G1/P1_no/ic95_wilson/1"), "idem", "0.49"),
    ("T3.aw2", "Tabla judges: auditoría erróneo G2", "0.19", J(AU, "auditoria/por_brazo/G2/P1_no/p"), "idem", "0.19"),
    ("T3.aw2lo", "Tabla judges: auditoría IC G2", "0.07", J(AU, "auditoria/por_brazo/G2/P1_no/ic95_wilson/0"), "idem", "0.07"),
    ("T3.aw2hi", "Tabla judges: auditoría IC G2", "0.43", J(AU, "auditoria/por_brazo/G2/P1_no/ic95_wilson/1"), "idem", "0.43"),
    ("T3.ad1", "Tabla judges: dudoso G1", "0.44", J(AU, "auditoria/por_brazo/G1/P1_no_o_dudoso/p") - J(AU, "auditoria/por_brazo/G1/P1_no/p"), "(no o dudoso) − no", "0.44"),
    ("T3.ad2", "Tabla judges: dudoso G2", "0.25", J(AU, "auditoria/por_brazo/G2/P1_no_o_dudoso/p") - J(AU, "auditoria/por_brazo/G2/P1_no/p"), "idem", "0.25"),
    ("R.aud4", "Resultados: erróneos G1 (de 16)", "4", J(AU, "auditoria/por_brazo/G1/P1_no/k"), "d39_d41 auditoría", "4 de (los )?16"),
    ("R.aud3", "Resultados: erróneos G2 (de 16)", "3", J(AU, "auditoria/por_brazo/G2/P1_no/k"), "idem", "3 de (los )?16"),
    ("R.exhl", "Resultados: excluyendo erróneos HL", "0.015", J(AU, "I4/excluye_P1_no/incondicional_27_pares/HL_G1_menos_G2"), "d39_d41 excluye_P1_no", "0.015"),
    ("R.exlo", "Resultados: excluyendo erróneos IC", "-0.007", J(AU, "I4/excluye_P1_no/incondicional_27_pares/HL_ic95/0"), "idem", "0.007"),
    ("R.exhi", "Resultados: excluyendo erróneos IC", "0.034", J(AU, "I4/excluye_P1_no/incondicional_27_pares/HL_ic95/1"), "idem", "0.034"),
    ("R.exp", "Resultados: excluyendo erróneos p", "0.26", J(AU, "I4/excluye_P1_no/incondicional_27_pares/p_bilateral"), "idem", "0.26"),
    ("R.err1", "Resultados: estado erróneo G1 (lote D)", "0.25", J(DA, EN + "/G1/estado_erroneo/p"), "d42 extractor/narrador", "0.25"),
    ("R.err2", "Resultados: estado erróneo G2 (lote D)", "0.48", J(DA, EN + "/G2/estado_erroneo/p"), "idem", "0.48"),
    ("R.nar1", "Resultados: contradice dado correcto G1", "0.93", J(DA, EN + "/G1/contradiccion_dado_estado_correcto/p"), "idem", "0.93"),
    ("R.nar2", "Resultados: contradice dado correcto G2", "0.88", J(DA, EN + "/G2/contradiccion_dado_estado_correcto/p"), "idem", "0.88"),
    ("R.ctx", "Resultados/Discusión: estado en contexto G2", "94", 100 * J("articulo_v5a/d31_i4_estado_presencia.json", "presencia_prompt/G2/proporcion_presente_mismo_estado"), "d31 presencia", "94 ?%"),
    ("L.ok1", "Limitaciones: estado correcto G1", "0.70", J(DA, EN + "/G1/estado_correcto/p"), "d42 extractor/narrador", "0.70|0.7\\b"),
    ("L.ok2", "Limitaciones: estado correcto G2", "0.45", J(DA, EN + "/G2/estado_correcto/p"), "idem", "0.45"),
    ("C.l1", "Costo: llamadas lado GM G1", "2.86", J(RA, "costo/llamadas_ladodm/mediana_G1"), "resultados_articulo costo", "2.86"),
    ("C.l2", "Costo: llamadas lado GM G2", "1.00", J(RA, "costo/llamadas_ladodm/mediana_G2"), "idem", "1.00|1.0\\b"),
    ("C.s1", "Costo: segundos GM G1", "28.5", J(RA, "costo/seg_dm/mediana_G1"), "idem", "28.5"),
    ("C.s2", "Costo: segundos GM G2", "10.8", J(RA, "costo/seg_dm/mediana_G2"), "idem", "10.8"),
    ("C.lt1", "Costo: llamadas sistema G1", "4.86", C["lt1"], "costo_arquitectura.csv, mediana", "4.86"),
    ("C.lt2", "Costo: llamadas sistema G2", "3.00", C["lt2"], "idem", "3.00|3.0\\b"),
    ("C.ltr", "Costo: razón llamadas sistema", "1.62", C["lt1"] / C["lt2"], "cociente de medianas", "1.62"),
    ("C.st1", "Costo: segundos sistema G1", "36.8", C["st1"], "idem", "36.8"),
    ("C.st2", "Costo: segundos sistema G2", "20.2", C["st2"], "idem", "20.2"),
    ("C.str", "Costo: razón segundos sistema", "1.82", C["st1"] / C["st2"], "cociente de medianas", "1.82"),
    ("C.dir", "Costo: pares en la misma dirección", "21", C["mismo"], "conteo por par", None),
    ("Q2.p5g2", "RQ2: Page MTLD G2", "0.47", J(CD, "I5/page_G2/p"), "complemento_degradacion", "0.47"),
    ("Q2.p7g2", "RQ2: Page distinct-2 G2", "0.22", J(CD, "I7/page_G2/p"), "idem", "0.22"),
    ("Q2.b1", "RQ2: MTLD G1 bloque 1", "109.7", J(CD, "I5/page_G1/medianas_bloque/0"), "idem", "109.7"),
    ("Q2.b7", "RQ2: MTLD G1 bloque 7", "108.5", J(CD, "I5/page_G1/medianas_bloque/6"), "idem", "108.5"),
    ("Q2.p5g1", "RQ2: Page MTLD G1", "0.017", J(CD, "I5/page_G1/p"), "idem", "0.017"),
    ("Q2.p7g1", "RQ2: Page distinct-2 G1", "0.09", J(CD, "I7/page_G1/p"), "idem", "0.09"),
    ("Q2.pos", "RQ2: pendientes positivas", "14", J(CD, "I5/pendiente_diferencia_G1_menos_G2/pendientes_positivas"), "idem", "14"),
    ("Q2.neg", "RQ2: pendientes negativas", "13", J(CD, "I5/pendiente_diferencia_G1_menos_G2/pendientes_negativas"), "idem", "13"),
    ("Q4.n13", "RQ4: especificaciones", "13", FO[0], "forest_valores.txt", None),
    ("Q4.n12", "RQ4: apuntan a más en G1", "12", FO[1], "idem", None),
    ("Q4.n5", "RQ4: excluyen cero", "5", FO[2], "idem", None),
    ("Q4.ead", "Tabla pitfalls (c): EAD por campaña HL", "-0.050", J("articulo_v5a/d36_ead.json", "original/EAD2_por_campana/HL_G1_menos_G2"), "d36_ead", "0.050|0.05\\b"),
    ("Q4.eadlo", "Tabla pitfalls (c): EAD IC 95%", "-0.057", J("articulo_v5a/d36_ead.json", "original/EAD2_por_campana/HL_ic95/0"), "d36_ead HL_ic95", "0.056|0.057"),
    ("Q4.eadhi", "Tabla pitfalls (c): EAD IC 95%", "-0.044", J("articulo_v5a/d36_ead.json", "original/EAD2_por_campana/HL_ic95/1"), "d36_ead HL_ic95", "0.045|0.044"),
    ("Q4.g1", "Tabla pitfalls (d): marcadas dado par G1", "0.30", 409 / 1377, "registro D?: 409/1377 (i9_por_tipo)", "0.30|0.3\\b"),
    ("Q4.g2", "Tabla pitfalls (d): marcadas dado par G2", "0.27", 858 / 3208, "registro: 858/3208", "0.27"),
    ("Q4.i9", "Tabla pitfalls (d): I9 HL", "-0.096", J(RA, "exploratorio/I9/HL_G1_menos_G2"), "resultados_articulo I9", "0.096"),
    ("Q4.i9lo", "Tabla pitfalls (d): I9 IC", "-0.129", J(RA, "exploratorio/I9/HL_ic95/0"), "idem", "0.129"),
    ("Q4.i9hi", "Tabla pitfalls (d): I9 IC", "-0.064", J(RA, "exploratorio/I9/HL_ic95/1"), "idem", "0.064"),
    ("Q4.sp", "Tabla pitfalls (e): precisión sintética", "0.99", J("nli_v5/validacion/resultados.json", "I4|principal/prueba/precision"), "nli_v5 validación (prueba)", "0.99"),
    ("Q4.sr", "Tabla pitfalls (e): recall sintético", "0.93", J("nli_v5/validacion/resultados.json", "I4|principal/prueba/exhaustividad"), "idem", "0.93"),
    ("M.fleiss", "Medición: κ Fleiss voluntarios", "0.29", J(DA, "3_ic_kappa/fleiss_lote_C/C1|q2/kappa_fleiss"), "d42 Fleiss C1 q2", "0.29"),
    ("M.dz", "Análisis: d_z detectable", "0.95", J(RA, "familias/longitudinal/mde_dz"), "resultados_articulo mde_dz", "0.95"),
    ("Ctl.npc1", "Tabla control: PNJ G1", "109", J("articulo_v5a/d36_reversiones_estado.json", "totales/G1/npcs"), "d36_reversiones", "109"),
    ("Ctl.npc2", "Tabla control: PNJ G2", "242", J("articulo_v5a/d36_reversiones_estado.json", "totales/G2/npcs"), "idem", "242"),
    ("Ctl.pres", "Tabla control: palabras de presión", "32", J("articulo_v5a/d36_i4_sin_presion.json", "palabras_por_turno/G1_presion"), "d36_i4_sin_presion", "32"),
    ("Ctl.pal", "Tabla control: palabras por turno G1", "158", J("articulo_v5a/d36_i4_densidad.json", "longitud/palabras_turno_mediana/G1"), "d36_i4_densidad", "158"),
]


def tesis_texto(p):
    d = docx.Document(p)
    return "\n".join("".join(x.text or "" for x in el.iter(qn("w:t"))) for el in d.element.body.iter() if el.tag == qn("w:p"))


def main():
    tex = "\n".join(f.read_text(encoding="utf-8") for f in sorted(ART.glob("main_v*.tex")) + sorted((ART / "partes").glob("*.tex")))
    tesis = tesis_texto(sys.argv[1])
    filas = []
    for cid, sec, art, fuente, cual, pat in CLAIMS:
        num = art.lstrip("<")
        dec = len(num.split(".")[1]) if "." in num else 0
        if art.startswith("<"):
            ok_f = fuente < float(num)
        else:
            ok_f = abs(round(fuente, dec) - float(num)) < 1e-9
        en_art = (num.lstrip("-") in tex.replace("\\,", ""))
        if pat is None:
            est_t = "n/a"
        else:
            pats = [p.replace(".", "[.,]") for p in pat.split("|")]
            est_t = "sí" if any(re.search(r"(?<![\d.,])" + p + r"(?![\d])", tesis) for p in pats) else "no"
        estado = "OK" if ok_f and en_art and est_t in ("sí", "n/a") else ("discrepa" if not ok_f or not en_art else "falta en tesis")
        filas.append((cid, sec, art, f"{fuente:.6g}" if isinstance(fuente, float) else str(fuente), cual, est_t, estado))
    out = ["| id | cifra | artículo | fuente (sin redondear) | de dónde | en tesis | estado |", "|---|---|---|---|---|---|---|"]
    out += [f"| {a} | {b} | {c} | {d} | {e} | {f} | {g} |" for a, b, c, d, e, f, g in filas]
    texto = "\n".join(out)
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(texto + "\n", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    from collections import Counter
    print(Counter(f[-1] for f in filas))
    for f in filas:
        if f[-1] != "OK":
            print(" | ".join(f))


if __name__ == "__main__":
    main()
