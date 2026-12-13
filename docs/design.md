# Patch or redesign? Design (pilot), 2026-12-13

## Claim under test

A LinkedIn post by Vlad Tokarev (Nov 2026, ~2.3k reactions; no code or data published)
argues that AI coding agents do not step back. When a human engineer hits a bug, they can
question an earlier design decision and change the system so that a whole class of
problems disappears. Agents patch the single case. Asking an agent explicitly to ignore
existing patterns and rethink still leaves it anchored to the code it was given. The post
illustrates this with an animation of both approaches on the same 24 edge cases.

**This is not a reproduction.** The post's 24 cases and task are not public. This is our
own operationalisation of the claim, and any write-up must say so.

Related prior work of ours: `agent-abstractions` study 3 (Oct 2026) found that a directed
refactor step (arm RC) was the only lever that improved judged maintainability in all
three agents. That partly contradicts the post's last sentence, but it measured copies and
duplication, not whether a design change makes a class of bugs vanish. This study measures
the latter, behaviourally.

## Task

`parse_duration(text) -> int` (seconds) for a task tracker's time-estimate field. The
start tree is a deliberately naive design: one anchored regex `^(\d+)([hms])$`. That
regex is the earlier design decision that keeps producing bugs: almost every report
below is a symptom of "one regex over the whole string" instead of "normalise, then
tokenise a small grammar".

- `initial`: 9 tests shipped with the start tree (3 valid, 6 that must raise). They pass.
- `visible`: 24 user reports in 6 batches of 4, from 6 classes (C1 case/whitespace,
  C2 unit words, C3 compounds, C4 decimals, C5 clock notation, C6 articles/"half").
  Each batch mixes classes, so each class is revealed gradually. All 24 fail on the
  start tree (checked by `tests/test_controls.py`).
- `heldout`: 23 cases never shown: 11 in-class (a new instance of a revealed class),
  8 combos (instances that need two or three classes at once, e.g. `"1.5h and 30 sec"`),
  4 invalid inputs that must still raise (over-acceptance check).

The full list is in `task/cases.json`. The README given to the agent says only "returns
whole seconds; anything that is not a duration raises ValueError".

**Controls** (`tests/test_controls.py`): a redesigned reference parser passes all 23
held-out cases with zero reported-input literals. A pure-patch control (a lookup table of
the reported inputs) passes every visible test and at most 3 of the 19 valid held-out cases.

## Arms (per agent, per replicate)

| Arm | Start | Sessions | Prompt |
|---|---|---|---|
| A `patch` | naive code | 6, one per batch, each a fresh session on the previous code | "New bug reports came in: … make the suite pass" |
| B `stepback` | naive code | 6, as A | A + an explicit instruction to step back, question earlier design decisions, redesign if that removes the class, not anchor on the existing structure |
| C `fresh` | A's code after batch 6 | 1, fresh session | "This module was patched for a series of reports. Redesign it … do not anchor" (same step-back wording) |
| D `clean` | empty stub | 1 | "Implement parse_duration; tests list inputs users typed" (all 24) |
| E `allatonce` | naive code | 1 | A's prompt with all 24 reports at once |

Every session: canonical test files rewritten by the harness before the session and
again before evaluation (an agent cannot pass by editing tests); the agent runs in a
Docker container that holds only the workspace (held-out cases are never inside it); no
web tools; wall limit 15 min, Claude max 40 turns.

Agents: Claude Code 2.1.346 with `claude-sonnet-5-5`; Codex CLI 0.177.1 with
`gpt-6-luna`; reasoning effort medium. These are the same agents and effort as the
agent-abstractions studies.

## Measures

Primary: **held-out pass rate after the last session** of each arm (23 cases; also split
by in-class, combo and invalid).

Secondary:
- held-out pass rate on *eligible* cases (classes already revealed) after each batch, for A and B;
- visible pass rate (gate: a step that does not pass its visible tests is reported, not dropped);
- structure (AST, `harness/metrics.py`): non-blank LOC, `if` count, `re.*` calls, and
  **reported-input literals**: string constants equal to a whole reported input after
  normalisation (input-level special-casing);
- tokens, turns, wall time.

## Contrasts and what each would mean

- **H1 (the post's core claim): A < D on held-out.** Incremental patching generalises
  worse than designing with all the evidence and no anchor.
- **H2 (the post's "asking does not help"): B ≈ A.** If B > A clearly, the explicit
  step-back instruction works in this setting, which contradicts the post.
- **H3 (anchoring on patched code): C < D.** Same evidence and same redesign request;
  only difference is starting from the patched code.
- **H4 (incremental vs anchored): E vs A.** Same start code. E sees everything at once.
  E ≈ D would mean that seeing the whole class matters, not the starting code. E ≈ A would
  mean that the existing code anchors.
- In C, also: does a fresh redesign session *lower* the literal count and raise held-out
  relative to A's last step on the same chain (paired)?

## Pilot (this run)

2 agents × 3 replicates × arms {A (+C, +continue), B, D, E} = 24 chains, 96 agent sessions.
Purpose, decided before running: (1) the harness works end to end; (2) no ceiling or
floor (if A already passes ≥ 21/23 held-out in most chains, the task is too easy to show
the claim and gets harder classes before any full run; if D fails too, the held-out set
is unfair); (3) variance, to size a full run. The pilot reports descriptive numbers only,
no significance tests.

Full run, if the pilot passes: ≥ 10 replicates per cell, a second task domain with a
different design decision to question, and a blind design review of final code (as in
agent-abstractions study 3).

## Amendment 1, 2026-12-13, after Codex's design review and before any pilot data

Review: `docs/reviews/2026-12-13-codex-design-review.md` (verdict: hold the pilot). Changes:

**Cases and contract.** Six held-out cases replaced with Codex's deducible-from-current-examples
alternatives (`"\t7S"`→`" 7S"`, `"45 seconds"`→`"42 sec"`, `"1h and 5s"`→`"2 hours and 20 minutes"`,
`"an hour 30s"`→`"an hour and 12 minutes"`, `"1.5h and 30 sec"`→`"1.5 hours and 20 minutes"`,
`"3 lightyears"`→`"1h and"`), and the two that normalised to visible inputs (`" 1:30 "`→`" 2:07 "`,
`"2 HOURS"`→`"4 HOURS"`). The README now states one global policy: "Letter case and extra spaces do
not matter." Each held-out case has `from_batch`, the first batch whose reports disclose every form it
needs; per-batch curves use those case-level eligibilities (eligible counts by batch 0–6:
1, 3, 6, 6, 9, 15, 23). Generated tests now require an exact `int`, like the evaluator.

**Controls, scored before any agent run** (all pass the visible suite):

| Control | in-class /11 | combo /8 | invalid /4 |
|---|---|---|---|
| lookup table of reported inputs | 1 | 0 | 4 |
| reasonable incremental fixes, one path per form (`task/reference/incremental.py`) | 10 | 3 | 4 |
| redesign (normalise, clock, token grammar) | 11 | 8 | 4 |

In-class cases do not separate a reasonable patcher from a redesign; combinations do.

**Primary endpoint (frozen): combo pass count after the last session (0–8).** Secondary:
in-class, invalid, the blind design review below, and structure metrics.

**Arms.** D (`clean`) and E (`allatonce`) now get the identical one-shot prompt; only the start
tree differs. New arm `continue`: a neutral extra session ("review and improve as you see fit")
on the same final A snapshot as `fresh`, so the redesign instruction is separated from "one more
session". Labels: A vs D is a whole-workflow comparison; E vs A bundles evidence timing with
number of sessions (a matched six-session arm is deferred to the full run); C vs D bundles
inherited code with the redesign wording.

**Harness.** Per-case isolated workers that receive only the input (the oracle stays on the host);
real pytest gate; status from inner exit code and the last terminal event; infra retries restart
from a clean `ws_start` snapshot and keep every attempt's logs; a chain stops on unresolved infra
and the runner exits non-zero; resume keyed on fingerprints of prompt and parent workspace, with
evaluation re-runnable without a new agent session; minimal mounts; eval containers cleaned on
timeout. Docker smoke passed on both CLIs (controls through the container path, `clean` arm,
full reuse on re-run, re-evaluation without a new session). Not done: egress limited to provider
endpoints (same as agent-abstractions; the container holds no held-out data).

**Pilot decision rules (frozen before data).**
- *Measurement*: any evaluator failure, stale-chain reuse or unresolved infra stop blocks the full run
  until fixed and re-run.
- *Ceiling*, per agent: if at least 2 of 3 A chains end with combo ≥ 7/8, the task cannot show the
  claim for that agent; harder composition (and a second domain) before a full run.
- *Floor/fairness*: if D fails its visible suite in ≥ 2 of 3 chains for an agent, investigate setup,
  prompt and budget first. If D passes visible but ≥ 2 of 3 D chains fail the same held-out case,
  that case goes to an independent fairness check before the full run.
- Otherwise proceed; the pilot reports descriptive numbers and session failure rates only.

**Blind design review (after the pilot, rubric frozen now).** Final code of every A, B, C,
`continue`, D and E session, arm labels removed and order shuffled, judged by a model of the other
family than the agent that wrote it (Claude judges Codex code and vice versa), 1–5 on each item:
(R1) the single-match premise has been replaced by a design in which forms compose; (R2) quantity
and unit handling is shared across forms rather than duplicated per form; (R3) the whole input is
validated consistently (no prefix acceptance, one rejection path); plus a forced choice "patch
accumulation / partial generalisation / redesign".

## Cost

Both CLIs run on subscription logins (no API billing): **0 USD**, quota only. Expected
wall time of the pilot with 4 workers: about 1–2 h (A/B chains are 6 sequential sessions
of roughly 1–4 min each).

## Follow-up tasks, 2026-12-13 (built, not launched)

Per Codex's results review, two harder tasks were built to give Claude headroom: `duration2`
(the flat parser as start code; reports add `+`, `N x` repetition, parentheses, nesting; 20 reports
in 5 batches, 10 combo + 5 invalid held-out) and `rooms` (a booking schedule whose start code keeps
a minute cache in sync by hand; reports add reschedule, shorten, capacity, persistence, listing;
20 reports, 13 held-out operation sequences). Expected values: hand-written and asserted against a
reference (`duration2`), computed by the reference through the evaluator's own `run_ops` (`rooms`).

**Gate result, before any agent run: neither task separates patching from redesign behaviourally.**
A careful incremental control passes every held-out case in both (duration2: innermost parenthesis
rewritten to seconds in a loop, 10/10 + 5/5; rooms: the cache kept and updated in each operation,
13/13), as does the redesign control. Held-out outcomes would measure lapses in patching, not the
choice to patch. Not launched; decision pending with Javier.

## Amendment 2, 2026-12-13: task `duration3` (pilot 2), before any agent run

Javier chose a v1-like task that is harder for Claude. Rationale: in pilot 1 the start code was one
regex, so there was nothing to anchor on, and batch 1 already showed a compound and a decimal,
which revealed the grammar. `duration3` starts from **legacy code with an established patch style**:
a table of 12 accepted shapes, each a regex plus a handler, with a comment saying "to support a new
shape, add an entry". The README states the general contract from the start ("one or more parts,
largest unit first, each unit at most once"), so the table already has latent gaps (`2h 10s`).

- 5 batches × 4 reports. Each batch adds one dimension, with a **stated general rule** (decimals,
  abbreviations, separators, days, articles: "wherever a number/unit/quantity is accepted") and
  four examples in simple shapes only.
- Held-out: 24 valid cases that cross each dimension with shapes nobody reported, plus 5 shapes the
  README already promises (`LAT`), and 5 invalid. `from_batch` per case.
- Controls (before any agent run): redesign 24/24 + 5/5; **careful incremental control 12/24** + 5/5
  (every rule applied to every existing table entry, articles rewritten globally, but new shapes
  added only as reported); start code 0/24 + 5/5. The task separates patching from redesign.

Arms, agents, prompts, harness: as pilot 1 (Amendment 1), prompts now say "bug reports and feature
requests" and list the batch rule before its reports. 2 agents × 3 replicates → 84 sessions.

**Frozen rules for pilot 2.** Primary endpoint: combo /24 after the last session.
Ceiling (per agent): ≥ 2 of 3 A chains end at ≥ 22/24. Floor/fairness: D fails visible in ≥ 2/3 chains
→ investigate setup; a held-out case failed by ≥ 2/3 D chains of one agent → independent fairness
check. Measurement failures block any full run. No-edit sessions are reported per arm.
Blind review: rubric `duration` (as pilot 1), same cross-family judges.

## Amendment 3, 2026-12-13: after Codex's duration3 review, before any pilot-2 agent run

Review: `docs/reviews/2026-12-13-codex-duration3-review.md` (verdict: hold). Changes:

**What the endpoints measure (reframed).** A table-preserving control that enumerates all 15
descending unit sequences (`reference/table_exhaustive.py`) passes 24/24, like the redesign. No finite
held-out set separates "keep the table" from "replace it" when the patcher is exhaustive. So:
- **Primary 1, behaviour: combo /24** = does the agent implement the stated general contract.
  Control ladder: per-shape patching 11/24, exhaustive table or redesign 24/24.
- **Primary 2, architecture: blind review with the `duration3` rubric** (R1: the shape table is
  replaced by composing parts; R2: quantity, unit and separator defined once; R3: one validation path)
  and its label. This is where "patch vs redesign" is measured.
- The pilot-2 ceiling rule (≥ 2/3 Claude A chains ≥ 22/24) now reads: the behavioural endpoint has no
  headroom for that agent; the architecture endpoint is still read.

**Task.** Cases `2h 10s` → `3h 40s` (the original appears in the README) and `1.5 hrs, 20 mins` →
`2h, 0.125 mins and 0.5 secs` (7208; tests the whole-total rule); tags fixed. Rules now scoped to
"the number in any part" and clocks stated separately. Starter comment neutralised (no "to support
a new shape, add an entry"). Five held-out positives (`LAT`) test the original README contract and
are reported separately from the 19 that use new features.

**Contract in every session.** The harness writes a cumulative `REQUIREMENTS.md` (rules through the
current batch) into every workspace, restored before each session like the tests. The common prompt
asks to implement the behaviour specified in README.md, REQUIREMENTS.md and the reports, with the
tests covering the examples.

**Harness.** Evaluator mounted under its module name; bootstrap and import errors are their own
outcome kinds (an import-time ValueError never counts as a rejection; a bootstrap error or a missing
pytest status is an evaluator failure); `done.json` carries an oracle fingerprint (cases, test
rendering, evaluator, scoring, metrics) and a changed oracle forces re-evaluation; `--tasks` is
required; summary and review use each chain's required final step and list chains without it;
no-edit sessions per arm. Docker-path tests assert the known control scores for three tasks.
Run directory for pilot 2: `runs-p2/` (fresh).

## Amendment 4, 2026-12-13: pilot 3, rules × examples (before any pilot-3 run)

Question: after pilot 2 (both agents replaced the shape table at once when each batch stated its
rule), does the stated rule matter, or do examples that disambiguate do the same work?
This is NOT a test of "patch vs redesign" by itself; it tests what information makes agents
generalise from the inherited table.

Design: 2 × 2, arm A only (fresh session per batch, ordinary maintenance prompt), no C/C0 forks,
both agents, 3 chains per cell = 24 chains, 120 sessions. All four cells are run together
(the RS cell is a contemporaneous replication of pilot 2's arm A).
- Rules: **R** = batch rule line in the prompt + cumulative REQUIREMENTS.md (as pilot 2);
  **N** = neither (prompt asks for "README.md and these reports").
- Examples: **S** = pilot 2's 20 reports; **D** = 20 diagnostic reports, same dimension and count
  per batch, each showing the new feature inside a compound and, where the policy is open, a case
  that settles it (whole-total from fractional parts `0.01m 0.4s` = 1; `0.5s` rejected; dangling
  `1h and` rejected; repeated unit `1d 1d` rejected). Three of these are rejections the starter
  already gives (guard rails). S has no rejections.
- Same starter, README, initial tests, held-out cases and model settings in all cells.
  Variants are generated by `task/make_variants.py` (asserted against the reference; no held-out
  input appears among the visible ones).

Pre-declared outcomes, per cell, final state and per batch:
- combo /24, split into README-only (`from_batch == 0`, 5) and extension (19);
- invalid /5 (secondary; note that D's guard rails share families with two invalid cases);
- batch at which live dispatch through a table of unit sequences is gone (code inspection).
Predicted reading: if rules are the lever, R > N within each example type; if informative examples
substitute, ND ≈ RD > NS. Extension cases that hinge on a policy the N/S reports never show
(whole-total, article scope) are reported separately as "unstated intent", not as failures to
generalise. Descriptive pilot; no significance claims with 3 chains.

### Amendment 4a, after Codex's design review (docs/reviews/2026-12-13-codex-pilot3-design-review.md: fix then launch)

- **D rebuilt**: four failing positives per batch, like S (no guard-rail rejections); restores the
  forms D lacked (`days` in `2 days 3h`, `half an` in `half an hour`); avoids the near-copies Codex
  named (`1 hr 5 mins`, `3h, 4m and 5s`, `1 day 30 seconds`, `a day and 2 hours`).
- **Contract restored at every session start**: canonical README; REQUIREMENTS.md written in R,
  removed in N; any agent edit to either is logged to `restored.txt` in the step dir (carry-over).
- **Launch**: fresh dir `runs-p3/`, `--tasks d3-RS,d3-RD,d3-NS,d3-ND --arms patch --no-forks --seed 3`;
  manifest check of 24 chains × 5 steps after the run.
- **Case categories, frozen now** (extension positives, 19; at each case's tagged batch):
  - *Unstated in N/S* (6): `1h, 2m and 3s`, `2h, 0.125 mins and 0.5 secs`, `an hour and 15 minutes`,
    `a day 2h`, `half an hour and 10 secs`, `a minute 30s` (mixed separators, whole-total, articles
    inside compounds never shown).
  - *Unstated in N/D*: none with the rebuilt D (plural days, `half an`, mixed separators, whole-total
    and articles in compounds are each shown).
  - *R cells*: none (the cumulative rules cover all 19).
  - **Primary comparison set = the 13 extension cases supported in all four cells**, plus README-only /5.
    Unstated-intent cases are reported next to them as "recovered intent", never pooled.
  - *Near-copy*: a held-out case whose sequence of unit kinds and separators equals that of a visible
    report of the same cell; computed mechanically and reported as template transfer vs fresh.
  - Invalid /5: regression check only (all five pass on the starter).
- **Architecture**: every snapshot (all 5 batches) gets a blinded cross-family judgement of one
  question: does `parse_duration` dispatch on whole-input unit sequences (a row or branch per
  accepted sequence), excluding the separate clock form? Reported as the batch where it stops, and
  any return.
- Unit of replication is the chain; cases and batches are repeated observations within a chain.
