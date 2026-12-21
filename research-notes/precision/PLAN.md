# Freeze | timing precision of the history midpoint

Token `FROZEN-PRECISION-1`. Written before any pressure sample was scored. Exploratory. Same 20 May 2018 recordings already used for annotation linkage, the pulse-shape recount, the three-file held recount, and the raw-pressure screen. Not a new encounter. A peak time is not a caller, a listener, or a second animal.

## Question

Can the midpoint of a history-only interval localize the strongest raw transient to a useful tolerance, or does the interval only mark a coarse neighborhood?

## What stays failed

The pressure ladder remains `detector_failed`. Its issuing-recorder check cut at the annotated mark and scored 2 of 44 above 2, median ratio 0.98, because that cut splits the local pulse. The +0.25 s shift scored 22 of 48 above 2, median ratio 1.47, because a quarter-second can still be the same coda. This test does not reopen either result and does not drop the six intervals with no remote annotated start. Remote marks do not admit, reject, or score a row.

## Projections

Pinned linkage module only, SHA-256 `7269ecd95a238b750076505dd2659606818e4dfbe242fcb9206c251cc40ea831`. Bound 15 ms. A row is kept when that module returns one remote file, one merged interval, and every hypothesis complete. Start is the local first mark. Completeness uses the gap to the second mark plus 2 ms. That deadline is not the predicted instant. The predicted instant is the midpoint of the merged interval.

Pre-audio fingerprint, already counted, and a mismatch stops the run before samples: 675 rows, 3986 marks, 625 with no history, 50 one-interval, no other status, 27 issuing side a, 23 side b, 4 remote files, 4 side-file pairs. Every width must fall in 54–65 ms. Worksheet bytes must match the module's 21-file manifest. Audio must be mono 60 kHz PCM-16 and match the pulse manifest plus the three held hashes.

## Statistic

Sample `i` has time `(i * 1_000_000_000) // 60000` nanoseconds. A closed window that is not fully inside `[0, duration)` is an abstention, not trimmed. Peak time is the maximum absolute deviation from the window median. A contiguous plateau uses its midpoint. A non-contiguous tie, a flat window, or a 16-bit rail (`|sample| ≥ 32767`) is unresolved. Synthetics are not 16-bit and are not clip-tested. Unresolved rows leave both the numerator and the denominator. They are not failures and not successes.

## Locks

Useful tolerance is 3 ms, the published pulse deadline. It is tighter than the 15 ms linkage allowance and tighter than the about 15 ms median error of a uniform draw inside a roughly 60 ms interval. The neighborhood that defines the strongest remote transient is ±250 ms about the midpoint, the same-coda scale already disclosed. The local positive control is a symmetric ±30 ms window about the issuing first mark. The earlier control failed because it was cut at that mark; this one is centered and is not a repair of that ladder.

A bar is met when `successes * 100 ≥ n * 80` and the median absolute error is at most 3 ms. Primary minimum n is 30. A competitor's minimum is 20. Fractions at 2 ms and 15 ms are reported and cannot change the verdict.

Chance, descriptive only: a uniform peak in the ±250 ms neighborhood falls inside a 60 ms interval about 12 percent of the time and within 3 ms about 1 percent. A uniform peak inside the interval is within 3 ms about 10 percent of the time.

## Controls, frozen before the remote score

1. Synthetic, seed 1380252, 200 draws, 3601 samples, standard normal. The same noise is used three ways: no impulse; impulse 20 at the center sample; impulse 20 at +15 ms. The center case must land on that sample every time. The off-center case must land on +15 ms every time and must not look centered. The empty case must have at most 25 percent of errors within 3 ms and a median of at least 10 ms.
2. Local positive control on the issuing recording, ±30 ms, 3 ms bar, minimum 30. Written to disk and reread before any remote window is opened.
3. Matched real null: the same ±30 ms statistic centered 1 s later on the issuing recording. It must not meet the bar. If fewer than 30 windows resolve, the null is unresolved.

## Competitors

All use earlier rows of the same issuing-side and remote-file pair, or a shift fixed above. None uses a remote mark.

- Pair slot constant: local first mark plus the median, over at least five earlier resolved rows, of (peak time − local first mark). This replaces the midpoint.
- Pair bias constant: midpoint plus the median of at least five earlier (peak − midpoint) residuals. This corrects the midpoint; it blocks a fine claim only if it improves the median absolute error by at least 1 ms.
- Point shifts of the same neighborhood peak by ±15 ms, ±30 ms, ±250 ms, and ±1 s.
- Narrow re-search, half-width 100 ms, centered at the midpoint ±250 ms and ±1 s. A different peak. It blocks if it meets the 3 ms bar.
- Unconditioned same-interval search: the peak inside the issued interval only. The midpoint beats it only if the median absolute error is at least 1 ms smaller than the median of width/4.
- Later residual: the same bias correction from at least five later rows. Non-causal. It blocks a fine claim if it improves the median by at least 1 ms. The fixed ±30 ms shift is the later jitter.

An unresolved primary competitor blocks a fine claim. The slot constant is reported even when it is not the blocker. Primary competitors are the bias constant, both 250 ms narrow searches, both 1 s narrow searches, the ±15 ms and ±30 ms shifts, the uniform interval comparison, and the later residual.

## Ladder

First match. Remote aggregates are still printed when an earlier gate stops the claim.

1. `integrity_failed` — fingerprint, hash, format, or width.
2. `finder_failed` — the synthetic impulse is not recovered.
3. `null_failed` — empty synthetic noise looks precise, or the +1 s recording null meets the bar.
4. `control_unresolved` — fewer than 30 local windows resolve.
5. `control_failed` — the local symmetric control misses the bar.
6. `null_unresolved` — fewer than 30 far-null windows resolve.
7. `coverage_short` — fewer than 30 neighborhood windows resolve.
8. `not_coarse` — fewer than 80 percent of those peaks fall inside the issued interval.
9. `coarse_not_fine` — the coarse bar holds and the 3 ms bar does not.
10. `fine_not_specific` — the 3 ms bar holds and a competitor blocks it.
11. `fine_timing` — none of the above.

If a neighborhood error of 3 ms or less ever falls outside its interval, the run is `logic_failed`. Leave-one-remote-file-out that still has at least 30 rows and changes step 7–10 adds `_file_sensitive`. If both issuing sides have at least 10 resolved rows and disagree on the 3 ms bar, add `_side_sensitive`. Those suffixes do not apply when the first match is earlier than `coverage_short`.

The pre-interval peak ratio is recomputed with the earlier definition and is not a ladder step: center against `[start − width, start − 1 ns]`, clipped control abstains, clipped center is kept, a zero control with a positive center is unbounded.

## Rejected before scores

- Retuning 3 ms, 80 percent, 30 ms, or 250 ms after scores.
- Dropping the six unmarked intervals.
- Using remote marks, loudness, or agreement with a target to choose rows or the tolerance.
- Calling a uniform draw inside the interval a success at 15 ms. That is about the median of chance.
- Treating the earlier asymmetric detector as passed because this window is symmetric.

## Replay

Python 3.12.3, NumPy 2.4.6, soundfile 0.13.1, xlrd 2.0.2. One process, nice 18, one BLAS thread, resident memory under 600 MB. Short windows only. From `research-notes/precision`, with this file as `PLAN.md` and the linkage audit at `../linkage/audit.py`. Worksheet directories are regular files, not links, and together match the module's 21-file manifest. Audio directories hold the matching recordings. Manifests are the pulse hash list and the held note. `DIAG_DIR` is outside this note.

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nice -n 18 \
  python3 -B -I measure.py \
  --audit ../linkage/audit.py \
  --plan PLAN.md \
  --sheets LAUNCH_XLS --sheets HELD_XLS \
  --audio LAUNCH_FLAC --audio HELD_FLAC \
  --manifest ../pulse/HASHES.txt --manifest ../held/NOTE.md \
  --out . \
  --diag DIAG_DIR
```

Expect `PLAN_OK`, `PROJECTIONS 50`, `CONTROL_FROZEN`, then `VERDICT`. The thresholds above are the freeze. This command does not change them.

## Credits

Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant, Automatic detection and annotation of eastern Caribbean sperm whale codas, Scientific Reports (2025), https://doi.org/10.1038/s41598-025-97009-z. Field recordings by the Dominica Sperm Whale Project. Worksheets and audio from the authors' archive. No separate dataset license was identified for those folders. No audio and no individual interval is included. This program does not run pull-request code.
