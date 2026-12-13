You reviewed this experiment twice today: the design (docs/reviews/2026-12-13-codex-design-review.md) and the
pilot results (docs/reviews/2026-12-13-codex-results-review.md). Following your results review, two harder
tasks (duration2, rooms) were built but failed a control gate (see docs/design.md, "Follow-up tasks"). A third
task, duration3, is now ready for pilot 2: docs/design.md "Amendment 2", task/duration3/ (start/, cases.json,
build_cases.py, reference/redesign.py, reference/incremental.py), harness/prompts.py, harness/taskgen.py
(report_lines with per-batch rules). Be adversarial. Do not modify any file.

Answer in English:
1. Is every held-out case fairly deducible from README + rules + reports by the batch in from_batch? List
   any to change, with a replacement.
2. Is the incremental control a credible "careful patcher anchored on the table"? Too weak or too strong?
   Would a reasonable engineer anchored on this code generalise further than it does? If so, what should
   the control do, and does the task still discriminate?
3. Do the start code, its comment ("to support a new shape, add an entry") or the stated rules push the
   agent too hard in either direction (making the result a prompt artefact rather than evidence about
   anchoring)? Propose neutral wording if needed.
4. Harness changes since the pilot (multi-task taskgen, prompts, evaluator ops support, metrics, summary,
   review): any bug that would corrupt pilot 2?
5. Must-fix list before launch (ranked), then nice-to-have.
