# The small California gain did not hold on the other files

**Inconclusive.** On 600 additional returns, weighting dates equally,
repeating the recipient path's last interval gave 60.697 ms average
error. Using the other path's recent pace to adjust it gave 60.711 ms.
The adjustment lost on five of six dates. Every score came from the
same recorder. The [plan](plan.md) required two independent instruments.

This is a follow-up to the small *exploratory* saving on two dates
in [PR 279](https://github.com/DenisSergeevitch/whales2human/pull/279).
The original forecast, its sample and its verdict are unchanged.
The new files occupy the same survey days. No claim of two distinct
animals or of independent encounters follows from two acoustic paths.

## What did the additional recordings contribute?

In a 56,414-file inventory, 112 passed the original first-minute
screen after exclusions. We previously used the earliest file from
each of the 21 eligible drift-days. The remaining 91 files cover 16
of those dates. The other five have no further qualifying file. No
file overlapped another on the same drift, crossed a UTC day or
duplicated an earlier first-channel sample stream. All 91 passed
the first-minute clock check. The input list included 60 files on
drift 4, 28 on drift 17, two on drift 12 and one on drift 7.

All 184,182 candidate peaks yielded 32,339 retained marks, 1,828
local tracks and 5,681 candidate forecasts for B. Of these, 2,847
had a verified return, 2,600 were early, 108 were missing, 118 had
competing marks and eight were ambiguous. In 34 files, 790 forecasts
also had a qualifying A. Of these, 117 were early, 48 missing, 20
competing and five ambiguous. Thirty files contributed the 600 scores.
All 842 repeat checks of the signals up to decision time agreed
with the corresponding original decisions. Moving the second channel
by one second left zero pairs. The earlier seven-spacing simulation
check was reused unchanged.

| 2018 date | Scoring files | Returns | Last gap, ms | With A, ms | Saved, ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Aug 1 | 7 | 40 | 38.618 | 40.196 | −1.578 |
| Aug 9 | 4 | 36 | 82.721 | 82.769 | −0.047 |
| Aug 10 | 6 | 187 | 46.327 | 47.321 | −0.995 |
| Aug 12 | 3 | 7 | 89.228 | 86.594 | +2.634 |
| Nov 10 | 4 | 129 | 57.683 | 57.686 | −0.003 |
| Nov 14 | 6 | 201 | 49.603 | 49.700 | −0.097 |

The only positive date had seven scores. The narrower comparison
required 20 on each of Aug 1 and Nov 13. On Nov 13, three new files
gave 62 tracks and 139 B opportunities, none with a qualifying A.
We could not compute the two-date comparison.

## Trying to make the gain survive

- Applying one tenth of A's fractional change, capped at ±2% of
  B's last gap, helped on 280 and hurt on 320. Reversing the sign gave
  61.442 ms error. Applying B's own change in either direction gave
  60.757 or 60.918 ms. The original three-gap median and its update
  gave 69.605 and 70.095 ms. The simultaneous second sensor saved
  −0.01431 ms on the same events. The first sensor gives −0.01434 ms.
- Equal weighting of files instead of days gave +0.338 ms. Equal
  weighting of returns gave −0.420 ms. Omit one date and the saving
  ranges from −0.544 to +0.298 ms, one deployment −0.050 to +0.004,
  one file or local path −0.302 to +0.383. Dropping the single
  recorder leaves no data.
- For 569 movable cases in the same ordered path pairs, rotating the
  adjustment gave an upper fraction of .6076 in 9,999 draws with
  the observed result included. The observed saving was −0.484 ms.
  Conditional on an underlying return in the 73 unresolved cases,
  bounds including those cases are −1.836 to +1.711 ms.
- Some sensitivities improved. The stricter echo check left 506 scores
  and +0.208 ms. Greedy disjoint sets from the beginning and end of
  each file gave +1.635 ms on 127 and +0.196 ms on 126. They cannot
  supply an additional recording system.

## Six complete timestamp matches are one cluster

Using the earlier [time check](../cc/tag-alignment.md), separate
archive marks were within 2 ms of A's last mark, B's forecast anchor
and its return for 77/589 eligible cases. Requiring separate marks
for **all ten** pulses reduced this to 6/570. The maxima over forty
shifted lists were zero for both. With a 5 ms tolerance, 24/570
matched all ten, and at 10 ms, 81/570 did. No score was selected or
replaced by these cross-checks.

A [separate check after seeing the totals](ten-plan.md) located all
six tight matches on 10 August in one file, `SM3-3_0_1_20180810_043200.flac`,
paths 12 and 14. The six anchors lie 69.099–70.294 s into that file.
The windows share 17 peaks in total. Each window has exactly one
ordered timestamp assignment. No two windows can be retained together
without reusing a peak. At the first anchor, the observed return took
591.385 ms, versus 569.667 by repetition and 569.201 with A.

Rereading the two channels, the nominal lower sensor led on all 17
peaks by 2.458–5.417 ms. The band checks differed from the full-band
estimate by at most one 96 kHz sample. Under the stated vertical
line and plane-wave assumptions the inferred angles clear 20° below
horizontal across the full spacing and speed sensitivity range. The
survey's Pm timestamps reflect a retrospective event label from the
same recording. Neither geometry nor timing proves two animals.

At 5 ms the 24 cases cover six files, three dates and 130 peaks,
with 11 overlapping or singleton components. At 10 ms the 81 cases
cover eight files, three dates and 306 peaks. Take the 2 ms result
as a candidate for closer acoustic inspection. Keep the recording
together in any later split.

## Reproduce

Read the [original sources and terms](plan.md) first. Use Python
3.12.3 and the packages listed in the [Pacific replay](../pascal/record.md).
Run at the root with P pointing to that Python, K to the original
[locked experiments](https://github.com/GusevV1987/whales2human/tree/651d4bdb6da000fa6e4b4da74685c94671bdd3f0/experiments)
and D to a fresh external working directory. Allow about 7 GB for
local files. The sample script checks the exact approved source-code
and file-list hashes. It does not fetch or execute third-party code.

```sh
export OPENBLAS_NUM_THREADS=1
mkdir -p "$D/cces/official"
"$P" -I "$K/cc_files.py" "$D/cces/coverage" inventory
"$P" -I "$K/cc_files.py" "$D/cces/data" pilot
"$P" -I "$K/cc_files.py" "$D/cces/reserved" test
"$P" -I "$K/cc_controls.py" "$D/cces/official/fresh.json"
"$P" -I research-notes/repeat/extra.py "$D" "$K" screen
"$P" -I research-notes/repeat/extra.py "$D" "$K" fetch
"$P" -I research-notes/repeat/extra.py "$D" "$K" score
"$P" -I research-notes/repeat/summary.py "$D/repeat/cases.jsonl" "$D/cces/official/fresh.json"
"$P" -I research-notes/cc/alignment.py "$D/repeat/cases.jsonl" "$D/cces/data/pm-time.csv"
"$P" -I research-notes/repeat/ten.py "$D" "$K"
```

The input version manifest SHA-256 was
`51f296a771f90f0d73433a61b6465396ffe12ab04167dd83926ec0ac66a2a737`.
A separate implementation checked all 91 recordings, all 5,681
forecast anchors and statuses, both sensors' 2,847 returns and
19,482 original predictions. The primary and reverse last-gap
forecasts agreed to within 10⁻⁹ ms. A secondary comparison had two
readings. Centering B's own adjustment on its two earlier gaps gives
73.590 and 78.067 ms. The scorer written before the experiment
centered that adjustment on B's latest gap and used the earlier two
as its scale reference. Both versions lose. The independent note
called 139 B opportunities “tracks” on Nov 13. They are distinct
anchors on 62 tracks. The input name for drift 12 was corrected to
1544081436 from the filenames before the final summary. Neither
drift 12 nor 7 contributed a paired score.
