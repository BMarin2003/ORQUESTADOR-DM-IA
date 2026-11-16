"""
Construye experimento/scripts/instrumentos/lexicon_persona2_v43.json a partir del léxico congelado (lexicon_persona2.json,
que NO se modifica) con los cambios de D13. Cada cambio lleva su fuente:
  ESPEC  = la especificación ya aprobada de v4.1/v4.2 (persona2_v4_reglas_dnd.md y recalcular_persona2_v42.py):
           la lista ACTITUDINAL (cognición que sí cuenta) y la expresión ACTITUD_EMO (emociones hacia agentes, OCC).
           Esos verbos estaban en «red_amplia», que no genera hallazgos primarios, así que la regla nunca se aplicaba.
  MCR    = Multilingual Central Repository 3.0 (Gonzalez-Agirre, Laparra y Rigau, 2012), WordNet en español distribuido
           en omw-data (github.com/omwn/omw-data, commit 406bf83b3c507a3d1f26e88252d5d66893fd36bf, wns/mcr/wn-data-spa.tab,
           SHA-256 en LEXICO_MCR_SHA). Synsets de «decidir» 00697589-v y de «elegir/optar» 00679389-v; se excluyen los lemas
           que MCR registra también en un synset de cognición (determinar: 00918872-v, «averiguar») o que ya tienen otra
           categoría primaria en el léxico (concluir: COGNICION).
Uso: python construir_lexico_v43.py
"""
import hashlib, json
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ORIGEN = AQUI / "lexicon_persona2.json"
DESTINO = AQUI / "lexicon_persona2_v43.json"
LEXICO_MCR_SHA = "0ec37ce94ee2acc63ad6b120e1051f9841d172778cc24adc0023fb8dccf0a7cd"

CAMBIOS = [
    # (categoría destino, entrada, quitar de red_amplia, fuente)
    ("COGNICION", "confiar:confí", "confiar", "ESPEC: ACTITUDINAL"),
    ("COGNICION", "desconfiar:desconfí", "desconfiar", "ESPEC: ACTITUDINAL"),
    ("COGNICION", "arrepentir:arrepient:arrepint@te", "arrepentir", "ESPEC: ACTITUDINAL"),
    ("COGNICION", "renegar:renieg", None, "ESPEC: ACTITUDINAL"),
    ("EMOCION", "amar", "amar", "ESPEC: ACTITUD_EMO (amas)"),
    ("EMOCION", "detestar", "detestar", "ESPEC: ACTITUD_EMO (detestas)"),
    ("EMOCION", "despreciar", "despreciar", "ESPEC: ACTITUD_EMO (desprecias)"),
    ("EMOCION", "admirar", "admirar", "ESPEC: ACTITUD_EMO (admiras)"),
    ("EMOCION", "reprochar", None, "ESPEC: ACTITUD_EMO (reprochas)"),
    ("EMOCION", "agradecer", "agradecer", "ESPEC: ACTITUD_EMO (agradecid*, gratitud: OCC)"),
    ("VOLICION", "decantar@te", None, "MCR 00679389-v"),
    ("VOLICION", "escoger:escog:escog", None, "MCR 00679389-v"),
    ("VOLICION", "seleccionar", None, "MCR 00679389-v"),
    ("VOLICION", "triar", None, "MCR 00679389-v"),
]


def lema(x):
    return (x if isinstance(x, str) else x["lema"]).split("@")[0].split(":")[0]


def main():
    lex = json.loads(ORIGEN.read_text(encoding="utf-8"))
    ya = {lema(x): c for c, v in lex["verbos"].items() for x in v}
    registro = []
    for cat, entrada, quitar, fuente in CAMBIOS:
        l = lema(entrada)
        assert l not in ya, f"{l} ya está en {ya.get(l)}"
        if quitar:
            antes = len(lex["red_amplia"])
            lex["red_amplia"] = [x for x in lex["red_amplia"] if lema(x) != quitar]
            assert len(lex["red_amplia"]) == antes - 1, quitar
        lex["verbos"][cat].append(entrada)
        registro.append({"categoria": cat, "entrada": entrada, "sale_de_red_amplia": bool(quitar), "fuente": fuente})
    lex["_fuentes"]["v43"] = ("persona2 v4.3 (D13, 06/11/2026): cambios de construir_lexico_v43.py sobre el léxico congelado; "
                              "fuentes: especificación v4.1/v4.2 (ESPEC) y MCR 3.0 (Gonzalez-Agirre et al., 2012).")
    lex["_cambios_v43"] = registro
    DESTINO.write_text(json.dumps(lex, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(registro), "cambios |", hashlib.sha256(DESTINO.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
