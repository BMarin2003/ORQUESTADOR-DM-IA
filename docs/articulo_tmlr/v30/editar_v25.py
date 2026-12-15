"""v24 -> v25: sexta revisión (ruta A completa sin datos nuevos).
Resumen, contribuciones y conclusiones como estudio de caso; resultados de contradicción al apéndice
«afectados por el defecto»; sin recuadros por RQ; figura de flujo; glosario; datasheet; uso de IA completo."""
import sys
base = sys.argv[1] if len(sys.argv) > 1 else '.'

def rd(f): return open(f'{base}/{f}').read()
def wr(f, s): open(f'{base}/{f}', 'w').write(s)
def rep(f, viejo, nuevo, n=1):
    s = rd(f); c = s.count(viejo)
    assert c == n, (f, viejo[:80], c)
    wr(f, s.replace(viejo, nuevo))

# ---------------- main: resumen, contribuciones, RQ2 sin recuadro, título de 6.1 ----------------
s = rd('main_v17.tex')
i = s.index('Multi-agent game masters for role-playing run by large language models (LLMs) assume'); j = s.index('\\end{abstract}')
s = s[:i] + ("Multi-agent game masters run by large language models (LLMs) are often assumed to keep story worlds more coherent than single-call ones, but comparisons rarely hold memory constant or check what reaches each model. "
             "We built a multi-agent (G1) and a single-call (G2) game master for Spanish \\textit{Dungeons \\& Dragons} that share the model, a world-state database and its extractor, the dice and the scenario, and ran 27 matched pairs of 1\\,400-turn campaigns. "
             "A code audit found that the characters' recorded status reached neither prompt and that G1 had its character actor speak for characters recorded as dead or captured, so the corpus cannot compare consistency with the world state. "
             "We report the study as a case of how a context-delivery defect and known measurement problems change such a comparison: a contradiction detector with a recall of 0.93 on injected errors did not discriminate on real narration; eligibility that depends on the treatment left 10 of 27 pairs; length adjustment extrapolated beyond the observed lengths; and length-sensitive lexical metrics changed which design looked more diverse, while length-robust ones found small differences. "
             "As built, G1 made 1.62 times the system's model calls. "
             "We release the corpus with per-turn world state and its known defects, the prompts and the deviations log, and list the checks that would have caught each problem.\n") + s[j:]
wr('main_v17.tex', s)

rep('main_v17.tex', 'A code audit (Section~\\ref{sec:resI4}) shows that this corpus cannot answer the consistency part of RQ1; how it fails is part of RQ4. The contributions follow the same order:',
    'A code audit (Section~\\ref{sec:resI4}) shows that this corpus cannot answer the consistency part of RQ1, so we report the study as a case of how such a comparison fails. Its contributions are:')
s = rd('main_v17.tex')
i = s.index('\\item \\textbf{A comparison with the memory mechanism held constant'); j = s.index('\\end{enumerate}', i)
s = s[:i] + (
 "\\item \\textbf{An audit of what reached each model} (gaps a, b): both GMs read and write the same world-state database through the same extractor over 1\\,400 turns, but the recorded status of the characters reached neither prompt and G1 voiced non-alive characters in every eligible turn of pairs 7--27 (Section~\\ref{sec:resI4}); holding the storage constant did not hold the model's context constant.\n"
 "\\item \\textbf{A cost account} of the two systems as built, in calls and time per turn (gap c; Section~\\ref{sec:cost}).\n"
 "\\item \\textbf{A case study of how five known measurement problems change an estimate when they occur together in one real system} (gaps d, e; Section~\\ref{sec:rq4}): (i) post-treatment eligibility \\citep{montgomery2018conditioning}, (ii) adjustment for a mediator \\citep{rosenbaum1984consequences}, (iii) length-sensitive metrics \\citep{liu2022rethinking,dubois2024length}, (iv) the coverage of sentence-level natural language inference (NLI) \\citep{laban2022summac} and (v) synthetic validation that does not transfer to real text \\citep{sai2021perturbation,ghazarian2022deam}. Each changed the significance or the size of an estimate; the sign change under length adjustment is between two intervals that include zero.\n"
 "\\item \\textbf{Lessons from a measurement protocol whose primary instrument failed on real narration}, a checklist for such comparisons (Section~\\ref{sec:discussion}) and an anonymized corpus of 54 campaigns (75\\,600 turns) with per-turn world state and its known defects (gap d; Appendix~\\ref{app:datasheet}).\n") + s[j:]
wr('main_v17.tex', s)

rep('main_v17.tex', '\\rqbox{Does each design degrade over 1\\,400 turns?}{Monotone trend over seven 200-turn blocks}{Page test on I5 and I7; I4 per block}{Lexical diversity: no degradation in G2, a small decline of MTLD in G1. Contradictions: cannot be tested}\n', '')
rep('main_v17.tex', '\\subsection{World-state contradictions and lexical diversity (RQ1)}', '\\subsection{What reached the prompt, and what the measures can say (RQ1)}')

# ---------------- 6.1 reescrita ----------------
old = rd('partes/res_i4.tex').split('\n')
filas_lex = [l for l in old if l.startswith('\\multirow{2}{*}{I5') or l.startswith('\\multirow{2}{*}{I7') or (l.startswith(' & Pooled length residuals & 27'))]
filas_i4 = [l for l in old if l.startswith('\\multirow{4}{*}{I4') or l.startswith(' & Share of all valid turns') or l.startswith(' & First 100 words') or l.startswith(' & Pooled length residuals & 10')]
assert len(filas_lex) == 4 and len(filas_i4) == 4, (len(filas_lex), len(filas_i4))
filas_lex = [filas_lex[0], filas_lex[1], '\\midrule' if False else filas_lex[2], filas_lex[3]]
kj = [n for n,l in enumerate(old) if 'label{tab:judges}' in l][0] - 1
ke = old.index('\\end{table}', kj)
judges = '\n'.join(old[kj:ke+1])
assert judges.startswith('\\begin{table}') and judges.rstrip().endswith('\\end{table}'), judges[:40]
p_frozen = [l for l in old if l.startswith('\\paragraph{The frozen contrast.}')][0]
p_judge = [l for l in old if l.startswith('\\paragraph{Agreement with the recorded state (exploratory).}')][0]
p_lex = [l for l in old if l.startswith('\\paragraph{Lexical diversity.}')][0]

audit_start = p_judge.index('A code audit shows that neither GM saw that state:')
audit_end = p_judge.index('Because the flag')
code_audit = p_judge[audit_start:audit_end].strip()
p_judge_rest = p_judge[:audit_start].rstrip() + ' ' + p_judge[audit_end:].replace(' Pair 2 has no eligible turns in either arm. Since the extractor reads each GM\'s prose, the comparison is of the whole system, GM and extractor, not of the GM alone.', '')
p_judge_rest = p_judge_rest.replace(' (Appendix~\\ref{app:masi4})', '')

lex_rows = filas_lex[0] + '\n' + filas_lex[1] + '\\midrule\n' + filas_lex[2] + '\n' + filas_lex[3] if False else None
lex_tab = ("\\begin{table}[t]\\centering\\small\n"
 "\\caption{Paired G1$-$G2 lexical contrasts: median per arm (Med.) and Hodges--Lehmann (HL) estimate with exact 95\\% CI; HL estimates the pseudomedian of the paired differences, not the difference of the medians. Instr.: instrument (I5: MTLD; I7: distinct-2). $p$ is two-sided and Holm-adjusted over the two instruments. ``Frozen'': pre-specified contrast; pooled length residuals: the plan's sensitivity analysis, which does not decide. Residual medians are omitted because they are centered by construction. $\\uparrow$: higher is better.}\\label{tab:main}\n"
 "\\begin{tabular}{@{}llrrrrr@{}}\\toprule\n"
 "Instr. & Specification & Pairs & Med.\\ G1 & Med.\\ G2 & HL G1$-$G2 [95\\% CI] & $p$ \\\\\\midrule\n")
lex_body = [l for l in old if l.startswith('\\multirow{2}{*}{I5') or l.startswith('\\multirow{2}{*}{I7')]
i5 = old.index(lex_body[0]); i7 = old.index(lex_body[1])
lex_tab += old[i5] + '\n' + old[i5 + 1] + '\n' + old[i7] + '\n' + old[i7 + 1] + '\n\\end{tabular}\n\\end{table}\n'

nuevo = (
 "The recorded status of the characters reached neither GM. This section describes that defect and its size, then what the contradiction measures can and cannot say, and then the lexical results.\n\n"
 "\\paragraph{What reached the prompt.} " + code_audit + " In all, the actor was called for a non-alive NPC in at least 4\\,290 of the 29\\,400 G1 turns of pairs 7--27 (0.15), and G1's non-alive NPC is named in a median of 0.33 of the turns after its first non-alive record, against 0.03 in G2 (Appendix~\\ref{app:masi4}); NPCs recorded as not alive are mentioned 6.6 times per 10\\,000 words in G1 and 4.0 in G2. Figure~\\ref{fig:flujo} shows where the status was lost. Pair 2 has no eligible turns in either arm. Because the extractor reads each GM's prose, the record is part of the system and not ground truth: a partly blind audit found it wrong for 4 of 16 audited NPCs in G1 and 3 of 16 in G2.\n\n"
 "\\begin{figure}[t]\\centering\n\\includegraphics[width=0.82\\linewidth]{fig_flujo.pdf}\n"
 "\\caption{Where the recorded status was lost. Both arms store each NPC's status, but the scene-context builder passes personas and the list of present NPCs without it; in G1 the router carries the list over between turns without filtering it, so the NPC actor speaks for NPCs recorded as not alive and the narrator quotes the line. Both arms' narration then goes to the shared extractor, which updates the database.}\\label{fig:flujo}\n\\end{figure}\n\n"
 "\\paragraph{What the contradiction measures can say.} Among eligible sentences whose source passage shows the recorded state, the authors' reference finds a real contradiction in 0.94 of flagged sentences and in 0.93 of unflagged ones (0.93 and 0.92 weighted by cell size; Appendix~\\ref{app:validation}). The pre-specified contradiction flag is therefore uninformative on real narration: it captures an estimated 0.27 of the real contradictions in G1 and 0.23 in G2, against a recall of 0.93 on injected errors, and its count follows how often each design narrates an NPC recorded as not alive. Every contradiction contrast between arms, pre-specified or exploratory, and an exploratory LLM judge, which finds that most mentions of an NPC recorded as not alive contradict the record in both arms, measure the defect and the reference rather than the architecture. They are reported in Appendix~\\ref{app:masi4}, labeled as affected by the defect, and the body uses them only to show how measurement choices move an estimate (Section~\\ref{sec:rq4}).\n\n"
 + lex_tab + "\n" + p_lex + "\n")
wr('partes/res_i4.tex', nuevo)

# ---------------- Apéndice: resultados afectados por el defecto ----------------
i4_tab = ("\\begin{table}[t]\\centering\\small\n"
 "\\caption{Paired G1$-$G2 contrasts of the contradiction flag (I4), affected by the context defect: median per arm (Med.) and HL estimate with exact 95\\% CI. ``Frozen'': pre-specified contrast; first 100 words and pooled length residuals: the plan's sensitivity analyses; all valid turns: exploratory. $\\downarrow$: lower is better.}\\label{tab:mainI4}\n"
 "\\begin{tabular}{@{}llrrrrr@{}}\\toprule\n"
 "Instr. & Specification & Pairs & Med.\\ G1 & Med.\\ G2 & HL G1$-$G2 [95\\% CI] & $p$ \\\\\\midrule\n"
 + '\n'.join(filas_i4[:-1] + [filas_i4[-1].replace('\\midrule','')]) + "\\bottomrule\n\\end{tabular}\n\\end{table}\n")
forest = rd('partes/res_rq4.tex')
fi = forest.index('\\begin{figure}[t]\\centering\n\\includegraphics[width=0.74\\linewidth]{fig_forest.pdf}'); fj = forest.index('\\end{figure}', fi) + len('\\end{figure}')
fig_forest = forest[fi:fj]
wr('partes/res_rq4.tex', forest[:fi] + forest[fj:])
p_frozen2 = p_frozen.replace('(Table~\\ref{tab:main})', '(Table~\\ref{tab:mainI4})')
apx_head = ("\\section{Contradiction Results Affected by the Context Defect}\\label{app:masi4}\n"
 "Every result in this appendix takes the recorded status as reference, although that status reached neither GM (Section~\\ref{sec:resI4}); they describe the defect and the instruments, not the architectures.\n\n"
 + i4_tab + "\n" + p_frozen2 + " G1 had the higher median of eligible turns per valid turn, without a significant paired difference ($p=0.18$).\n\n"
 + fig_forest + "\n\n" + judges + "\n\n" + p_judge_rest + "\n\n")
rep('partes/apendices.tex', '\\section{Additional Results for I4}\\label{app:masi4}\n', apx_head)

# ---------------- 6.3 y 6.4 sin recuadros; Tabla 7 ----------------
s = rd('partes/res_cost.tex'); k = s.index('\n'); assert s.startswith('\\rqbox');
wr('partes/res_cost.tex', 'G1 roughly doubled the model time per turn of the whole system. ' + s[k+1:])
s = rd('partes/res_rq4.tex'); k = s.index('\n'); assert s.startswith('\\rqbox')
s = s[k+1:]
rep_old = "Figure~\\ref{fig:forest} shows the contradiction contrast under every specification, in absolute units. The specifications are correlated and differ in base rate and in the number of pairs, so the figure is descriptive and is not read as a count of votes; only the length-residual adjustment, which extrapolates beyond the observed lengths, points to fewer contradictions in G1. Table~\\ref{tab:pitfalls} isolates the effect of each of the five measurement problems against a reference specification."
assert s.count(rep_old) == 1
s = s.replace(rep_old, "Each of the five measurement problems changed the significance or the size of an estimate in this case. Table~\\ref{tab:pitfalls} isolates each against a reference specification. Contradiction values are affected by the context defect and serve only to show how an estimate moves; Figure~\\ref{fig:forest} (Appendix~\\ref{app:masi4}) shows the contradiction contrast under every specification, and only the length-residual adjustment, which extrapolates, points to fewer contradictions in G1.")
s = s.replace('Row (iv) is illustrated with an exploratory instrument.}', 'Row (iv) uses an instrument that failed validation (I9), so it only illustrates the mechanism; contradiction values (rows i, ii, v) are affected by the context defect.}')
wr('partes/res_rq4.tex', s)

# ---------------- Discusión ----------------
rep('partes/discussion.tex', "The cost and lexical results describe the two systems as built, defect included: in at least 4\\,290 of the 29\\,400 G1 turns of pairs 7--27 (0.15) the NPC actor was called for a non-alive NPC, and G1's non-alive NPC is named in a median of 0.33 of the turns after its first non-alive record, against 0.03 in G2 (Appendix~\\ref{app:masi4}).",
    "The cost and lexical results describe the two systems as built, defect included (Section~\\ref{sec:resI4}).")
s = rd('partes/discussion.tex')
i = s.index('\\paragraph{Recommendations.}'); j = s.index('A consistency comparison', i)
s = s[:i] + ("\\paragraph{Checklist.} Each row of Table~\\ref{tab:pitfalls} gives a check: (0) verify in the code, turn by turn, which facts reach each prompt; (i) define error rates over all output and report eligibility as an outcome; (ii) report the total effect and cap length by design; (iii) use length-corrected metrics on full texts, with equivalence margins declared before seeing results, which we did not do; (iv) report how many sentences an NLI instrument can check per arm; (v) validate on a stratified sample of real outputs and report the false-omission rate. ") + s[j:]
wr('partes/discussion.tex', s)

# ---------------- Conclusiones ----------------
wr('partes/conclusions.tex',
 "This case ran 27 matched pairs of 1\\,400-turn Spanish D\\&D campaigns with a multi-agent and a single-call GM that shared the model and the world-state database. Its main lesson is that a shared database did not give either GM the state: the characters' recorded status reached neither prompt and G1 voiced characters recorded as dead or captured, so the corpus cannot say which design is more consistent with the world state (RQ1). With the defect included, lexical differences were small and lexical diversity did not degrade in G2, with a slight decline of MTLD in G1 (RQ2, exploratory), and the multi-agent GM made 2.86 times as many GM-side calls (1.62 times for the whole system; RQ3). Each of five known measurement problems changed the significance or size of an estimate (RQ4). Before comparing narrative architectures, check in the code which facts reach each prompt and validate contradiction measures on real outputs.\n")

# ---------------- Uso de IA y ética ----------------
rep('partes/impact.tex', "Claude was used for code and editing and for simulated", "Claude was used for code, analysis scripts and editing, and for simulated")
rep('partes/impact.tex', "the authors' institution did not require ethics review, and no exemption was requested.",
    "the authors' institution did not require ethics review, and no exemption was requested; volunteers were not paid because the study had no funding.")
rep('partes/analysis.tex', '\\paragraph{Unit and tests.}', '\\paragraph{Unit and tests.} The analysis scripts were written with an AI assistant (Claude); every analytic decision was the authors\' (Broader Impact Statement).')

# ---------------- Apéndices: desviaciones, glosario, datasheet ----------------
rep('partes/apendices.tex', 'None changed the status of an instrument or the primary result.',
    'None changed the status of an instrument or the value of the primary result, but one, the code audit Dev-43, changed how every consistency result is read.')
glosario = ("\\section{Glossary}\\label{app:glossary}\n"
 "\\begin{table}[h]\\centering\\small\n\\begin{tabular}{@{}lp{0.78\\linewidth}@{}}\\toprule\n"
 "GM & Game master. G1: the multi-agent GM; G2: the single-call GM.\\\\\n"
 "NPC & Non-player character, voiced by the GM.\\\\\n"
 "Recorded status & An NPC's state in the world-state database (alive, dead, missing, captured), written by the shared extractor.\\\\\n"
 "Eligible turn / sentence & A turn or sentence of narration that names an NPC recorded as not alive; only these can be checked for contradictions.\\\\\n"
 "I4 & Contradiction flag: NLI between the recorded non-alive status and each sentence naming the NPC (pre-specified).\\\\\n"
 "I5, I7 & Lexical diversity: MTLD (measure of textual lexical diversity) and distinct-2 on the first 100 words (pre-specified).\\\\\n"
 "I9--I11 & Reactive-coherence instruments that failed validation (exploratory).\\\\\n"
 "EAD, MATTR & Expectation-adjusted distinct and moving-average type--token ratio, length-robust lexical measures.\\\\\n"
 "NLI & Natural language inference.\\\\\n"
 "HL & Hodges--Lehmann estimate of the pseudomedian of paired differences.\\\\\n"
 "GEE & Generalized estimating equations, used for a cluster-robust odds ratio.\\\\\n"
 "$\\kappa$ & Cohen's (two raters) or Fleiss' (several raters) chance-corrected agreement.\\\\\n"
 "$d_z$ & Mean paired difference divided by the standard deviation of the differences.\\\\\n"
 "Lot D & The 96 eligible sentences re-annotated by two of the authors.\\\\\n"
 "Dev-$n$ & Entry $n$ of the deviations log (Table~\\ref{tab:dev}); ``Sim.\\ review'': prompted by a simulated review by LLM agents.\\\\\\bottomrule\n"
 "\\end{tabular}\n\\end{table}\n\n")
s = rd('partes/apendices.tex'); wr('partes/apendices.tex', glosario + s)
datasheet = ("\n\\section{Corpus Datasheet}\\label{app:datasheet}\n"
 "\\paragraph{Contents.} 54 campaigns (27 pairs, two arms) of 1\\,400 turns, 75\\,600 turns in Spanish, all synthetic: the GM text was generated by gemma-4-31B-it and the player turns by an LLM player; no real persons are involved. Each turn has the player action, the narration, the dice and the world-state snapshot written by the extractor; annotations and judge outputs are included.\n"
 "\\paragraph{Known defects.} The recorded status reached neither GM; in G1 the NPC actor spoke for NPCs recorded as not alive in every eligible turn of pairs 7--27; on lot D the recorded status is wrong for 0.25 of G1's and 0.48 of G2's eligible sentences; per-call logs exist from pair 7 and the output check from pair 18; from pair 4 the player shares the GM's model.\n"
 "\\paragraph{Content, licenses and uses.} The text was not filtered beyond provider defaults and may contain fictional violence and other mature themes; it is released with a content notice under CC BY 4.0 (code: MIT). It is intended for research on narrative consistency and its evaluation, not for training systems meant to deceive users.\n")
s = rd('partes/apendices.tex'); wr('partes/apendices.tex', s.rstrip('\n') + '\n' + datasheet)
print('ok v25')

# --- ajustes posteriores ---
rep('partes/res_i4.tex','A code audit shows that neither GM saw that state: the scene context omits the recorded status,','A code audit shows that neither GM saw the recorded status: the scene context omits it,')
s = rd('partes/res_rq4.tex'); i = s.index('\\begin{table}[!b]\\centering\\scriptsize'); j = s.index('\\end{table}', i) + len('\\end{table}')
tab = s[i:j]; wr('partes/res_rq4.tex', s[:i] + s[j:]); wr('partes/res_cost.tex', tab + '\n\n' + rd('partes/res_cost.tex'))
s = rd('partes/apendices.tex')
s = s.replace("\\section{Glossary}\\label{app:glossary}\n\\begin{table}[h]\\centering\\small\n", "\\section{Glossary}\\label{app:glossary}\n\\begin{center}\\small\n", 1)
k = s.index('\\section{What Was Known'); g = s[:k].replace("\\end{tabular}\n\\end{table}\n", "\\end{tabular}\n\\end{center}\n", 1); s = g + s[k:]
s = s.replace('\\begin{table}[h]', '\\begin{table}[!htbp]').replace('\\begin{figure}[h]', '\\begin{figure}[!htbp]')
wr('partes/apendices.tex', s)
print('ok ajustes')
