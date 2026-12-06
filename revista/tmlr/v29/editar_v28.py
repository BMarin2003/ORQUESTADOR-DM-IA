"""v27 -> v28: nombres descriptivos. G1 -> MA (multi-agent GM), G2 -> SC (single-call GM);
instrumentos con nombres en vez de identificadores del plan; sin choques de nombres (P1/P2, C1, P8)."""
import sys, re, glob
base = sys.argv[1] if len(sys.argv) > 1 else '.'
files = [f'{base}/main_v17.tex'] + sorted(glob.glob(f'{base}/partes/*.tex'))
def rd(f): return open(f).read()
def wr(f, s): open(f, 'w').write(s)
def rep1(f, viejo, nuevo, n=1):
    p = f'{base}/{f}'; s = rd(p); c = s.count(viejo)
    assert c == n, (f, viejo[:80], c)
    wr(p, s.replace(viejo, nuevo))

# ---- 1. Choques de nombres, antes del reemplazo general ----
# Preguntas del lote D: P1 = ¿el pasaje muestra el estado?, P2 = ¿la oración lo contradice?
rep1('partes/measurement.tex', 'whether the source passage shows the recorded state (P1) and whether the sentence contradicts that state, taken as true (P2).',
     'whether the source passage shows the recorded state (the state question) and whether the sentence contradicts that state, taken as true (the contradiction question).')
rep1('partes/measurement.tex', 'its agreement with this reference on P2 reached', 'its agreement with this reference on the contradiction question reached')
a = f'{base}/partes/apendices.tex'; s = rd(a)
pares = [
 ('($\\kappa=0.44$ [0.26, 0.60] on P1, 0.39 [0.21, 0.57] on P2)', '($\\kappa=0.44$ [0.26, 0.60] on the state question, 0.39 [0.21, 0.57] on the contradiction question)'),
 ('among eligible sentences with P1 = yes,', 'among eligible sentences whose passage shows the state,'),
 ('(Dev-41: 11 changes, all on P1)', '(Dev-41: 11 changes, all on the state question)'),
 ('$\\kappa$(P2, judge vs.\\ authors)', '$\\kappa$(contradiction question, judge vs.\\ authors)'),
 ('which changes no P2 label. On P1 the first judge', 'which changes no contradiction label. On the state question the first judge'),
 # auditoría de PNJ: otras dos preguntas
 ('For each NPC they answered P1 (was the first non-alive record correct?) and P2 (is the NPC later narrated incompatibly with it?)',
  'For each NPC they answered a record question (was the first non-alive record correct?) and a narration question (is the NPC later narrated incompatibly with it?)'),
 ('$\\kappa=0.71$ [0.44, 0.90] on P1 and 0.63 [0.00, 1.00] on P2', '$\\kappa=0.71$ [0.44, 0.90] on the record question and 0.63 [0.00, 1.00] on the narration question'),
 ('P1 was ``no\'\' for 4 of 16', 'The record was wrong for 4 of 16'),
 ('; P2 was ``yes\'\' for all 16', '; the NPC was narrated incompatibly for all 16'),
 ('Excluding the NPCs with P1 = no,', 'Excluding the NPCs with a wrong record,'),
 ('(Dev-39): P1, whether the first non-alive record was correct', '(Dev-39): record, whether the first non-alive record was correct'),
 ('and P2, whether the NPC is later narrated incompatibly', 'and narration, whether the NPC is later narrated incompatibly'),
 # lotes humanos C1-C3 frente a la perturbación C1
 ('Three lots (C1 I4, C2 I3, C3 unflagged sentences)', 'Three lots (C-flag: I4, C-profile: I3, C-unflagged)'),
 ('was 0.29 on lot C1 and 0.69 on lot C3', 'was 0.29 on lot C-flag and 0.69 on lot C-unflagged'),
 ('on contradiction in lot C1 and 0.69 [0.50, 0.84] in lot C3', 'on contradiction in lot C-flag and 0.69 [0.50, 0.84] in lot C-unflagged'),
 ('I1--I4', 'G-Eval, I3 and I4'),
 ('I1, I2 & G-Eval coherence and grounding', 'G-Eval (two) & G-Eval coherence and grounding'),
]
for o, n in pares:
    assert s.count(o) == 1, (o[:70], s.count(o)); s = s.replace(o, n)
wr(a, s)
v = f'{base}/partes/res_validacion.tex'; s = rd(v)
assert len(re.findall(r'\bC1\b', s)) == 2 and len(re.findall(r'\bP8\b', s)) == 3
s = re.sub(r'\bC1\b', 'NEG', s); s = re.sub(r'\bP8\b', 'X2', s); wr(v, s)

# ---- 2. Reemplazo general ----
subs = [
 (r'MTLD \(I5\)', 'MTLD'), (r'distinct-2 \(I7\)', 'distinct-2'), (r' \(I5: MTLD; I7: distinct-2\)', ''),
 (r'\bI9--I11\b', 'GroundNLI, NextFit and ActionFit'),
 (r'\bI4\b', 'StatusNLI'), (r'\bI5\b', 'MTLD'), (r'\bI7\b', 'distinct-2'),
 (r'\bI9\b', 'GroundNLI'), (r'\bI10\b', 'NextFit'), (r'\bI11\b', 'ActionFit'),
 (r'\bI3\b', 'ProfileNLI'), (r'\bI6\b', 'MATTR-500'), (r'\bI8\b', 'agency detector'),
 (r'\bG1\b', 'MA'), (r'\bG2\b', 'SC'),
]
for f in files:
    s = rd(f)
    for pat, new in subs: s = re.sub(pat, new, s)
    for dup in ['MTLD (MTLD)', 'distinct-2 (distinct-2)', 'StatusNLI (StatusNLI)']:
        s = s.replace(dup, dup.split(' (')[0])
    wr(f, s)

# ---- 3. Primeras apariciones y glosario ----
rep1('main_v17.tex', 'We built a multi-agent (MA) and a single-call (SC) game master', 'We built a multi-agent (MA) and a single-call (SC) game master')
s = rd(a)
i = s.index('\\section{Glossary}'); j = s.index('\\section{What Was Known')
glos = ("\\section{Glossary}\\label{app:glossary}\n\\begin{center}\\small\n\\begin{tabular}{@{}lp{0.74\\linewidth}@{}}\\toprule\n"
 "GM & Game master. MA: the multi-agent GM; SC: the single-call GM.\\\\\n"
 "NPC & Non-player character, voiced by the GM.\\\\\n"
 "Recorded status & An NPC's state in the world-state database (alive, dead, missing, captured), written by the shared extractor.\\\\\n"
 "Eligible turn / sentence & A turn or sentence of narration that names an NPC recorded as not alive; only these can be checked for contradictions.\\\\\n"
 "StatusNLI & Contradiction flag: NLI between the recorded non-alive status and each sentence naming the NPC (pre-specified; I4 in the plan).\\\\\n"
 "MTLD, distinct-2 & Lexical diversity: measure of textual lexical diversity, and distinct bigrams on the first 100 words (pre-specified; I5 and I7).\\\\\n"
 "GroundNLI, NextFit, ActionFit & Reactive-coherence instruments: grounding in the turn's source, next-utterance fit, responsiveness to the action; all failed validation (exploratory; I9--I11).\\\\\n"
 "ProfileNLI, MATTR-500 & Plan instruments not used here (I3 and I6; Table~\\ref{tab:fallidos}).\\\\\n"
 "EAD, MATTR & Expectation-adjusted distinct and moving-average type--token ratio, length-robust lexical measures.\\\\\n"
 "NLI & Natural language inference.\\\\\n"
 "HL & Hodges--Lehmann estimate of the pseudomedian of paired differences.\\\\\n"
 "GEE & Generalized estimating equations, used for a cluster-robust odds ratio.\\\\\n"
 "$\\kappa$ & Cohen's (two raters) or Fleiss' (several raters) chance-corrected agreement.\\\\\n"
 "$d_z$ & Mean paired difference divided by the standard deviation of the differences.\\\\\n"
 "Lot D & The 96 eligible sentences re-annotated by two of the authors, each with a state question and a contradiction question.\\\\\n"
 "Dev-$n$ & Entry $n$ of the deviations log (Table~\\ref{tab:dev}); ``Sim.\\ review'': prompted by a simulated review by LLM agents.\\\\\\bottomrule\n"
 "\\end{tabular}\n\\end{center}\n"
 "The frozen plan and the deposit use the plan identifiers (I1--I11); the article uses the names above.\n\n")
wr(a, s[:i] + glos + s[j:])
print('ok v28')
rep1('partes/apendices.tex', "GM & Game master. MA: the multi-agent GM; SC: the single-call GM.\\\\", "GM & Game master. MA: the multi-agent GM; SC: the single-call GM (G1 and G2 in the code and the deposit).\\\\")
