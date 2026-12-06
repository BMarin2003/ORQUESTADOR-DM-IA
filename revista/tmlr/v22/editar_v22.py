"""v21 -> v22: tercera revisión ciega, ruta B (sin regenerar). Resultados del sistema tal como se construyó,
defecto incluido; Tabla 7 sin sobreinterpretar; etiquetas sin colisión; correcciones de referencias y licencia."""
import sys
base = sys.argv[1] if len(sys.argv) > 1 else '.'

def rep(f, viejo, nuevo, n=1):
    p = f'{base}/{f}'
    s = open(p).read()
    c = s.count(viejo)
    assert c == n, (f, viejo[:80], c)
    open(p, 'w').write(s.replace(viejo, nuevo))

# ---------- T2: costo y léxico son del sistema tal como se construyó ----------
rep('main_v17.tex', 'the comparison supports conclusions on cost and lexical diversity, not on consistency.',
    'the cost and lexical results describe the systems as built, defect included, and the comparison says nothing about consistency.')
rep('main_v17.tex', 'G1 made 2.86 times as many game-master model calls (1.62 times for the whole system).',
    'As built, defect included, G1 made 2.86 times as many game-master model calls (1.62 times for the whole system).')
s = open(f'{base}/partes/discussion.tex').read()
i = s.index('\\paragraph{What the comparison supports.}'); j = s.index('\\paragraph{Recommendations.}')
s = s[:i] + ('\\paragraph{What the comparison supports.} Nothing about consistency with the world state: the status reached neither prompt, G1 voiced non-alive NPCs carried over between turns, and the pre-specified detector does not discriminate. The cost and lexical results describe the two systems as built, defect included: in at least 4\\,290 of the 29\\,400 G1 turns of pairs 7--27 (0.15) the NPC actor was called for a non-alive NPC, and G1\'s non-alive NPC is named in a median of 0.33 of the turns after its first non-alive record, against 0.03 in G2 (Appendix~\\ref{app:masi4}), which may shape what the narration is about. Calling the same model several times can by itself improve output \\citep{kapoor2025agents,wang2023selfconsistency}, so cost must be reported with any quality claim. Unlike \\citet{jorgensen2025static} and \\citet{ho2026magnet}, where memory changed together with the architecture, our pairing shares the storage and its schema, but not the content that reaches the model.\n\n') + s[j:]
open(f'{base}/partes/discussion.tex', 'w').write(s)
rep('partes/discussion.tex', 'This matches the fact-conflict rates of 40--68\\% of narrator agents in NCP-Bench \\citep{ma2026ncpbench} and the prevalence of factual contradictions in long stories \\citep{li2026constory}.',
    'This is consistent in direction with the fact-conflict rates of narrator agents in NCP-Bench \\citep{ma2026ncpbench}, measured per interaction rather than per mention, and with the prevalence of factual contradictions in long stories \\citep{li2026constory}.')
rep('partes/conclusions.tex', 'RQ3: the multi-agent GM made 2.86 times as many GM-side calls (1.62 times for the whole system).',
    'RQ3: as built, defect included, the multi-agent GM made 2.86 times as many GM-side calls (1.62 times for the whole system).')

# ---------- «Memoria constante» -> almacenamiento y esquema compartidos (G1 del revisor) ----------
rep('partes/related.tex', '& Section~\\ref{sec:resI4} & yes (mechanism; content diverges)\\\\', '& Section~\\ref{sec:resI4} & partly (storage shared; status not delivered)\\\\')

# ---------- 6.1: el mecanismo del defecto y la tasa de mención como dato principal ----------
rep('partes/res_i4.tex', 'and its line was quoted in 0.82 of the narrations.',
    'and its line was quoted in 0.82 of the narrations, as G1\'s narrator prompt requires each actor line verbatim (Appendix~\\ref{app:prompts}). Because the flag\'s precision and false omission are almost equal, its flagged share tracks the mention rate, the informative quantity: 6.6 against 4.0 eligible sentences per 10\\,000 words in G1 and G2 (Appendix~\\ref{app:masi4}). Pair 2 has no eligible turns in either arm.')
rep('partes/apendices.tex', 'Translation of the two instructions cited in the Discussion.}', 'Translation of the two G1 instructions cited in Section~\\ref{sec:resI4}.}')

# ---------- 6.3: medianas no aditivas ----------
rep('partes/res_cost.tex', 'and used 28.5 against 10.8 seconds of model time.', 'and used 28.5 against 10.8 seconds of model time (medians, which are not additive across components).')

# ---------- Tabla 7 sin sobreinterpretar (G5) y etiquetas (i)-(v) que no chocan con las brechas (a)-(e) ----------
rep('partes/res_rq4.tex', '(a) Post-treatment eligibility', '(i) Post-treatment eligibility')
rep('partes/res_rq4.tex', '& larger estimate, interval includes 0\\\\', '& larger estimate, interval includes 0; also 17 fewer pairs, so power changes too\\\\')
rep('partes/res_rq4.tex', '(b) Adjusting for a mediator', '(ii) Adjusting for a mediator')
rep('partes/res_rq4.tex', '& sign reverses (extrapolation)\\\\', '& both intervals include 0; uninformative, as it extrapolates\\\\')
rep('partes/res_rq4.tex', '(c) Length-sensitive metrics', '(iii) Length-sensitive metrics')
rep('partes/res_rq4.tex', '& the favored design changes\\\\', '& the favored design changes (different units; margins set after the fact)\\\\')
rep('partes/res_rq4.tex', '(d) Coverage of sentence-level NLI', '(iv) Coverage of sentence-level NLI')
rep('partes/res_rq4.tex', '(e) Synthetic validation', '(v) Synthetic validation')
rep('partes/res_rq4.tex', 'Row (d) is illustrated with an exploratory instrument.}', 'Row (iv) is illustrated with an exploratory instrument.}')
rep('main_v17.tex', '(a) post-treatment eligibility \\citep{montgomery2018conditioning}, (b) adjustment for a mediator \\citep{rosenbaum1984consequences}, (c) length-sensitive metrics \\citep{liu2022rethinking,dubois2024length}, (d) the coverage',
    '(i) post-treatment eligibility \\citep{montgomery2018conditioning}, (ii) adjustment for a mediator \\citep{rosenbaum1984consequences}, (iii) length-sensitive metrics \\citep{liu2022rethinking,dubois2024length}, (iv) the coverage')
rep('main_v17.tex', ' and (e) synthetic validation that does not transfer', ' and (v) synthetic validation that does not transfer')
rep('main_v17.tex', 'They changed the significance and the size of the contradiction contrast; only the length adjustment, which extrapolates, reversed its direction.',
    'Each changed the significance or the size of an estimate; the sign change under length adjustment is between two intervals that include zero.')
rep('partes/conclusions.tex', 'RQ4: each of the five measurement problems changed the significance or size of the comparison,',
    'RQ4: each of the five measurement problems changed the significance or size of an estimate,')

# ---------- Diseño: versiones del sistema durante la generación (M4) ----------
rep('partes/corpus.tex', 'Each pair has its own setting',
    'The system changed during generation, equally in both arms: the player model (above), complete per-call logs from pair 7, and the output check and deterministic narrative clocks from pair 18 (Appendix~\\ref{app:masi4}). Each pair has its own setting')

# ---------- Referencias y licencia (m7) ----------
rep('main_v17.tex', 'Single-agent systems match or exceed multi-agent ones when computation is matched \\citep{tran2026single,jwalapuram2026illusion}',
    'Single-agent systems match or exceed multi-agent ones when computation is matched \\citep{tran2026single}, automatically generated multi-agent systems underperform cheaper baselines \\citep{jwalapuram2026illusion}')
rep('partes/impact.tex', 'generated text remains subject to the terms of the models that produced it (Gemma; Llama 3.1 for the Hermes-3 player turns).',
    'the model that produced the text, Gemma 4, is released under Apache 2.0, and the Hermes-3 player turns are subject to the Llama 3.1 Community License.')
print('ok v22')

# ---------- Recortes para seguir en 12 páginas ----------
rep('partes/res_rq4.tex', '\\includegraphics[width=\\linewidth]{fig_forest.pdf}', '\\includegraphics[width=0.8\\linewidth]{fig_forest.pdf}')
s = open(f'{base}/main_v17.tex').read()
i = s.index('Neither lexical measure degraded over the seven blocks in G2'); j = s.index("the GM's context does not.", i) + len("the GM's context does not.")
s = s[:i] + "Neither lexical measure degraded in G2 (Page test, \\citealp{page1963ordered}; MTLD $p=0.47$, distinct-2 $p=0.22$); in G1 MTLD fell by about 1\\% (block medians 109.7 to 108.5; $p=0.017$, exploratory), a negligible change, and per-pair MTLD slopes were positive in 14 pairs and negative in 13. Contradictions could not be tested, because no G1 campaign has eligible turns in all seven blocks, and the GM's context does not grow with the campaign; only the database does." + s[j:]
open(f'{base}/main_v17.tex', 'w').write(s)
rep('partes/discussion.tex', ' Calling the same model several times can by itself improve output \\citep{kapoor2025agents,wang2023selfconsistency}, so cost must be reported with any quality claim.', '')
rep('partes/limitations.tex', ' failed validation in Spanish; we did not test them in English, so the failures cannot be attributed to the language.', ' failed validation in Spanish (not tested in English).')
rep('partes/conclusions.tex', 'Beyond the comparison, an exploratory LLM judge finds that, in both designs, most mentions of a character recorded as dead, missing or captured contradict the record, a status that was stored but reached neither prompt: holding a memory mechanism constant does not ensure that the state reaches the model.',
    'Beyond the comparison, an exploratory LLM judge finds that most mentions of a character recorded as not alive contradict the record in both designs; holding a memory mechanism constant did not ensure that the state reached the model.')
print('ok recortes v22')
rep('partes/impact.tex', 'Third-party weights and data, including the next-sentence-prediction weights (NSP-ML) of \\citet{mendonca2023dialevalml} and the esXNLI test data of \\citet{artetxe2020translation}, are not redistributed and are pinned by hash.',
    'Third-party weights and data (the next-sentence-prediction weights, NSP-ML, of \\citet{mendonca2023dialevalml}; esXNLI of \\citet{artetxe2020translation}) are pinned by hash, not redistributed.')
rep('partes/impact.tex', '\\textit{Dual use.} The NPC actor administers secrets within the fiction; agents that manage hidden information toward a user can be used manipulatively outside games.',
    '\\textit{Dual use.} Agents that manage hidden information toward a user, like the NPC actor, can be used manipulatively outside games.')
rep('partes/impact.tex', 'The corpus with per-turn world state, annotations, frozen plans, deviations log, hash manifest with OpenTimestamps proofs, scripts and logs are in the anonymized supplementary material;',
    'Corpus, annotations, plans, deviations log, hash manifest, scripts and logs are in the anonymized supplementary material;')
print('ok recortes v22b')
rep('partes/impact.tex', 'The annotation involved only synthetic fiction and posed minimal risk. The authors\' institution did not require ethics review for this task and no exemption was requested.',
    'The task involved only synthetic fiction and minimal risk; the authors\' institution did not require ethics review, and no exemption was requested.')
rep('partes/discussion.tex', 'Above all, check in the code which facts reach each prompt. A comparison of the designs on consistency needs a replication',
    'Above all, check in the code which facts reach each prompt; a consistency comparison needs a replication')
rep('partes/corpus.tex', 'The system changed during generation, equally in both arms: the player model (above), complete per-call logs from pair 7, and the output check and deterministic narrative clocks from pair 18 (Appendix~\\ref{app:masi4}).',
    'The system changed during generation, equally in both arms: player model (above), per-call logs from pair 7, output check and narrative clocks from pair 18.')
print('ok recortes v22c')
rep('partes/res_i4.tex', '{Consistency cannot be compared: the status reached neither prompt, G1 voiced non-alive NPCs and the flag does not discriminate; the flagged share did not differ significantly, and the judge finds most mentions contradictory in both arms. Lexical differences are practically zero}',
    '{Consistency cannot be compared (status in neither prompt; G1 voiced non-alive NPCs; the flag does not discriminate). Lexical differences are practically zero}')
rep('partes/discussion.tex', ' (Appendix~\\ref{app:masi4}), which may shape what the narration is about.', ' (Appendix~\\ref{app:masi4}).')
print('ok recortes v22d')
rep('partes/limitations.tex', 'so only the reactive instruments were specified before any of their values had been computed. The estimand, the unconditional rate and every exploratory analysis were added after the main results had been seen; each choice of this kind is a branch in a garden of forking paths \\citep{gelman2013garden,simmons2011false}, so all are labeled exploratory and dated in the deviations log.',
    'so only the reactive instruments were specified blind to their values; the estimand, the unconditional rate and every exploratory analysis came after the main results, each a branch in a garden of forking paths \\citep{gelman2013garden,simmons2011false}, and all are dated in the deviations log.')
print('ok recortes v22e')
