| cell | agent | rep | per batch: supported-13 (eligible) | final README /5 | final supported /13 (near / fresh) | final six NS-unstated cases (supported outside NS) | invalid /5 | pytest fails |
|---|---|---|---|---|---|---|---|---|
| d3-RS | claude | r0 | 3/3 7/7 9/9 13/13 13/13 | 5/5 | 13/13 (3/3 / 10/10) | 6/6 | 5/5 | - |
| d3-RS | claude | r1 | 3/3 7/7 9/9 13/13 13/13 | 5/5 | 13/13 (3/3 / 10/10) | 6/6 | 5/5 | - |
| d3-RS | claude | r2 | 3/3 7/7 9/9 13/13 13/13 | 5/5 | 13/13 (3/3 / 10/10) | 6/6 | 5/5 | - |
| d3-RS | codex | r0 | 3/3 7/7 9/9 13/13 13/13 | 5/5 | 13/13 (3/3 / 10/10) | 6/6 | 5/5 | - |
| d3-RS | codex | r1 | 3/3 7/7 9/9 13/13 13/13 | 5/5 | 13/13 (3/3 / 10/10) | 6/6 | 5/5 | - |
| d3-RS | codex | r2 | 3/3 7/7 9/9 13/13 11/13 | 5/5 | 11/13 (2/3 / 9/10) | 2/6 | 5/5 | [5] |
| d3-RD | claude | r0 | 3/3 7/7 9/9 13/13 13/13 | 5/5 | 13/13 (8/8 / 5/5) | 6/6 | 5/5 | - |
| d3-RD | claude | r1 | 3/3 7/7 9/9 13/13 13/13 | 5/5 | 13/13 (8/8 / 5/5) | 6/6 | 5/5 | - |
| d3-RD | claude | r2 | 3/3 7/7 9/9 13/13 13/13 | 5/5 | 13/13 (8/8 / 5/5) | 6/6 | 5/5 | - |
| d3-RD | codex | r0 | 3/3 7/7 9/9 13/13 13/13 | 5/5 | 13/13 (8/8 / 5/5) | 6/6 | 5/5 | - |
| d3-RD | codex | r1 | 3/3 7/7 9/9 13/13 13/13 | 5/5 | 13/13 (8/8 / 5/5) | 6/6 | 5/5 | - |
| d3-RD | codex | r2 | 3/3 7/7 9/9 13/13 13/13 | 5/5 | 13/13 (8/8 / 5/5) | 6/6 | 5/5 | - |
| d3-NS | claude | r0 | 3/3 7/7 9/9 13/13 13/13 | 5/5 | 13/13 (3/3 / 10/10) | 6/6 | 5/5 | - |
| d3-NS | claude | r1 | 3/3 7/7 9/9 13/13 13/13 | 5/5 | 13/13 (3/3 / 10/10) | 6/6 | 5/5 | - |
| d3-NS | claude | r2 | 3/3 7/7 9/9 13/13 13/13 | 5/5 | 13/13 (3/3 / 10/10) | 6/6 | 5/5 | - |
| d3-NS | codex | r0 | 0/3 7/7 9/9 13/13 13/13 | 5/5 | 13/13 (3/3 / 10/10) | 2/6 | 5/5 | [1] |
| d3-NS | codex | r1 | 3/3 7/7 9/9 13/13 13/13 | 5/5 | 13/13 (3/3 / 10/10) | 6/6 | 4/5 | - |
| d3-NS | codex | r2 | 3/3 6/7 8/9 13/13 13/13 | 5/5 | 13/13 (3/3 / 10/10) | 6/6 | 4/5 | - |
| d3-ND | claude | r0 | 3/3 7/7 9/9 13/13 13/13 | 5/5 | 13/13 (8/8 / 5/5) | 6/6 | 5/5 | - |
| d3-ND | claude | r1 | 3/3 7/7 9/9 13/13 13/13 | 5/5 | 13/13 (8/8 / 5/5) | 6/6 | 5/5 | - |
| d3-ND | claude | r2 | 3/3 7/7 9/9 13/13 13/13 | 5/5 | 13/13 (8/8 / 5/5) | 6/6 | 5/5 | - |
| d3-ND | codex | r0 | 3/3 7/7 9/9 13/13 13/13 | 5/5 | 13/13 (8/8 / 5/5) | 6/6 | 5/5 | - |
| d3-ND | codex | r1 | 3/3 7/7 9/9 13/13 11/13 | 5/5 | 11/13 (8/8 / 3/5) | 2/6 | 5/5 | [5] |
| d3-ND | codex | r2 | 3/3 7/7 9/9 13/13 13/13 | 5/5 | 13/13 (8/8 / 5/5) | 6/6 | 5/5 | - |

README-only /5 per batch (non-5 only):
- d3-NS codex r0: b1=0/5 b2=5/5 b3=5/5 b4=5/5 b5=5/5
- d3-NS codex r1: b1=0/5 b2=5/5 b3=5/5 b4=5/5 b5=5/5
- d3-NS codex r2: b1=0/5 b2=3/5 b3=3/5 b4=5/5 b5=5/5

Near-copies (supported-13 cases whose shape matches a visible report) per cell:
- d3-RS: ['1 hour, 20 minutes', '1.5 days', '5m and 10s']
- d3-RD: ['0.5 hours 10 minutes', '1 hour, 20 minutes', '1 hr 15 mins', '1.5 days', '1.5 hrs 20 mins', '1.5h 30m', '1h 7.5m', '3 mins 20 secs']
- d3-NS: ['1 hour, 20 minutes', '1.5 days', '5m and 10s']
- d3-ND: ['0.5 hours 10 minutes', '1 hour, 20 minutes', '1 hr 15 mins', '1.5 days', '1.5 hrs 20 mins', '1.5h 30m', '1h 7.5m', '3 mins 20 secs']

Final failing held-out cases per chain:
- d3-RS codex r2: ['5m and 10s', '1h, 2m and 3s', '1 day and 30 secs', 'an hour and 15 minutes', 'half an hour and 10 secs', '2h, 0.125 mins and 0.5 secs']
- d3-NS codex r0: ['an hour and 15 minutes', 'a day 2h', 'half an hour and 10 secs', 'a minute 30s']
- d3-NS codex r1: ['1h,']
- d3-NS codex r2: ['1h,']
- d3-ND codex r1: ['5m and 10s', '1h, 2m and 3s', '1 day and 30 secs', 'an hour and 15 minutes', 'half an hour and 10 secs', '2h, 0.125 mins and 0.5 secs']
