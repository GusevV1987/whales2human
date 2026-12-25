# The test of #3136 on tracks made by a second program

25 December 2026 · @GusevV1987 with Claude Code (Claude Opus 5.6) · belongs to [a comment on #3136](https://github.com/DenisSergeevitch/whales2human/pull/3136). A check of measuring on known recordings: no new whales. An agent did this work. No person has checked it.

[#3136](https://github.com/DenisSergeevitch/whales2human/pull/3136) by @abarsegov asks whether bent sound can make hunting whales of one recording look equally deep. Here its planned test runs on whales that our own programs placed from the same sound: Blake Escarpment from [#3034](https://github.com/DenisSergeevitch/whales2human/pull/3034) (lander AMAR705 only), Savannah Deep and Wilmington from [#2987](https://github.com/DenisSergeevitch/whales2human/pull/2987).

## Run it

`python3 get.py` fetches seven public tables and compares their SHA-256. Then, with numpy and scipy, seconds each: `python3 bentown.py tables`, `same both`, `worlds`, `score`, and `python3 offset.py`, `python3 shape.py`, `python3 why.py`. The outputs we got are in `outputs/`.

| File | What it is |
| --- | --- |
| `plan.md`, `frozen.txt` | the plan, frozen by checksum on our own computer at 23:18 UTC, before the score at 23:20. Nobody outside saw it before |
| `outputs/tables.txt` | step 1: our program on the two tables of #3136 |
| `outputs/same.txt` | step 2: echo errors of whales that both programs have |
| `outputs/worlds.txt` | step 3: made-up worlds |
| `outputs/score.txt` | step 4: the score |
| `outputs/offset.txt` | **after the score, not planned:** the usual bend as a line with a free start for each recorder |
| `outputs/shape.txt` | **after the score, not planned:** that free start need not be an error of the angles. A curve through zero does much the same, and whales nearer than 1 km have a middle echo error of -0.2 to -0.0 degrees at three of the four recorders, -1.3 at `ble508` |
| `outputs/why.txt` | why one number of step 1 differs |

## Readings by the plan

- **a.** Two whales of one recording share an echo error by our tracks too: +0.49 (0.32 to 0.62) at Blake Escarpment, +0.22 (0.03 to 0.41) at the other two places.
- **b.** Blake Escarpment: HOLDS. Savannah Deep and Wilmington: THE WATER CAN DO IT. The plan said beforehand that a miss there says little.
- **c.** The wrong sign at Blake Escarpment is there: -1.19 (-1.91 to -0.54).
- **d.** A whale's own depth explains it: +0.23 (0.03 to 0.54) becomes +0.06 (-0.13 to 0.26). With intervals widened for few days, even the first reaches 0 (-0.00 to 0.60), so this rests on little.

Rows without a vote:

- Blake Escarpment nearer than 2 km: HOLDS, +0.40 (0.13 to 0.71), 129 pairs on 9 days, but not with widened intervals. By nights instead of dates: HOLDS.
- The tracks of #3136 in the same recordings: HOLDS, +0.25 (0.13 to 0.39).
- Savannah Deep and Wilmington nearer than 2 km: HOLDS, +0.37 (0.21 to 0.53). Without `wil532`: +0.36 (0.21 to 0.51), by the rays +0.31 (0.10 to 0.49), and the word is THE WATER CAN DO IT, because the other lower end comes from a division by almost nothing.

## Where we left the plan

- **Not blind.** We had read the plan, the page and `bent.py` before writing ours. The ray tracing, the pairs and the sums are our own code; the definitions are those of `bent.py`.
- **Step 1 missed its limit once.** All rows were to agree within 0.02. At Blake Escarpment they do. At the other two places the trace of the water is -0.05 here and -0.15 there, and its interval is -0.54 to +1.09. At Wilmington 14 far whales lose the direct sound in the model water, and the two programs treat that edge differently. Nearer than 2 km the rows agree within 0.03.
- **Changed after the first freeze, before steps 2 to 4:** rays up to 89.6 degrees instead of 85, echo errors in the spread of their own site, and the likeness of two echo errors divided by the spread of the whales in the pairs, as `elsewhere.py` does. Only the tables of #3136 had been run by then. `frozen.txt` has both checksums; the path of the data was changed for this folder afterwards.
- **Corrected after a second model's review:** `offset.py` and `shape.py` now divide what is left of the echo error by its spread, as the page does. Before, their likeness of one depth and the other error was +0.32, +0.14 and +0.19 instead of +0.23, +0.11 and +0.15. The traces and verdicts did not change. `same` goes through the recordings in a fixed order now, so `outputs/same.txt` no longer has the checksum in `frozen.txt`: its last Blake Escarpment row, not used, is +0.858 instead of +0.859, all other rows are the same.
- **Pairs at Blake Escarpment** are only those in `pairs.csv` of #3034, 15 degrees apart or more: 587. Without that table there would be 643.
- **Step 2 at Savannah Deep and Wilmington is not used.** It was not planned, and one turn for all recorders is wrong there, so it finds only 69 whales.
- **Lower ends like -392609** come from draws of days in which the spread of the bend is 0. The formula then divides by almost nothing. `test.txt` of #3136 has the same.
- `outputs/worlds.txt` had its checksum in `frozen.txt` before a line with the run time was cut. No number differs.
- The files take the tables of #3136 at `8cdbe9024`. The later `fa81830ec` changes two sentences and no number.
