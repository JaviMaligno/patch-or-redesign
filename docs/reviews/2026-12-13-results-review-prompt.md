You reviewed this experiment's design before the pilot (docs/reviews/2026-12-13-codex-design-review.md);
the changes made in response are in docs/design.md, "Amendment 1". The pilot has now run.

Read docs/results-pilot.md, data/pilot-summary.md, data/review-verdicts.json, and spot-check raw runs in
~/Documents/experiment-data/patch-or-redesign/runs (each step has ws/duration.py, prompt.txt, eval.json,
metrics.json, attempts/a1/transcript.jsonl). Be adversarial. Do not modify any file.

Answer in English:
1. Is each numbered statement in "Reading" supported by the data? For each: supported / overstated / wrong,
   with the evidence you checked (name the run paths you opened).
2. Anything in the raw runs that the summary misses or mis-measures (e.g. a literal that is not
   special-casing, an arm whose code differs from what the table suggests, judge errors).
3. The two fairness-check cases ("half an hour and 10 minutes", "1h and"): are they fair given what the
   agent saw by batch 6? Keep, replace (with what), or drop.
4. What the full run must change, given Claude hit the ceiling: concrete proposals for a harder task or
   second domain where a reasonable patcher and a redesign diverge for Claude too, and whether the
   Codex-only finding is worth a full run on its own. Search the web for related published work if useful.
5. One paragraph: what could honestly be written about this pilot today, and what must not be claimed.
