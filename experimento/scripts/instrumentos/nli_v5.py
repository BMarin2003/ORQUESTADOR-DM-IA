"""
Puntuación de contradicción por NLI (instrumentos I3 e I4, plan v5). Welleck et al. (2019), §4, Ec. 1: la puntuación
de una oración es la máxima probabilidad softmax de la clase «contradicción» sobre las premisas aplicables (0 si no hay).
Modelo y commit fijados; CPU, FP32; la etiqueta se toma de config.id2label (no por posición).
"""
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

MODELOS = {
    "principal": ("MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7", "b5113eb38ab63efdd7f280f8c144ea8b13f978ce"),
    "secundario": ("joeddav/xlm-roberta-large-xnli", "b227ee8435ceadfa86dc1368a34254e2838bf242"),
}


class NLI:
    def __init__(self, cual="principal", hilos=8, lote=32):
        repo, rev = MODELOS[cual]
        torch.set_num_threads(hilos)
        torch.use_deterministic_algorithms(True)
        self.tok = AutoTokenizer.from_pretrained(repo, revision=rev)
        self.mod = AutoModelForSequenceClassification.from_pretrained(repo, revision=rev, torch_dtype=torch.float32).eval()
        etiquetas = {v.lower(): int(k) for k, v in self.mod.config.id2label.items()}
        self.i_contra = etiquetas["contradiction"]
        self.lote = lote
        self.id = f"{repo}@{rev}"

    @torch.inference_mode()
    def p_contradiccion(self, pares):
        """pares: [(premisa, hipótesis)] -> [P(contradicción)]"""
        out = []
        for i in range(0, len(pares), self.lote):
            b = pares[i:i + self.lote]
            enc = self.tok([p for p, _ in b], [h for _, h in b], return_tensors="pt", padding=True, truncation=True, max_length=256)
            out.extend(torch.softmax(self.mod(**enc).logits, -1)[:, self.i_contra].tolist())
        return out
