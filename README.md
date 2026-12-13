# patch-or-redesign

Do coding agents patch edge cases one by one, or step back and change the design that keeps producing
them? This repo tests that question, raised in [a LinkedIn post by Vlad Tokarev](https://lnkd.in/p/eszifKxn)
(which publishes no code, so this is **not** a reproduction of his demo).

Article: [Whether a Coding Agent Patches or Redesigns Depends on Your Bug Report](https://www.javieraguilar.ai/en/blog/patch-or-redesign-depends-on-the-ticket/).

## Setup

- Task: `parse_duration(text) -> int` for a time-estimate field. Bug reports arrive in batches, one fresh
  agent session per batch; held-out combinations that nobody reported score whether the agent generalised.
- Agents: Claude Code (Sonnet 5.5) and Codex (GPT-6 Luna), medium effort, in Docker (`docker/`), no web.
- Design judged blind by a model of the other family (Claude Opus 5.5 for Codex's code, Codex with
  GPT-6.2 Sol for Claude's), plus a mechanical check in round 3.
- Three chains per condition; 300 sessions over three rounds.

| Round | Task | Question | Results |
|---|---|---|---|
| 1 | `task/duration` (single-regex start) | ordinary prompt vs step-back paragraph vs redesign/fresh/one-shot arms | `docs/results-pilot.md` |
| 2 | `task/duration3` (inherited 12-row shape table, rules stated per batch) | does the agent replace the table? | `docs/results-pilot2.md` |
| 3 | `task/d3-{RS,RD,NS,ND}` | stated rules × sparse/diagnostic examples | `docs/results-pilot3.md` |

`docs/design.md` holds the design with every amendment, frozen before each run; `docs/reviews/` holds
Codex's adversarial reviews of each design and each set of results, and the prompts that produced them.
`data/` holds per-chain summaries, the per-case analysis and the judges' verdicts. Raw workspaces and
transcripts are not included.

## Running

```bash
docker build -t por-cli docker/
python3 -m pytest -q tests                       # controls, evaluator, variants (Docker tests need the image)
POR_RUNS=<dir> python3 -m harness.runner --tasks d3-RS,d3-RD,d3-NS,d3-ND --agents claude,codex \
  --reps 0,1,2 --arms patch --no-forks --seed 3 --workers 4
python3 -m harness.pilot3 <dir>                   # round-3 analysis
python3 -m harness.arch_judge <dir> <out>         # blinded per-snapshot design judgement
```

Agent auth is read from `~/.aa-claude-token` (Claude Code OAuth token) and `~/.codex/auth.json`.

## Limits

One synthetic task, two agents at one effort level, three chains per condition. Results describe when these
agents abandoned an inherited design given the information in the reports; they say nothing about how often
agents or engineers revisit design decisions in real projects.
