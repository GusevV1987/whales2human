# Freeze | raw pressure at history-only projections

Frozen 2026-12-21T12:08:22Z, before any pressure score. Exploratory. Same 20 May 2018 recordings already used for the annotation linkage, the pulse-shape recount, and the three-file held recount. Not a new encounter. No biological claim. A pressure rise does not identify a caller, a listener, or a second animal.

## Question

When earlier annotated history issues one interval on the other recorder, does raw pressure in that interval rise above the equal-length moment before it, and is that rise specific against same-file shifts of 0.25 s and 1 s?

## Forecast

If the detector checks and coverage pass, the expected verdict is `rise_not_specific`: the issued interval beats its own immediate past and both one-second shifts on the bars below, and it does not beat the +0.25 s shift. That expectation is not a second rule. The ladder below decides.

## What was already known

Disclosed, not used to set the factor, the percentage, or which projections count.

- Linkage audit, 15 ms allowance: 50 of 675 rows issued one interval. 44 contained one remote row start and 6 contained none. Every-mark search: 45 single hits and 5 empty. Shifts of −1 s, +0.25 s and +1 s contained a mark in 0, 28 and 9 windows. Both disputed returns were hit. +0.25 s can land on a later mark of the same call.
- Pulse-shape recount on the 27-file launch set: after the dominant recorder is removed, shape ties same-window volume.
- Held recount on the three May 20 files left out of that launch list: no shape advantage over same-window volume or the pre-click window.
- Live pull-request list on 21 December 2026, 12:05 UTC, ran through at least #737. No title was a raw-pressure test of these intervals. Linkage-word search returned pauses (#312), switches (#497), coarticulation (#597), and a merged body-axis result (#90). The notes' proposed next test is a quarter-second gap on new recordings with a shared clock. This check does not run that test.

## Eligibility

Issue time is the local second mark plus 2 ms. A row is eligible only when the pinned linkage module, at a 15 ms bound, returns one remote file, one merged interval, and every hypothesis complete. Anchors are earlier four-mark prefixes only. Remote target marks, later local marks, and loudness do not admit or reject a row. The integrity count is 50. Any other count stops the run before audio samples are read.

The primary pair reads only the issued interval and the equal-length interval immediately before it. Both end at or before the issued interval. Shifts of ±0.25 s and ±1 s are retrospective controls and may use later samples. They do not change eligibility.

## Statistic

Sample rate 60 kHz. Sample `s` is inside a closed nanosecond interval when its time is inside that interval. Windows that are not fully inside the file are abstentions, not trimmed. Peak is the maximum absolute deviation from the window median. Ratio is center peak divided by control peak. A zero control peak with a positive center counts as a very large ratio. Both peaks zero abstains. A clipped control abstains. A clipped center is kept, which can only shrink the ratio. Full scale is 32767/32768.

The pre-interval is `[start − width, start − 1 ns]`. Shifts add exactly ±0.25 s or ±1 s to both ends. The local detector check, on the issuing recorder at its own first mark, uses length `min(width, gap to the second mark + 2 ms)` and does not read past that deadline.

## Bars

A set meets the bar when it has the stated minimum count, at least 80 percent of ratios exceed 2 (integer test: successes × 100 ≥ count × 80), and the median ratio is at least 3.

- Primary rise: minimum 30, center against pre-interval.
- Leave-one-recorder-file-out: every reduced primary set still meets the bar, and the largest remote file is at most 60 percent of the primary set.
- Issuing-recorder check: same bar, minimum 30, or the detector fails.
- Same timestamps on the issuing recorder: if at least 20 exist and they meet the bar, the rise is not specific to the projected recorder.
- Each of the four shifts: minimum 20 on the primary set.

## Ladder

First match. Acoustic aggregates are fixed before the annotation identity check is read.

1. `window_identity_failed` — the 50 intervals are not the published set: 44 single remote starts, 6 empty, none multiple; every-mark counts 45, 5 and 0 at shift 0; at-least-one mark counts 0, 28 and 9 at −1 s, +0.25 s and +1 s.
2. `detector_failed` — synthetic battery or the issuing-recorder check misses its bar.
3. `coverage_short` — fewer than 30 primary pairs.
4. `no_pressure_rise` — primary bar fails.
5. `rise_concentrated` — one remote file or a leave-one-out fold fails.
6. `rise_not_recorder_specific` — the same timestamps on the issuing recorder also meet the bar.
7. `pressure_rises_recorder_untested` — fewer than 20 cross-recorder pairs.
8. `pressure_rises_control_uncovered` — any of the four shifts has fewer than 20 pairs.
9. `rise_not_specific` — any shift misses the bar.
10. `rise_not_both_directions` — a local side with at least 10 primary pairs misses the bar.
11. `localized_rise` — none of the above.

Steps 1–3 are not interpreted as a whale result. From step 4 on, the aggregates are the result.

## Synthetics

Seed 1380249, 200 draws, normal noise, one added sample of amplitude 20. Run at the median sample count of the 50 intervals and again at the minimum count. This battery is not whale audio.

- Null, and the same impulse in both windows: fraction above 2 at most 0.10, median at most 1.5.
- Impulse in the test window, middle or third sample: fraction at least 0.95, median at least 4.
- Impulse only in the control window: fraction above 2 at most 0.10, median at most 0.5.

A Gaussian pilot at 1800 and 3600 samples, seed 1380248, was used only to place these detector bars. It is not a whale score. Null medians were about 1 and positive medians about 5.4.

## Rejected before scores

- A loudest 2 ms probe inside the interval. That searches on the outcome and biases the maximum.
- A crest-factor gate. A click spread across a 30–60 ms window does not keep a one-sample crest.
- Scoring only the +0.25 s sign. Both signs were fixed first.
- Dropping the six intervals with no annotated start.
- Refitting 2, 80 percent, or 3 after scores.
- An unequal pre-click of 2 ms. The issued object is an interval, so the matched past has the same length. A click closer than that length counts as already present. That makes the rise harder to show, not easier.

## Replay

Python 3.12.3, NumPy 2.4.6, soundfile 0.13.1, xlrd 2.0.2. The projection arithmetic is the pinned linkage module, SHA-256 `7269ecd95a238b750076505dd2659606818e4dfbe242fcb9206c251cc40ea831`, loaded by path after that check. Worksheet bytes must match manifest `8ef810577a9b998ba916342ca82635869a59a00d8d946768c404ca60b3edd3ca` (21 files, 675 rows, 3986 marks). Audio hashes are the 18 launch recordings in the pulse manifest plus the three held recordings named in the held note. One process, nice 18, one BLAS thread, resident memory under 700 MB. The program prints aggregates only.

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nice -n 18 \
  python3 -I -B replay.py --plan PLAN.md --audit AUDIT.py \
  --sheets SHEET_DIR --sheets EXTRA_SHEET_DIR \
  --audio AUDIO_DIR --audio EXTRA_AUDIO_DIR --out OUT
```

## Credits

Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant, Automatic detection and annotation of eastern Caribbean sperm whale codas, Scientific Reports (2025), https://doi.org/10.1038/s41598-025-97009-z. Field recordings by the Dominica Sperm Whale Project. Worksheets and audio from the authors' archive. The project ledger identifies no separate dataset license for those folders. No audio and no individual interval is included here. This program does not run pull-request code.

## Limits

One day, two recorders, dependent intervals, unknown clock and travel time, uncalibrated 16-bit samples. Missing audio is an abstention, not silence. Annotation identity is a window check after the aggregates, not a tuning input.
