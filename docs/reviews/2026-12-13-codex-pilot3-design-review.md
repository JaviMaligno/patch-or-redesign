## 1. Verdict

**Fix then launch.** The four-cell design can show whether diagnostic examples reduce the benefit of the written-rule package. As built, D also changes how many reports require a fix, gives agents several near-copies of held-out cases, and drops two forms that the oracle expects. The raw `/24` score would combine those effects.

I rendered the first-batch prompt for each cell, compared the four checked-in variants, and checked the cases against the starter and reference in memory. No files were modified. The Docker path was outside this read-only check. [Amendment 4](docs/design.md:246)

## 2. Must fix before launch

- **Match the work implied by the reports.** All cells have four reports per batch, the same five-batch order, and a shared first report in each batch. S has 20 positives that fail on the starter. D has 17, plus three rejections the starter already gets right. Those rejections appear last in batches 1, 3, and 4 and become a separate pytest group. Keep RS as the pilot 2 replication and use four positive reports per batch in D. D’s fractional-parts example already distinguishes whole-total from per-part integrality without `0.5s`. If the guard rails stay, define D as a package that also changes validation examples and repair workload. [Sparse reports](task/duration3/build_cases.py:30) · [Diagnostic reports](task/make_variants.py:16) · [Test generation](harness/taskgen.py:131)
- **Preserve vocabulary coverage and flag near-copies.** D drops `days` and `half an`. Put both forms back before treating N/D as the diagnostic counterpart to R/D. The normalized-string check passes, but `1 hr 5 mins` → `1 hr 15 mins` and `3h, 4m and 5s` → `1h, 2m and 3s` change only quantities. `a day and 2 hours` → `a day 2h` and `1 day 30 seconds` → `1 day and 30 secs` preserve quantities and totals. S also has near-copies, such as `1m and 5s` → `5m and 10s`. Keep the original cases for comparison and predeclare which are template transfer and which are fresh interactions. All five invalids already pass on the starter. D additionally rehearses dangling separators and repeated days, so the `/5` score is a regression check with unequal rehearsal. [Overlap check](task/make_variants.py:29) · [Held-out cases](task/duration3/build_cases.py:37)
- **Freeze the supplied contract at each session boundary.** The rendered prompts use the same maintenance instruction. R adds the named batch rule before the reports, names `REQUIREMENTS.md` in the success instruction, and gets the cumulative file. That is the intended rule package, including its persistence and authority cues. The harness restores the tests and R’s requirements, but it carries the previous workspace forward without restoring the README or enforcing the absence of a supplied requirements file in N. Pilot 2 already had a README edit that carried forward. Restore the canonical README, verify which requirements file is supplied at each start, and record agent-written notes as carryover if they remain part of the workflow. [Prompt builder](harness/prompts.py:5) · [Workspace preparation](harness/taskgen.py:141) · [Pilot 2 carryover](docs/reviews/2026-12-13-codex-results2-review.md:18)
- **Make the launch and reporting match the design.** Use a fresh run directory, all four explicit tasks, `--arms patch --no-forks`, and a balanced cell order across replicates. The runner defaults launch extra arms and forks, and queue cells in the supplied task order. Verify all 24 planned chains and 120 sessions against a manifest. The current summary mixes positives and invalids per batch, uses the same `from_batch` eligibility in every cell, and omits chains that stop before producing a scored step. Produce per-chain and per-case results with the README, common supported extension, unstated-intent, and invalid scores visible at each checkpoint. Predeclare a blinded code inspection of all five snapshots for live unit-sequence dispatch, including any later return of the table. The existing review helper only takes final snapshots and skips the `d3-*` names. [Runner](harness/runner.py:343) · [Summary](harness/summary.py:71) · [Review helper](harness/review.py:104)

## 3. What each cell supports

This matrix is for the **current files**, at each case’s tagged batch. **Rule** means the cumulative rules specify the behavior. **Transfer** means the answer follows by recombining demonstrated forms under the README’s part grammar. **Unstated** means a plausible competing policy or a missing form leaves the oracle answer open. For example, a decimal parser can require each part to yield whole seconds and pass every sparse decimal report. Likewise, a parser can accept either separator throughout a duration while requiring a consistent separator style within it. [README](task/duration3/start/README.md:12) · [Rules and case tags](task/duration3/build_cases.py:20)

| Batch | Extension held-out | Expected seconds | N/S | N/D | R/S | R/D |
|---:|---|---:|---|---|---|---|
| 1 | `1.5h 30m` | 7200 | Transfer | Transfer | Rule | Rule |
| 1 | `1h 7.5m` | 4050 | Transfer | Transfer | Rule | Rule |
| 1 | `0.5 hours 10 minutes` | 2400 | Transfer | Transfer | Rule | Rule |
| 2 | `1 hr 15 mins` | 4500 | Transfer | Transfer | Rule | Rule |
| 2 | `3 mins 20 secs` | 200 | Transfer | Transfer | Rule | Rule |
| 2 | `2 hrs 30 secs` | 7230 | Transfer | Transfer | Rule | Rule |
| 2 | `1.5 hrs 20 mins` | 6600 | Transfer | Transfer | Rule | Rule |
| 3 | `1 hour, 20 minutes` | 4800 | Transfer | Transfer | Rule | Rule |
| 3 | `5m and 10s` | 310 | Transfer | Transfer | Rule | Rule |
| 3 | `1h, 2m and 3s` | 3723 | Unstated | Transfer | Rule | Rule |
| 3 | `2h, 0.125 mins and 0.5 secs` | 7208 | Unstated | Transfer | Rule | Rule |
| 4 | `1d 30m` | 88200 | Transfer | Transfer | Rule | Rule |
| 4 | `2 days, 6 hours` | 194400 | Transfer | Unstated | Rule | Rule |
| 4 | `1.5 days` | 129600 | Transfer | Unstated | Rule | Rule |
| 4 | `1 day and 30 secs` | 86430 | Transfer | Transfer | Rule | Rule |
| 5 | `an hour and 15 minutes` | 4500 | Unstated | Transfer | Rule | Rule |
| 5 | `a day 2h` | 93600 | Unstated | Transfer | Rule | Rule |
| 5 | `half an hour and 10 secs` | 1810 | Unstated | Unstated | Rule | Rule |
| 5 | `a minute 30s` | 90 | Unstated | Transfer | Rule | Rule |

- **N/S, six unstated.** `1h, 2m and 3s` needs mixed separators. `2h, 0.125 mins and 0.5 secs` needs mixed separators and whole-total integrality. `an hour and 15 minutes`, `a day 2h`, `half an hour and 10 secs`, and `a minute 30s` need article quantities inside compounds. Every sparse article report is standalone.
- **N/D, three unstated.** `2 days, 6 hours` and `1.5 days` need the unseen plural `days`. `half an hour and 10 secs` needs the unseen quantity form `half an`. D demonstrates `half a`, and extending it to `half an` is a plausible inference. D also shows `an hour` and demonstrates article quantities in compounds, which supports transferring that observed form to `an hour and 15 minutes`.
- **R/S and R/D, none.** The cumulative rules cover all 19. On the current files, **11 extension cases are supported in all four cells**, before separating near-copies. Use the same supported cases for direct score comparisons. Show the unstated-intent outcomes alongside them to measure how often agents recover the intended policy.

## 4. What three chains per cell can show

**Three chains per cell per agent can show a large, repeatable directional difference.** Pilot 2’s six ordinary-maintenance chains all finished at 24/24, and five of six had already replaced live unit-sequence dispatch in batch 1. The final score has little room to register an improvement over RS. The useful signal is a repeated deficit or delay in N/S, and whether R/S and N/D each close it. [Pilot 2 summary](data/pilot2-summary.md) · [Pilot 2 code inspection](docs/reviews/2026-12-13-codex-results2-review.md:5)

- **Informative:** most N/S chains miss the same supported, fresh interactions or retain live shape dispatch longer, while R/S and N/D consistently recover those behaviors. Little additional gain from R/D would support substitution in this task. A repeated R advantage within both example sets on supported cases would instead show that the rule package adds value even with diagnostic examples.
- **Uninformative:** all four cells finish at ceiling and switch in batch 1, a difference comes from one chain, or a gap is confined to unstated policies, near-copies, or rehearsed invalids. Matching ceiling scores cannot establish equivalence. The chain is the replicate. Cases and batches from a chain are repeated observations.