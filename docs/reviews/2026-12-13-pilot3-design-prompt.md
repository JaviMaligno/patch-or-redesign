You reviewed pilot 2's results (docs/reviews/2026-12-13-codex-results2-review.md) and proposed crossing
rule presence with sparse vs diagnostic examples. The design is docs/design.md "Amendment 4". Read it,
task/make_variants.py, task/d3-*/cases.json (compare visible sets), task/duration3/build_cases.py (held-out
cases and tags), harness/prompts.py and harness/taskgen.py (how prompts and REQUIREMENTS.md are built,
with and without rules), and render a prompt per cell if useful (python3 -c "from harness import taskgen,
prompts; t=taskgen.get('d3-ND'); print(prompts.patch(t, t.visible_in(1)))"). Do not modify files.

Answer in English:
1. Verdict: launch / fix-then-launch / hold.
2. Must-fix problems: confounds between cells (e.g. D has guard-rail rejections and S none; D examples
   may leak held-out families; report count or ordering), unfair held-out cases per cell, prompt
   differences beyond the intended factor, harness issues.
3. For each extension held-out case, whether the information in each cell (N/S, N/D, R/S, R/D) determines
   the expected answer; list the cases that should be reported as "unstated intent" per cell.
4. Whether 3 chains per cell can show anything given pilot 2's ceiling, and what result would be
   informative vs uninformative.
