"""
Evidencia externa de los modelos NLI de I3 e I4 en español nativo (plan v5, §1, aspecto externo de Messick).
Datos: esXNLI (Artetxe, Labaka y Agirre, 2020), 2 490 pares anotados originalmente en español,
repositorio github.com/artetxem/esxnli, commit b03a5a4d4db700deaa7dd6cf5d4d2d179696905c,
esxnli.tsv SHA-256 e5a4ac15738511c8d021f66046234482bf57013b861ae536a86d08bef4ac3ffd (se verifica al cargar).
Reporta: exactitud de 3 clases (argmax) y, como el instrumento solo usa la clase contradicción, precisión y
exhaustividad de «contradicción frente al resto» a τ = 0.5, 0.6, 0.7, 0.8, 0.9, con intervalos de Wilson.
Salida: datos/datos_v2/nli_v5/esxnli/resultados.json
"""
import csv, hashlib, json, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "instrumentos"))
sys.path.insert(0, str(AQUI))
import nli_v5                            # noqa: E402
from validar_nli_v5 import wilson        # noqa: E402

RAIZ = AQUI.parents[2]
TSV = RAIZ / "datos" / "externos" / "esxnli" / "esxnli.tsv"
SHA = "e5a4ac15738511c8d021f66046234482bf57013b861ae536a86d08bef4ac3ffd"


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    assert hashlib.sha256(TSV.read_bytes()).hexdigest() == SHA, "esxnli.tsv no coincide con el SHA-256 registrado"
    filas = [r for r in csv.DictReader(open(TSV, encoding="utf-8"), delimiter="\t") if r["language"] == "es"]
    assert len(filas) == 2490
    res = {"n": len(filas), "commit": "b03a5a4d4db700deaa7dd6cf5d4d2d179696905c"}
    import torch
    for cual in ("principal", "secundario"):
        m = nli_v5.NLI(cual)
        etiquetas = {int(k): v.lower() for k, v in m.mod.config.id2label.items()}
        pred, pc = [], []
        with torch.inference_mode():
            for i in range(0, len(filas), m.lote):
                b = filas[i:i + m.lote]
                enc = m.tok([r["sentence1"] for r in b], [r["sentence2"] for r in b], return_tensors="pt",
                            padding=True, truncation=True, max_length=256)
                pr = torch.softmax(m.mod(**enc).logits, -1)
                pred += [etiquetas[int(j)] for j in pr.argmax(-1)]
                pc += pr[:, m.i_contra].tolist()
        oro = [r["gold_label"] for r in filas]
        acc = sum(a == b for a, b in zip(pred, oro)) / len(oro)
        umbrales = {}
        for tau in (0.5, 0.6, 0.7, 0.8, 0.9):
            tp = sum(p >= tau and g == "contradiction" for p, g in zip(pc, oro))
            fp = sum(p >= tau and g != "contradiction" for p, g in zip(pc, oro))
            fn = sum(p < tau and g == "contradiction" for p, g in zip(pc, oro))
            fp_neutral = sum(p >= tau and g == "neutral" for p, g in zip(pc, oro))
            umbrales[str(tau)] = {"precision": tp / (tp + fp), "precision_wilson": wilson(tp, tp + fp),
                                  "exhaustividad": tp / (tp + fn), "exhaustividad_wilson": wilson(tp, tp + fn),
                                  "falsos_positivos_neutral": fp_neutral, "falsos_positivos_total": fp}
        res[cual] = {"modelo": m.id, "exactitud_3_clases": acc, "contradiccion": umbrales}
        print(f"{cual} ({m.id}): exactitud {acc:.3f}")
        for tau, u in umbrales.items():
            print(f"   τ={tau}: P={u['precision']:.3f} R={u['exhaustividad']:.3f}  FP neutral {u['falsos_positivos_neutral']}/{u['falsos_positivos_total']}")
    out = RAIZ / "datos" / "datos_v2" / "nli_v5" / "esxnli"
    out.mkdir(parents=True, exist_ok=True)
    (out / "resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
