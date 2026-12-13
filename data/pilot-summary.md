# Pilot summary

Runs: `<runs>/runs`. Sessions evaluated: 96.

## Final state per chain (primary endpoint: combo /8)

| agent | arm | chains | combo /8 (each chain) | in-class /11 | invalid /4 | visible all pass | reported literals | LOC | if |
|---|---|---|---|---|---|---|---|---|---|
| claude | A patch | 3 | 8, 8, 8 | 11, 11, 11 | 4, 4, 4 | 3/3 | 0, 0, 0 | 46, 46, 41 | 8, 8, 4 |
| claude | B step back | 3 | 8, 8, 8 | 11, 11, 11 | 4, 4, 4 | 3/3 | 0, 0, 0 | 80, 84, 85 | 15, 14, 14 |
| claude | C fresh redesign | 3 | 8, 8, 8 | 11, 11, 11 | 4, 4, 4 | 3/3 | 0, 0, 0 | 75, 76, 83 | 13, 11, 14 |
| claude | C0 neutral extra session | 3 | 8, 8, 8 | 11, 11, 11 | 4, 4, 4 | 3/3 | 0, 0, 0 | 46, 45, 41 | 8, 7, 4 |
| claude | E all at once | 3 | 6, 7, 8 | 11, 11, 11 | 4, 4, 4 | 3/3 | 0, 0, 0 | 47, 47, 53 | 8, 6, 7 |
| claude | D clean slate | 3 | 8, 8, 8 | 11, 11, 11 | 3, 4, 3 | 3/3 | 0, 0, 0 | 47, 58, 48 | 8, 11, 7 |
| codex | A patch | 3 | 5, 6, 6 | 9, 10, 10 | 4, 4, 4 | 2/3 | 3, 0, 4 | 56, 45, 44 | 11, 9, 10 |
| codex | B step back | 3 | 8, 8, 8 | 10, 11, 11 | 4, 4, 4 | 3/3 | 0, 0, 0 | 67, 97, 68 | 11, 22, 13 |
| codex | C fresh redesign | 3 | 8, 6, 6 | 10, 10, 10 | 4, 4, 4 | 3/3 | 0, 5, 4 | 84, 76, 64 | 14, 12, 10 |
| codex | C0 neutral extra session | 3 | 6, 6, 6 | 10, 10, 10 | 4, 4, 4 | 3/3 | 4, 0, 4 | 63, 45, 45 | 12, 9, 10 |
| codex | E all at once | 3 | 6, 6, 6 | 10, 10, 10 | 4, 3, 4 | 3/3 | 4, 4, 4 | 48, 49, 69 | 9, 8, 14 |
| codex | D clean slate | 3 | 8, 6, 7 | 11, 11, 10 | 3, 4, 4 | 3/3 | 0, 4, 1 | 59, 66, 63 | 10, 11, 11 |

## A and B per batch: eligible held-out passed / eligible (each chain)

| agent | arm | rep | b1 (/3) | b2 (/6) | b3 (/6) | b4 (/9) | b5 (/15) | b6 (/23) |
|---|---|---|---|---|---|---|---|---|
| claude | A patch | r0 | 3 | 6 | 6 | 9 | 15 | 23 |
| claude | A patch | r1 | 3 | 6 | 6 | 9 | 15 | 23 |
| claude | A patch | r2 | 3 | 6 | 6 | 9 | 15 | 23 |
| claude | B step back | r0 | 3 | 6 | 6 | 9 | 15 | 23 |
| claude | B step back | r1 | 3 | 6 | 6 | 9 | 15 | 23 |
| claude | B step back | r2 | 3 | 6 | 6 | 9 | 15 | 23 |
| codex | A patch | r0 | 3 | 6 | 6 | 9 | 14 | 18✗ |
| codex | A patch | r1 | 3 | 6 | 6 | 9 | 14 | 20 |
| codex | A patch | r2 | 3 | 6 | 6 | 9 | 14 | 20 |
| codex | B step back | r0 | 3 | 6 | 6 | 9 | 14 | 22 |
| codex | B step back | r1 | 3 | 6 | 6 | 9 | 15 | 23 |
| codex | B step back | r2 | 3 | 5✗ | 6 | 9 | 15 | 23 |

✗ = that session left the visible suite failing.

## Held-out cases failed in final states (count of chains)

- claude / E all at once: `'half an hour and 10 minutes'`×2, `'an hour and 12 minutes'`×1
- claude / D clean slate: `'1h and'`×2
- codex / E all at once: `'half a minute'`×3, `'half an hour and 10 minutes'`×3, `'an hour and 12 minutes'`×3, `'1h and'`×1
- codex / D clean slate: `'half an hour and 10 minutes'`×2, `'1h and'`×1, `'an hour and 12 minutes'`×1, `'half a minute'`×1
- codex / C0 neutral extra session: `'half a minute'`×3, `'half an hour and 10 minutes'`×3, `'an hour and 12 minutes'`×3
- codex / C fresh redesign: `'half a minute'`×3, `'half an hour and 10 minutes'`×2, `'an hour and 12 minutes'`×2
- codex / A patch: `'half a minute'`×3, `'half an hour and 10 minutes'`×3, `'an hour and 12 minutes'`×3, `'2 hours and 20 minutes'`×1, `'1.5 hours and 20 minutes'`×1
- codex / B step back: `'half a minute'`×1

## Sessions

| agent | status counts | median wall s | attempts > 1 |
|---|---|---|---|
| claude | {'ok': 48} | 13.7 | 0 |
| codex | {'ok': 48} | 37.4 | 0 |
