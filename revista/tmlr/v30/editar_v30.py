"""v29 -> v30: remisión de 6.2, «always longer», comparación léxica a RQ2."""
import sys
base = sys.argv[1] if len(sys.argv) > 1 else '.'
def rd(f): return open(f'{base}/{f}').read()
def wr(f, s): open(f'{base}/{f}', 'w').write(s)
def rep(f, viejo, nuevo, n=1):
    s = rd(f); c = s.count(viejo)
    assert c == n, (f, viejo[:80], c)
    wr(f, s.replace(viejo, nuevo))

rep('main_v17.tex', 'later appear in another state (Appendix~\\ref{app:d42})', 'later appear in another state (Appendix~\\ref{app:masi4})')
rep('main_v17.tex', "MA's narrations were always longer, so adjusting for length meant extrapolating beyond any observed SC length;",
    "MA's narrations were longer, with campaign means that overlapped in only two campaigns of each arm, so adjusting for length meant extrapolating beyond the observed lengths;")
rep('main_v17.tex', '\\item \\textbf{RQ2} (gap b). Did the recorded world state stay stable over 1\\,400 turns, and did lexical diversity change?',
    '\\item \\textbf{RQ2} (gap b). Did the recorded world state stay stable over 1\\,400 turns, and how did lexical diversity differ between the designs and change over the campaign?')
rep('main_v17.tex', '\\subsection{Stability of the recorded state over the campaign (RQ2)}', '\\subsection{Stability of the record and lexical diversity (RQ2)}')
# mover la tabla léxica y su párrafo de 6.1 a 6.2
s = rd('partes/res_i4.tex')
i = s.index('\\begin{table}[t]\\centering\\small\n\\caption{Paired MA$-$SC lexical contrasts')
lex = s[i:].strip('\n')
s = s[:i].rstrip('\n') + '\n'
s = s.replace(' This section describes that defect and its size, then what the contradiction measures can and cannot say, and then the lexical results.',
              ' This section describes that defect and its size, and then what the contradiction measures can and cannot say.')
wr('partes/res_i4.tex', s)
assert lex.count('\\paragraph{Lexical diversity.}') == 1
rep('main_v17.tex', 'Neither lexical measure degraded in SC (Page test,', lex + '\n\nOver the campaign, neither lexical measure degraded in SC (Page test,')
print('ok v30')
