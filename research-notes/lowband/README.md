# The caller score also works before the click

Five of five unclipped pairs agreed with a reversed audio rule.
All five also agreed when we measured only the four milliseconds
ending two milliseconds **before** each mark. That control makes
the apparent success unsafe for assigning callers. Six more pairs
were clipped. All eleven came from one date.

Exploratory, 21 December 2026. GusevV1987 with Grok and a separate
Codex replay. We knew the original direction scored zero before
testing the reversal. See also the [timing audit](../linkage/REPORT.md).

## What was already on the record

Open [pull request 538](https://github.com/DenisSergeevitch/whales2human/pull/538), head `9b775b2e58a29f6525a1ede16e9016eb78ed37f0`, updated `2026-12-21T092403Z`. The same head, state and body digest `98102b6c225f06079bf30e6897cef707e4639107c69e1762d8027d0c90899c4e` appear in snapshots `2026-12-21T094548Z` (digest `0ae814c6c7304170e31087a1f2742f77d0872dcc88c41db84d2005b285db92f0`) and `2026-12-21T101526Z` (digest `8f6a9678964c0577e150297f5af5a999bfebb24ac9253565d763ba60ce5e9d76`). Plan commit `9ee7c9e495ff9cd6c9c2f296996b659ad2aa4965`. The published low-band-on-focal score was 0 of 11, including 0 of 5 unclipped. This rebuild gets that original-direction count. The reversal had already been marked as something that would need new evidence. The new evidence here is the pre-click match.

Related timing notes are [the May transfer](../may/results.md) and [the onset comparison](../onset/results.md). They are not inputs to this score.

## Order of the check

1. The first rule text, digest `9f3fe38b3e83ec9433979c3a81e67400b2d066141ce5b3f724d2c9d399ea9914`, was written before measurement.
2. Amendment 1, after column headers and before any link count or spectrum. Click times are seconds from column 5. The focal cells are 1, 0 or empty. Empty is not a nonfocal credit.
3. Amendment 2, still before any link count or spectrum. Shifting every worksheet time in one file by one second does not change gaps, so that recount is not a spectral pass. The alignment count is how many mutually unique links sit within 0.015 s of the median offset plus or minus one second. It is reported and does not enter the verdict.
4. The amended rule digest is `18ac4b4c63d982179edecad9cc99a8e1174fb4f0e473a9abd2bc20256718bfc0`.
5. The pinned manifest has 21 unique worksheets and 7 recordings, 28 files, and every one matched the public lists at that head. Naming the 18 launch sheets and the 7 study sheets together makes 25 labels, because the four `sw140a` sheets are in both lists. The sensor-shape list digest is `bf967176bb164c1a0a5417f8783483c2d13f7b7dca2a13dedde3c06201a6baac`. Per-file digests are `HASHES` in `spectrum.py`.
6. The measurement then ran. The plant passed before the residual reading.

## Rule

Seven recordings, first worksheets only. `sw140a_Coda_2`, `sw140a_Coda_3`, `sw140a_Coda_15`, `sw140a_Coda_16`, `sw140b_Coda_19`, `sw140b_Coda_21` and `sw140b_Coda_26`. The 21-sheet uniqueness check adds launch sheets `sw140b` 7, 8, 11, 12, 13, 14, 25, 27, 28, 30, 31, 33, 36 and 38. `sw143a` is not in this set.

A series needs at least four strictly increasing times. If the median positive gap is greater than 1, stored numbers are milliseconds. Otherwise they are seconds. These sheets are seconds. Empty focal cells stay unresolved and can still be timing partners. A link needs the same click count and every corresponding gap within 0.002 s, and it must be the only partner each way. A window needs at least four mutually unique links whose leave-one-out start-offset residuals are all at most 0.015 s. Exclusive means one explicit focal flag and one explicit nonfocal flag.

Sample rate must be 60000 Hz. Channel 0 is used. For click time `t`, `c` is the nearest sample, with ties away from zero. The primary window is `[c-120, c+120)`. The blocking sensitivity uses `[c-119, c+121)`. The pre-click window is `[c-360, c-120)`. The taper is `0.5 - 0.5*cos(2*pi*n/239)`. Low power is bins 2 through 7. High power is bins 20 through 59. The primary ratio sums those powers across clicks 1 and 2, then divides. A link is clipped when any absolute sample in either primary window on either file is at least 0.999. The primary score uses the unclipped exclusive links. The original rule agrees when the focal side is higher. The reversed rule agrees when the nonfocal side is higher. A tie agrees with neither.

WINDOW if the plant passes, the direct Fourier sums agree, and any of file identity, habitual clicks, paired pre-click audio, the 30 ms-earlier read, either one-second read, or the best sham agrees at least as often as the reversed unclipped score. RESIDUAL needs every one of the stricter conditions in the amended rule, including a composition fraction below 0.05 and an earlier-only residual on every unclipped link. WINDOW is decided before RESIDUAL. Anything else that is not a method failure is unresolved.

## Counts

| Pair | Links kept | Both focal | Neither | Exclusive | Unclipped exclusive |
| --- | --- | --- | --- | --- | --- |
| sw140a_Coda_15 with sw140b_Coda_19 | 9 | 3 | 2 | 4 | 2 |
| sw140a_Coda_16 with sw140b_Coda_21 | 13 | 6 | 0 | 7 | 3 |

No other pair among the seven recordings had a mutual gap match. `sw140a_Coda_2`, `sw140a_Coda_3` and `sw140b_Coda_26` contribute no window.

Unclipped exclusive links. All five are reversed, and all five match on pre-click audio. Spreadsheet row 1 is the header.

| Earlier row | Later row | Focal on earlier | Higher click side | File-median side |
| --- | --- | --- | --- | --- |
| sw140a_Coda_15 row 10 | sw140b_Coda_19 row 8 | yes | later | later |
| sw140a_Coda_15 row 13 | sw140b_Coda_19 row 10 | no | earlier | later |
| sw140a_Coda_16 row 12 | sw140b_Coda_21 row 8 | no | earlier | earlier |
| sw140a_Coda_16 row 22 | sw140b_Coda_21 row 18 | no | earlier | earlier |
| sw140a_Coda_16 row 24 | sw140b_Coda_21 row 20 | no | earlier | earlier |

The second row is the one file-median miss. Its click ratio and its pre-click ratio both favor the earlier file, while the file median favors the later file.

Clipped exclusive links stay reversed and still match on pre-click audio. The two public locators are in this set. `sw140a_Coda_16` row 21 and `sw140b_Coda_21` row 16.

| Earlier row | Later row | Focal on earlier |
| --- | --- | --- |
| sw140a_Coda_15 row 7 | sw140b_Coda_19 row 7 | no |
| sw140a_Coda_15 row 18 | sw140b_Coda_19 row 14 | yes |
| sw140a_Coda_16 row 11 | sw140b_Coda_21 row 7 | no |
| sw140a_Coda_16 row 19 | sw140b_Coda_21 row 15 | yes |
| sw140a_Coda_16 row 20 | sw140b_Coda_21 row 16 | no |
| sw140a_Coda_16 row 21 | sw140b_Coda_21 row 17 | yes |

| Control on the 5 unclipped links | Agrees |
| --- | --- |
| Pre-click audio, paired inside the link | 5 |
| File median | 4 |
| Habitual clicks, exclusive series removed | 4 |
| Best sham re-pairing | 4 |
| One second earlier | 2 |
| 30 ms earlier | 1 |
| One second later | 1 |
| Earlier-only file level | 1 |

The earlier-only level is a real median. Both windows had at least three pre-click series starting before their first exclusive link. In both windows that level says the later file is higher. It agrees once. The pair-specific pre-click ratio is what matches the clicks.

Sham re-pairing has two valid labelings, because the second window's three unclipped links are all focal-on-later and cannot be relabeled. The fraction that reaches 5 agreements is 0.5. The cutoff for a residual claim is below 0.05.

After subtracting those earlier-only medians, the residual side still agreed on all 5. Both spectral sensitivities agreed on all 5. Those facts cannot override the pre-click tie. The plant passed on every recording, and the direct Fourier sums agreed.

Caller length cannot separate the sides. Matching already forces the same click count. On the 5 unclipped links the median focal span is 516.816667 ms and the median nonfocal span is 516.316667 ms, a difference of 0.5 ms.

Absolute gaps between the two click ratios on the 11 exclusive links run from 7.89 dB to 23.41 dB.

A one-second shift of the later worksheet leaves the mutual-link count at 22 in both directions. Zero kept links sit within 15 ms of the median offset plus or minus one second.

On the 21 worksheets, both named locators parse and each has two partners, so both are non-unique. Eight of the 11 exclusive focal series still have fewer than two partners. Eight launch sheets have no 0 or 1 focal value and competed only as timing partners. They are `sw140b` 7, 8, 28, 30, 31, 33, 36 and 38. Kept series are 671, of which 212 are focal, 216 are nonfocal and 243 are unresolved.

In the second window, every unclipped exclusive link has its focal flag on `sw140b_Coda_21`. A file-level difference scores those three by itself. Flags and spectra come from the same recordings. Agreement in the pre-click window means the reversed sign is already in that 4 ms. It does not say which sound occupies it.

## Replay

One core. The interpreter is Python 3.12 with NumPy, soundfile and xlrd, invoked as `python -B -I`. No package is installed. No pull-request program is executed.

The reference `results.json` has SHA-256 `2ed40ecb93fc24623a12cd853b9387ba6658c859a8999cedd97eb249c4ea1dbd`. An isolated replay matched every field in that file except `rss_kb`. The reference recorded 41136 KB. Replays of this script recorded 41272 KB and 41296 KB. `over_memory` stayed false. The printed line is `WINDOW 5 / 5`. Expected core counts are 5 of 5 reversed unclipped, 11 of 11 reversed inclusive, 0 of 5 and 0 of 11 in the original direction, control agreements 5, 4, 4, 4, 2, 1, 1 and 1 in the table order above, relabel fraction 0.5, two windows, 671 series, and gap-invariance counts 22 and 22. Wall time on this replay was 1.93 s and the maximum resident set was 41400 KB.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 18 python -B -I test_rule.py
nice -n 18 python -B -I test_rule.py \
  --launch path/to/launch-worksheets \
  --extra path/to/sw140b-19-21-26-xls \
  --audio-a path/to/sw140a-flac \
  --audio-b path/to/sw140b-flac
nice -n 18 python -B -I spectrum.py \
  --launch path/to/launch-worksheets \
  --extra path/to/sw140b-19-21-26-xls \
  --audio-a path/to/sw140a-flac \
  --audio-b path/to/sw140b-flac \
  --out path/to/output-directory
```

`--audio-a` may be the same directory as `--launch`. `test_rule.py` hashes only the 28 names in `HASHES` and does not hash any other file in those directories. A missing name or a mismatched digest fails the test. The 21-sheet count in the note is this unique manifest.

## Source terms

Recordings and worksheets. Gubnitsky, Mevorach, Gero, Gruber and Diamant, [Scientific Reports (2025)](https://doi.org/10.1038/s41598-025-97009-z). Field collection by the Dominica Sperm Whale Project. No separate dataset license was identified in the project ledger. Audio and worksheets are not included. Ledger entries are [S04](../../SOURCES.md#s04-may-recordings) and the [use log](../../SOURCES.md#use-log).

The claim under test is pull request 538. This note is an independent exploratory check of that published direction and of the reversed sign. No rows of audio, no media and no coordinates are included.

## Limits

This does not name an animal or confirm a date. A perfect reversal is not itself a pass. The pre-click tie blocks a caller-change reading even though the residual after an earlier-only subtraction still agreed. Focal flags and spectra come from the same recordings.
