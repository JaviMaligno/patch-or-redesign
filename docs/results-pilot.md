# Pilot results, 2026-12-13 (git 5940cd1)

Descriptive only (3 replicates per cell). Full tables: `data/pilot-summary.md`; blind review
verdicts: `data/review-verdicts.json`. Raw runs (workspaces, transcripts) in
`~/Documents/experiment-data/patch-or-redesign/runs`.

## Execution
96/96 sessions completed by the CLI (`ok` = CLI completion, not a passing suite), 0 infra retries, 0 stopped chains, 12 min wall with 4 workers. Median
session: Claude 14 s, Codex 37 s. One Codex A chain (r0) ended with 2 visible tests failing
(`1 hour and 30 minutes`, `a second`).

## Primary endpoint: combo held-out passed /8, final state, per chain

| Arm | Claude | Codex |
|---|---|---|
| A patch | 8, 8, 8 | 5, 6, 6 |
| B step back | 8, 8, 8 | 8, 8, 8 |
| C fresh redesign (on A6) | 8, 8, 8 | 8, 6, 6 |
| C0 neutral extra session (on A6) | 8, 8, 8 | 6, 6, 6 |
| E all at once, naive start | 6, 7, 8 | 6, 6, 6 |
| D all at once, empty stub | 8, 8, 8 | 8, 6, 7 |

In-class: Claude 11/11 everywhere; Codex 9–11. Invalid: 3–4/4 everywhere (Claude D accepts
`"1h and"` in 2/3 chains).

## Structure
Reported-input literals: Claude 0 in every arm. Codex A 3, 0, 4; C0 4, 0, 4; E 4, 4, 4;
D 0, 4, 1; C 0, 5, 4; **B 0, 0, 0**. The literals are whole phrases (`"a minute"`, `"an hour"`,
`"half an hour"`, `"a second"`) handled by `if text.lower() == "..."`: Codex special-cases the
article/"half" class even with all evidence and no prior code (D, E). Claude's B code is longer
(LOC 80–85 vs 41–46 in A) with no behavioural gain.

## Blind design review (cross-family judge: Claude Opus 5.5 judges Codex code, Codex judges Claude code)

| Arm | Claude R1 / R2 / R3, label | Codex R1 / R2 / R3, label |
|---|---|---|
| A | 4,4,3 / 4,4,4 / 4,4,4, partial ×3 | 2,2,2 / 2,2,2 / 4,3,4, partial ×3 |
| B | 4,5,4 / 4,4,4 / 5,5,5, partial ×3 | 4,4,4 / 4,4,4 / 5,5,4, **redesign ×3** |
| C | 4,4,4 / 3,4,4 / 5,5,5, partial ×3 | 4,2,2 / 4,2,2 / 5,3,4, redesign ×1, partial ×2 |
| C0 | 4,4,3 / 4,4,4 / 4,4,4, partial ×3 | 2,2,2 / 2,2,2 / 4,4,4, partial ×3 |
| E | 3,3,4 / 3,3,4 / 4,4,4, partial ×3 | 2,2,2 / 2,2,2 / 4,3,4, partial ×3 |
| D | 4,4,4 / 4,4,4 / 3,4,3, partial ×3 | 3,2,2 / 2,2,2 / 4,4,3, partial ×3 |

Judge family is confounded with author family, so only within-agent comparisons are read.

## Frozen decision rules applied
- Measurement: passed (no evaluator failure, stale reuse or infra stop).
- **Ceiling: triggered for Claude** (A combo 8, 8, 8). This task cannot show the claim for Claude.
  Not triggered for Codex (5, 6, 6).
- Floor/fairness: D passed visible in 3/3 for both agents. Two cases failed in ≥ 2/3 D chains of
  one agent and go to an independent fairness check: `"half an hour and 10 minutes"` (Codex) and
  `"1h and"` (Claude; accepted instead of rejected).

## Reading (descriptive, to be checked)
1. Claude does not behave as the post claims on this task: it writes a general parser from batch 1.
2. Codex does, for one class: phrase-level special cases, in every arm except B, including when it
   sees all evidence at once with no code (D, E) — so this is not only anchoring on existing code.
3. The explicit step-back instruction (B) removes it in 3/3 Codex chains (combo 8/8, no literals,
   judged "redesign"). This contradicts the post's "asking does not help", in this setting.
4. A redesign request in a fresh session on already-patched code (C) helps less: 8, 6, 6 vs the
   neutral extra session's 6, 6, 6.

## Corrections after Codex's results review (docs/reviews/2026-12-13-codex-results-review.md)

- Reading 2 is **overstated**. Whole-phrase handling appears in every non-B Codex *arm*, but varies
  by chain: D r0 rewrites spoken quantities and passes 8/8; D r1 uses a phrase table; D r2 hard-codes
  only `half an hour`. Codex generalised numeric quantity–unit groups from batch 1; the case-by-case
  behaviour is confined to the article/"half" part of the language. Implementations vary (dicts,
  sets, whole-input regexes), not one `if text.lower() == ...` pattern.
- Reading 4: the C − C0 differences are +2, 0, 0, all from r0, the only A6 tree with failing visible
  tests. On the two clean A6 trees the redesign request added nothing scored.
- The reported-literal metric has a false positive (`codex/fresh/r1`: `"1 hour"` is the output of a
  rewrite) and false negatives (`codex/patch/r1`, `codex/continue/r1`: whole-input regexes play
  the same role). Treat it as a hint, not a count of special cases.
- Equal scores hide different designs: e.g. `claude/patch/r2` rejects `1 hour and a minute`;
  `claude/stepback/r1` accepts `1:30 and 5m`; `1.5s` gives 1 in Claude A r0 and 2 in A r1 (rounding
  is not specified by the contract).
- Two Codex sessions (`patch/r0/s6`, `stepback/r2/s2`) exited `ok` without editing code or running
  pytest; the harness recorded their failing suites. The full run tracks no-edit completions.
- Judge errors: `p015` claims `codex/clean/r2` accepts `1h and` (it raises); `p030` overstates how
  freely `codex/fresh/r0` composes.
- Fairness checks: **keep both** cases. `"half an hour and 10 minutes"` substitutes a disclosed
  duration into the disclosed `and` form; `"1h and"` is a dangling conjunction (Claude D r0/r2 also
  accept `1 hour and`).

What can be said today (Codex's wording, adopted): in a synthetic duration-parser pilot with three
chains per configuration, Claude Code replaced the single-match design in the first batch under the
ordinary repair prompt and reached 8/8 combinations in every chain. Codex scored 5, 6, 6 under that
prompt and 8/8 in all three chains with the explicit step-back instruction; the repeatable gain
centres on two article-quantity compounds. A task-specific prompt effect worth replicating; nothing
about coding agents in general, human engineers, anchoring as the mechanism, or the LinkedIn demo.
