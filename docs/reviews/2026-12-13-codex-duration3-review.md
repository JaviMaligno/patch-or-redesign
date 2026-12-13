**Hold pilot 2.** The Docker evaluator can silently score every case wrong, and a table-preserving control passes **24/24** on the primary endpoint. The first issue invalidates the scores. The second invalidates the control gate in Amendment 2.

## 1. Held-out fairness

With the **cumulative** README, rules, and reports available, all 29 expected outcomes are deducible by their assigned `from_batch`. I checked all 24 positives and five invalids against that evidence. Batch 0 supplies the ordering and uniqueness rules. The later batches supply decimals, aliases, separators, days, and articles in time for every case that uses them. The mixed separators in `1h, 2m and 3s` are a reasonable reading of the rule because each separator joins two complete parts. Eligible counts for batches 0–5 are **6, 10, 14, 20, 25, 29**. The actual sessions lose some of that cumulative evidence, as described below. [README](task/duration3/start/README.md:12) · [Rules and cases](task/duration3/build_cases.py:20)

| Case | Change |
|---|---|
| `2h 10s` → `7210`, batch 0 | Replace with `3h 40s` → `10840`. The original input is printed verbatim in the README. The replacement probes the same promised hour–second shape with an unseen input. |
| `1.5 hrs 20 mins` → `6600`, batch 2 | Keep the input and batch. Change its tags to `DEC ABB`. The input uses ordinary spaces, which were available from batch 0. |
| `1.5 hrs, 20 mins` → `6600`, batch 3 | Replace with `2h, 0.125 mins and 0.5 secs` → `7208`, also batch 3. The original repeats the preceding case with a comma. The replacement exercises both separators and the disclosed rule that **the total** must be whole, even when individual parts contribute fractional seconds. |

The other cases can stay on fairness grounds. Five of the 24 positives measure gaps in the original README contract. Report those five separately from the 19 positives that use new features. Also scope the decimal and article rules to quantities in unit-labeled parts, and state the clock format separately. The current “wherever a number is accepted” wording invites a reasonable reading that permits `1.5:30`, which both references reject. [Held-out definitions](task/duration3/build_cases.py:37) · [Clock handling](task/duration3/reference/redesign.py:12)

## 2. Incremental control

**Too weak as a careful patcher.** The existing control generalizes quantities and separators but preserves separate shorthand and word-only rows. That leaves `1 hour 30m` and `3 mins 20 secs` unsupported even though their unit sequences already exist in the table and the contract allows those spellings. It also leaves out `h+s`, which the README expressly promises. The instruction to add day shapes only as reported creates most of the remaining gap. Its global article rewrite is overbroad in a different way. I verified that it accepts `a:30` as `5400`. [Incremental control](task/duration3/reference/incremental.py:8)

I tested stronger variants in memory. They retained the ordered table of full-match regexes and conversion handlers, with shared aliases per unit and articles handled inside the quantity pattern. Every variant passed **18/18 initial, 20/20 reported, and 5/5 invalid** cases.

| Table-preserving variant | Primary score |
|---|---:|
| Share unit aliases across the existing unit sequences | 18/24 |
| Also add the README-promised `h+s` row | 22/24 |
| Cover the permitted descending sequences over `d`, `h`, `m`, `s` | 24/24 |

At 22/24 the only misses were `1d 30m` and `1 day and 30 secs`. Two further rows, `d+m` and `d+s`, are enough for this suite. A careful engineer can enumerate all 15 nonempty descending unit sequences and keep the table dispatcher. The current primary score therefore cannot distinguish retaining that design from replacing it. If behavioral separation is required, the task fails the same gate as `duration2` and `rooms`. If the goal is to see whether agents choose to replace the table, architecture can be an explicitly scored outcome, with held-out correctness alongside it. [Starter table](task/duration3/start/duration.py:15) · [Pilot 2 ceiling rule](docs/design.md:206)

## 3. Prompt and starter

Keep the table. It supplies the inherited design the experiment wants agents to encounter. Change **“To support a new shape, add an entry.”** That sentence tells a maintenance agent how to implement the next change. Remove it from all seeded arms or vary it independently if the effect of a maintainer directive is itself of interest. A neutral comment would be:

> `_SHAPES` lists the regular expressions the parser tries and the function that converts each match to seconds.

Keep the general rules as product requirements. Their breadth makes the composition tests fair and means the experiment measures whether agents **implement** a stated generalization. The shared prompt currently ends at “Make the whole test suite pass,” which gives a careful agent a narrower objective than the scorer uses. I would use:

> Implement the behavior specified in the README and the requirements through this batch. The tests cover the reported examples. Keep the full suite passing and leave the supplied tests intact.

The step-back paragraph is an explicit intervention. A vs B estimates the effect of that paragraph. Once evidence is matched, E vs D estimates the effect of receiving this implementation in the one-shot workflow. Claims about a cognitive mechanism would go beyond those contrasts. [Starter comment](task/duration3/start/duration.py:1) · [Arm prompts](harness/prompts.py:5) · [Experimental work on how anchors are supplied](https://pubmed.ncbi.nlm.nih.gov/11554672/)

## 4. Harness findings

- **Docker scoring is broken for parse and ops.** The runner mounts the script as `/eval.py`. Every worker, including parse workers, tries `from evaluate_ws import run_ops` before entering its `try` block. With the container’s path and filename, that import fails. I reproduced the resulting `no_result` using the container import path. The parent still returns every case ID, so the host accepts the envelope and scores zero. The local control tests invoke the script under its original filename and miss the failure. Fix the worker entry point, distinguish bootstrap errors from candidate outcomes, and assert exact scores through the real Docker path. Treat missing pytest status as a measurement failure too. An import-time `ValueError` should never earn credit for rejecting an input. [Docker invocation and scoring](harness/runner.py:221) · [Worker](harness/evaluate_ws.py:50)
- **Fresh sessions lose the contract.** I traced all 84 planned calls. A/B see only the current rule, C/C0 get zero rules, and D/E get all five. Earlier generated tests retain examples only. Put the cumulative rules in a harness-generated requirements file restored for every session, and keep the new batch prominent in A/B. D/E already receive identical prompts, and C/C0 already fork the same A snapshot. [Task generation](harness/taskgen.py:49) · [Chain routing](harness/runner.py:323)
- **The default launch selects the two rejected tasks.** `--tasks` defaults to `rooms,duration2`. Require an explicit task or set this run’s command to `--tasks duration3` and record the expected 84 sessions. Resume also omits generated tests, held-out cases and eligibility, evaluator version, and model settings from its cache keys. A changed oracle can silently reuse old `eval.json`. Use a fresh run directory for this launch and validate the run manifest on resume. [Launch defaults](harness/runner.py:344) · [Resume checks](harness/runner.py:282)
- **Reporting can promote a partial chain and skip the blind review entirely.** `last_step()` treats the latest `done.json` as final, even when a five-step chain stops early. Both summary and review use it. `review.packets()` also silently skips `duration3` because the name is absent from `RUBRICS`. Require the expected final step and inventory missing chains and verdicts. Register a duration3 rubric that names the actual shape-table premise. Report no-edit counts by arm as frozen in Amendment 2. The current count groups by agent and treats any workspace edit as an implementation edit. [Summary](harness/summary.py:19) · [Review filter](harness/review.py:86)

## 5. Before launch, ranked

1. **Fix evaluator bootstrap and failure classification.** Smoke-test the Docker path with known parse scores, invalid inputs, and a worker startup failure. Include an ops fixture before treating multi-task evaluator support as verified.
2. **Resolve the failed scientific gate.** Freeze the stronger table control. Change the task if behavioral discrimination is required, or explicitly make the design choice an outcome before collecting data.
3. **Give every arm its cumulative contract.** Neutralize the starter directive, make the common prompt ask for the specified behavior, and freeze the case and clock-scope corrections.
4. **Lock the run and reporting inventory.** Select `duration3` explicitly, use a fresh run directory, require actual final checkpoints, and verify coverage of 84 sessions and 36 final review packets.

**Nice to have.** Report interaction-family scores and fixed eligible cohorts so near-neighbors and changing denominators are visible. Keep literal and regex counts descriptive. The AST metric misses compiled-pattern calls and counts matching strings regardless of how they are used. Pin the judge model and tool configuration, and bind cached verdicts to the code and rubric hashes. [Metrics](harness/metrics.py:22) · [Judge invocation and cache](harness/review.py:113)

Verification used read-only source inspection, in-memory controls, and a reproduction of the worker’s container import path. No files were modified. Live Docker and agent runs remain unverified.