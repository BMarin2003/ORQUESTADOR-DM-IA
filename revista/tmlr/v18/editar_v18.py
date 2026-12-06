"""Ediciones v17 -> v18: símbolos y siglas en su primera aparición, IC de EAD,
orden de referencias internas. Se aplica sobre la fuente del repo copiada en este directorio."""
import sys, re
base = sys.argv[1] if len(sys.argv) > 1 else '.'

def rep(f, viejo, nuevo, n=1):
    p = f'{base}/{f}'
    s = open(p).read()
    c = s.count(viejo)
    assert c == n, (f, viejo[:70], c)
    open(p, 'w').write(s.replace(viejo, nuevo))

# --- Resumen e introducción ---
rep('main_v17.tex', 'Multi-agent game masters for LLM-run role-playing assume',
    'Multi-agent game masters for role-playing run by large language models (LLMs) assume')
rep('main_v17.tex', "agrees with the authors' annotation at $\\kappa=0.64$",
    "agrees with the authors' annotation at Cohen's $\\kappa=0.64$")
rep('main_v17.tex', 'An LLM acting as the game master (GM)',
    'A large language model (LLM) acting as the game master (GM)')
rep('main_v17.tex', 'The GMs differ in more than the number of agents (Table~\\ref{tab:control}), so the treatment is the design as a whole.',
    'The GMs differ in more than the number of agents (Section~\\ref{sec:design}), so the treatment is the design as a whole.')

# --- Diseño ---
rep('partes/corpus.tex', '(FP8 according to the provider)', '(8-bit floating-point weights, FP8, according to the provider)')
rep('partes/arch.tex', 'Calls: median model calls per turn, pairs 7--27.',
    '$T$: sampling temperature. Calls: median model calls per turn, pairs 7--27.')

# --- Medición ---
rep('partes/measurement.tex', 'instruments that failed validation are listed in Appendix~\\ref{app:dev}.}',
    'instruments that failed validation are listed in Appendix~\\ref{app:dev}. $\\tau$: threshold on the contradiction probability. $\\downarrow$: lower is better; $\\uparrow$: higher is better.}')
rep('partes/measurement.tex', 'and a turn is flagged if any pair exceeds $\\tau=0.8$, fixed on a development split.',
    'and a turn is flagged if the contradiction probability of any pair exceeds the threshold $\\tau=0.8$, fixed on a development split.')
rep('partes/measurement.tex', 'reached $\\kappa\\geq0.6$, a rule frozen before labeling',
    "reached Cohen's $\\kappa\\geq0.6$, a rule frozen before labeling")
rep('partes/measurement.tex', 'reached only $\\kappa=0.29$ (Fleiss) on contradiction',
    "reached only Fleiss' $\\kappa=0.29$ on contradiction")

# --- Análisis ---
rep('partes/analysis.tex', 'with exact 95\\% intervals', 'with exact 95\\% confidence intervals (CI)')
rep('partes/analysis.tex', 'a marginal GEE estimates', 'a marginal model fitted by generalized estimating equations (GEE) estimates')
rep('partes/analysis.tex', 'could detect only standardized effects $d_z\\geq0.95$ at 80\\% power',
    'could detect at 80\\% power only standardized paired effects $d_z\\geq0.95$ ($d_z$: mean paired difference divided by the standard deviation of the differences)')

# --- Resultados ---
rep('partes/res_i4.tex', 'Paired G1$-$G2 contrasts: median per arm and Hodges--Lehmann (HL) estimate with exact 95\\% interval.',
    'Paired G1$-$G2 contrasts: median per arm (Med.) and Hodges--Lehmann (HL) estimate with exact 95\\% CI. Instr.: instrument.')
rep('partes/res_rq4.tex', 'Expectation-adjusted distinct per campaign: $-0.050$ [$-0.056$, $-0.045$]',
    'Expectation-adjusted distinct per campaign: $-0.050$ [$-0.057$, $-0.044$]')

# --- Impacto ---
rep('partes/impact.tex', 'the NSP-ML weights are those published by', 'the next-sentence-prediction weights (NSP-ML) are those published by')

# --- Apéndices ---
rep('partes/apendices.tex', '\\caption{Chronology of the study.}\\label{tab:crono}',
    '\\caption{Chronology of the study. Dev-$k$: entry $k$ of the deviations log (Table~\\ref{tab:dev}).}\\label{tab:crono}')
rep('partes/apendices.tex', 'When the addendum was written (17~November~2026),',
    'Table~\\ref{tab:crono} gives the chronology of the study. When the addendum was written (17~November~2026),')
rep('partes/apendices.tex', 'census of non-alive NPCs, state reversals, EAD, periods,',
    'census of non-alive NPCs, state reversals, expectation-adjusted distinct (EAD), periods,')
s = open(f'{base}/partes/apendices.tex').read()
nW = s.count('$W=50$') + s.count('$W=500$')
s = s.replace('MATTR $W=50$', 'MATTR with a 50-word window').replace('MATTR, $W=500$', 'MATTR, 500-word window')
s = s.replace('MATTR with $W=500$', 'MATTR with a 500-word window').replace('$W=50$ enters only', 'The 50-word window enters only').replace('with $W=50$ it passes', 'with a 50-word window it passes')
assert '$W=' not in s, re.findall(r'.{40}\$W=.{20}', s)
open(f'{base}/partes/apendices.tex', 'w').write(s)
rep('partes/apendices.tex', 'Reacted to the loss of diversity ($\\delta=-1.00$)', "Reacted to the loss of diversity (Cliff's $\\delta=-1.00$)")
rep('partes/apendices.tex', 'Failed roll inversion (AUROC 0.52)', 'Failed roll inversion (area under the ROC curve, AUROC, 0.52)')
print('ok; W reemplazados:', nW)

# --- Nombres que corresponden con la figura y las tablas ---
rep('partes/arch.tex', 'From pair 18 on, a narration that breaks character is regenerated up to twice in both arms.',
    'From pair 18 on, an output check (code; Figure~\\ref{fig:arch}) regenerates, up to twice and in both arms, a narration that breaks character, talks about rules or narrates a fumble as a success.')
rep('partes/corpus.tex', 'Safeguards (from pair 18 in both arms)', 'Output check (from pair 18, in both arms)')
rep('partes/corpus.tex', 'Memory content (109 vs.\\ 242 NPCs)', 'Memory content (109 NPCs in G1 vs.\\ 242 in G2)')
rep('partes/arch.tex', '(109 against 242 NPCs in the database)', '(109 NPCs in the database of G1 against 242 in G2)')
rep('partes/measurement.tex', "Three instruments added for reactive coherence (grounding in the turn's source, next-utterance fit and responsiveness to the action)",
    "Three instruments added for reactive coherence (grounding in the turn's source, I9; next-utterance fit, I10; and responsiveness to the action, I11)")
rep('partes/res_rq4.tex', 'Grounding instrument, given a pairing:', 'Grounding instrument (I9), given a pairing:')

# --- Una sola forma de reportar el error del estado (igual que Resultados y Apéndice H) ---
rep('partes/limitations.tex', "in the authors' reference that state is correct for only 0.45 of G2's eligible sentences (0.70 in G1), with eight items per cell;",
    "in the authors' reference that state is wrong for 0.48 of G2's eligible sentences and 0.25 of G1's, and undecidable for a further 0.07 and 0.04 (Appendix~\\ref{app:d42}), with eight items per cell;")

# --- Orden de lectura: la Tabla 7 no debe aparecer antes de la sección 6.4 ---
rep('partes/res_rq4.tex', '\\begin{table}[t]\\centering\\scriptsize', '\\begin{table}[!b]\\centering\\scriptsize')

# --- Conclusiones en el orden de las preguntas ---
s = open(f'{base}/partes/conclusions.tex').read()
assert s.startswith('In 27 matched pairs')
open(f'{base}/partes/conclusions.tex', 'w').write(
"In 27 matched pairs of 1\\,400-turn Spanish D\\&D campaigns, with the model and the memory mechanism held constant, the answers to the four questions are these. RQ1: the multi-agent GM did not produce fewer contradictions of the recorded world state than the single-call GM; most estimates point the other way, but the evidence does not confirm it, and lexical differences were practically zero. RQ2: the single-call GM did not degrade over the campaign on the lexical measures, the multi-agent GM showed only a small exploratory decline in MTLD, and degradation of contradictions could not be tested. RQ3: the multi-agent GM made 2.86 times as many GM-side calls. RQ4: the comparison is fragile with respect to measurement: eligibility, length adjustment, length-sensitive metrics, the coverage of sentence-level NLI and synthetic validation each changed its significance or size, so they should be declared and checked before comparing narrative architectures. Beyond the comparison, both designs contradict the state of their characters although that state is in their context: most mentions of a character recorded as dead, missing or captured contradict the record.\n")
print('ok bloque 2')

# --- Trabajos relacionados (solo en la fuente del repo) ---
import os
if 'Reported values are taken from the full text' in open(f'{base}/partes/related.tex').read():
    rep('partes/related.tex', 'and an XLM-R model extends them', 'and an XLM-RoBERTa (XLM-R) model extends them')
    rep('partes/related.tex', 'lexical diversity is measured by distinct-$n$, MTLD and MATTR',
        'lexical diversity is measured by distinct-$n$ (the share of distinct $n$-grams), the measure of textual lexical diversity (MTLD) and the moving-average type--token ratio (MATTR)')
    rep('partes/related.tex', '& Tables~\\ref{tab:main} and~\\ref{tab:judges} &', '& Section~\\ref{sec:resI4} &')
    rep('partes/related.tex', 'LLM as RPG engine', 'LLM as role-playing game engine')
    rep('partes/related.tex', 'questionnaire ($-3$ to $+3$), $N=12$', 'questionnaire ($-3$ to $+3$), 12 players')
    for nombre, clave in [('FIREBALL &', 'zhu2023fireball'), ('CALYPSO &', 'zhu2023calypso'), ('RPGBench &', 'yu2025rpgbench'),
                          ('NCP-Bench &', 'ma2026ncpbench'), ('NARRA-Gym &', 'huang2026narragym'), ('ConStory-Bench &', 'li2026constory'),
                          ('MAGNET &', 'ho2026magnet')]:
        rep('partes/related.tex', '\n' + nombre, '\n' + nombre[:-2] + ' \\citep{' + clave + '} &')
    for nombre, clave in [('J{\\o}rgensen et al. &', 'jorgensen2025static'), ('Tran and Kiela &', 'tran2026single'), ('Jwalapuram et al. &', 'jwalapuram2026illusion')]:
        rep('partes/related.tex', '\n' + nombre, '\n\\citet{' + clave + '} &')
    rep('partes/related.tex', 'Reported values are taken from the full text of each source.}',
        'Reported values are taken from the full text of each source; their tasks and metrics differ, so they are not directly comparable.}')
    print('ok related')
rep('partes/arch.tex', 'width=0.58\\linewidth]{fig_arch.pdf}', 'width=0.72\\linewidth]{fig_arch.pdf}')
print('ok figura 1')
