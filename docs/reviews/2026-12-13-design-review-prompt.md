You are reviewing the design of a small experiment BEFORE it is launched. Be adversarial and concrete.

Read: docs/design.md (the design), task/cases.json (all cases), task/start/ (what the agent gets),
task/reference/*.py and tests/test_controls.py (controls), harness/prompts.py (exact prompts per arm),
harness/runner.py, harness/evaluate_ws.py, harness/metrics.py (how it is run and measured).

The claim under test comes from a LinkedIn post (Vlad Tokarev, ~Nov 2026): AI coding agents patch
individual edge cases instead of stepping back and changing an earlier design decision; asking them
to rethink still leaves them anchored to existing code. You may search the web for related published
work (e.g. studies on agents and code design, incremental bug-fixing, overfitting to tests,
SWE-bench-style patch overfitting) and say whether the design should reproduce or align with any of it.

Answer, in English, with these sections:
1. Validity threats that would make a result uninterpretable (construct validity of "patch vs redesign"
   as measured by held-out cases; fairness/deducibility of each held-out case from the visible ones and
   the README; ambiguous expected values; leakage; prompt confounds between arms).
2. For each held-out case in task/cases.json: is it fairly deducible? List any you would change, with
   the replacement.
3. Harness bugs you can see in the code (status classification, evaluation, resumability, docker usage).
4. Whether the pilot's ceiling/floor decision rule is sensible, and what pilot outcome should stop or
   change the full run.
5. A ranked list of the changes you would require before launching the pilot (must-fix vs nice-to-have).
Do not modify any file.
