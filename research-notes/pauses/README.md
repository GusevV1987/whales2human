# The apparent shortage of starts came later in the pause

We counted five starts in the first quarter second after the
other role's annotated last click, against 4.59 expected. In
the second from one to two seconds later, we counted 13 against
23.16 expected. The immediate comparison falls short of its
minimum expected count of eight. The pooled difference after a
detectable pause reverses on 23 May when two disputed worksheets
are removed.

Exploratory, 21 December 2026. GusevV1987 with Grok and a separate
Codex replay. This comparison examines *when* the shortage occurs.
The [transfer without refitting](../may/results.md) asks whether
an ending label improves prediction beyond a recent click.

The pre-count rule digest is `9125b0aa121272ef2194261eead7aa8cc3511c92529749598b79ee1e0c06eb94`. Snapshot `2026-12-21T094548Z` has digest `0ae814c6c7304170e31087a1f2742f77d0872dcc88c41db84d2005b285db92f0`. Later edits of those pull requests are not used. Context already published here is [the May transfer](../may/results.md) and [the onset comparison](../onset/results.md). This note does not repeat them as a new test.

## What was already on the record

- [Pull request 465](https://github.com/DenisSergeevitch/whales2human/pull/465) at `82356744f9dd2a83442171f62051976493ed624e` passed its own gates on 2014–2016 and withdrew a holding-back reading. The first 0.25 s was an excess. Same-cluster forecast gain was negative. Pulse-similar codas put the ratio on an interval that includes 1. Direction only. This is not that cohort.
- [Pull request 516](https://github.com/DenisSergeevitch/whales2human/pull/516) at `604cad354d2d1a4a8485c8b801e095784512972e` is the confirmation target. The reported May hazard ratio is 0.676 after a screen correction, and 0.640 before it. Gates passed. Without two uncertain sheets the interval includes 1. The time arrow was left open.
- [Pull request 543](https://github.com/DenisSergeevitch/whales2human/pull/543) at `1907361a96aa68a218829201a3c6baca72024f31` saved log loss from onset age on two of three later dates and failed the seven-date rule. A 200 ms warning lost on all three later dates. The saved bits were mostly 1–5 s after the onset. Not refit.
- [Pull request 500](https://github.com/DenisSergeevitch/whales2human/pull/500) at `7223b9069f37a69c656d20bdb1393eb3a5f3317d` is a retired one-second warning that lost to a cue shifted five seconds earlier. Not recomputed.
- [Pull request 551](https://github.com/DenisSergeevitch/whales2human/pull/551) at `fbeed0373eb778123e17af920d2e38b921f53b84` was an unscored draft in that snapshot. No result.

## Order of the check

1. The snapshot was pinned.
2. The rule below was locked. No cutoff was edited after the scores.
3. Synthetic checks passed before any field cue. Future clicks are not past endings. A planted shortage is recovered. An own-clock confound does not create a matched residual. An immediate excess separates from a delayed shortage.
4. The field cache was checked against the direct cue on every May start and every exposed start.
5. The scores below were computed. A second run of the same code writes the same file.

## Rule

Confirmation dates are 20 and 23 May 2018 only. The 2014–2016 median pause, 3.553 s from 1,015 within-cluster gaps, is the only number taken from the earlier years. Worksheets are excerpts. Follow-up stops at 60 s or at the end of a 30 s activity cluster. Time outside a cluster is not counted as quiet. A cue window that begins before the cluster is an abstention, not a zero. A duplicate flag drops a case only when it is already knowable at the origin. A cross-tag duplicate needs both trains to have at least two clicks, the same count, and every gap within 2 ms.

Information time is a quarter-second before the scored instant. The naive immediate bin uses an annotated last click in the quarter-second ending at the instant. The naive delayed bin uses an annotated last click from 2 s before the instant up to that quarter-second. The pooled 2 s window is only a bridge to the published comparison.

A knowable onset is another first click in the two seconds before information time. A knowable ending is the latest click already heard, quiet for a quarter-second before information time, and inside that two-second window. Clicks after information time are not used.

Risk sets are other wearer intervals on the same tag that are still followed at the same elapsed time since that wearer's own last click. The competitor also requires the same side of the 2014–2016 median pause, a fully recorded two-second window, and the same caller-blind bit. That bit is any click other than the origin coda in the window. Role labels are not used for the bit. A matched set of size one is dropped.

Support requires an expected count of at least 8. Otherwise the arm is inconclusive. An immediate ratio of at least 1 and a delayed ratio below 1 would falsify an immediate hold-back reading. Both ratios below 1 would leave that reading standing. Any other pair is mixed. The competitor is ending-specific when the knowable-ending ratio is at most 0.8 and the knowable-onset ratio is at least 1. An ending ratio of at least 0.9 means the ending lost to the prior-only match. Same-cluster sets, dropping the two uncertain sheets, single-cue hazard ratios, and 99 within-cluster rotations with seed 20261221 are descriptive and do not move the verdict.

Uncertain sheets are `sw140b_Coda_27.xls` and `sw143a_Coda_8.xls`. Screen-only views are `sw140b_Coda_19.xls`, `sw140b_Coda_21.xls` and `sw140b_Coda_26.xls`.

## Counts

The May sample uses 27 launch worksheets plus the 3 screen views. Wearer rows 274. Duplicates removed 17. Own overlap 1. No follow-up 12. Retained 244. Starts 234. Censored 10. Shared-click and echo screening removed 0 covariate rows. The largest tag contributes 110 of 234 starts.

| Naive ending age | Observed | Expected | Ratio | One-cue hazard ratio |
| --- | --- | --- | --- | --- |
| 0 to 0.25 s | 5 | 4.59 | 1.090 | 1.094 |
| 0.25 to 1 s | 14 | 13.69 | 1.023 | |
| 1 to 2 s | 13 | 23.16 | 0.561 | |
| 0.25 to 2 s | 26 | 35.65 | 0.729 | 0.679 |
| 0 to 2 s | 31 | 39.77 | 0.779 | 0.732 |

The immediate expected count is below 8, so the arrow is inconclusive. The point estimate is an excess. Rotations put a ratio at least this high at tail probability 0.53. The delayed shortage has tail probability 0.02. Same-cluster risk sets move the immediate ratio to 0.875, which is 5 against 5.71, and the delayed ratio to 0.646.

Among 200 starts with a known prior pause and a competitor, a knowable ending is 34 against 45.98, ratio 0.739, and a knowable onset is 54 against 47.64, ratio 1.134. Twenty-three starts had no within-cluster prior pause and 11 had no matched competitor. None were dropped for an unrecorded window. Without that match the onset ratio is 1.484, which is 64 against 43.13. The frozen pooled label is ending-specific.

By date the knowable-ending ratios are 0.696 on 20 May, 23 against 33.03 with 112 starts, and 0.850 on 23 May, 11 against 12.95 with 88 starts. The onset ratios are 1.119 and 1.161.

Dropping the two uncertain sheets leaves pooled ratios 0.714 and 1.157. On 23 May that cut gives a knowable-ending ratio of 1.141, 10 against 8.76 with 70 starts. The pooled label does not describe the second date. The rule was not changed.

The same code on 2014–2016 keeps 1,111 intervals and 1,061 starts, not the 996 and 959 in pull request 465. The immediate ratio is 1.218, 29 against 23.81, and the delayed ratio is 0.689, 100 against 145.06. The direction agrees with a first-quarter excess. It is not a reproduction of 1.47.

## What would reverse the reading

An immediate ratio below 1 with expected count at least 8, on these dates, would restore a real-time hold-back reading. A knowable-ending ratio above 0.9 on the pooled restricted sets would mean the lagged ending lost to the prior-only match.

## Replay

One core. The interpreter is Python 3.12 with NumPy and xlrd, invoked as `python -B -I`. No package is installed. Public submission text was read. Public and downloaded analysis code was not executed.

A clean replay writes `results.json` with SHA-256 `845ec145a157df8aba3427fb9fa634ed81e93b4a989517ec9147fa175821fd12`. The isolated replay of this script matched that digest byte for byte. Wall time was 44.26 s and the maximum resident set was 47528 KB, under 800 MB. The printed decision is inconclusive for the arrow and ending-specific for the competitor. Printed counts were 5.0 against 4.59 and 26.0 against 35.65. Cache audit counts are 234 and 1061. Core observed and expected counts are the table above.

Input digests.

- `DominicaCodas.csv` is `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`
- The retagged 2014–2016 table is `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
- The 27 launch worksheets, name then file digest, roll to `80bfa42d536342f252523dec03470d736e6ac9a76d6f4f31a718e9a52b020ff0`
- The 3 screen worksheets roll to `ac91980f4039c62d7a1f55e0e74cfa6f43461455016d78d4e117fd2202c6499d`

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 18 python -B -I test_rule.py
nice -n 18 python -B -I test_rule.py \
  --s01 path/to/DominicaCodas.csv \
  --s88a path/to/dswp-2014-2016-retagged-maor-2025.csv \
  --s04 path/to/launch-worksheets \
  --screen path/to/screen-worksheets
nice -n 18 python -B -I calibrate.py path/to/calibration.json
nice -n 18 python -B -I score.py \
  --s01 path/to/DominicaCodas.csv \
  --s88a path/to/dswp-2014-2016-retagged-maor-2025.csv \
  --s04 path/to/launch-worksheets \
  --screen path/to/screen-worksheets \
  --out path/to/results.json
```

The launch directory must contain exactly the 27 named worksheets and no other `.xls` file. The screen directory must contain exactly the three named views. `test_rule.py` hashes those files and refuses extras. The scorer makes these same checks before scoring and verifies the hash of [the recorded plan](FREEZE.md).

## Source terms

Dialogue dates. Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas, with Project CETI and the Dominica Sperm Whale Project, [Nature Communications (2024)](https://doi.org/10.1038/s41467-024-47221-8). The paper carries CC BY 4.0. No standalone license was identified in the code repository at the pinned revision. Link only. Ledger entry [S01](../../SOURCES.md#s01-dominica-dialogues). This check uses `DominicaCodas.csv` for dates.

Exposed years. Assayag, Gero, Paradise and Diamant, [Bioacoustics (2026)](https://doi.org/10.1080/09524622.2026.2684665). Field recordings by the Dominica Sperm Whale Project. The repository license is Apache 2.0. No separate dataset license was identified. Link only. Ledger entry [S19A](../../SOURCES.md#s19a-retagged-deployment). The median and the exposed description use this table. It does not decide the May verdict.

May worksheets. Gubnitsky, Mevorach, Gero, Gruber and Diamant, [Scientific Reports (2025)](https://doi.org/10.1038/s41598-025-97009-z). Field collection by the Dominica Sperm Whale Project. No separate dataset license was identified in the project ledger. Worksheets are not included. Ledger entry [S04](../../SOURCES.md#s04-may-recordings) and the [use log](../../SOURCES.md#use-log).

The May claim under test is Takexito's pull request 516. The onset-timing claim is hikkamisama's pull request 543. The retired warning is AlexVolkov31's pull request 500. The unscored draft is KarimovDev's pull request 551. Pull request 465 is the exposed-year context. This note is an independent exploratory check. No rows, media or coordinates are included.

## Limits

Nothing here identifies a caller, shows that a tag wearer heard the cue, or treats a missing mark as silence. Two dates, one of them fragile, are not a general result. Roles can pool animals. Annotations can split one animal.
