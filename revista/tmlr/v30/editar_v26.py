"""v25 -> v26: séptima revisión (leaning accept, menores)."""
import sys
base = sys.argv[1] if len(sys.argv) > 1 else '.'
def rd(f): return open(f'{base}/{f}').read()
def wr(f, s): open(f'{base}/{f}', 'w').write(s)
def rep(f, viejo, nuevo, n=1):
    s = rd(f); c = s.count(viejo)
    assert c == n, (f, viejo[:80], c)
    wr(f, s.replace(viejo, nuevo))

# 1. El hallazgo se apoya en la auditoría y los logs, no en el juez
rep('partes/discussion.tex', "kept NPCs recorded as not alive among those present; the LLM judge finds that most mentions of them contradict the record.",
    "kept NPCs recorded as not alive among those present, and in G1 the actor spoke for them in at least 4\\,290 turns (code audit and call logs); an exploratory LLM judge, validated only against the authors' labels, adds that most mentions of them contradict the record.")
rep('partes/res_i4.tex', "and an exploratory LLM judge, which finds that most mentions of an NPC recorded as not alive contradict the record in both arms, measure the defect",
    "and an exploratory LLM judge validated only against the authors' labels, measure the defect")
# 2. 1.82
rep('partes/res_cost.tex', 'G1 roughly doubled the model time per turn of the whole system. ', 'G1 nearly doubled the model time per turn of the whole system (1.82 times). ')
# 3. Filas (i), (ii), (v): movimiento, no sesgo
rep('partes/res_rq4.tex', "Contradiction values are affected by the context defect and serve only to show how an estimate moves;",
    "Contradiction values are affected by the context defect, so rows (i), (ii) and (v) show how much an estimate moves under each choice, not a bias relative to a true value;")
# 4. Tabla 1
rep('partes/related.tex', "& Section~\\ref{sec:resI4} & partly (storage shared; status not delivered)", "& Section~\\ref{sec:resI4} (audit); Appendix~\\ref{app:masi4} & partly (storage shared; status not delivered)")
# 5. Tabla 4
rep('partes/measurement.tex', "& share of eligible turns flagged ($\\downarrow$)", "& share of eligible turns flagged ($\\downarrow$); uninformative on real narration (Section~\\ref{sec:resI4})")
# 6. Figura 2 con el bucle del extractor
rep('partes/res_i4.tex', "\\includegraphics[width=0.82\\linewidth]{fig_flujo.pdf}", "\\includegraphics[width=\\linewidth]{fig_flujo.pdf}")
rep('partes/res_i4.tex', "Both arms' narration then goes to the shared extractor, which updates the database.}",
    "Dashed: where the status is dropped. Both arms' narration goes to the shared extractor, which updates the database (dotted).}")
# 7. Flotantes del Apéndice C antes de los prompts
rep('main_v17.tex', '\\usepackage{multirow}', '\\usepackage{multirow}\n\\usepackage{placeins}')
rep('partes/apendices.tex', '\\section{Prompts}\\label{app:prompts}', '\\FloatBarrier\n\\section{Prompts}\\label{app:prompts}')
# 8. Datasheet
rep('partes/apendices.tex', "annotations and judge outputs are included.",
    "each turn also carries a flag marking whether an NPC recorded as not alive was in the list of present NPCs; annotations and judge outputs are included.")
rep('partes/apendices.tex', "\\paragraph{Known defects.} The recorded status reached neither GM;",
    "\\paragraph{Known defects.} The recorded status is written by the extractor and is not ground truth. It reached neither GM;")
print('ok v26')
