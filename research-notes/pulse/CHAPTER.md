# Pulse shape ties same-window volume once the dominant recorder is removed

On the 127 sequences kept by the written rule, normalized pulse shape is still ahead of level (120 versus 112), of the energy in the same pulse window (120 versus 117), and of an equal-length window taken from immediately before the pulse (120 versus 117). After recorder sw140b is removed, shape and that same-window energy make the same assignments, 37 of 38. The comparison frozen before these scores required a strict lead. The shape advantage does not survive that test.

The two dates are the May 2018 recordings already used for the public checks. Matching the published counts shows that the recount is the same calculation. It is not a new encounter, and it does not identify a caller or a listener.

## Why this test

Public pull request 636 reports that, given four marks already placed on two interleaved worksheet rows, using pulse shape when received level and rhythm disagree matched 120 of 127 next rows. On the 36 disagreements the published counts are shape 30, level 22 and rhythm 12. Without sw140b the published edge over level is one assignment, 37 versus 36 of 38. Pull request 589, on a different question, found that level beat shape at the first click of a series. Pull request 615 estimates a pulse interval and is not an assignment test. Pull request 645 counts starts from two tags on one animal and is not this comparison.

The open question was whether the reported edge is the pulse's shape, or instead a loudness cue, a cue shared by the recording, or sound from outside the pulse, and whether the window needs audio from after the stated deadline of 3 ms.

## Frozen rule

Selection, level, rhythm and normalized shape follow the public plan, not a refit. Four immediately previous marks must be two rows in the order ABAB or ABBA. Each span is at most 600 ms and each successive gap is over 6 ms. A row is not reused. The peak is the largest absolute deviation from the local mean inside ±2 ms. Shape uses a demeaned, length-1 window of ±1 ms and the maximum absolute correlation at shifts of ±0.25 ms. Level and rhythm decide when they agree. Shape breaks a disagreement. A fifth mark from any other row counts wrong. No final row length and no Focal label is used.

The rivals, the deadline check and the pass lines are in `FREEZE.md`, written before scoring. Its SHA-256 is `001752401775745617e33425941094109517e0cc53a43b5e864293cf7e64821e`. This program does not run the pull request's code. A NumPy dot product, a direct SciPy correlation and a plain Python dot product agreed on every shape decision (`checker_mismatches=0`).

The alternate normalization divides by the two Euclidean
norms of the overlapping segments. The plan calls those
quantities lengths. Neither denominator is a count of samples.

## Recount

The public funnel and scores match exactly: 758 rows, 4,421 marks, 4,313 five-mark windows, 3,910 other patterns, 69 spans over 600 ms, 8 close gaps, 199 reused rows, and 127 kept sequences. May 20 contributes 107 and May 23 contributes 20. Level scores 112, rhythm 102, shape alone 114, the combined rule 120, and the published 30 ms-earlier control 110. The 36 disagreements score 22, 12 and 30. All seven published mistakes match in recording, rank, rows and choice. No kept pair from different files on one date repeats all four gaps within 2 ms. Choosing the best fixed weight of level and rhythm after seeing the outcomes still reaches at most 116, as published. The full aggregate is `RESULT.txt`. Decision digest `81ec0fbc7794e64fdedb4ac358235f15b56a75f29f1be5d88e137a6ed6361d5c`.

| Rule | All 127 | Without sw140b, 38 | 36 disagreements |
| --- | ---: | ---: | ---: |
| Shape breaks disagreements | 120 | 37 | 30 |
| Level | 112 | 36 | 22 |
| Same-window volume | 117 | 37 | 27 |
| Adjacent pre-click window | 117 | 35 | 27 |
| Amplitude left in the correlation | 113 | — | 23 |
| No peak search | 117 | — | 27 |
| Samples after 3 ms removed | 120 | — | 30 |

The three-assignment pooled lead over same-window volume is entirely inside sw140b, where shape scores 83 of 89 against volume 80 and level 76. On the other 38 sequences the shape rule and the volume rule never differ. The adjacent pre-click window stays behind after sw140b is removed, 35 versus 37. On sw140a alone the three rules tie at 17 of 18. On sw143a, shape and volume tie at 20 of 20, one ahead of level.

Leaving out the largest file, `sw140b_Coda_25` with 15 sequences, leaves shape at 106 against 103 for both volume and the pre-click window. Leaving out any single file still leaves shape ahead of both. The group that removes the volume lead is the recorder, not one file.

A recording-average control uses at least eight earlier pulses in the same file, on 124 of the 127 sequences. After that shared direction is removed, residual shape scores 115 against level 109 and volume 114 on that subset. The lead is not only the file's average pulse.

The peak search ends about 1 ms before the 3 ms deadline and never reads past it. One kept extract includes one sample after the deadline. Deleting every sample past the deadline leaves the shape rule at 120, including the 30 disagreements. The rule does not use the end of the row or any later mark. Centering on the supplied timestamp, with no peak search, scores 117. The searched offset adds the other three correct assignments, and that offset is available before the deadline.

Leaving amplitude inside the correlation is worse than normalizing, 113 overall and 23 of 36 disagreements against 30. The close rival is the energy of the same 121 samples. Dividing the correlation by the two overlap norms, the one pre-declared alternate reading, also scores 120. It was not allowed to replace the primary rule.

A literal clipping and noise screen did not recover the published clean subset of 45. This run found 55 sequences with no near-full-scale sample in ±3 ms and a target peak at least five times the noise from 20 to 5 ms earlier. That screen is not part of the frozen verdict.

## What failed, and what did not

The pooled lead over level, volume and the pre-click window holds. Scale-weighted correlation is not better than normalized shape. The lead over volume and the pre-click window holds after the largest file is removed. Residual shape still leads on its subset. No sample after the deadline is required.

The failed line is the dominant recorder. Without sw140b, shape is not strictly ahead of same-window volume. It remains one ahead of level and two ahead of the pre-click window.

## What this does not show

These are dependent sequences from two dates already examined. A match to a worksheet row is not a whale's identity, a direct path, evidence of hearing, or a response. Annotators may have followed loudness, and a stable path on sw140b can still explain the three extra assignments there. Thirty-eight sequences outside that recorder are too few to estimate a rate for other places.

## Repeat

GusevV1987 with Grok and a separate Codex replay. See
[the comparison in PR 636](https://github.com/DenisSergeevitch/whales2human/pull/636)
and the [S04 archive credits](../../SOURCES.md#s04-may-recordings).
The release checks all 54 listed hashes before scoring. This
guard was added after the first run. The printed totals are
identical to the original [aggregate results](RESULT.txt).


Put the 27 first-sheet worksheets and the 27 mono 60 kHz recordings in one directory. `HASHES.txt` lists SHA-256 values as `S04/<file>`. All 27 recording hashes match the public audio manifest issued with pull request 636, and all 27 worksheet hashes match that revision's input manifest. From this directory:

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nice -n 18 python3 -B -I score.py DIRECTORY
```

This run used Python 3.12.3, NumPy 2.4.6, SciPy 1.15.3, xlrd 2.0.2 and soundfile 0.13.1. The program reads one recording at a time. Expect `reproduction_scores=yes`, `checker_mismatches=0`, the decision digest above, and `verdict=advantage_does_not_survive`.

`score.py` SHA-256 `db0028641419a0bb4ef4f957b7fc793623146faa8d2a5940b88245f4453ef092`.

## Credits

Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant, [Automatic detection and annotation of eastern Caribbean sperm whale codas](https://doi.org/10.1038/s41598-025-97009-z), *Scientific Reports* (2025). Field recordings by the Dominica Sperm Whale Project. The worksheets and recordings are the public S04 launch set. No separate dataset license was identified for those folders. No audio and no individual sequence is included here.

As checked on 21 December 2026, the claim under test is pull request 636 by @weals-theater. The plan is commit `913a696` and the result text is commit `cd9069a5`. At the time of this check the result page was not on the project main branch, the pull request was open, and pull requests 589, 615 and 636 had no review comments.
