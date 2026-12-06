"""v28 -> v29: hoja de ruta (niveles 0-2 que se resuelven con texto)."""
import sys, re
base = sys.argv[1] if len(sys.argv) > 1 else '.'
def rd(f): return open(f'{base}/{f}').read()
def wr(f, s): open(f'{base}/{f}', 'w').write(s)
def rep(f, viejo, nuevo, n=1):
    s = rd(f); c = s.count(viejo)
    assert c == n, (f, viejo[:80], c)
    wr(f, s.replace(viejo, nuevo))

# Título corto y resumen en lenguaje llano
rep('main_v17.tex', '\\title{What Reaches the Prompt: A Treatment-Fidelity Audit of Multi-Agent and Single-Call LLM Game Masters for Spanish-Language \\textit{Dungeons \\& Dragons}}',
    '\\title{What Reaches the Prompt: A Treatment-Fidelity Audit of LLM Game Masters}')
s = rd('main_v17.tex')
i = s.index('Multi-agent game masters run by large language models'); j = s.index('\\end{abstract}')
s = s[:i] + ("Comparisons of multi-agent and single-call agents built on large language models (LLMs) often claim to hold memory constant. "
 "We set out to compare a multi-agent (MA) and a single-call (SC) game master for Spanish-language \\textit{Dungeons \\& Dragons} that share the model, a world-state database and its extractor, the dice code and the scenario, over 27 matched pairs of 1\\,400-turn campaigns. "
 "A code audit after generation showed that the treatment was not delivered as designed: the characters' recorded status (alive, dead, missing, captured) never reached either game master's prompt, because the shared scene-context builder dropped it, and MA also voiced characters recorded as dead or captured, because its list of present characters was not filtered. "
 "The corpus therefore cannot say which design stays more consistent with the world state. "
 "We report what reached each model and with what consequences, how stable the recorded state stayed, what each design cost (MA made 1.62 times the system's model calls), and how known measurement problems move the estimates: which turns could be scored depended on what each system wrote, so only 10 of 27 pairs had turns to compare; MA's narrations were always longer, so adjusting for length meant extrapolating beyond any observed SC length; length-sensitive lexical metrics changed which design looked more diverse; and a contradiction detector that caught 0.93 of injected errors caught about a quarter of the real ones. "
 "We release the corpus with its known defects, the prompts and the deviations log, and list the checks that would have caught each problem.\n") + s[j:]
wr('main_v17.tex', s)

# Preguntas de investigación como preguntas de auditoría
rep('main_v17.tex', 'Each research question answers one or more of the gaps:',
    'The study was designed to compare consistency with the world state; the code audit (Section~\\ref{sec:resI4}) showed that this comparison cannot be made, so the research questions are those the corpus can answer:')
rep('main_v17.tex', '\\item \\textbf{RQ1} (gap a). With the model and the memory mechanism held constant, does the multi-agent GM produce fewer contradictions of the recorded world state and more varied prose than the single-call GM?',
    '\\item \\textbf{RQ1} (gap a). Did the recorded world state reach each GM, and what measurable consequences followed?')
rep('main_v17.tex', '\\item \\textbf{RQ2} (gap b). Does the narration of either design degrade over a 1\\,400-turn campaign, in contradictions or in lexical diversity?',
    '\\item \\textbf{RQ2} (gap b). Did the recorded world state stay stable over 1\\,400 turns, and did lexical diversity change?')
rep('main_v17.tex', '\\item \\textbf{RQ4} (gaps d, e). How much do the answers to RQ1 depend on known measurement problems?',
    '\\item \\textbf{RQ4} (gaps d, e). How do known measurement problems move the estimates of such a comparison?')
rep('main_v17.tex', 'A code audit (Section~\\ref{sec:resI4}) shows that this corpus cannot answer the consistency part of RQ1, so we report the study as a case of how such a comparison fails. Its contributions are:', 'Its contributions are:')
rep('main_v17.tex', 'the check that experimental designs call a manipulation check:', 'a check of the delivery of the treatment in the sense of treatment fidelity \\citep{bellg2004enhancing}:')
rep('main_v17.tex', 'change an estimate when they occur together in one real system', 'move the estimates in one real system')
rep('main_v17.tex', '\\subsection{Change over the campaign (RQ2)}', '\\subsection{Stability of the recorded state over the campaign (RQ2)}')
rep('main_v17.tex', 'Neither lexical measure degraded in SC (Page test,',
    'The record itself was unstable. Of the NPCs ever recorded as dead, 8 of 12 in MA and 18 of 46 in SC later appear in another state (Appendix~\\ref{app:d42}), and the record was wrong for 4 of 16 audited NPCs in MA and 3 of 16 in SC (Section~\\ref{sec:resI4}); its accuracy cannot be traced block by block, because the audit and lot D are too small. Neither lexical measure degraded in SC (Page test,')

# 6.1: lista de presentes y muestra efectiva
rep('partes/res_i4.tex', "(first listed in 0.94 of SC's eligible turns)", "(in 0.94 of SC's eligible turns it was the first NPC of that list)")
rep('partes/res_i4.tex', 'NPCs recorded as not alive are mentioned 6.6 times per 10\\,000 words in MA and 4.0 in SC.',
    "NPCs recorded as not alive are mentioned 6.6 times per 10\\,000 words in MA and 4.0 in SC. The effective sample is small: each MA campaign with eligible turns has a single non-alive NPC, so MA's flags come from 16 NPCs, and pairs 11 and 13 contribute 1\\,638 of MA's 3\\,923 eligible turns in the 10 comparable pairs (0.42).")

# Análisis: fuera los odds ratios y Pratt del cuerpo
rep('partes/analysis.tex', "Pairs with a zero difference are dropped before ranking; a sensitivity analysis that keeps them (Pratt's rule; \\citealp{pratt1959remarks}) is in Appendix~\\ref{app:d42}.",
    "Pairs with a zero difference are dropped before ranking (Appendix~\\ref{app:d42}).")
rep('partes/analysis.tex', "No common odds ratio is read: pairs are strongly heterogeneous (Breslow--Day $p<0.001$ for the Mantel--Haenszel ratio, \\citealp{mantel1959statistical}), and a binomial generalized estimating equation (GEE) model with cluster-robust errors shows no effect (odds ratio 1.16 [0.60, 2.26]; Appendix~\\ref{app:masi4}). ", "")

# Figura 3 al cuerpo
s = rd('partes/apendices.tex')
fi = s.index('\\begin{figure}[t]\\centering\n\\includegraphics[width=0.74\\linewidth]{fig_forest.pdf}'); fj = s.index('\\end{figure}', fi) + len('\\end{figure}')
fig = s[fi:fj]; wr('partes/apendices.tex', s[:fi] + s[fj:])
rep('partes/res_rq4.tex', 'Figure~\\ref{fig:forest} (Appendix~\\ref{app:masi4}) shows', 'Figure~\\ref{fig:forest} shows')
s = rd('partes/res_rq4.tex'); wr('partes/res_rq4.tex', s.rstrip('\n') + '\n\n' + fig + '\n')

# Tabla 6: columna izquierda = especificación pre-especificada o diseñada
rep('partes/res_cost.tex', 'Reference & Alternative & Effect', 'Pre-specified or as designed & Changed choice & Effect')
rep('partes/res_cost.tex', 'Each row contrasts a reference specification with the alternative that the problem produces;',
    'Each row contrasts the pre-specified or designed specification with one that changes the choice at issue;')
rep('partes/res_cost.tex', '& All valid turns, 27 pairs: $+0.026$ [$0.003$, $0.054$] & Eligible turns only, 10 pairs: $+0.067$ [$-0.043$, $0.177$] & larger estimate, interval includes 0; also 17 fewer pairs, so power changes too\\\\',
    '& Eligible turns only, 10 pairs: $+0.067$ [$-0.043$, $0.177$] & All valid turns, 27 pairs: $+0.026$ [$0.003$, $0.054$] & smaller estimate whose interval excludes 0; also 17 more pairs, so power changes too\\\\')

# Colisión X2 (ActionFit pasa a XA)
rep('partes/res_validacion.tex', 'X2 & ActionFit & Action from another turn', 'XA & ActionFit & Action from another turn')
rep('partes/res_validacion.tex', '& X2 & $-0.457$', '& XA & $-0.457$')

# Pies de tabla obsoletos
rep('partes/measurement.tex', 'Identifiers follow the frozen measurement plan;', 'Plan identifiers are mapped in Appendix~\\ref{app:glossary};')
rep('partes/apendices.tex', 'Identifiers follow the frozen plan and its addendum.', 'Plan identifiers are mapped in Appendix~\\ref{app:glossary}.')

# Apéndice H: sin el argumento de independencia; Gemini sin «cuota gratuita»
rep('partes/apendices.tex', "Because the flag's precision and false omission are almost equal, its flagged share tracks the mention rate, the informative quantity: 6.6 against 4.0 eligible sentences per 10\\,000 words in MA and SC.",
    "With its specificity unestimable, the flagged share cannot be split into true and false contradictions and is reported only as a description of the pipeline; NPCs recorded as not alive are named in 6.6 eligible sentences per 10\\,000 words in MA and 4.0 in SC.")
rep('partes/apendices.tex', 'but its free quota covered only lot D', 'but was run only on lot D')

# Discusión: defecto compartido frente a defecto propio de MA
rep('partes/discussion.tex', "The main finding is descriptive and shown for this system only; the defect belongs to the specification and system-design failures of multi-agent systems \\citep{cemri2025why}.",
    "The main finding is descriptive and shown for this system only. The larger defect was in the shared scene-context builder, which dropped the status for both GMs: a failure of context engineering, not of coordination between agents, which can affect a single-call system as much. Only the unfiltered presence list is specific to MA, where it resembles the system-design failures catalogued for multi-agent systems \\citep{cemri2025why}.")

# Trabajo relacionado
rep('partes/related.tex', "under matched computation single-agent systems match or exceed them on multi-hop reasoning \\citep{tran2026single},",
    "under matched computation single-agent systems match or exceed them on multi-hop reasoning, although multi-agent systems are predicted to become competitive when a single agent's effective use of its context is degraded \\citep{tran2026single},")
s = rd('partes/related.tex'); k = s.index('\\paragraph{Decomposition and the cost of multi-agent systems.}')
s = s[:k].rstrip('\n') + " Giving an AI GM function calls that manage the game state improved its narrative quality and the consistency of its state updates \\citep{song2024labyrinth}.\n\n" + s[k:]
s2 = re.sub(r'\\\\\\midrule\s*\nThis study &.*?\\\\\\bottomrule', r'\\\\\\bottomrule', s, count=1, flags=re.S)
assert s2 != s; wr('partes/related.tex', s2)

# Amenazas: defectos de diseño, asimetrías de prompts, proceso
rep('partes/limitations.tex', 'shares the GM\'s model, and dice sequences differ within each pair.',
    "shares the GM's model, and, a design defect, the dice seed was derived from the campaign rather than the pair, so dice sequences differ within each pair. The prompts differ beyond the number of calls: only SC's asks that everything it names persist and allows a bracketed out-of-character mode, whose comments the output check (from pair 18) then regenerated in 23 SC turns and no MA turn; only MA's narrator must end with a pressure section, 32 of its 158 words per turn (Appendix~\\ref{app:prompts}).")
rep('partes/limitations.tex', 'and all are dated in the deviations log.',
    "and all are dated in the deviations log. Eleven deviations were prompted by simulated reviews by LLM agents (Claude), the assistant that also wrote analysis scripts and, in a model of its family, is one of the judges; in the sense of a preregistration, no analysis here is confirmatory.")

# Conclusiones
wr('partes/conclusions.tex',
 "This audit ran 27 matched pairs of 1\\,400-turn Spanish D\\&D campaigns with a multi-agent and a single-call GM that shared the model and the world-state database. Its main lesson is that a shared database did not give either GM the state: the shared scene-context builder dropped the characters' recorded status for both, and MA also voiced characters recorded as dead or captured, so the corpus cannot say which design is more consistent with the world state (RQ1). The record itself was unstable, and lexical differences were small (RQ2); the multi-agent GM made 2.86 times as many GM-side calls (1.62 times for the whole system; RQ3); and each of five known measurement problems moved an estimate, which illustrates, without a true value, how fragile such a comparison is (RQ4). Before comparing agent architectures, check in the code which facts reach each prompt, and validate contradiction measures on real outputs.\n")

# Impacto: doble uso
rep('partes/impact.tex', 'could be misused outside games.', 'could be misused outside games to withhold facts from users; the released prompts are those of the game.')

# Bibliografía
s = rd('refs.bib')
s += ("\n@article{bellg2004enhancing, author={Bellg, Albert J. and others}, title={Enhancing Treatment Fidelity in Health Behavior Change Studies: Best Practices and Recommendations from the {NIH} Behavior Change Consortium}, journal={Health Psychology}, volume={23}, number={5}, pages={443--451}, year={2004}, doi={10.1037/0278-6133.23.5.443}}\n"
      "@misc{song2024labyrinth, author={Song, Jaewoo and Zhu, Andrew and Callison-Burch, Chris}, title={You Have Thirteen Hours in Which to Solve the Labyrinth: Enhancing {AI} Game Masters with Function Calling}, year={2024}, howpublished={arXiv:2409.06949}, doi={10.48550/arXiv.2409.06949}}\n")
wr('refs.bib', s)
print('ok v29')
