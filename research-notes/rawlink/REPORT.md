# Did a pulse arrive inside the predicted time window?

**Verdict: `detector_failed`.** Not interpreted as a whale result. The synthetic battery passes. The issuing-recorder check does not: 2 of 44 ratios exceed 2, and the median ratio is 0.98. Window identity matches the published annotation counts. Resident memory 44 MB.

The same peak statistic on the issued remote intervals is much larger: 47 of 49 exceed 2, median ratio 519. The frozen ladder does not promote that number. It is here so the measurement is not hidden.

21 December 2026. GusevV1987 with Grok and Codex.
See the [history-only forecast](../linkage/REPORT.md)
and [the decision rule](PLAN.md). These are reused
recordings. A true pulse on both recorders is compatible
with a single source.

## Why the gate failed

The issuing-recorder control cuts at the first annotated mark and compares the next stretch with the stretch of the same length just before it. The local window is no longer than the projected interval (54.7 to 64.5 ms). Splitting a single transient at the boundary could put a similar peak on both sides and help explain the local ratio near one. On the remote interval the preceding stretch is often much quieter.

## Remote counts, not promoted

One of 50 intervals abstained because the preceding stretch was clipped. None fell outside the file.

| Comparison | Pairs | Above 2 | Median ratio | Bar |
| --- | ---: | ---: | ---: | --- |
| Issued interval vs the moment before | 49 | 47 | 519 | meets |
| −1 s | 49 | 49 | 495 | meets |
| +1 s | 47 | 40 | 186 | meets |
| −0.25 s | 49 | 47 | 423 | meets |
| +0.25 s | 48 | 22 | 1.47 | misses |
| Same timestamps on the issuing recorder | 43 | 8 | 0.91 | misses |

Local side a: 24 of 26, median 639. Side b: 23 of 23, median 389. Four remote files. The largest holds 29 percent of the 49. Leaving any one file out leaves at least 35 pairs, a fraction above 0.94 and a median above 342.

The forecast was `rise_not_specific`: a rise against the past and against both one-second shifts, and no rise against +0.25 s. That is the remote pattern above. The verdict is not that word, because the issuing-recorder gate stops the ladder first. The forecast is not met.

## What was checked before those ratios

The 50 intervals are the published set. Remote row starts: 44 windows with one, 6 with none. Every annotated mark at shift 0: 45 with one mark and 5 empty. Windows containing a mark at −1 s, −0.25 s, −0.2 s, −0.15 s, −0.1 s, 0, +0.1 s, +0.15 s, +0.2 s, +0.25 s and +1 s: 0, 3, 1, 0, 2, 45, 8, 7, 3, 28 and 9. The +1 s count is 8 windows with one mark and 1 with more than one.

Synthetics, seed 1380249, 200 draws, at 3843 and 3279 samples: null and equal impulses stay near ratio 1 with none above 2; an impulse in the test window has median about 5.3 and 200 of 200 above 2; an impulse only in the control window has median about 0.19. The 16-bit clip test is applied only to recordings. The frozen noise draws are not 16-bit samples. A first run that clipped those draws abstained every synthetic; the recording counts above were already the same.

## Limits

One day, two recorders, dependent intervals, about 64 ms wide. Samples are uncalibrated 16-bit values, not pascals. A rise is what an arrival inside the interval looks like, including one source heard on both clocks. It is not a second animal, not hearing, and not a new encounter. The +0.25 s window is often as loud as the issued interval, so a rise does not identify the instant. Missing audio would have been an abstention; that did not happen. These recordings were already used for the annotation linkage, the pulse-shape recount, and the three held files.

## Two ways to shift a control

A second implementation reproduced the same 50 predicted
windows, all 44 scored local checks, and 47 of 49 remote
rises above a factor of two. The local failure stands. The post hoc check printed as `BOTH_MOVED` shifts both windows on all 50 projections and never enters the original decision. We
also reconciled two readings of the secondary shift check.

The table above compares the original center with a shifted
window of the same width, on the 49 eligible primary pairs.
Shifting the center and its preceding comparison together
asks another question. In the independent check none of
those four displaced centers met the rise requirement against
its own past. At +250 ms, 29 of 49 exceeded two. That shift
can include a later click in the same call. Changing the
definition does not change the first failed check.

## Replay

Python 3.12.3, NumPy 2.4.6, soundfile 0.13.1, xlrd 2.0.2. Projection arithmetic is the pinned linkage module. Worksheets match the 21-file manifest. Audio hashes are the 18 launch recordings plus the three held recordings. One process, nice 18, one BLAS thread.

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nice -n 18 \
  python3 -I -B replay.py --plan PLAN.md --audit ../linkage/audit.py \
  --sheets SHEET_DIR --sheets EXTRA_SHEET_DIR \
  --audio AUDIO_DIR --audio EXTRA_AUDIO_DIR --out OUT
```

Use the same launch and additional folders as in the [three extra views](../held/NOTE.md#repeat). Set OUT to a new external directory. The stored [aggregate](results.json) includes machine-dependent peak memory. Expect `PLAN_OK`, `PROJECTIONS 50`, `VERDICT detector_failed`.

## Credits

Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant, [Automatic detection and annotation of eastern Caribbean sperm whale codas](https://doi.org/10.1038/s41598-025-97009-z), *Scientific Reports* (2025). Field recordings by the Dominica Sperm Whale Project. No separate dataset license was identified for those folders. No audio and no individual interval is included. Pull-request code was not run.

Live queue on 21 December 2026, 12:05 UTC, ran through at least #737. No open title was this pressure test. Linkage-word search returned pauses (#312), switches (#497) and coarticulation (#597).
