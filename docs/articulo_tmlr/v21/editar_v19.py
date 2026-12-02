"""v18 -> v19: respuesta a la revisión ciega de la v18 (reencuadre sin reestructurar).
Solo texto con cifras ya existentes; los análisis de Dev-43 entran en otra pasada."""
import sys
base = sys.argv[1] if len(sys.argv) > 1 else '.'

def rep(f, viejo, nuevo, n=1):
    p = f'{base}/{f}'
    s = open(p).read()
    c = s.count(viejo)
    assert c == n, (f, viejo[:80], c)
    open(p, 'w').write(s.replace(viejo, nuevo))

# ---------- Resumen (C1, C2, C6) ----------
s = open(f'{base}/main_v17.tex').read()
i = s.index('We compare a multi-agent game master (G1)')
j = s.index('\\footnote{The authors used an AI assistant')
s = s[:i] + ("We compare a multi-agent game master (G1) with a single-call one (G2) that share the model, a world-state database, a state extractor, the dice and the scenario, over 27 matched pairs of 1\\,400-turn Spanish \\textit{Dungeons \\& Dragons} campaigns. "
             "The pre-specified contradiction detector, with a recall of 0.93 on injected errors, captured about a quarter of the real contradictions in the sentences it checks and did not discriminate on real narration, so it cannot tell whether G1 contradicts the recorded world state less; its flagged share did not differ significantly between designs. "
             "In an exploratory analysis, an LLM judge (Cohen's $\\kappa=0.64$ against the authors' annotation) finds that, in both designs, most mentions of a character recorded as dead, missing or captured contradict that record, although it was in the game master's own context. "
             "G1 made 2.86 times as many game-master model calls. We show how five known measurement problems change the significance and size of such a comparison, and release the corpus, protocol and deviations log.") + s[j:]
open(f'{base}/main_v17.tex', 'w').write(s)

# ---------- RQ2 alineada con lo que se mide (C4) ----------
rep('main_v17.tex', '\\textbf{RQ2} (gap b). Does the coherence of either design degrade over a 1\\,400-turn campaign?',
    '\\textbf{RQ2} (gap b). Does the narration of either design degrade over a 1\\,400-turn campaign, in contradictions or in lexical diversity?')
rep('main_v17.tex', '{No degradation in G2; a small decline of MTLD in G1; the gap between arms does not change; I4 cannot be tested}',
    '{Lexical diversity: no degradation in G2, a small decline of MTLD in G1. Contradictions: cannot be tested}')
rep('main_v17.tex', 'Degradation of contradictions could not be tested, because no G1 campaign has eligible turns in all seven blocks.',
    'Degradation of contradictions could not be tested, because no G1 campaign has eligible turns in all seven blocks. Only the database grows with the campaign; the GM\'s context does not.')
rep('main_v17.tex', '(Page test, MTLD', '(Page test, \\citealp{page1963ordered}; MTLD')

# ---------- Diseño: dados, ejecución en paralelo, output check, GM-side ----------
rep('partes/corpus.tex', 'seed derived from campaign, turn and skill, so the mechanism is shared but the sequences differ within a pair.',
    'seed derived from the campaign identifier, the turn and the skill; the two arms of a pair have different campaign identifiers, so the mechanism is shared but the sequences differ within a pair. Both arms of each pair were generated simultaneously, so an unannounced change of the serving endpoint would affect both.')
rep('partes/arch.tex', '$T$: sampling temperature. Calls: median model calls per turn, pairs 7--27.',
    '$T$: sampling temperature. Calls: median model calls per turn, pairs 7--27; GM-side calls are those of the components that produce the GM\'s response, that is, all but the extractor and the player agent.')
rep('partes/arch.tex', 'Both arms read the same world-state database and write to it only through the extractor.}',
    'Both arms read the same world-state database and write to it only through the extractor. The output check exists from pair 18 on.}')

# ---------- Medición ----------
rep('partes/measurement.tex', 'I4 therefore measures agreement between the narration and the recorded state, not narrative error in general.',
    'I4 therefore measures agreement between the narration and the recorded state, not narrative error in general \\citep{jacobs2021measurement}.')
rep('partes/measurement.tex', 'two of the authors re-annotated 96 eligible sentences (lot D)', 'two of the authors re-annotated 96 eligible sentences (lot D, plus 5 attention controls that enter no estimate)')
rep('partes/measurement.tex', "reached Cohen's $\\kappa\\geq0.6$, a rule frozen before labeling",
    "reached Cohen's $\\kappa\\geq0.6$ \\citep{cohen1960coefficient}, a rule frozen before labeling, as LLM judges must be checked against human labels before use \\citep{zheng2023judging}")
rep('partes/measurement.tex', "reached only Fleiss' $\\kappa=0.29$ on contradiction", "reached only Fleiss' $\\kappa=0.29$ \\citep{fleiss1971measuring} on contradiction")

# ---------- Análisis (C5) ----------
rep('partes/analysis.tex', 'rank tests \\citep{wilcoxon1945individual}', 'rank tests \\citep{wilcoxon1945individual,dror2018hitchhiker}')
rep('partes/analysis.tex', '(Pratt\'s rule) is in', '(Pratt\'s rule; \\citealp{pratt1959remarks}) is in')
rep('partes/analysis.tex', 'so both the eligibility and the selection of those 10 pairs depend on the treatment.',
    'so both the eligibility and the selection of those 10 pairs depend on the treatment \\citep{frangakis2002principal,lee2009training}.')
rep('partes/analysis.tex', 'Mantel--Haenszel ratio stratified by pair', 'Mantel--Haenszel ratio \\citep{mantel1959statistical} stratified by pair')
rep('partes/analysis.tex', 'so we read every null result as absence of evidence.',
    'so we read every null result as absence of evidence, and a significant estimate from so few pairs would tend to exaggerate the effect \\citep{gelman2014beyond,card2020little}. Sensitivity analyses do not decide: a significant one, such as truncation to the first 100 words ($p=0.020$), does not change the decision.')

# ---------- Resultados 6.1 (C1, C2, C5.2) ----------
rep('partes/res_i4.tex', 'Only the rows marked ``frozen\'\' are confirmatory.',
    'Rows marked ``frozen\'\' are the confirmatory contrasts; the first-100-words and pooled-length-residual rows are the plan\'s confirmatory sensitivity analyses, which do not decide; the share of all valid turns is exploratory.')
rep('partes/res_i4.tex', 'G1 did not have fewer contradictions: it had the higher flagged share in 7 of them, without a significant paired difference',
    'G1 did not have a lower flagged share: it had the higher one in 7 of them, without a significant paired difference')
rep('partes/res_i4.tex', 'Within the sentences it checks, the flag is therefore uninformative, and its count follows how often each design narrates an NPC recorded as not alive.',
    'Within the sentences it checks, the flag is therefore uninformative: it captures an estimated 0.27 of the real contradictions in G1 and 0.23 in G2 (Appendix~\\ref{app:masi4}), against a recall of 0.93 on injected errors, and its count follows how often each design narrates an NPC recorded as not alive. The frozen contrast therefore cannot answer RQ1.')
rep('partes/res_i4.tex', '\\paragraph{Real contradictions (exploratory).} An LLM judge that passed the acceptance rule estimates real contradictions over all eligible sentences (Table~\\ref{tab:judges}). Taking the recorded state as true, it finds',
    '\\paragraph{Adherence to the state in context (exploratory).} An LLM judge that passed the acceptance rule on its point estimate checks every eligible sentence against the recorded state, taken as true (Table~\\ref{tab:judges}); it therefore measures whether the GM narrates in line with the state that its own context shows, whether or not that state is right for the story. It finds')
rep('partes/res_i4.tex', 'in a partly blind audit of the recorded statuses, the record was wrong for 4 of 16 NPCs in G1 and 3 of 16 in G2,',
    'per NPC, a partly blind audit of the recorded statuses found the record wrong for 4 of 16 NPCs in G1 (0.25 [0.10, 0.49]) and 3 of 16 in G2 (0.19 [0.07, 0.43]), and doubtful for 7 and 4;')
rep('partes/res_i4.tex', 'On lot D, separating the two sources of error, the recorded state was wrong in 0.25 of G1\'s eligible sentences and 0.48 of G2\'s,',
    'Per sentence, on lot D, the recorded state was wrong in 0.25 of G1\'s eligible sentences and 0.48 of G2\'s (an NPC with a wrong record can account for many sentences, so the two units differ),')
rep('partes/res_i4.tex', 'In the 21 pairs with complete logs, the recorded state was in the GM\'s context for every eligible mention in G1 and for 94\\% in G2.',
    'In the 21 pairs with complete logs, the recorded state was in the GM\'s context for every eligible mention in G1 and for 94\\% in G2. Since the extractor reads each GM\'s prose, the comparison is of the whole system, GM and extractor, not of the GM alone.')
# Tabla 6 sin la auditoría (queda en el texto)
rep('partes/res_i4.tex', ' Audit: 16 of 16 NPCs in G1 and 16 of 50 in G2, two authors, Wilson intervals.}', '}')
rep('partes/res_i4.tex', '\\midrule\n & & G1 & G2 & & \\\\\nAudit: record wrong & & 0.25 [0.10, 0.49] & 0.19 [0.07, 0.43] & & \\\\\nAudit: record doubtful & & 0.44 & 0.25 & & \\\\\\bottomrule',
    '\\bottomrule')
rep('partes/res_i4.tex', '\\caption{Exploratory estimates of real contradiction.', '\\caption{Adherence to the state in context (exploratory).')
rep('partes/res_i4.tex', 'and its verdicts on up to 30 eligible sentences', 'and its verdicts, taking the recorded state as true, on up to 30 eligible sentences')
rep('partes/res_i4.tex', ' (1\\,365 sentences), taking the recorded state as true.', ' (1\\,365 sentences).')

# ---------- 6.4 sin conteo de votos (C7) y Tabla 7 (C1, C6) ----------
rep('partes/res_rq4.tex', 'Twelve of the thirteen estimates point to more contradictions in G1 and five exclude zero; only the length-residual adjustment, which extrapolates beyond the observed lengths, points the other way.',
    'The specifications are correlated and differ in base rate and in the number of pairs, so the figure is descriptive and is not read as a count of votes; only the length-residual adjustment, which extrapolates beyond the observed lengths, points to fewer contradictions in G1.')
rep('partes/res_rq4.tex', '(e) Synthetic validation \\citep{sai2021perturbation} & Injected errors: precision 0.99, recall 0.93 & Real sentences: precision 0.94, false omission 0.93 & the flag stops discriminating',
    '(e) Synthetic validation \\citep{sai2021perturbation} & Injected errors: recall 0.93 & Real sentences: share of real contradictions flagged 0.27 (G1), 0.23 (G2) & recall falls to about a quarter; precision 0.94 equals false omission 0.93')
rep('partes/res_rq4.tex', 'values are paired HL estimates G1$-$G2 with 95\\% intervals unless stated.}',
    'values are paired HL estimates G1$-$G2 with 95\\% intervals unless stated. Row (d) is illustrated with an exploratory instrument.}')
rep('partes/res_rq4.tex', 'Filled markers: confirmatory (frozen plan); hollow: exploratory.',
    'Filled markers: frozen plan (the confirmatory contrast and its sensitivity analyses); hollow: exploratory.')

# ---------- Discusión (C6, I1) ----------
rep('partes/discussion.tex', 'Memory that stores the state is not memory that is used.',
    'In this design, storing the state did not make the GM use it. The GM receives only the previous narration besides the database, so these absolute rates are specific to this memory design.')
rep('partes/discussion.tex', 'The clearest behavioral difference was not a coherence rate: G2\'s responses were tied more closely to the specific player action (Appendix~\\ref{app:react}),',
    'An exploratory instrument that did not pass validation (I11) suggests that G2\'s responses were tied more closely to the specific player action (Appendix~\\ref{app:react}),')

# ---------- Conclusiones (C1, C6) ----------
rep('partes/conclusions.tex', 'RQ1: the multi-agent GM did not produce fewer contradictions of the recorded world state than the single-call GM; most estimates point the other way, but the evidence does not confirm it, and lexical differences were practically zero.',
    'RQ1: the pre-specified detector cannot answer whether the multi-agent GM contradicts the recorded world state less, because it does not discriminate on real narration; its flagged share did not differ significantly, and lexical differences were practically zero.')
rep('partes/conclusions.tex', 'RQ3: the multi-agent GM made 2.86 times as many GM-side calls.', 'RQ3: the multi-agent GM made 2.86 times as many GM-side calls (1.62 times for the whole system).')
rep('partes/conclusions.tex', 'Beyond the comparison, both designs contradict the state of their characters although that state is in their context: most mentions of a character recorded as dead, missing or captured contradict the record.',
    'Beyond the comparison, an exploratory LLM judge finds that both designs narrate against the state of their characters that is in their own context: most mentions of a character recorded as dead, missing or captured contradict the record.')

# ---------- Trabajos relacionados ----------
rep('partes/related.tex', 'Surveys list coherence over long interactions as open \\citep{plaat2025agentic,gallotta2024llms}.',
    'Surveys list coherence over long interactions as open \\citep{plaat2025agentic,gallotta2024llms}, and long-term conversational memory is studied with external stores and dedicated benchmarks \\citep{packer2023memgpt,maharana2024locomo}.')

# ---------- Impacto: licencias del texto generado (C8) ----------
rep('partes/impact.tex', 'Licensing.} The corpus and annotations are released under CC BY 4.0 and the code under the MIT license;',
    'Licensing.} The corpus and annotations are released under CC BY 4.0 and the code under the MIT license; generated text remains subject to the terms of use of the models that produced it (Gemma; Llama 3.1 for the turns of the Hermes-3 player);')

# ---------- Apéndices (menores) ----------
rep('partes/apendices.tex', 'The frozen contrast keeps the Holm correction of the plan\'s confirmatory family; the rate over all valid turns is exploratory and is reported unadjusted instead of sharing a correction with it.',
    'The contradiction family has a single confirmatory contrast, so Holm\'s correction leaves it unchanged; the rate over all valid turns is exploratory and is reported unadjusted.')
rep('partes/apendices.tex', '\\section{Exploratory Analyses Added After the Simulated Review of the Previous Version}', '\\section{Additional Exploratory Analyses (Dev-42)}')
rep('partes/apendices.tex', '& Review &', '& Sim.\\ review &', n=10)
rep('partes/apendices.tex', '``Review\'\' marks entries prompted by simulated pre-submission reviews', '``Sim.\\ review\'\' marks entries prompted by simulated pre-submission reviews')
rep('partes/impact.tex', 'marked ``Review\'\' in Table~\\ref{tab:dev}', 'marked ``Sim.\\ review\'\' in Table~\\ref{tab:dev}')
rep('partes/apendices.tex', 'there is exactly one non-alive NPC, and it accounts', 'exactly one non-alive NPC is mentioned in eligible turns, and it accounts')
rep('partes/apendices.tex', 'Hermes-3-70B', 'Hermes-3-Llama-3.1-70B')
rep('partes/apendices.tex', '; The 50-word window enters only', '; the 50-word window enters only')
rep('partes/apendices.tex', 'G-Eval and the agency detector) are listed for completeness.', 'G-Eval \\citep{liu2023geval} and the agency detector) are listed for completeness.')
rep('partes/apendices.tex', 'Mancl--DeRouen correction', 'Mancl--DeRouen correction \\citep{mancl2001covariance}')
rep('partes/apendices.tex', 'paired two one-sided Wilcoxon test (TOST)', 'paired two one-sided Wilcoxon test (TOST; \\citealp{schuirmann1987comparison})')

# ---------- Bibliografía nueva (DOI a verificar por Code en Dev-43) ----------
open(f'{base}/refs.bib', 'a').write(r'''
@article{mantel1959statistical, author={Mantel, Nathan and Haenszel, William}, title={Statistical Aspects of the Analysis of Data From Retrospective Studies of Disease}, journal={Journal of the National Cancer Institute}, volume={22}, number={4}, pages={719--748}, year={1959}, doi={10.1093/jnci/22.4.719}}
@article{schuirmann1987comparison, author={Schuirmann, Donald J.}, title={A Comparison of the Two One-Sided Tests Procedure and the Power Approach for Assessing the Equivalence of Average Bioavailability}, journal={Journal of Pharmacokinetics and Biopharmaceutics}, volume={15}, number={6}, pages={657--680}, year={1987}, doi={10.1007/BF01068419}}
@article{pratt1959remarks, author={Pratt, John W.}, title={Remarks on Zeros and Ties in the {W}ilcoxon Signed Rank Procedures}, journal={Journal of the American Statistical Association}, volume={54}, number={287}, pages={655--667}, year={1959}, doi={10.1080/01621459.1959.10501526}}
@article{gelman2014beyond, author={Gelman, Andrew and Carlin, John}, title={Beyond Power Calculations: Assessing Type {S} (Sign) and Type {M} (Magnitude) Errors}, journal={Perspectives on Psychological Science}, volume={9}, number={6}, pages={641--651}, year={2014}, doi={10.1177/1745691614551642}}
@article{lee2009training, author={Lee, David S.}, title={Training, Wages, and Sample Selection: Estimating Sharp Bounds on Treatment Effects}, journal={The Review of Economic Studies}, volume={76}, number={3}, pages={1071--1102}, year={2009}, doi={10.1111/j.1467-937X.2009.00536.x}}
@article{frangakis2002principal, author={Frangakis, Constantine E. and Rubin, Donald B.}, title={Principal Stratification in Causal Inference}, journal={Biometrics}, volume={58}, number={1}, pages={21--29}, year={2002}, doi={10.1111/j.0006-341X.2002.00021.x}}
@inproceedings{card2020little, author={Card, Dallas and Henderson, Peter and Khandelwal, Urvashi and Jia, Robin and Mahowald, Kyle and Jurafsky, Dan}, title={With Little Power Comes Great Responsibility}, booktitle={Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing}, pages={9263--9274}, year={2020}, doi={10.18653/v1/2020.emnlp-main.745}}
@inproceedings{jacobs2021measurement, author={Jacobs, Abigail Z. and Wallach, Hanna}, title={Measurement and Fairness}, booktitle={Proceedings of the 2021 ACM Conference on Fairness, Accountability, and Transparency}, pages={375--385}, year={2021}, doi={10.1145/3442188.3445901}}
@article{mancl2001covariance, author={Mancl, Lloyd A. and DeRouen, Timothy A.}, title={A Covariance Estimator for {GEE} with Improved Small-Sample Properties}, journal={Biometrics}, volume={57}, number={1}, pages={126--134}, year={2001}, doi={10.1111/j.0006-341X.2001.00126.x}}
@inproceedings{zheng2023judging, author={Zheng, Lianmin and Chiang, Wei-Lin and Sheng, Ying and Zhuang, Siyuan and Wu, Zhanghao and Zhuang, Yonghao and Lin, Zi and Li, Zhuohan and Li, Dacheng and Xing, Eric P. and Zhang, Hao and Gonzalez, Joseph E. and Stoica, Ion}, title={Judging {LLM}-as-a-Judge with {MT}-Bench and Chatbot Arena}, booktitle={Advances in Neural Information Processing Systems 36, Datasets and Benchmarks Track}, year={2023}}
@article{packer2023memgpt, author={Packer, Charles and Wooders, Sarah and Lin, Kevin and Fang, Vivian and Patil, Shishir G. and Stoica, Ion and Gonzalez, Joseph E.}, title={{MemGPT}: Towards {LLMs} as Operating Systems}, journal={arXiv:2310.08560}, year={2023}}
@inproceedings{maharana2024locomo, author={Maharana, Adyasha and Lee, Dong-Ho and Tulyakov, Sergey and Bansal, Mohit and Barbieri, Francesco and Fang, Yuwei}, title={Evaluating Very Long-Term Conversational Memory of {LLM} Agents}, booktitle={Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers)}, pages={13851--13870}, year={2024}, doi={10.18653/v1/2024.acl-long.747}}
''')
print('ok v19')

# ---------- Recortes para volver a 12 páginas (revisor: mover al apéndice) ----------
s = open(f'{base}/partes/analysis.tex').read()
i = s.index('Of the odds ratios that can be computed'); j = s.index('With 10 pairs the frozen test')
s = s[:i] + 'Of the odds ratios, only the Mantel--Haenszel ratio \\citep{mantel1959statistical} stratified by pair is read as an estimate (Appendix~\\ref{app:masi4}). ' + s[j:]
open(f'{base}/partes/analysis.tex', 'w').write(s)
rep('partes/apendices.tex', 'GEE on complete pairs', 'generalized estimating equations (GEE) on complete pairs')
rep('partes/res_i4.tex', 'With margins declared after the fact ($\\pm1\\%$ of G2\'s median for distinct-2 and MATTR, $\\pm5\\%$ for expectation-adjusted distinct), these differences are practically equivalent to zero, except expectation-adjusted distinct over whole campaigns, which favors G2.',
    'These differences are practically zero, except expectation-adjusted distinct over whole campaigns, which favors G2 (equivalence margins in Appendix~\\ref{app:masi4}).')
print('ok recortes')
# Uso de IA: una sola vez, sin repetir la nota al pie; la circularidad del juez va aquí
s = open(f'{base}/partes/impact.tex').read()
i = s.index('Use of AI.} The authors used an AI assistant'); j = s.index('validated against the authors\' annotation before use.') + len('validated against the authors\' annotation before use.')
s = s[:i] + ('Use of AI.} The simulated pre-submission reviews (footnote~1) were run by LLM agents (Claude) with the venue\'s criteria, not by people; the authors accepted or rejected each point and decided, dated and approved every analysis that followed, marked ``Sim.\\ review\'\' in Table~\\ref{tab:dev} and treated as exploratory. The same assistant is one of the LLM judges (Section~\\ref{sec:resI4}), accepted against the authors\' annotation.') + s[j:]
open(f'{base}/partes/impact.tex', 'w').write(s)
rep('partes/discussion.tex', 'Most estimates point the other way, but we do not claim that G1 is worse: the frozen contrast is not significant, the mention rate that drives the count does not differ significantly, and the exploratory rates over all valid turns lose significance once audited wrong records are excluded.',
    'Most estimates point the other way, but we do not claim that G1 is worse: the frozen detector does not discriminate, and the exploratory rates over all valid turns lose significance once audited wrong records are excluded.')
print('ok recortes 2')
# Disponibilidad de datos dentro del impacto (ahorra el título de sección)
s = open(f'{base}/main_v17.tex').read()
i = s.index('\\section*{Data and Code Availability}'); j = s.index('\\bibliography{refs}')
s = s[:i] + s[j:]
open(f'{base}/main_v17.tex', 'w').write(s)
rep('partes/impact.tex', '\\textit{Licensing.} The corpus and annotations are released under',
    '\\textit{Data and code.} The corpus with per-turn world state, annotations, frozen plans, deviations log, hash manifest with OpenTimestamps proofs, scripts and logs are in the anonymized supplementary material; a DOI will be added on acceptance. \\textit{Licensing.} The corpus and annotations are released under')
print('ok datos')
rep('partes/impact.tex', 'The campaigns were generated without content filtering beyond the model provider\'s defaults and have not been reviewed turn by turn; they may contain fictional violence and other mature themes typical of the genre, and are released with a notice to that effect.',
    'The campaigns were not filtered beyond the provider\'s defaults nor reviewed turn by turn; they may contain fictional violence and other mature themes, and are released with a notice.')
rep('partes/conclusions.tex', 'RQ2: the single-call GM did not degrade over the campaign on the lexical measures, the multi-agent GM showed only a small exploratory decline in MTLD, and degradation of contradictions could not be tested.',
    'RQ2: lexical diversity did not degrade in the single-call GM and declined slightly in the multi-agent GM (exploratory); degradation of contradictions could not be tested.')
rep('partes/conclusions.tex', 'In 27 matched pairs of 1\\,400-turn Spanish D\\&D campaigns, with the model and the memory mechanism held constant, the answers to the four questions are these.',
    'In 27 matched pairs of 1\\,400-turn Spanish D\\&D campaigns, with the model and the memory mechanism held constant:')
print('ok recortes 3')
rep('partes/limitations.tex', ' All text is in one language, Spanish.', '')
print('ok recortes 4')
rep('partes/discussion.tex', 'The comparison of 10 complete pairs is itself selected by the treatment, and per-NPC comparisons are descriptive, because the NPCs of one campaign are not independent.',
    'Per-NPC comparisons are descriptive, because the NPCs of one campaign are not independent.')
rep('partes/res_i4.tex', 'Rows marked ``frozen\'\' are the confirmatory contrasts; the first-100-words and pooled-length-residual rows are the plan\'s confirmatory sensitivity analyses, which do not decide; the share of all valid turns is exploratory.',
    '``Frozen\'\': confirmatory contrast; first 100 words and pooled length residuals: the plan\'s sensitivity analyses, which do not decide; all valid turns: exploratory.')
print('ok recortes 5')
rep('partes/impact.tex', 'Dual use.} The NPC actor holds secrets and administers them strategically within the fiction; agents that manage hidden information toward a user have uses outside games, including manipulative ones.',
    'Dual use.} The NPC actor administers secrets within the fiction; agents that manage hidden information toward a user can be used manipulatively outside games.')
print('ok recortes 6')
