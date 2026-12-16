"""
Análisis multiverso del plan v5 (§6; Steegen, Tuerlinckx, Gelman y Vanpaemel, 2016, Perspectives on Psychological
Science, 11(5), 702-712, doi:10.1177/1745691616658637). Descriptivo: NO decide ninguna hipótesis; muestra si la
conclusión de cada instrumento depende de las decisiones de medición.

Para cada variante se calculan, con las MISMAS funciones del análisis confirmatorio congelado
(analisis_confirmatorio_v5.comparar / degradar, estadistica_v5), la comparación G1 frente a G2 (Wilcoxon exacto
unilateral a favor de G1, Hodges-Lehmann, r biserial) y la degradación de G2 (Page). Sin Holm: cada fila es una
especificación, no una prueba de la familia. La fila marcada «principal» es la del análisis confirmatorio.

Variantes (§6 y desviaciones D6, D8, D9, D13):
  I3  : modelo {XLM-R (principal, D6), mDeBERTa} × τ {0.5, 0.7, 0.9} × unidad {turno (principal), oración (D8)}
  I4  : modelo {mDeBERTa (principal), XLM-R} × τ {0.5, 0.7, 0.8 (principal, calibrado), 0.9} × unidad {turno, oración}
  I5  : MTLD (una sola especificación)
  I6  : MATTR W = 500 (anexo, D9) y W = 50
  I7  : turnos con ≥ 100 palabras (principal) y todos los turnos
  I8  : persona2 v2b (literal), v3b, v4.1, v4.2 y v4.3 (principal, D13)
  I1, I2: juez Qwen3-30B (principal) y gpt-oss-20b, cuando existan sus valores
Salida: datos/datos_v2/v5_resultados/multiverso_v5.{csv,md}; valores intermedios en datos/datos_v2/v5_valores/multiverso/.
Candado: como el multiverso muestra valores p de G1 frente a G2, se niega a calcularlos mientras quede algún
instrumento «pendiente» en estatus_instrumentos_v5.json (igual que el análisis confirmatorio). Con --solo-valores
genera los valores de las variantes sin ninguna prueba.
Uso: PYTHONUTF8=1 <venv>/python experimento/scripts/reporte_v2/multiverso_v5.py [--solo-valores]
"""
import csv, json, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import preparar_valores_v5 as PV         # noqa: E402
import analisis_confirmatorio_v5 as AC   # noqa: E402

RAIZ = AQUI.parents[2]
D = RAIZ / "datos" / "datos_v2"
MV = D / "v5_valores" / "multiverso"
SALIDA = D / "v5_resultados"
MEJOR = {"I3": "menor", "I4": "menor", "I5": "mayor", "I6": "mayor", "I7": "mayor", "I8": "menor", "I1": "mayor", "I2": "mayor"}


def generar():
    """Escribe los valores de cada variante con las funciones congeladas de preparar_valores_v5 (sin pruebas)."""
    MV.mkdir(parents=True, exist_ok=True)
    PV.SALIDA = MV
    var = []
    for inst, modelos, taus, tau_p, mod_p in (("I3", ("secundario", "principal"), (0.5, 0.7, 0.9), 0.5, "secundario"),
                                              ("I4", ("principal", "secundario"), (0.5, 0.7, 0.8, 0.9), 0.8, "principal")):
        for m in modelos:
            for t in taus:
                nombre = f"{inst}__{'xlmr' if m == 'secundario' else 'mdeberta'}_t{t}"
                PV.nli(nombre, f"{inst}_{m}", t)
                for unidad, suf in (("turno", ""), ("oracion", "_oracion")):
                    var.append((inst, nombre + suf, f"{'XLM-R' if m == 'secundario' else 'mDeBERTa'}, τ = {t}, por {unidad}",
                                m == mod_p and t == tau_p and unidad == "turno"))
    PV.qn1()
    var += [("I5", "I5", "MTLD", True), ("I6", "I6_anexo", "MATTR W = 500 (anexo)", False),
            ("I6", "I6_w50_exploratorio", "MATTR W = 50", False), ("I7", "I7", "distinct-2, turnos ≥ 100 palabras", True),
            ("I7", "I7_todos_multiverso", "distinct-2, todos los turnos", False)]
    for etiqueta, carpeta, principal in (("v2b (literal)", "persona2", False), ("v3b", "persona2_v3b", False),
                                         ("v4.1", "persona2_v4", False), ("v4.2", "persona2_v42", False),
                                         ("v4.3", "persona2_v43", True)):
        nombre = f"I8__{carpeta}"
        PV.persona2(nombre, carpeta)
        var.append(("I8", nombre, f"persona2 {etiqueta}", principal))
    for inst in ("I1", "I2"):
        for juez, principal in (("qwen3", True), ("gptoss", False)):
            if (MV / f"{inst}__{juez}.csv").exists():
                var.append((inst, f"{inst}__{juez}", f"juez {juez}", principal))
    return var


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    var = generar()
    print(f"{len(var)} especificaciones generadas en {MV}")
    if "--solo-valores" in sys.argv:
        return
    est = json.loads(AC.ESTATUS.read_text(encoding="utf-8"))
    pend = [k for k, v in est.items() if not k.startswith("_") and v["estatus"] == "pendiente"]
    if pend:
        sys.exit(f"Instrumentos pendientes de validación: {pend}. El multiverso no calcula pruebas hasta cerrarlos.")
    filas = []
    for inst, nombre, desc, principal in var:
        d = AC.leer(MV, nombre)
        c = AC.comparar(d, MEJOR[inst])
        g = AC.degradar(d, MEJOR[inst])
        filas.append({"instrumento": inst, "variante": desc, "principal": "sí" if principal else "",
                      "pares": c["n_pares"], "mediana_G1": c["mediana_G1"], "mediana_G2": c["mediana_G2"],
                      "HL_G1_menos_G2": c["HL_G1_menos_G2"], "r_a_favor_G1": c["r_biserial_favor_G1"], "magnitud": c["magnitud"],
                      "p_a_favor_G1": c["p_favor_G1"], "p_en_contra": c["p_contra"],
                      "page_campanas": g["n_campanas"], "page_p_degradacion_G2": g.get("p")})
    SALIDA.mkdir(parents=True, exist_ok=True)
    with open(SALIDA / "multiverso_v5.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    L = ["# Multiverso v5 (descriptivo; no decide hipótesis)", "",
         "Cada fila es una especificación. «p a favor» es el Wilcoxon unilateral a favor de G1 y «p en contra» el contrario, sin Holm.", "",
         "| Instr. | Variante | Principal | Pares | Mediana G1 | Mediana G2 | HL G1−G2 | r (a favor de G1) | Magnitud | p a favor | p en contra | Page G2 (p) |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    f4 = lambda x: "—" if x is None else f"{x:.4g}"  # noqa: E731
    for r in filas:
        L.append(f"| {r['instrumento']} | {r['variante']} | {r['principal']} | {r['pares']} | {f4(r['mediana_G1'])} | {f4(r['mediana_G2'])} | "
                 f"{f4(r['HL_G1_menos_G2'])} | {r['r_a_favor_G1']:.3f} | {r['magnitud']} | {f4(r['p_a_favor_G1'])} | {f4(r['p_en_contra'])} | {f4(r['page_p_degradacion_G2'])} |")
    L += ["", "## Resumen por instrumento", "",
          "| Instr. | Especificaciones | Con p a favor < .05 | Con p en contra < .05 | Mismo signo de r que la principal |", "|---|---|---|---|---|"]
    for inst in dict.fromkeys(r["instrumento"] for r in filas):
        sub = [r for r in filas if r["instrumento"] == inst]
        pr = next((r for r in sub if r["principal"]), None)
        mismo = sum(1 for r in sub if pr and (r["r_a_favor_G1"] > 0) == (pr["r_a_favor_G1"] > 0))
        L.append(f"| {inst} | {len(sub)} | {sum(r['p_a_favor_G1'] < .05 for r in sub)} | {sum(r['p_en_contra'] < .05 for r in sub)} | {mismo if pr else '—'} |")
    (SALIDA / "multiverso_v5.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{len(filas)} especificaciones; informe en {SALIDA / 'multiverso_v5.md'} (no se imprime aquí)")


if __name__ == "__main__":
    main()
