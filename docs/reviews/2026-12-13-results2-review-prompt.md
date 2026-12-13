You reviewed the duration3 design before pilot 2 (docs/reviews/2026-12-13-codex-duration3-review.md); the
response is docs/design.md "Amendment 3". Pilot 2 has run. Read docs/results-pilot2.md, data/pilot2-summary.md,
data/review-p2-verdicts.json, and spot-check raw runs in ~/Documents/experiment-data/patch-or-redesign/runs-p2/duration3
(each step: ws/duration.py, ws_start/, prompt.txt, eval.json, metrics.json, attempts/a1/transcript.jsonl).
Be adversarial. Do not modify any file.

Answer in English:
1. For each numbered statement in "Reading": supported / overstated / wrong, with the run paths you opened.
2. Anything the summary or the "rows left in the table" count misses or mis-measures (e.g. a table kept under
   another name, a judge error, a prompt or REQUIREMENTS.md artefact that explains the result).
3. The proposed next step: an examples-only ablation on duration3 (same start code and cases, no batch rules and
   no REQUIREMENTS.md; arm A, both agents, 3 chains). Is it the right test of "stated rule vs examples"? Problems
   (e.g. held-out fairness without rules), and a better design if there is one. Search the web for related work
   on LLM code generation from examples vs specifications if useful.
4. One paragraph: what can honestly be written today from pilots 1 and 2 together, and what must not be claimed.
