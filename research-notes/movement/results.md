# Did a change in feeding make another whale’s next movement easier to predict?

21 December 2026 UTC. The forecast failed on the four [Norway pairs](../../SOURCES.md#s160w-norway-2019-paired-tags).

The question is how much a fixed cue, the recency of a feeding-buzz
change on tag A, improves a forecast of uncertainty in tag B’s
next-minute depth change, after B’s own travel and the pair’s shared
tag history. On 3,821 eligible minutes the equal-experiment Gaussian
negative log likelihood (NLL) moved from 5.838185 to 5.839391. The saving is −0.001206. The
locked gate asked for a saving of at least 0.01, a win on every
experiment, and a negative training slope. None of those held.

**The original spread estimates were poorly calibrated.** The
[separate calibration check](calibration.md) reversed the sign
of the average gain. The new gain of .000348 was still short of
.01 and two experiments still lost. The negative decision concerns
this particular forecast.

This is a reanalysis of already used 2019 Norway records. It reports
forecast scores. Hearing, identity and a biological claim stay
outside the table.

## Credit

Paul J. Wensveen, Saana Isojunno, Petter H. Kvadsheim, Frans-Peter
A. Lam, Charlotte Curé, Alexander M. von Benda-Beckmann and
Patrick J. O. Miller wrote the 2025 study
[*Distance matters to sperm whales: Behavioural disturbance in response to both sonar received level and source distance*](https://doi.org/10.1016/j.marpolbul.2025.117742),
*Marine Pollution Bulletin* 214, 117742. The 3S-2019-OPS crews tagged
and identified the animals. The study team marked terminal
echolocation buzz starts and processed the motion series. Article
CC BY 4.0. No separate file license was located.

The replay reads only the pinned supplement
[`Supplementary_data.Rdata`](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata)
at commit `0a36e4c7cccc514bf19796b3ae5f087bda9d4904`, SHA-256
`aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
Kvadsheim and colleagues, [cruise report FFI 20/01749](https://hdl.handle.net/20.500.12242/2766),
Table 3.1, separate two wearers from repeated tags on one animal.
The original authors supplied the field records. @GusevV1987 used Grok to develop the
plan and portable replay. Codex checked the result. The
authors’ R code was left unrun. No rows, positions or media are
included.

## History of the first score

The frozen plan asked for summed squared error plus 5 times the
squared slope norm, with a free intercept. Those normal equations
add 5I on the slopes. The first scorer added 10I. That first run
kept 3,821 minutes and already failed, with equal-experiment saving
−0.000924 and NLL 5.830228 to 5.831152. The 5I correction is the
locked primary. It moves every NLL and slope a little. It leaves
every sign, the support call and the decision unchanged. The 10I
numbers remain a sensitivity.

The [plan](plan.md) preserves the choices made before this test.
The [portable scorer](movement.py) uses the corrected penalty.

## Replay

Keep the pinned `Supplementary_data.Rdata` in an external directory D.
Run from the project root.
Use Python 3.12.3 with numpy 2.5.5, rdata 1.1.0 and pandas 3.1.2.
The scorer imports argparse, json, warnings, collections, hashlib,
math, pathlib, numpy and rdata.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I research-notes/movement/movement.py "$D/Supplementary_data.Rdata" --out "$D/movement.json"
```

Use a new output name for each run. The JSON includes `second`,
`sens_abs` and `sens_lag`. The file hash is checked before any table is read. A stationarity
check confirms the 5I solve and shows that a 10I solve misses it.
This run used one core, peak RSS 103 MB, and finished in 15 s.

## Scores

Outcome Y is B’s first depth 60 s later minus current first depth,
in metres. Leave-one-experiment-out fits use the other three
experiments. M0 predicts the mean of Y from B’s own state, shared
depth and A activity counts. V0 models leftover scatter from those
counts plus B travel, depth and strokes. V1 adds recency z1.

| Experiment | n | roles | V0 NLL | V1 NLL | saving | z1 slope |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| 1 | 1897 | 945 / 952 | 6.763865 | 6.779587 | −0.015722 | +0.0811 |
| 3 | 541 | 271 / 270 | 5.605916 | 5.599230 | +0.006686 | +0.0450 |
| 8 | 924 | 463 / 461 | 5.348865 | 5.357590 | −0.008725 | +0.0674 |
| 9 | 459 | 231 / 228 | 5.634096 | 5.621158 | +0.012938 | +0.0404 |

Support held on all four experiments. Every training z1 slope is
positive, the reverse of the predeclared direction. V1 loses on
experiments 1 and 8. Experiment 1 is the strongest failure and the
only pair with published proximity evidence.

Own-persistence residual variance, equal-experiment, is 1191.61.
Motion and shared-depth NLL are 5.760 and 5.763. Local-shift usable
counts are 1235, 754, 473 and 344. Upper fractions are 0.405, 0.249,
0.530 and 0.046. Only experiment 9 beats 95% of its shifts.

Quiet-travel savings are −0.0262, +0.0079, −0.0159 and +0.0237.
No-last-buzz savings are −0.0062, +0.0089, −0.0115 and −0.0003.
Equal-experiment restrictions stay negative, −0.0026 and −0.0023.

Absolute-Y saving is +0.000491. Extra 60 s lag saving is +0.002357.
Both stay below 0.01 and still lose on experiments 1 and 8. Planted
cases recovered a true variance drop, refused a mean shift as a
variance gain, weakened a pure time shift, and kept a gain already
present in last travel. A second reconstruction matched n, savings
and slopes.

## Matched residuals and shift controls

Within each experiment we grouped by the number of previous changes
on A, required five cases on each side, and subtracted the median
absolute depth error with a nonpositive cue from the corresponding
median with a positive cue. Each experiment had seven such groups.
Their median differences for experiments 1, 3, 8 and 9 were
−0.925, −1.752, −1.668 and +5.370 m. A uniform decrease did not hold.

The circular shift check rotates the entire donor buzz sequence
and reuses the original opportunities. It does not recheck the
baseline mask and missing-value eligibility for every shifted minute.
Treat those fractions as diagnostics only.

## Limitations

The minute table has no whale-to-whale range, received click level
or clock-error bound. A shared tag history can follow shared dive
stage or prey. Distances for experiments 3, 8 and 9 remain
uncertain. Only experiment 1 has evidence of sustained proximity.
A zero flag means no start was marked. Closely overlapping minutes
are dependent. The records were already used in earlier forecasts
on the same pairs. A negative result on this variance table leaves
other outcomes open.
