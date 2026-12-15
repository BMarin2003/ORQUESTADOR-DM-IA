"""v20 -> v21: segunda revisión ciega. Identidad metodológica explícita, sin conclusiones de arquitectura
sobre consistencia; «confirmatory» -> «pre-specified»; errores objetivos corregidos."""
import sys, re
base = sys.argv[1] if len(sys.argv) > 1 else '.'

def rep(f, viejo, nuevo, n=1):
    p = f'{base}/{f}'
    s = open(p).read()
    c = s.count(viejo)
    assert c == n, (f, viejo[:80], c)
    open(p, 'w').write(s.replace(viejo, nuevo))

# ---------- Resumen ----------
s = open(f'{base}/main_v17.tex').read()
i = s.index('We compare a multi-agent game master (G1)'); j = s.index('\\footnote{The authors used an AI assistant')
s = s[:i] + ("We compare a multi-agent game master (G1) with a single-call one (G2) that share the model, a world-state database, a state extractor, the dice and the scenario, over 27 matched pairs of 1\\,400-turn Spanish \\textit{Dungeons \\& Dragons} campaigns, and document how known measurement problems change what such a comparison concludes. "
             "A code audit found that neither game master received the recorded status of its characters and that the multi-agent design had its character actor speak for characters recorded as dead or captured, so we draw no architectural conclusion about consistency with the world state. "
             "A contradiction detector with a recall of 0.93 on injected errors captured about a quarter of the real contradictions and did not discriminate on real narration; eligibility that depends on the treatment left 10 comparable pairs; length adjustments extrapolated beyond the observed lengths; and length-sensitive lexical metrics changed which design looked more diverse, while length-robust ones found differences near zero. "
             "G1 made 2.86 times as many game-master model calls (1.62 times for the whole system). We release the corpus with per-turn world state, the protocol and the deviations log.") + s[j:]
open(f'{base}/main_v17.tex', 'w').write(s)

# ---------- Introducción: RQ1 y contribuciones ----------
rep('main_v17.tex', 'The contributions follow the same order:',
    'A code audit made after the main analysis (Section~\\ref{sec:resI4}) shows that this corpus cannot answer the consistency part of RQ1; we keep the question because the way it fails is the subject of RQ4. The contributions follow the same order:')
rep('main_v17.tex', '\\item \\textbf{A comparison with the memory mechanism held constant} (gaps a, b): both GMs read and write the same world-state database through the same extractor, over 1\\,400 turns, with a stated list of what the pairing does and does not control (Section~\\ref{sec:design}).',
    '\\item \\textbf{A comparison with the memory mechanism held constant, and an audit of what reached each model} (gaps a, b): both GMs read and write the same world-state database through the same extractor over 1\\,400 turns, but the recorded status of the characters reached neither prompt and G1 voiced non-alive characters (Sections~\\ref{sec:design} and~\\ref{sec:resI4}); the comparison supports conclusions on cost and lexical diversity, not on consistency.')
rep('main_v17.tex', 'affect the comparison} (gaps d, e; Section~\\ref{sec:rq4}): post-treatment eligibility and adjustment for a mediator \\citep{rosenbaum1984consequences,montgomery2018conditioning}, length-sensitive metrics \\citep{liu2022rethinking,dubois2024length}, the coverage of sentence-level natural language inference (NLI) \\citep{laban2022summac}, and synthetic validation that does not transfer to real text \\citep{sai2021perturbation,ghazarian2022deam}. They changed the significance and the size of the contradiction contrast; only an adjustment for length reversed its direction.',
    'affect the comparison} (gaps d, e; Section~\\ref{sec:rq4}): (a) post-treatment eligibility \\citep{montgomery2018conditioning}, (b) adjustment for a mediator \\citep{rosenbaum1984consequences}, (c) length-sensitive metrics \\citep{liu2022rethinking,dubois2024length}, (d) the coverage of sentence-level natural language inference (NLI) \\citep{laban2022summac} and (e) synthetic validation that does not transfer to real text \\citep{sai2021perturbation,ghazarian2022deam}. They changed the significance and the size of the contradiction contrast; only the length adjustment, which extrapolates, reversed its direction.')

# ---------- «confirmatory» -> «pre-specified» (el plan se escribió con el corpus ya generado) ----------
for f in ['main_v17.tex', 'partes/analysis.tex', 'partes/apendices.tex', 'partes/res_i4.tex', 'partes/res_rq4.tex', 'partes/measurement.tex', 'partes/res_validacion.tex', 'partes/limitations.tex', 'partes/discussion.tex', 'partes/conclusions.tex']:
    p = f'{base}/{f}'; s = open(p).read()
    s = s.replace('confirmatory', 'pre-specified').replace('Confirmatory', 'Pre-specified')
    open(p, 'w').write(s)
rep('partes/apendices.tex', '(I4, I5 and I7 pre-specified)', '(I4, I5 and I7 validated)')
rep('partes/res_validacion.tex', 'An instrument is pre-specified only if it passes', 'An instrument enters the pre-specified analysis only if it passes')
rep('partes/res_validacion.tex', 'the reactive family has no pre-specified instrument', 'the reactive family has no validated instrument')
rep('partes/measurement.tex', 'before pre-specified use,', 'before use in the pre-specified analysis,')
rep('partes/analysis.tex', '\\paragraph{Pre-specified analyses and multiplicity.}',
    '\\paragraph{Pre-specified analyses and multiplicity.} We call \\emph{pre-specified} the analyses fixed in the frozen measurement plan; the plan was written after the corpus existed (Appendix~\\ref{app:transparency}), so none of them is confirmatory in the sense of a preregistration.')

# ---------- Errores objetivos ----------
rep('partes/apendices.tex', ' In the 21 pairs with complete logs, the recorded state was in the GM\'s context for every eligible mention in G1 and for 94\\% in G2.', '')
rep('partes/measurement.tex', 'stratified by arm, status and flag', 'stratified by arm, status (dead, missing, captured) and flag, 8 per cell')
rep('partes/apendices.tex', 'stratified by arm $\\times$ state $\\times$ flag, 8 per cell', 'stratified by arm $\\times$ state (three) $\\times$ flag, 12 cells of 8')
rep('partes/res_i4.tex', 'median per arm (Med.) and Hodges--Lehmann (HL) estimate with exact 95\\% CI.',
    'median per arm (Med.) and Hodges--Lehmann (HL) estimate with exact 95\\% CI; HL estimates the median of the paired differences, not the difference of the medians.')
rep('partes/res_i4.tex', 'per valid turn it is larger in G1, with an interval that reaches zero.',
    'per valid turn it is larger in G1, with an interval that reaches zero ($p=0.046$; 0.053 with Pratt\'s rule).')

# ---------- Discusión: qué sostiene la comparación ----------
s = open(f'{base}/partes/discussion.tex').read()
i = s.index('\\paragraph{What the comparison supports.}'); j = s.index('\\paragraph{Recommendations.}')
s = s[:i] + ('\\paragraph{What the comparison supports.} With the model and the memory mechanism shared, the comparison supports conclusions on cost and lexical diversity, not on consistency with the world state: the status reached neither prompt, G1 voiced non-alive NPCs carried over between turns, and the pre-specified detector does not discriminate. The cost result fits the view that many multi-agent gains reflect computation, context or memory rather than specialization \\citep{tran2026single,jwalapuram2026illusion,cemri2025why}; calling the same model several times can by itself improve output \\citep{kapoor2025agents,wang2023selfconsistency}, so cost must be reported with any quality claim. Unlike \\citet{jorgensen2025static} and \\citet{ho2026magnet}, where memory changed together with the architecture, our pairing isolates the mechanism, but not the content that reaches the model. An exploratory instrument that did not pass validation (I11) suggests that G2\'s responses were tied more closely to the specific player action (Appendix~\\ref{app:react}).\n\n') + s[j:]
open(f'{base}/partes/discussion.tex', 'w').write(s)
rep('partes/discussion.tex', 'and validate on a stratified sample of real flagged and unflagged outputs, reporting the false-omission rate.',
    'and validate on a stratified sample of real flagged and unflagged outputs, reporting the false-omission rate. Above all, check in the code which facts reach each prompt. A comparison of the designs on consistency needs a replication that passes the status to both prompts, filters present NPCs by status and fixes a validated outcome before generation.')

# ---------- Conclusiones ----------
rep('partes/conclusions.tex', 'RQ1: the pre-specified detector cannot answer whether the multi-agent GM contradicts the recorded world state less, because it does not discriminate on real narration; its flagged share did not differ significantly, and lexical differences were practically zero.',
    'RQ1: this corpus cannot answer whether the multi-agent GM contradicts the recorded world state less, because the status reached neither prompt, G1 voiced non-alive characters and the pre-specified detector does not discriminate on real narration; lexical differences were practically zero.')
print('ok v21')

# ---------- Recortes para seguir en 12 páginas ----------
s = open(f'{base}/partes/impact.tex').read()
i = s.index('\\textit{Licensing.}'); j = s.index('\\textit{Dual use.}')
s = s[:i] + '\\textit{Licensing.} Corpus and annotations: CC BY 4.0; code: MIT; generated text remains subject to the terms of the models that produced it (Gemma; Llama 3.1 for the Hermes-3 player turns). Third-party weights and data, including the next-sentence-prediction weights (NSP-ML) of \\citet{mendonca2023dialevalml} and the esXNLI test data of \\citet{artetxe2020translation}, are not redistributed and are pinned by hash. ' + s[j:]
open(f'{base}/partes/impact.tex', 'w').write(s)
rep('main_v17.tex', 'A code audit made after the main analysis (Section~\\ref{sec:resI4}) shows that this corpus cannot answer the consistency part of RQ1; we keep the question because the way it fails is the subject of RQ4.',
    'A code audit (Section~\\ref{sec:resI4}) shows that this corpus cannot answer the consistency part of RQ1; how it fails is part of RQ4.')
rep('partes/limitations.tex', ' G1\'s list of present NPCs is carried over between turns without filtering by status, so its actor voices non-alive NPCs; this biases the contradiction comparison against G1.', '')
rep('partes/discussion.tex', ' An exploratory instrument that did not pass validation (I11) suggests that G2\'s responses were tied more closely to the specific player action (Appendix~\\ref{app:react}).', '')
print('ok recortes v21')
rep('partes/res_i4.tex', '{G1 did not contradict less: medians higher in G1, no significant frozen contrast. The flag does not discriminate; the judge finds most mentions contradictory in both arms. Lexical differences are practically zero}',
    '{Consistency cannot be compared: the status reached neither prompt, G1 voiced non-alive NPCs and the flag does not discriminate; the flagged share did not differ significantly, and the judge finds most mentions contradictory in both arms. Lexical differences are practically zero}')
print('ok rqbox')
