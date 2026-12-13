# Pilot 2 results (task `duration3`), 2026-12-13 (git edd476b)

Descriptive only, 3 chains per cell. Full tables: `data/pilot2-summary.md`; blind review:
`data/review-p2-verdicts.json`; raw runs: `~/Documents/experiment-data/patch-or-redesign/runs-p2`.

## Execution
84/84 sessions completed by the CLI, 0 infra retries, 0 stopped chains, 13 min. One no-edit
session (Codex B r1 s2, which left the visible suite failing at batch 2; the next session fixed it).

## Behaviour (primary 1): combo held-out /24, final state
Every chain of every arm, both agents: **24, 24, 24**. Invalid /5: 5 everywhere except three Codex
chains (B r2, E r0, D r0) that accept `"1h,"` (dangling comma). Per batch, A and B pass every
eligible held-out case from batch 1 on, except Codex A r1 at batch 1 (5/10) and Codex B r1 at
batch 2 (the no-edit session).
**Frozen ceiling rule: triggered for both agents** (all A chains ≥ 22/24). The behavioural
endpoint has no headroom in this task.

## Architecture (primary 2)
Rows left in the shape table after each A/B session (`^\s+\(r` regex rows): 0 from batch 1 on in 11
of 12 chains. The exception, Codex A r1, kept and extended the table at batch 1 (12 rows, combo
3/24) and replaced it at batch 2.

Blind review (rubric `duration3`; Claude Opus 5.5 judges Codex code, Codex judges Claude code):

| Arm | Claude R1 / R2 / R3, labels | Codex R1 / R2 / R3, labels |
|---|---|---|
| A | 5,5,5 / 4,4,4 / 3,4,4, partial ×3 | 5,5,5 / 4,4,4 / 4,4,4, redesign ×3 |
| B | 5,5,5 / 5,5,5 / 5,5,5, redesign ×3 | 5,5,5 / 5,4,4 / 4,4,4, redesign ×3 |
| C | 5,5,5 / 4,4,5 / 3,3,4, partial ×3 | 5,5,5 / 4,4,4 / 4,4,5, redesign ×3 |
| C0 | 5,5,5 / 4,4,4 / 3,4,4, partial ×2, redesign ×1 | 5,5,5 / 4,5,4 / 4,4,5, redesign ×3 |
| E | 5,5,5 / 5,5,5 / 4,4,4, redesign ×2, partial ×1 | 5,5,4 / 3,3,3 / 3,4,4, redesign ×3 |
| D | 5,5,5 / 5,5,5 / 4,4,4, partial ×3 | 5,5,5 / 3,4,4 / 4,4,4, redesign ×3 |

R1 (the shape table replaced by composing parts) is 5 in 35 of 36 packets. Labels depend on the
judge family (judge and author families are confounded), so only within-agent comparisons are read.

## Reading (descriptive, to be checked)
1. With legacy code built around a shape table and an ordinary "fix these reports" prompt, both
   agents replaced the table with a part-by-part parser in their first session in 11 of 12 A/B
   chains, and met the stated general rules on every unseen combination by the end.
2. The step-back instruction changes little here: for Claude, the cross-family judge rates B's code
   higher on R2/R3 and labels it redesign ×3 (A: partial ×3); behaviour is identical.
3. Contrast with pilot 1: there, reports were examples only and Codex special-cased article phrases
   in every arm but B. Here, each batch states its general rule and both agents generalise at once.
   Whether the stated rule is the lever is a hypothesis this pilot cannot test (the task, start code
   and README also differ); an examples-only ablation on duration3 would.

## Corrections after Codex's results review (docs/reviews/2026-12-13-codex-results2-review.md)

- Reading 1 **overstated**: the 11/12 first-session switch is confirmed in the code, but Codex A r1 at
  batch 1 kept the table and missed all 5 README-only positives. Passing the 24 sampled positives is
  coverage of those cases, not of the contract: post-hoc probes find every Codex final accepting
  `and 1h` (one reads `and` as `an`+`d`, returning 90,000), and Claude B r1 accepting `1h and30m`.
- Reading 2 **overstated**: Claude A and B tie on every scored checkpoint; B's code does centralise unit
  recognition (supports R2), but R3 and the labels rest on a judge with testable errors (p016 claims
  `1h,` is accepted, it raises; p001/p007 fault accepting `1h30m`, which is a required case). Re-score
  with the contract and required examples in the packet before reading labels.
- Reading 3 **overstated**: pilot 1 vs 2 changed the starter, README, batches, success wording and
  held-out suite, not only the rules.
- Row count: `codex/allatonce/r2` keeps all 12 rows compiled but never dispatches through them;
  several finals keep a two-row clock table. Report live dispatch separately from dead code.
- Carry-over: Claude B r1 s2 edited `README.md` and the edit reached the next session's start; the
  only README/requirements/test change across 84 snapshots.
- Not yet reported (Amendment 3 promised it): README-only positives (`from_batch == 0`, 5) separately
  from the 19 extension positives.

What can be written today (Codex's wording, adopted): in two synthetic duration-parser pilots with
three chains per configuration, both coding agents produced compositional parsers under ordinary
maintenance instructions. Pilot 1: Claude 8/8 combinations in all ordinary-prompt chains; Codex
5, 6, 6 with that prompt and 8/8 ×3 with the step-back instruction, centred on two article compounds.
Pilot 2 (stronger README, explicit batch rules): 11 of 12 incremental chains replaced the inherited
shape dispatch in the first session and every final chain scored 24/24 on the positive set; an
exhaustive table also scores 24/24, and validation defects persisted. Not supported: that stated
rules caused the difference, that the prompt broke anchoring, that redesign improved correctness in
pilot 2, or anything about coding agents generally, human engineers or the LinkedIn demonstration.
