"""v19 -> v20: integra Dev-43 (auditoría de código y diagnósticos)."""
import sys
base = sys.argv[1] if len(sys.argv) > 1 else '.'

def rep(f, viejo, nuevo, n=1):
    p = f'{base}/{f}'
    s = open(p).read()
    c = s.count(viejo)
    assert c == n, (f, viejo[:80], c)
    open(p, 'w').write(s.replace(viejo, nuevo))

# ---------- Resumen: el estado no estaba en el prompt ----------
rep('main_v17.tex', "contradict that record, although it was in the game master's own context.",
    "contradict that record; a code audit shows that this status was stored in the shared database but reached neither game master's prompt, and that the multi-agent design had its character actor speak for these characters.")

# ---------- Diseño ----------
rep('partes/arch.tex', 'Before the GM acts, the system builds a scene context from the database for the NPCs present,',
    'Before the GM acts, the system builds a scene context from the database for the NPCs present (persona, bonds, secrets and disposition, but not the recorded status),')
rep('partes/arch.tex', 'From pair 18 on, an output check (code; Figure~\\ref{fig:arch}) regenerates, up to twice and in both arms, a narration that breaks character, talks about rules or narrates a fumble as a success.',
    'From pair 18 on, an output check (code; Figure~\\ref{fig:arch}) regenerates, up to twice and in both arms, a narration with a bracketed out-of-character comment (23 turns in G2, none in G1); talk about rules and fumbles narrated as success are only flagged.')

# ---------- Medición: detección de menciones ----------
rep('partes/measurement.tex', 'hypotheses are the narration sentences that name that NPC,',
    'hypotheses are the narration sentences that name that NPC, that is, that contain its full name (ignoring case and accents, at word boundaries) or its first name when that is capitalized and shared by no other NPC, without aliases or coreference,')

# ---------- Análisis: cómo se agrega cada instrumento ----------
rep('partes/analysis.tex', 'turn scores are averaged within blocks and block means within campaigns before any contrast.',
    'values are aggregated within each campaign before any contrast: for I4, the flagged share of the campaign\'s eligible turns; for I5 and I7, the mean of the seven block values.')

# ---------- Resultados 6.1 ----------
rep('partes/res_i4.tex', 'Over all valid turns of the 27 pairs, an exploratory estimand, the share was also higher in G1.',
    'Over all valid turns of the 27 pairs, an exploratory estimand, the share was also higher in G1. The arms check different mixes: missing or captured NPCs account for 0.73 of G1\'s eligible turns and 0.41 of G2\'s; on dead NPCs alone (6 pairs) the contrast is $+0.109$ [$-0.080$, $0.328$], $p=0.31$.')
rep('partes/res_i4.tex', 'finds a real contradiction in 0.94 of flagged sentences and in 0.93 of unflagged ones (Appendix~\\ref{app:validation}).',
    'finds a real contradiction in 0.94 of flagged sentences and in 0.93 of unflagged ones (0.93 and 0.92 weighted by cell size; Appendix~\\ref{app:validation}).')
rep('partes/res_i4.tex', '\\paragraph{Adherence to the state in context (exploratory).} An LLM judge that passed the acceptance rule on its point estimate checks every eligible sentence against the recorded state, taken as true (Table~\\ref{tab:judges}); it therefore measures whether the GM narrates in line with the state that its own context shows, whether or not that state is right for the story. It finds',
    '\\paragraph{Agreement with the recorded state (exploratory).} An LLM judge that passed the acceptance rule on its point estimate checks every eligible sentence against the recorded state, taken as true, whether or not that state is right for the story (Table~\\ref{tab:judges}). It finds')
rep('partes/res_i4.tex', '\\caption{Adherence to the state in context (exploratory).', '\\caption{Agreement with the recorded state (exploratory).')
rep('partes/res_i4.tex', 'In the 21 pairs with complete logs, the recorded state was in the GM\'s context for every eligible mention in G1 and for 94\\% in G2.',
    'A code audit shows that neither GM saw that state: the scene context omits the recorded status, and NPCs recorded as not alive stayed in the list of present NPCs (first listed in 0.94 of G2\'s eligible turns). In G1 that list is carried over from the previous turn without filtering by status, so in every eligible turn of pairs 7--27 the router sent the NPC actor to speak for the non-alive NPC, and its line was quoted in 0.82 of the narrations.')

# ---------- Costo ----------
rep('partes/res_cost.tex', 'but none to a status was accepted.',
    'but none to a status was accepted. Regenerations of the output check are not counted as calls; in 0.14 of G1\'s turns at least one NPC actor returned no line and the narrator went on without it.')

# ---------- Discusión ----------
s = open(f'{base}/partes/discussion.tex').read()
i = s.index('\\paragraph{Both designs contradict a state they have.}'); j = s.index('\\paragraph{What the comparison supports.}')
s = s[:i] + ('\\paragraph{Neither design received the state it contradicts.} The most transferable finding is descriptive. Both arms stored each NPC\'s status in the shared database, but the scene context passed to the GM omitted it and kept NPCs recorded as not alive among those present; the LLM judge finds that most mentions of them contradict the record. This matches NCP-Bench, where narrator agents show fact-conflict rates of 40--68\\% across models \\citep{ma2026ncpbench}, and ConStory-Bench, where factual contradictions are the most common consistency error in long stories \\citep{li2026constory}. Holding the memory mechanism constant controls what is stored, not what reaches the model; whether a fact is in a model\'s context has to be checked in the code that builds the prompt. The GM receives only the previous narration besides the scene context, so these absolute rates are specific to this memory design.\n\n') + s[j:]
open(f'{base}/partes/discussion.tex', 'w').write(s)
rep('partes/discussion.tex', 'With the model and the memory mechanism shared, this multi-agent design did not produce fewer contradictions.',
    'With the model and the memory mechanism shared, this multi-agent design did not show a lower flagged share. Part of its higher share may come from a defect of our implementation, not of multi-agent design: its NPC actor was asked to speak for non-alive NPCs carried over from the previous turn.')

# ---------- Amenazas ----------
rep('partes/limitations.tex', 'the treatment is a package of changes, so no component can be credited or blamed.',
    'the treatment is a package of changes, so no component can be credited or blamed. G1\'s list of present NPCs is carried over between turns without filtering by status, so its actor voices non-alive NPCs; this biases the contradiction comparison against G1.')

# ---------- Conclusiones ----------
rep('partes/conclusions.tex', 'Beyond the comparison, an exploratory LLM judge finds that both designs narrate against the state of their characters that is in their own context: most mentions of a character recorded as dead, missing or captured contradict the record.',
    'Beyond the comparison, an exploratory LLM judge finds that, in both designs, most mentions of a character recorded as dead, missing or captured contradict the record, a status that was stored but reached neither prompt: holding a memory mechanism constant does not ensure that the state reaches the model.')

# ---------- Apéndices ----------
rep('partes/apendices.tex', '\\section{Additional Exploratory Analyses (Dev-42)}', '\\section{Additional Exploratory Analyses (Dev-42 and Dev-43)}')
rep('partes/apendices.tex', 'Nov--1 Dec & Dev-36--Dev-42 sensitivity analyses after simulated reviews', 'Nov--2 Dec & Dev-36--Dev-43 sensitivity analyses and code audit after simulated reviews')
s = open(f'{base}/partes/apendices.tex').read()
k = s.index('Dev-42 & 01/12 & Sim.\\ review &'); e = s.index('\\\\', k) + 2
s = s[:e] + '\nDev-43 & 02/12 & Sim.\\ review & Aggregation of I4, presence list and NPC actor in G1, output check, weighted precision and false omission, status mix; code audit finds the recorded status absent from both prompts (the ``in context\'\' reading of Dev-31 came from a console line) & after\\\\' + s[e:]
# nota de Dev-43 al final de la sección de análisis adicionales
k = s.index('\\section{Paired Examples}')
s = s[:k] + ('\\paragraph{Diagnostics of Dev-43.} \\textit{Aggregation.} The frozen value of I4 per campaign is the flagged share of eligible turns; the mean of block values gives medians 0.370 (G1) and 0.271 (G2), HL $+0.004$ [$-0.110$, $0.142$], $p=0.92$. '
             '\\textit{Status in context.} Neither scene-context function passes an NPC\'s recorded status, and the NPC actor\'s persona does not include it. '
             '\\textit{Presence in G1.} Present NPCs are filtered by status when detected, but the list carried over from the previous turn and a fallback are not, and the router does not filter by status; over 4\\,290 eligible G1 turns of pairs 7--27 (1\\,681 flagged), the router sent the non-alive NPC to answer in all of them, and the actor\'s line was quoted in 0.82 (0.83 of flagged turns). '
             '\\textit{G1 operation} (21 campaigns, mean and median across campaigns): turns with a missing actor line 0.140 and 0.132; arbiter model calls 0.001 and 0; world agent, 2 proposals accepted (none of a status) and 2\\,745 rejected (1\\,815 for a non-existent entity, 845 by the database, 85 malformed). '
             '\\textit{Output check} (pairs 18--27): 23 regenerations in G2 and none in G1, all for bracketed comments; none used the second attempt. '
             '\\textit{Lot D weighted by cell size:} precision 0.93 [0.84, 1.00] and false omission 0.92 [0.80, 1.00]; dead NPCs 1.00 and 0.88, missing or captured 0.87 and 0.93.\n\n') + s[k:]
open(f'{base}/partes/apendices.tex', 'w').write(s)
print('ok v20')

# ---------- Recortes para volver a 12 páginas ----------
rep('partes/arch.tex', 'GM-side calls are those of the components that produce the GM\'s response, that is, all but the extractor and the player agent.',
    'GM-side: all components but the extractor and the player agent.')
rep('partes/res_i4.tex', 'The arms check different mixes: missing or captured NPCs account for 0.73 of G1\'s eligible turns and 0.41 of G2\'s; on dead NPCs alone (6 pairs) the contrast is $+0.109$ [$-0.080$, $0.328$], $p=0.31$.',
    'The arms check different mixes (missing or captured NPCs: 0.73 of G1\'s eligible turns, 0.41 of G2\'s); dead NPCs alone are in Figure~\\ref{fig:forest}.')
rep('partes/res_cost.tex', 'Regenerations of the output check are not counted as calls; in 0.14 of G1\'s turns at least one NPC actor returned no line and the narrator went on without it.',
    'Regenerations are not counted as calls; in 0.14 of G1\'s turns an NPC actor returned no line.')
rep('partes/discussion.tex', 'Part of its higher share may come from a defect of our implementation, not of multi-agent design: its NPC actor was asked to speak for non-alive NPCs carried over from the previous turn.',
    'Part of its higher share may come from an implementation defect, not from multi-agent design (Section~\\ref{sec:limitations}).')
rep('partes/discussion.tex', 'This matches NCP-Bench, where narrator agents show fact-conflict rates of 40--68\\% across models \\citep{ma2026ncpbench}, and ConStory-Bench, where factual contradictions are the most common consistency error in long stories \\citep{li2026constory}.',
    'This matches the fact-conflict rates of 40--68\\% of narrator agents in NCP-Bench \\citep{ma2026ncpbench} and the prevalence of factual contradictions in long stories \\citep{li2026constory}.')
print('ok recortes v20')
s = open(f'{base}/partes/impact.tex').read()
i = s.index('Use of AI.} The simulated'); j = s.index("accepted against the authors' annotation.", i) + len("accepted against the authors' annotation.")
s = s[:i] + 'Use of AI.} The simulated reviews of footnote~1 were run by LLM agents (Claude), not by people; the deviations they prompted are marked ``Sim.\\ review\'\' in Table~\\ref{tab:dev} and treated as exploratory. The same assistant is one of the LLM judges, accepted against the authors\' annotation.' + s[j:]
open(f'{base}/partes/impact.tex', 'w').write(s)
rep('partes/related.tex', ', and long-term conversational memory is studied with external stores and dedicated benchmarks \\citep{packer2023memgpt,maharana2024locomo}.',
    ', as does long-term conversational memory \\citep{packer2023memgpt,maharana2024locomo}.')
rep('partes/res_rq4.tex', '& recall falls to about a quarter; precision 0.94 equals false omission 0.93\\\\', '& recall falls to about a quarter\\\\')
print('ok recortes v20b')
rep('partes/conclusions.tex', 'RQ4: the comparison is fragile with respect to measurement: eligibility, length adjustment, length-sensitive metrics, the coverage of sentence-level NLI and synthetic validation each changed its significance or size, so they should be declared and checked before comparing narrative architectures.',
    'RQ4: each of the five measurement problems changed the significance or size of the comparison, so they should be declared and checked before comparing narrative architectures.')
rep('partes/impact.tex', 'their responses are stored under codes, and the correspondence between codes and identities is kept by the authors and is not released.',
    'their responses are stored under codes whose key is kept by the authors and not released.')
print('ok recortes v20c')
rep('partes/limitations.tex', 'The study was unfunded, and the budget fixed the number of pairs, the 1\\,400-turn horizon and the single run per arm and pair. For the same reason we could not run a matched-computation baseline',
    'Time and budget fixed the number of pairs, the 1\\,400-turn horizon and the single run per arm and pair, and we did not run a matched-computation baseline')
rep('main_v17.tex', "\\footnote{The authors used an AI assistant (Claude) to write code and analysis scripts, to edit the text and to run simulated pre-submission reviews; all analytic decisions and claims are the authors' own (Broader Impact Statement).}",
    "\\footnote{The authors used an AI assistant (Claude) for code, analysis scripts, editing and simulated pre-submission reviews; all analytic decisions and claims are the authors' own.}")
print('ok recortes v20d')
rep('main_v17.tex', "\\footnote{The authors used an AI assistant (Claude) for code, analysis scripts, editing and simulated pre-submission reviews; all analytic decisions and claims are the authors' own.}",
    "\\footnote{The authors used an AI assistant (Claude) for code, analysis scripts, editing and simulated pre-submission reviews, which were run by LLM agents, not by people; the deviations they prompted are marked ``Sim.\\ review'' in Table~\\ref{tab:dev} and treated as exploratory. All analytic decisions and claims are the authors' own. The same assistant is one of the LLM judges of Section~\\ref{sec:resI4}.}")
s = open(f'{base}/partes/impact.tex').read()
i = s.index('\\textit{Use of AI.}') if '\\textit{Use of AI.}' in s else s.index('Use of AI.}')
j = s.index("accepted against the authors' annotation.", i) + len("accepted against the authors' annotation.")
s = s[:i].rstrip() + s[j:]
open(f'{base}/partes/impact.tex', 'w').write(s)
print('ok uso de IA a la nota al pie')
