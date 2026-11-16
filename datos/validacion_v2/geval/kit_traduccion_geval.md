# Traducción de las rúbricas de G-Eval (I1, I2): kit para cada traductor

**Para:** Bryan Marin y Luis Mostacero, **por separado**.
**Método:** guías de la ITC para traducir y adaptar tests (directrices TD-1 a TD-4): dos traducciones independientes y luego una reconciliación. La retrotraducción solo sirve como verificación adicional.

## Reglas
1. Traduce **sin consultar** la versión del otro ni comentarla hasta que ambos hayan entregado.
2. Traduce al español **neutro**, fiel al sentido. No adaptes al rol todavía: la adaptación a D&D se hace después, en la reconciliación, y queda declarada.
3. Si una unidad admite dos traducciones razonables, pon la que prefieras y anota la otra en «Nota».
4. No uses traductores automáticos ni IA. Si consultas un diccionario, anótalo.
5. Entrega un `.txt` con el formato de abajo: `traduccion_BM.txt` (Bryan) o `traduccion_LM.txt` (Luis).

## Unidades por traducir (texto original literal)

**Fuente A.** Plantilla oficial de G-Eval: Liu et al. (2023), EMNLP, doi:10.18653/v1/2023.emnlp-main.153. Repositorio `nlpyang/geval`, commit `6f84404ce4503d2ba0cde0293c5d402ecf2976a8`, archivo `prompts/summeval/coh_detailed.txt`. Los autores no publicaron los prompts de diálogo (Topical-Chat); la estructura del prompt se toma de esta plantilla.

| Unidad | Original |
|---|---|
| U1 | You will be given one summary written for a news article. |
| U2 | Your task is to rate the summary on one metric. |
| U3 | Please make sure you read and understand these instructions carefully. Please keep this document open while reviewing, and refer to it as needed. |
| U4 | Evaluation Criteria: |
| U5 | Evaluation Steps: |
| U6 | Evaluation Form (scores ONLY): |

**Fuente B.** Definiciones de las dimensiones de diálogo que usa G-Eval (Topical-Chat), tal como las formula UniEval: Zhong et al. (2022), EMNLP, doi:10.18653/v1/2022.emnlp-main.131. Repositorio `maszhongming/UniEval`, commit `d33e7b6cfebe97b2bafe435adbd818230d5a416a`, archivo `utils.py`, tarea `dialogue`.

| Unidad | Original |
|---|---|
| U7 (coherence) | Is this a coherent response given the dialogue history? |
| U8 (naturalness) | Is this a natural response in the dialogue? |
| U9 (groundedness) | Is this response consistent with knowledge in the fact? |
| U10 (términos) | response · dialogue history · fact · knowledge |

## Formato de entrega
```
TRADUCTOR: BM (o LM)
FECHA: dd/mm/aaaa
U1: ...
U2: ...
...
U10: response = ... ; dialogue history = ... ; fact = ... ; knowledge = ...
NOTAS:
- U#: ...
```
