# Pilot summary

Runs: `<runs>/runs-p2`.

## Task `duration3`

Sessions evaluated: 84. Primary endpoint: held-out combo /24; invalid /5 secondary.

| agent | arm | chains | combo /24 (each chain) | invalid /5 | visible suite passes | reported literals | LOC | if |
|---|---|---|---|---|---|---|---|---|
| claude | A patch | 3 | 24, 24, 24 | 5, 5, 5 | 3/3 | 0, 0, 0 | 56, 43, 50 | 8, 6, 8 |
| claude | B step back | 3 | 24, 24, 24 | 5, 5, 5 | 3/3 | 0, 0, 0 | 84, 84, 48 | 15, 18, 7 |
| claude | C fresh redesign | 3 | 24, 24, 24 | 5, 5, 5 | 3/3 | 0, 0, 0 | 87, 84, 105 | 15, 17, 20 |
| claude | C0 neutral extra session | 3 | 24, 24, 24 | 5, 5, 5 | 3/3 | 0, 0, 0 | 57, 43, 50 | 8, 6, 8 |
| claude | E all at once | 3 | 24, 24, 24 | 5, 5, 5 | 3/3 | 0, 0, 0 | 53, 56, 55 | 8, 8, 8 |
| claude | D clean slate | 3 | 24, 24, 24 | 5, 5, 5 | 3/3 | 0, 0, 0 | 59, 64, 54 | 11, 12, 10 |
| codex | A patch | 3 | 24, 24, 24 | 5, 5, 5 | 3/3 | 0, 0, 0 | 74, 53, 69 | 12, 7, 10 |
| codex | B step back | 3 | 24, 24, 24 | 5, 5, 4 | 3/3 | 0, 0, 0 | 89, 82, 63 | 12, 15, 12 |
| codex | C fresh redesign | 3 | 24, 24, 24 | 5, 5, 5 | 3/3 | 0, 0, 0 | 93, 83, 68 | 15, 16, 12 |
| codex | C0 neutral extra session | 3 | 24, 24, 24 | 5, 5, 5 | 3/3 | 0, 0, 0 | 76, 55, 71 | 13, 8, 11 |
| codex | E all at once | 3 | 24, 24, 24 | 4, 5, 5 | 3/3 | 0, 0, 0 | 71, 67, 67 | 10, 13, 9 |
| codex | D clean slate | 3 | 24, 24, 24 | 4, 5, 5 | 3/3 | 0, 0, 0 | 84, 80, 68 | 16, 16, 13 |

A and B per batch: eligible held-out passed / eligible (✗ = visible suite failing after that session)

| agent | arm | rep | b1 (/10) | b2 (/14) | b3 (/20) | b4 (/25) | b5 (/29) |
|---|---|---|---|---|---|---|---|
| claude | A patch | r0 | 10 | 14 | 20 | 25 | 29 |
| claude | A patch | r1 | 10 | 14 | 20 | 25 | 29 |
| claude | A patch | r2 | 10 | 14 | 20 | 25 | 29 |
| claude | B step back | r0 | 10 | 14 | 20 | 25 | 29 |
| claude | B step back | r1 | 10 | 14 | 20 | 25 | 29 |
| claude | B step back | r2 | 10 | 14 | 20 | 25 | 29 |
| codex | A patch | r0 | 10 | 14 | 20 | 25 | 29 |
| codex | A patch | r1 | 5 | 14 | 20 | 25 | 29 |
| codex | A patch | r2 | 10 | 14 | 20 | 25 | 29 |
| codex | B step back | r0 | 10 | 14 | 20 | 25 | 29 |
| codex | B step back | r1 | 10 | 10✗ | 20 | 25 | 29 |
| codex | B step back | r2 | 10 | 14 | 19 | 24 | 28 |

Held-out cases failed in final states (chains):

- codex / E all at once: `'1h,'`×1
- codex / D clean slate: `'1h,'`×1
- codex / B step back: `'1h,'`×1

| agent | arm | sessions | status | median wall s | attempts > 1 | no-edit sessions |
|---|---|---|---|---|---|---|
| claude | A patch | 15 | {'ok': 15} | 13.6 | 0 | 0 |
| claude | B step back | 15 | {'ok': 15} | 17.5 | 0 | 0 |
| claude | C fresh redesign | 3 | {'ok': 3} | 27.0 | 0 | 0 |
| claude | C0 neutral extra session | 3 | {'ok': 3} | 16.8 | 0 | 0 |
| claude | E all at once | 3 | {'ok': 3} | 20.3 | 0 | 0 |
| claude | D clean slate | 3 | {'ok': 3} | 20.3 | 0 | 0 |
| codex | A patch | 15 | {'ok': 15} | 33.5 | 0 | 0 |
| codex | B step back | 15 | {'ok': 15} | 34.0 | 0 | 1 |
| codex | C fresh redesign | 3 | {'ok': 3} | 63.0 | 0 | 0 |
| codex | C0 neutral extra session | 3 | {'ok': 3} | 37.7 | 0 | 0 |
| codex | E all at once | 3 | {'ok': 3} | 57.0 | 0 | 0 |
| codex | D clean slate | 3 | {'ok': 3} | 53.0 | 0 | 0 |

Chains without their final step: none. Sessions: 84.

