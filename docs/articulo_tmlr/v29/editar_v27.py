"""v26 -> v27: octava revisión (ciega). Fidelidad del tratamiento; I4 = sensibilidad baja,
especificidad no estimable; problemas como ilustraciones; generalidad acotada; cifras unificadas."""
import sys
base = sys.argv[1] if len(sys.argv) > 1 else '.'
def rd(f): return open(f'{base}/{f}').read()
def wr(f, s): open(f'{base}/{f}', 'w').write(s)
def rep(f, viejo, nuevo, n=1):
    s = rd(f); c = s.count(viejo)
    assert c == n, (f, viejo[:80], c)
    wr(f, s.replace(viejo, nuevo))

rep('main_v17.tex', '\\title{What Reaches the Prompt: A Case Study of Measurement Failures When Comparing LLM Game Masters in Spanish \\textit{Dungeons \\& Dragons}}',
    '\\title{What Reaches the Prompt: A Treatment-Fidelity Audit of Multi-Agent and Single-Call LLM Game Masters for Spanish-Language \\textit{Dungeons \\& Dragons}}')
rep('main_v17.tex', "We report the study as a case of how a context-delivery defect and known measurement problems change such a comparison: a contradiction detector with a recall of 0.93 on injected errors did not discriminate on real narration;",
    "The treatment was therefore not delivered as designed. We report the study as a treatment-fidelity audit and illustrate how known measurement problems move the estimates of such a comparison: a contradiction detector that caught 0.93 of injected errors caught about a quarter of the real ones;")
rep('main_v17.tex', "Each changed the significance or the size of an estimate; the sign change under length adjustment is between two intervals that include zero.",
    "Each moved an estimate; without a true value, these are illustrations, not measured biases, and the sign change under length adjustment is between two intervals that include zero.")
rep('main_v17.tex', "\\item \\textbf{An audit of what reached each model} (gaps a, b):", "\\item \\textbf{A treatment-fidelity audit of what reached each model} (gaps a, b), the check that experimental designs call a manipulation check:")

# I4: sensibilidad baja; especificidad no estimable
rep('partes/res_i4.tex', "The pre-specified contradiction flag is therefore uninformative on real narration: it captures an estimated 0.27 of the real contradictions in G1 and 0.23 in G2, against a recall of 0.93 on injected errors, and its count follows how often each design narrates an NPC recorded as not alive.",
    "Since neither model was told the status, a high contradiction rate is expected and describes the pipeline, not the model. Only 4 of the 61 sentences with a visible state do not contradict it, so the flag's specificity cannot be estimated; what the data support is its low sensitivity on real narration: it captures an estimated 0.27 of the real contradictions in G1 and 0.23 in G2, against 0.93 on injected errors, and its count follows how often each design narrates an NPC recorded as not alive.")
rep('partes/measurement.tex', "uninformative on real narration (Section~\\ref{sec:resI4})", "low sensitivity on real narration (Section~\\ref{sec:resI4})")
rep('partes/discussion.tex', "and the pre-specified detector does not discriminate.", "and the pre-specified detector has low sensitivity on real narration.")
rep('partes/limitations.tex', "The flag does not discriminate within eligible sentences, and it checks", "The flag has low sensitivity on real narration and an unestimable specificity, and it checks")

# Generalidad acotada y MAST
rep('partes/discussion.tex', "The most transferable finding is descriptive.",
    "The main finding is descriptive and shown for this system only; the defect belongs to the specification and system-design failures of multi-agent systems \\citep{cemri2025why}.")

# Problemas como ilustraciones
rep('partes/res_rq4.tex', "Each of the five measurement problems changed the significance or the size of an estimate in this case.",
    "Each of the five measurement problems moved an estimate in this case; with no true value, the rows illustrate how a choice moves an estimate rather than measure a bias.")
rep('partes/conclusions.tex', "Each of five known measurement problems changed the significance or size of an estimate (RQ4).",
    "Each of five known measurement problems moved an estimate, which illustrates, without a true value, how fragile such a comparison is (RQ4).")

# Cifras unificadas
rep('partes/res_i4.tex', "These differences are small, within 1\\% of G2's median, except", "These differences are small, within 1\\% of G2's median (5\\% for per-turn expectation-adjusted distinct), except")
rep('partes/apendices.tex', "EAD over whole campaigns differs more ($-0.050$ [$-0.056$, $-0.045$]).", "EAD over whole campaigns differs more ($-0.050$, 90\\% interval [$-0.056$, $-0.045$]; 95\\% [$-0.057$, $-0.044$]).")
print('ok v27')
rep('main_v17.tex', "game master for Spanish \\textit{Dungeons \\& Dragons} that share", "game master for Spanish-language \\textit{Dungeons \\& Dragons} that share")
