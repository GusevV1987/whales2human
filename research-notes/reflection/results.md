# Two timing contradictions come from one Pacific file

**The physical counterexample did not repeat across dates under the
specified test.** The selected California example and two pairs in
one older Pacific file are hard to reconcile with a single direct
source moving slowly in still water. A change in which part of a
pulse we match is a serious alternative. These measurements do not
identify two whales or establish a reply.

[Development example](pilot.md) · [Interval test](interval-plan.md) ·
[Survey plan](survey-plan.md) · [Motion correction](motion.md) ·
[Seabed check](../relief/results.md)

## Why the time between two pulses matters

Suppose just one source emits twice, T seconds apart. At one
receiver the direct arrivals are D seconds apart. If source and
receiver speeds in still water are bounded by V and sound travels at
c, then |c(D−T)| ≤ V(D+T) by the triangle inequality. Dividing
the extreme allowed intervals at the two receivers gives

    Q = max(1, (larger D − 2ε)/(smaller D + 2ε))
    V ≥ c (√Q − 1)/(√Q + 1).

ε is an assumed error per timestamp. Constant differences in clock
origin cancel. Path switches, clock rate differences and selecting
different pressure peaks need not cancel. The bound is a requirement
on at least one moving endpoint under the model. It is not an
estimate of a whale's velocity.

| Example | Recording | Two measured intervals, ms | Required V, m/s | Conditional reply ceiling, ms |
| --- | --- | ---: | ---: | ---: |
| A, selected | 10 Aug 2018, CCES 4 | 25.229 / 22.292 | 37.405 | 22.815 |
| B | 23 Sep 2016, PASCAL 22, 80.509 s | 29.938 / 27.271 | 27.746 | 27.866 |
| C | Same file, 90.552 s | 20.979 / 24.333 | 45.685 | 21.484 |

These numbers assume c = 1,400 m/s and ε = 0.1 ms.
The reply ceiling separately allows 10 m/s each for the responder
and receiver. The original fixed-site calculation missed motion of
the responder. [The correction](motion.md) changes the ceiling,
not one waveform selection, speed threshold or verdict. For C the
correlation sign on the first pulse flips between the low and high
frequency bands. The locked magnitude test still passes it. Requiring
the same sign would leave only B in the older survey.

## Where the cases came from

Each recording contributes a first-minute alignment check and
a separate search in its next minute. A Pm marker is an archive
annotation. Two nearby annotations need not be distinct emissions.
The detector required a unique match for each within 2 ms after
the first-minute adjustment. We tested pairs at 20–100 ms separation,
including all frequencies in the predeclared bands on both sensors.

| Set | Files passing clock / input | Marker pairs | Edge / assignment / spacing exclusions | Checked in both bands | Verified | >20 m/s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CCES without A’s date | 136 / 137 | 10,217 | 161 / 5,423 / 4,286 | 347 | 313 | 0 |
| PASCAL first set | 5 / 18 | 474 | 6 / 157 / 275 | 36 | 30 | 2 |
| PASCAL other dates | 7 / 17 | 105 | 0 / 102 / 3 | 0 | 0 | 0 |
| PASCAL more files on seen dates | 30 / 162 | 1,891 | 27 / 1,488 / 367 | 9 | 3 | 0 |

The first two sets used 493 distinct peaks. Of 343 pairs, 237
share a peak with another pair. The CCES 313 span 22 files and
eight dates. The PASCAL 30 are all in one file. Only 244/313 and
29/30 had consistent correlation sign per pulse across bands.
Shifting one channel by ±50 or ±200 ms recovered **zero** pairs
in all four searches on all 383 nominations. The other nine
nominations also gave zero under displacement. Independent code
recovered the same 343 pairs and all three extra pairs. The three
extra speeds were 8.67, 4.41 and 12.76 m/s, all on 23 September again.

At 10 / 20 / 30 m/s the primary counts were 5 / 0 / 0 on CCES
and 10 / 2 / 1 on the first PASCAL set. With timestamp error
0 / .1 / .25 / .5 / 1 ms the counts above 20 m/s were 1 / 0 / 0 / 0 / 0
and 5 / 2 / 2 / 1 / 0. Both native-band delay estimates retain the
two PASCAL cases at .1 ms. We needed two dates on two instruments
within a survey. That criterion fails. The extra 2016 files supplied
no event on a previously untested date. The whole-file boundary
[qualification](../series/midnight.md) was identified afterward.
The older file across midnight failed its clock check.

## Replay

Use the NOAA SWFSC and Adrift versions and credits in the linked
plans. Set D to the Pacific cache with the [CCES repeat inputs](../repeat/results.md),
[background comparisons](../background/results.md), [first PASCAL inputs](../pascal/record.md)
and [additional recordings](../series/plan.md).
P is Python 3.12 with NumPy 2.4.6, SciPy 1.15.3 and SoundFile 0.13.1.
K is the directory with the [locked California code](https://github.com/GusevV1987/whales2human/tree/651d4bdb6da000fa6e4b4da74685c94671bdd3f0/experiments).
Rebuild the development marks as in [the pilot](pilot.md). Start
with new output directories when changing the code.

```sh
export OPENBLAS_NUM_THREADS=1
"$P" -I research-notes/reflection/interval.py "$D"
"$P" -I research-notes/reflection/survey.py "$D" "$K"
"$P" -I research-notes/series/series_checks.py "$D" "$K"
```

See `reflection/survey_v2/summary.json` and
`series/measurement/summary.json` under D. The strongest next
check needs simultaneous direct-path marks at more than two sensors
with channel timing and polarity calibration. Many repetitions of
the same uncertain alignment cannot provide that measurement.

### Rechecking the end of each minute

The first implementation measured the far edge from the file
length. A file can run a little past 120 s. The new implementation
still reads every frame, but requires archived candidates to be
at least 0.6 s from both the file and minute ends. We tested the
inclusive boundary and its two neighbors, repeated all 155 initial
and 179 additional recordings and compared the reported counts
and every file’s measurements. They matched byte for byte.
