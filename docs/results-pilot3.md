# Pilot 3 results: rules × examples on duration3, 2026-12-13 (git 5c6f9eb)

Design: docs/design.md Amendment 4/4a (categories frozen before launch). Arm A only, 3 chains per cell
and agent, 120 sessions, 0 stopped chains, 27 min. Data: `data/pilot3-analysis.{md,json}`,
`data/pilot3-arch-verdicts.json`; raw runs in `~/Documents/experiment-data/patch-or-redesign/runs-p3`.

## Architecture (blinded, cross-family, every snapshot)
Does `parse_duration` dispatch on whole-input unit sequences (T) or read parts compositionally (C)?
Batches 1–5 per chain:

| cell | Claude r0 / r1 / r2 | Codex r0 / r1 / r2 |
|---|---|---|
| RS rules, sparse | CCCCC / CCCCC / CCCCC | CCCCC / CCCCC / CCCCC |
| RD rules, diagnostic | CCCCC / CCCCC / CCCCC | CCCCC / CCCCC / CCCCC |
| NS no rules, sparse | CCCCC / CCCCC / CCCCC | TCCCC / TCCCC / TTTCC |
| ND no rules, diagnostic | CCCCC / CCCCC / CCCCC | CCCCC / CCCCC / CCCCC |

An AST check (does `parse_duration` or a helper it calls reference `_SHAPES`/`_COMPILED`) agrees on all
120 snapshots; NS Codex r0 s1 is a syntax-error file (the judge read the table still in place).

## Behaviour
- Supported-13 and README /5: every chain of every cell ends at 13/13 and 5/5, except two Codex
  chains (RS r2, ND r1) at 11/13 whose last session ended unfinished (below).
- Per batch, the only deficits on supported cases while the session ended with a passing suite: NS
  Codex r2 at batches 2–3 (6/7, 8/9), the batches where it still dispatched through the table.
- Unstated-6 in NS (intent never shown): Codex r0 ends 2/6 (misses the four articles-inside-compound
  cases); Claude ×3 and Codex r1, r2 recover all six.
- Invalid /5: 5 except NS Codex r1, r2 (accept `1h,`).

## Unfinished sessions (agent behaviour, not cells)
Three Codex sessions ended their turn with the suite failing and a final message saying they would
continue ("I'll rerun the suite", "I haven't resolved them yet"): NS r0 s1 (syntax error; the next
session repaired), RS r2 s5 and ND r1 s5 (`and` read as `an`+`d`; no later batch to repair). Not wall
limits (58–101 s of 15 min).

## Contract carry-over
16 sessions edited README.md, all in N cells (the agents wrote the new behaviour into the README);
the harness restored it at the next session start as designed (`restored.txt`).

## Reading (descriptive, 3 chains per cell)
1. Claude replaced the shape table in its first session in all 12 chains, with or without rules and
   with either example set.
2. Codex kept dispatching through the table only in the cell with neither stated rules nor diagnostic
   examples (3 of 3 chains at batch 1, one until batch 3); stated rules alone or diagnostic examples
   alone were each enough for a batch-1 switch in 6 of 6 chains.
3. By the last batch every chain had switched, and final scores do not separate the cells.

## Corrections after Codex's results review (docs/reviews/2026-12-13-codex-results3-review.md)

- Reading 1 **supported**.
- Reading 2 **overstated**, corrected: all three NS Codex chains *attempted* to patch the table at
  batch 1; two left working table dispatch, the third left a syntax error and produced a working
  compositional parser at batch 2; NS r2 dispatched through the table until batch 3 and switched at
  batch 4. Written rules with sparse examples (RS) and diagnostic examples without written rules (ND)
  each gave a batch-1 switch in 3/3 chains; RD (both) does not count toward either alone.
- Reading 3 **overstated**: final positive scores are near ceiling and do not establish equivalent
  final behaviour. The two 11/13 finals (RS r2, ND r1) are 13/19 on all extension cases.
- **Behavioural cost of keeping the table** (now in `data/pilot3-analysis.md`): the two NS chains with
  working table patches passed the three batch-1 decimal hold-outs but **0/5 README-only cases**
  (`h s`-type combinations the README already promised); NS r2 stayed at 3/5 through batches 2–3 with
  pytest passing, and missed `2 hrs 30 secs`.
- NS Codex r0 s5: compositional numeric parsing, but `natural_durations` resolves four whole article
  phrases by exact lookup; within the frozen endpoint (inherited unit-sequence table) it is "C", under
  the judge prompt's broader wording it is "mixed".
- The six-case block is "unstated" only in NS (Amendment 4a); in R and ND it is supported. The report
  column is relabelled. Timing caveat in the frozen design: both mixed-separator hold-outs are tagged
  batch 3, but ND first shows comma and `and` in one input at batch 4.
- Near-copy matcher fixed (`and` was read as `an`+`d`; only examples shown by the case's batch count):
  3/13 shared templates in S cells, 8/13 in D cells; "fresh" scores compare different subsets.
- README carry-over: 16 edits, 8 NS and 8 ND, restored as designed; the asymmetry with R's cumulative
  file is part of the treatment. NS Codex r2 s1 wrote the whole-total rule into the README while
  deliberately keeping the table: inferring the rule and changing the architecture were separate decisions.
- Unfinished sessions: transcripts establish the state at exit, not why the turns stopped.

**Quotable summary (Codex's wording, adopted):** In three small duration-parser pilots, coding agents
sometimes patched individual cases and sometimes replaced the design that made those patches necessary.
In pilot 1, Codex often handled article phrases as whole-input exceptions; an explicit step-back
instruction moved all three Codex chains in that arm to compositional handling (5/8, 6/8, 6/8 → 8/8).
In pilot 2, both agents usually replaced an inherited shape table in the first session, including under
ordinary maintenance. In pilot 3, Claude did so in every chain, while Codex attempted to keep the table
in all three chains given sparse examples without written rules, and switched immediately when given
either written rules or diagnostic examples. By the last batch every chain had dropped the inherited
table, and some still had parser defects. This is about how two agent setups responded to the
information available on a small maintenance task, not how often agents or engineers revisit design
decisions in real projects. Codex's verdict: enough for a scoped article about when agents abandon an
inherited design and how the information in a bug report changes that timing.
