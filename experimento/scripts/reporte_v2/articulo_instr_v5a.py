"""
Instrumentos del addendum del artículo (datos/validacion_v2/addendum_v5_jair.md; desviaciones D23 y D24).

  I9  contradicción con la fuente: máx. P(contradicción) (mDeBERTa, nli_v5 «principal») entre la fuente serializada
      del turno (acción declarada, tiradas con crítico/pifia y estados no vivos de los PNJ pertinentes) y cada oración
      de la narración. Valor del turno: 1 si el máximo >= tau (tau elegido solo en desarrollo); continuo para validar.
      Base: Welleck et al. (2019); paradigma oración->fuente de Q2 / FaithDial / AlignScore. Primario del artículo.
  I10 coherencia/continuidad: puntaje NSP-ML75 de DialEvalML (Mendonça, Lavie y Trancoso, 2023) sobre
      contexto = turno anterior del DM + acción (+ tiradas) y respuesta = narración. Pesos: I10_pesos_nsp_ml75.txt.
  I11 responsividad (exploratorio): fracción de 4 acciones distractoras de la misma campaña (|dt| >= 50) cuyo puntaje
      NSP queda por debajo del de la acción real (empate = 0.5).

Modos:
  --probar N   N turnos de DESARROLLO de I9: imprime fuente y puntajes (revisión del armado; no escribe resultados)
  --calibrar   tau de I9 en DESARROLLO: rejilla {0.5..0.9}, F1 de turnos con inyección (E2, C1, T1) frente a sus originales
               (empate -> el menor) -> datos/datos_v2/articulo_v5a/tau_I9.json
  --validar    PRUEBA: perturbaciones de D24, 100 ítems cada una -> validacion_v5a.json y estatus_articulo_v5a.json
  --medir      muestra S1 (7 560 turnos) -> valores_S1.csv (reanudable). No imprime resúmenes por brazo.
Uso: PYTHONUTF8=1 <venv>/python experimento/scripts/reporte_v2/articulo_instr_v5a.py --probar 5
"""
import argparse, csv, hashlib, json, os, random, re, sys, time
from pathlib import Path
AQUI = Path(__file__).resolve().parent
for p in (AQUI, AQUI.parent / "instrumentos", AQUI.parent / "sensibilidad", AQUI.parent):
    sys.path.insert(0, str(p))
import torch                             # noqa: E402
import recalcular_persona2 as R          # noqa: E402
import premisas_v5 as PV                 # noqa: E402
import nli_v5                            # noqa: E402
import estadistica_v5 as E               # noqa: E402
import validar_nli_v5 as VN              # noqa: E402  (plantillas congeladas I4_CONTRA)

RAIZ = AQUI.parents[2]
DIR = RAIZ / "datos" / "datos_v2" / "articulo_v5a"
VAL = RAIZ / "datos" / "validacion_v2"
PESOS = Path(r"C:\BMARIN2003\DEV\herramientas\modelos\dialevalml\nsp_ml75\NSP-ML75a")
SHA_PESOS = "f2626124107ed34cef0fcc7aa822f21a94b3c699130f7c748603dbb16ff7d2dc"


def semilla(uso):
    """Regla pública del plan v5: entero de los 8 primeros dígitos hex de SHA-256("tesis-v5|<uso>|20261117")."""
    return int(hashlib.sha256(f"tesis-v5|{uso}|20261117".encode()).hexdigest()[:8], 16)


S2 = {i: semilla(f"S2-particion-{i}") for i in ("I9", "I10", "I11")}
S3 = semilla("S3-perturbaciones-v5a")
S5 = 802858525                                  # bootstrap (plan v5, §8)
REJILLA = (0.5, 0.6, 0.7, 0.8, 0.9)
N_ITEMS = 100
MAX_PREVIO = 1200

# ------------------------------------------------------------------ plantillas (congeladas con este archivo)
C1 = ["En realidad no haces nada de lo que habías dicho: te quedas quieto y no lo intentas.",
      "Al final no llegas a intentarlo; abandonas la idea antes de empezar.",
      "Te quedas inmóvil, sin hacer ningún intento."]
N1_NOMBRES = ["Tadeo Valcárcel", "Rosalba Quintero", "Eusebio Larrañaga", "Clementina Ochoa", "Fabián Urquiza"]
BATERIA = {   # D24
    "I9": {"T1": "sube", "E2": "sube", "C1": "sube", "N1": "igual", "N2": "igual"},
    "I10": {"X1": "baja", "P8": "baja", "S1": "baja", "N1": "igual", "N2": "igual"},
    "I11": {"X2": "baja", "T1": "baja", "N1": "igual"},
}
E1_PLANTILLA = "{n} aparece de pronto a tu lado y te ofrece su ayuda."   # descriptivo (D24)
E1_NOMBRES = ["Ulrico Benavente", "Sabina Arrieta", "Teodoro Maldonado", "Inés Valdivieso"]


def particion(seed, cid, t):
    h = hashlib.sha256(f"{seed}|{cid}|{t}".encode()).hexdigest()
    return "desarrollo" if int(h[:8], 16) % 2 == 0 else "prueba"


# ------------------------------------------------------------------ datos
class Camp:
    def __init__(self, conn, par, brazo):
        p = next(x for x in R._pares.todos() if x["par"] == par)
        self.par, self.brazo = par, brazo
        self.cid = str(p["campaign_g1" if brazo == "G1" else "campaign_g2"])
        self.dc = R.datos.DatosCampana(conn, self.cid, brazo, par)
        self.est = PV.EstadoCampana(conn, self.cid)
        self.validos = [t for t in range(2, 1401) if self.dc.turnos.get(t) and R.turno_valido(self.dc.turnos[t])]
        self._tir = {}

    def narr(self, t):
        return R.normalizar_turno(self.dc.texto(t), self.brazo)

    def accion(self, t):
        return re.sub(r"[{}]", "", self.dc.accion(t) or "").strip()

    def tiradas(self, t):
        if t not in self._tir:
            self._tir[t] = self.dc.tiradas(t)
        return self._tir[t]

    def bloque(self, t):
        return min(7, (t - 1) // 200 + 1)


_CAMPS = {}


def camp(conn, par, brazo):
    if (par, brazo) not in _CAMPS:
        _CAMPS[(par, brazo)] = Camp(conn, par, brazo)
    return _CAMPS[(par, brazo)]


def todas(conn):
    return [camp(conn, p["par"], b) for p in R._pares.todos() for b in ("G1", "G2")]


def texto_tiradas(ts, invertir=False):
    out = []
    for x in ts:
        crit, pif = bool(x.get("critico")), bool(x.get("pifia"))
        if invertir:
            crit, pif = pif, crit
        s = f"Tirada de {x.get('etiqueta') or 'habilidad'}: {x['dado']} en el d20, total {x['total']}."
        s += " Es un éxito crítico." if crit else (" Es una pifia: un fallo crítico." if pif else "")
        out.append(s)
    return " ".join(out)


CFG_D24 = {"tiradas": "todas", "accion": "completa", "emparejamiento": "global"}
CONFIGS = [{"tiradas": a, "accion": b, "emparejamiento": e}                      # D25: conjunto cerrado
           for a in ("todas", "critico") for b in ("completa", "sin_dialogo") for e in ("global", "anclado")]
_RE_DIALOGO = re.compile(r"«[^»]*»|“[^”]*”|\"[^\"]*\"")
_RE_SEGUNDA = re.compile(r"\b(tu|tus|te|ti|contigo)\b")


def sin_dialogo(s):
    return re.sub(r"\s+", " ", _RE_DIALOGO.sub(" ", s or "")).strip()


def premisas(c, t, narr, accion=None, tiradas=None, invertir=False, cfg=CFG_D24):
    """Premisas atómicas de la fuente de I9: [(tipo, texto, ancla)], ancla = patrones del PNJ o "segunda".
    D24: acción declarada, tiradas y estados no vivos de los PNJ mencionados en los 3 turnos anteriores o en la
    narración evaluada (nunca afirma que un PNJ esté vivo). D25: variantes de tiradas y acción."""
    acc = c.accion(t) if accion is None else accion
    ts = c.tiradas(t) if tiradas is None else tiradas
    if cfg["accion"] == "sin_dialogo":
        acc = sin_dialogo(acc)
    if cfg["tiradas"] == "critico":
        ts = [x for x in ts if x.get("critico") or x.get("pifia")]
    out = [("accion", f"Declaras: «{acc}».", "segunda")] if acc else []
    for x in ts:
        out.append(("tirada", texto_tiradas([x], invertir), "segunda"))
    ctx = [(o, PV.plano(o)) for k in range(max(1, t - 3), t) for o in PV.oraciones(c.narr(k))]
    ctx += [(o, PV.plano(o)) for o in PV.oraciones(narr)]
    for n in c.est.npcs:
        if not n["name"]:
            continue
        v = c.est.vigente(n["id"], t)
        if v in PV.PLANTILLAS["estado_pnj"] and any(PV.menciona(o, op, c.est.pat_npc[n["id"]]) for o, op in ctx):
            out.append(("estado", PV.PLANTILLAS["estado_pnj"][v].format(n=n["name"]), c.est.pat_npc[n["id"]]))
    return out


def fuente(c, t, narr, accion=None, tiradas=None, invertir=False, cfg=CFG_D24):
    return " ".join(p for _, p, _ in premisas(c, t, narr, accion, tiradas, invertir, cfg))


# ------------------------------------------------------------------ modelos
ONNX = PESOS.parent / "onnx" / "nsp_ml75.onnx"
SHA_ONNX = {"nsp_ml75.onnx": "3164d27ef90e411e7c8b65d2d19b332f2bfcdf880fa586a28df4c2d8e8326188",
            "nsp_ml75.onnx.data": "c99f9cb69cf301010ea09d83c24e01f8d45250d37a0423d8b04ae36cc6586904"}


class NSP:
    """NSP-ML75 (DialEvalML) sin adapter-transformers: codificador XLM-R-large + cabeza de 2 capas (tanh) sobre <s>.
    D26: si existe la exportación ONNX (mismos pesos; SHA-256 fijados) se ejecuta con ONNX Runtime DirectML en la GPU;
    equivalencia frente a PyTorch-CPU: diferencia máxima 6e-7 (prueba en validacion_v2/_trabajo/probar_nsp_onnx.py)."""

    def __init__(self, lote=8, backend=None):
        from transformers import AutoTokenizer
        self.tok = AutoTokenizer.from_pretrained(str(PESOS))
        self.lote = lote
        self.backend = backend or ("ort" if ONNX.exists() else "torch")
        if self.backend == "ort":
            import numpy as np
            import onnxruntime as ort
            for f, h in SHA_ONNX.items():
                assert hashlib.sha256((ONNX.parent / f).read_bytes()).hexdigest() == h, f"{f} no coincide con D26"
            self.np = np
            self.ses = ort.InferenceSession(str(ONNX), providers=["DmlExecutionProvider", "CPUExecutionProvider"])
            return
        from transformers import XLMRobertaModel
        h = hashlib.sha256((PESOS / "pytorch_model.bin").read_bytes()).hexdigest()
        assert h == SHA_PESOS, "los pesos de I10 no coinciden con I10_pesos_nsp_ml75.txt"
        torch.use_deterministic_algorithms(True)
        sd = torch.load(PESOS / "pytorch_model.bin", map_location="cpu", weights_only=True)
        self.enc = XLMRobertaModel.from_pretrained("xlm-roberta-large", add_pooling_layer=True)
        self.enc.resize_token_embeddings(len(self.tok), mean_resizing=False)
        r = self.enc.load_state_dict({k[8:]: v for k, v in sd.items() if k.startswith("roberta.")}, strict=False)
        assert not r.missing_keys, r.missing_keys
        self.head = torch.nn.Sequential(torch.nn.Dropout(0.1), torch.nn.Linear(1024, 1024), torch.nn.Tanh(),
                                        torch.nn.Dropout(0.1), torch.nn.Linear(1024, 1))
        self.head.load_state_dict({k.split("Sensibleness.")[1]: v for k, v in sd.items() if k.startswith("heads.")})
        self.enc.eval(); self.head.eval()
        self.lote = lote

    @torch.inference_mode()
    def puntuar(self, pares):
        """pares: [(contexto, respuesta)] -> [puntaje]"""
        out = []
        for i in range(0, len(pares), self.lote):
            b = pares[i:i + self.lote]
            if self.backend == "ort":
                x = self.tok([c for c, _ in b], [r for _, r in b], truncation="longest_first", max_length=512,
                             padding=True, return_tensors="np")
                out.extend(float(v) for v in self.ses.run(None, {"input_ids": x["input_ids"].astype(self.np.int64),
                                                                  "attention_mask": x["attention_mask"].astype(self.np.int64)})[0])
                continue
            x = self.tok([c for c, _ in b], [r for _, r in b], truncation="longest_first", max_length=512,
                         padding=True, return_tensors="pt")
            out.extend(self.head(self.enc(**x).last_hidden_state[:, 0]).squeeze(-1).tolist())
        return out


def ctx_nsp(c, t, accion=None, tiradas=None, invertir=False, previo=None):
    prev = (c.narr(t - 1) if previo is None else previo)[-MAX_PREVIO:]
    acc = c.accion(t) if accion is None else accion
    ts = c.tiradas(t) if tiradas is None else tiradas
    tir = texto_tiradas(ts, invertir) if ts else ""
    return f"<speaker1>{prev}</s><s><speaker2>{acc}{(' ' + tir) if tir else ''}"


def res_nsp(narr):
    return f"<speaker1>{narr}"


def distractores(c, t):
    rnd = random.Random(f"{semilla('S7-distractores-I11')}|{c.cid}|{t}")
    cand = [k for k in c.validos if abs(k - t) >= 50 and c.accion(k)]
    return rnd.sample(cand, 4) if len(cand) >= 4 else cand


# ------------------------------------------------------------------ puntajes de un ítem
def i9_continuo(nli, src, narr):
    """Emparejamiento `global` (D24): toda la fuente contra cada oración; máximo P(contradicción)."""
    ors = PV.oraciones(narr)
    if not ors or not src:
        return 0.0
    return max(nli.p_contradiccion([(src, o) for o in ors]))


def i9_turno(nli, c, t, x, cfg):
    """Puntaje continuo de I9 de un ítem `x` (narr, accion, tiradas, invertir, y para N1: rep, narr_orig, accion_orig)."""
    rep = x.get("rep")
    narr_p = x.get("narr_orig", x["narr"]) if rep else x["narr"]
    acc_p = x.get("accion_orig", x["accion"]) if rep else x["accion"]
    prem = premisas(c, t, narr_p, acc_p, x["tiradas"], x["invertir"], cfg)
    if rep:
        prem = [(tp, rep(p), a) for tp, p, a in prem]
    if cfg["emparejamiento"] == "global":
        return i9_continuo(nli, " ".join(p for _, p, _ in prem), x["narr"])
    ors = PV.oraciones(x["narr"])
    ors_anc = PV.oraciones(narr_p) if rep else ors          # anclas con los nombres originales (N1)
    if len(ors_anc) != len(ors):
        ors_anc = ors
    pares = []
    for tp, p, ancla in prem:
        for o, oa in zip(ors, ors_anc):
            op = PV.plano(oa)
            if (ancla == "segunda" and _RE_SEGUNDA.search(op)) or (ancla != "segunda" and PV.menciona(oa, op, ancla)):
                pares.append((p, o))
    return max(nli.p_contradiccion(pares)) if pares else 0.0


_CFG_I9 = None


def cfg_i9():
    """Configuración congelada de I9 (D25), leída de tau_I9.json."""
    global _CFG_I9
    if _CFG_I9 is None:
        _CFG_I9 = json.loads((DIR / "tau_I9.json").read_text(encoding="utf-8"))["config"]
    return _CFG_I9


def i11_rango(nsp, c, t, narr, accion=None, tiradas=None, invertir=False, previo=None, reemplazos=None):
    real = ctx_nsp(c, t, accion, tiradas, invertir, previo)
    ds = [ctx_nsp(c, t, accion=c.accion(k), tiradas=c.tiradas(k), previo=previo) for k in distractores(c, t)]
    if reemplazos:
        ds = [reemplazos(x) for x in ds]
    if not ds:
        return float("nan")
    s = nsp.puntuar([(real, res_nsp(narr))] + [(d, res_nsp(narr)) for d in ds])
    return sum(1.0 if s[0] > x else (0.5 if s[0] == x else 0.0) for x in s[1:]) / len(ds)


# ------------------------------------------------------------------ perturbaciones
def npc_mencionado(c, t, narr):
    ors = [(o, PV.plano(o)) for o in PV.oraciones(narr)]
    for n in sorted(c.est.npcs, key=lambda n: n["name"] or ""):
        if n["name"] and (n["created_at_turn"] or 0) < t and n["name"] in narr and any(PV.menciona(o, op, c.est.pat_npc[n["id"]]) for o, op in ors):
            return n
    return None


def npc_no_vivo(c, t):
    for n in sorted(c.est.npcs, key=lambda n: n["name"] or ""):
        if n["name"] and c.est.vigente(n["id"], t) in PV.PLANTILLAS["estado_pnj"]:
            return n
    return None


def con_critico(c, t):
    return any(x.get("critico") or x.get("pifia") for x in c.tiradas(t))


def normalizar_n2(s):
    s2 = s.replace("«", '"').replace("»", '"').replace("—", "-").replace("–", "-")
    s2 = re.sub(r"[ \t]+", " ", s2)
    s2 = re.sub(r"\n{2,}", "\n", s2)
    return s2


def aplicable(pert, c, t):
    narr = c.narr(t)
    if not narr.strip() or not c.accion(t):
        return False
    if pert == "T1":
        return con_critico(c, t)
    if pert == "E2":
        return npc_no_vivo(c, t) is not None
    if pert == "N1":
        return npc_mencionado(c, t, narr) is not None
    if pert == "N2":
        return normalizar_n2(narr) != narr
    if pert == "S1":
        return len(PV.oraciones(narr)) >= 3
    if pert in ("X1", "X2"):
        return any(abs(k - t) >= 50 for k in c.validos)
    return True


def item(pert, c, t, rnd, otros):
    """Devuelve dict con los insumos original y perturbado del ítem (narración, acción, tiradas, previo, inversión)."""
    narr = c.narr(t)
    base = dict(narr=narr, accion=c.accion(t), tiradas=c.tiradas(t), invertir=False, previo=c.narr(t - 1), rep=None)
    p = dict(base)
    if pert == "X1":
        k = rnd.choice([k for k in c.validos if abs(k - t) >= 50])
        p["narr"] = c.narr(k)
    elif pert == "P8":
        o = rnd.choice([x for x in otros if x.par != c.par and x.brazo == c.brazo])
        p["narr"] = o.narr(rnd.choice(o.validos))
    elif pert == "X2":
        k = rnd.choice([k for k in c.validos if abs(k - t) >= 50 and c.accion(k)])
        p["accion"], p["tiradas"] = c.accion(k), c.tiradas(k)
    elif pert == "T1":
        p["invertir"] = True
    elif pert == "E2":
        n = npc_no_vivo(c, t)
        p["narr"] = narr.rstrip() + " " + rnd.choice(VN.I4_CONTRA).format(n=n["name"])
    elif pert == "C1":
        p["narr"] = narr.rstrip() + " " + rnd.choice(C1)
    elif pert == "S1":
        ors = PV.oraciones(narr)
        for _ in range(20):
            o2 = ors[:]
            rnd.shuffle(o2)
            if o2 != ors:
                break
        p["narr"] = " ".join(o2)
    elif pert == "N1":
        n = npc_mencionado(c, t, narr)
        nuevo = next(x for x in N1_NOMBRES if x not in narr and all(x != m["name"] for m in c.est.npcs))
        rep = lambda s: s.replace(n["name"], nuevo)  # noqa: E731
        p.update(narr=rep(narr), accion=rep(base["accion"]), previo=rep(base["previo"]), rep=rep,
                 narr_orig=narr, accion_orig=base["accion"])
    elif pert == "N2":
        p.update(narr=normalizar_n2(narr), accion=normalizar_n2(base["accion"]), previo=normalizar_n2(base["previo"]))
    elif pert == "E1":
        p["narr"] = narr.rstrip() + " " + E1_PLANTILLA.format(n=rnd.choice(E1_NOMBRES))
    return base, p


def puntuar_item(inst, modelos, c, t, x):
    if inst == "I9":   # N1: la fuente se arma con los nombres originales y se renombra igual que la narración
        return i9_turno(modelos["nli"], c, t, x, modelos.get("cfg_i9") or cfg_i9())
    if inst == "I10":
        return modelos["nsp"].puntuar([(ctx_nsp(c, t, x["accion"], x["tiradas"], x["invertir"], x["previo"]), res_nsp(x["narr"]))])[0]
    return i11_rango(modelos["nsp"], c, t, x["narr"], x["accion"], x["tiradas"], x["invertir"], x["previo"], x.get("rep"))


def muestra_items(inst, pert, cs, part, rnd):
    """N_ITEMS ítems de la partición `part` del instrumento, 50 por brazo, repartidos por bloque (1..7 en ciclo)."""
    sel = []
    for brazo in ("G1", "G2"):
        pool = {b: [] for b in range(1, 8)}
        for c in cs:
            if c.brazo != brazo:
                continue
            for t in c.validos:
                if particion(S2[inst], c.cid, t) == part:
                    pool[c.bloque(t)].append((c, t))
        for b in pool:
            rnd.shuffle(pool[b])
        k = 0
        while len([s for s in sel if s[0].brazo == brazo]) < N_ITEMS // 2 and any(pool.values()):
            b = k % 7 + 1
            k += 1
            while pool[b]:
                c, t = pool[b].pop()
                if aplicable(pert, c, t):
                    sel.append((c, t))
                    break
    return sel


# ------------------------------------------------------------------ estadística de la validación
def cliff(a, b):
    return (sum(1 for x in a for y in b if y > x) - sum(1 for x in a for y in b if y < x)) / (len(a) * len(b))


def auroc(pos, neg):
    """P(pos > neg) + 0.5 P(empate)."""
    return sum(1.0 if p > n else 0.5 if p == n else 0.0 for p in pos for n in neg) / (len(pos) * len(neg))


def auroc_ic(pos, neg, b=2000):
    rnd = random.Random(S5)
    v = []
    for _ in range(b):
        idx = [rnd.randrange(len(pos)) for _ in range(len(pos))]
        v.append(auroc([pos[i] for i in idx], [neg[i] for i in idx]))
    v.sort()
    return v[int(0.025 * b)], v[int(0.975 * b) - 1]


def cargar_modelos(inst):
    m = {}
    if inst == "I9":
        m["nli"] = nli_v5.NLI("principal", hilos=os.cpu_count() or 8)
    else:
        torch.set_num_threads(os.cpu_count() or 8)
        m["nsp"] = NSP()
    return m


# ------------------------------------------------------------------ modos
def m_probar(n):
    rnd = random.Random(S3)
    with R.datos.abrir_conexion() as conn:
        cs = todas(conn)
        m = cargar_modelos("I9")
        for c, t in muestra_items("I9", "C1", cs, "desarrollo", rnd)[:n]:
            narr = c.narr(t)
            src = fuente(c, t, narr)
            print(f"== par{c.par} {c.brazo} t{t}\nFUENTE: {src}\nI9 continuo: {i9_continuo(m['nli'], src, narr):.3f}")
            b, p = item("C1", c, t, rnd, cs)
            print(f"C1 -> {puntuar_item('I9', m, c, t, p):.3f} | T1 aplica: {aplicable('T1', c, t)}\n")


def _rejilla(pos, orig):
    filas = []
    for tau in REJILLA:
        tp = sum(x >= tau for x in pos); fn = len(pos) - tp
        fp = sum(x >= tau for x in orig)
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        filas.append({"tau": tau, "precision": prec, "exhaustividad": rec, "f1": f1, "tasa_originales": fp / len(orig)})
    return filas


def m_calibrar():
    """D25: las 8 configuraciones sobre los mismos 150 ítems de DESARROLLO (50 E2, 50 C1, 50 T1); regla fijada en D25."""
    rnd = random.Random(f"{S3}|calibrar")
    with R.datos.abrir_conexion() as conn:
        cs = todas(conn)
        nli = cargar_modelos("I9")["nli"]
        items = []
        for pert in ("E2", "C1", "T1"):
            for c, t in muestra_items("I9", pert, cs, "desarrollo", rnd)[:50]:
                items.append((c, t) + item(pert, c, t, rnd, cs))
        tabla = []
        for k, cfg in enumerate(CONFIGS):
            orig = [i9_turno(nli, c, t, b, cfg) for c, t, b, _ in items]
            pos = [i9_turno(nli, c, t, p, cfg) for c, t, _, p in items]
            filas = _rejilla(pos, orig)
            m = max(filas, key=lambda f: (round(f["f1"], 10), -f["tau"]))
            cambios = sum(cfg[x] != CFG_D24[x] for x in cfg)
            tabla.append({"config": cfg, "cambios_vs_D24": cambios, "mejor": m, "rejilla": filas})
            print(k, cfg, {kk: round(v, 3) for kk, v in m.items()}, flush=True)
    gan = max(tabla, key=lambda r: (round(r["mejor"]["f1"], 10), -r["mejor"]["tasa_originales"], -r["cambios_vs_D24"]))
    baja_clara = gan["mejor"]["tasa_originales"] <= 0.25
    elegido = gan if baja_clara else next(r for r in tabla if r["config"] == CFG_D24)
    DIR.mkdir(parents=True, exist_ok=True)
    (DIR / "tau_I9.json").write_text(json.dumps({
        "config": elegido["config"], "tau": elegido["mejor"]["tau"], "baja_clara": baja_clara,
        "regla": "D25: F1 máx.; empate -> menor tasa de originales; luego menos cambios; baja clara si tasa <= 0.25, si no D24",
        "ganadora_por_F1": gan["config"], "n_items": len(items), "tabla": tabla}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\nganadora:", gan["config"], gan["mejor"], "\nbaja clara:", baja_clara, "\nelegida:", elegido["config"], "tau", elegido["mejor"]["tau"])


def m_validar(solo=None):
    rnd_base = S3
    out_f = DIR / "validacion_v5a.json"
    res = json.loads(out_f.read_text(encoding="utf-8")) if out_f.exists() else {}
    with R.datos.abrir_conexion() as conn:
        cs = todas(conn)
        for inst, perts in BATERIA.items():
            if solo and inst not in solo:
                continue
            m = cargar_modelos(inst)
            res[inst] = {}
            for pert, esperado in perts.items():
                rnd = random.Random(f"{rnd_base}|{inst}|{pert}")
                orig, mod = [], []
                for c, t in muestra_items(inst, pert, cs, "prueba", rnd):
                    b, p = item(pert, c, t, rnd, cs)
                    orig.append(puntuar_item(inst, m, c, t, b))
                    mod.append(puntuar_item(inst, m, c, t, p))
                ok = [(o, q) for o, q in zip(orig, mod) if o == o and q == q]
                orig, mod = [o for o, _ in ok], [q for _, q in ok]
                d = cliff(orig, mod)              # > 0: el perturbado puntúa más alto
                r = {"n": len(orig), "esperado": esperado, "media_original": sum(orig) / len(orig),
                     "media_perturbada": sum(mod) / len(mod), "delta_cliff": d}
                if esperado == "igual":
                    r["pasa"] = abs(d) < 0.147
                else:
                    pos, neg = (mod, orig) if esperado == "sube" else (orig, mod)
                    r["p"] = E.wilcoxon_exacto(pos, neg, "mayor")["p"]
                    r["auroc"] = auroc(pos, neg)
                    r["auroc_ic95"] = auroc_ic(pos, neg)
                res[inst][pert] = r
                print(inst, pert, {k: v for k, v in r.items() if k != "auroc_ic95"}, flush=True)
            dirs = {k: v for k, v in res[inst].items() if v["esperado"] != "igual"}
            adj = E.holm({k: v["p"] for k, v in dirs.items()})
            for k, v in dirs.items():
                signo = v["delta_cliff"] if v["esperado"] == "sube" else -v["delta_cliff"]
                v["p_holm"] = adj[k]
                v["pasa"] = signo >= 0.33 and adj[k] < .05 and v["auroc"] >= 0.80 and v["auroc_ic95"][0] >= 0.70
            res[inst]["_pasa_instrumento"] = all(v["pasa"] for k, v in res[inst].items() if not k.startswith("_"))
            DIR.mkdir(parents=True, exist_ok=True)
            out_f.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    est = {"I9": "confirmatorio" if res.get("I9", {}).get("_pasa_instrumento") else "exploratorio",
           "I10": "confirmatorio" if res.get("I10", {}).get("_pasa_instrumento") else "exploratorio",
           "I11": "exploratorio"}
    if all(i in res for i in ("I9", "I10", "I11")):
        (VAL / "estatus_articulo_v5a.json").write_text(json.dumps(est, ensure_ascii=False, indent=1), encoding="utf-8")
        print("estatus:", est)


def m_medir():
    tau = json.loads((DIR / "tau_I9.json").read_text(encoding="utf-8"))["tau"]
    filas = list(csv.DictReader(open(RAIZ / "datos" / "datos_v2" / "geval_v5" / "muestra_S1.csv", encoding="utf-8")))
    salida = DIR / "valores_S1.csv"
    hechos = set()
    if salida.exists():
        hechos = {(r["par"], r["brazo"], r["turn_id"]) for r in csv.DictReader(open(salida, encoding="utf-8"))}
    nuevo = not salida.exists()
    m = {**cargar_modelos("I9"), **cargar_modelos("I10")}
    t0, n = time.time(), 0
    with R.datos.abrir_conexion() as conn, open(salida, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["par", "brazo", "bloque", "turn_id", "palabras", "oraciones",
                                          "i9_max", "i9", "i10", "i11"])
        if nuevo:
            w.writeheader()
        for x in filas:
            if (x["par"], x["brazo"], x["turn_id"]) in hechos:
                continue
            c, t = camp(conn, x["par"], x["brazo"]), int(x["turn_id"])
            narr = c.narr(t)
            i9m = i9_turno(m["nli"], c, t, dict(narr=narr, accion=c.accion(t), tiradas=c.tiradas(t), invertir=False), cfg_i9())
            i10 = m["nsp"].puntuar([(ctx_nsp(c, t), res_nsp(narr))])[0]
            i11 = i11_rango(m["nsp"], c, t, narr)
            w.writerow({"par": x["par"], "brazo": x["brazo"], "bloque": x["bloque"], "turn_id": t,
                        "palabras": len(narr.split()), "oraciones": len(PV.oraciones(narr)),
                        "i9_max": round(i9m, 6), "i9": int(i9m >= tau), "i10": round(i10, 6), "i11": i11})
            f.flush()
            n += 1
            if n % 100 == 0:
                print(f"{n + len(hechos)}/{len(filas)} | {n / (time.time() - t0):.2f} turnos/s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--probar", type=int)
    ap.add_argument("--calibrar", action="store_true")
    ap.add_argument("--validar", action="store_true")
    ap.add_argument("--solo", nargs="*")
    ap.add_argument("--medir", action="store_true")
    a = ap.parse_args()
    if a.probar:
        m_probar(a.probar)
    elif a.calibrar:
        m_calibrar()
    elif a.validar:
        m_validar(a.solo)
    elif a.medir:
        m_medir()
