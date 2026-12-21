# The timing test often misses the response it was built to detect

When we planted the exact two-gap adjustment in artificial click
trains, the full timing test recognized **25 of 200** trials on
the exact event clocks and **75 of 200** on the mixed stereo
signals. Even a substantial effect of this specified kind can
fail the test. The original [Mediterranean result](https://github.com/DenisSergeevitch/whales2human/pull/421)
still records how well that forecast did on one clip. It cannot
bound the frequency of this behavior in animals.

Exploratory, GusevV1987 with Codex and independent Grok checks,
21 December 2026. [First plan](plan.md) ·
[Check corrections](replay-note.md) · [Subset plan](disjoint-plan.md)

## What is known in the simulation?

Use two regular clocks. On the next eligible pulse of B, the
two-gap generator offsets its usual interval P by a signed
amount x determined by the other clock. It then uses P − x.
Thus the two intervals sum to 2P regardless of x. During that
second interval it is already committed. The alternatives run
independently or make just the first adjustment. Each generator
gets the same starting phases and noise conditions within a seed.
No whale observation entered the generator.

Apply the timing tests of #421, first with exact times and then
after mixing pulses into stereo pressure samples and detecting
the two paths again. The primary method issues a forecast at
every eligible mark. The second skips the next potential issue
on the same path, to avoid asking for a new response in the
middle of the previous one. Both methods apply to all generators.

## Every planted recovery count

Each cell is out of 100 seeds. Require 90 in **each** period
pair, with at most five on each alternative. Periods are in ms.
The last three columns are diagnostics added after initial
exact-time outcomes. They cannot rescue the first test.

| Input | Periods | Issues | Original checks | One each | Two each | Drop forward check |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Exact | 730/1010 | All | 15 | 97 | 49 | 100 |
| Exact | 810/860 | All | 10 | 84 | 82 | 99 |
| Exact | 730/1010 | Skip | 26 | 80 | 52 | 100 |
| Exact | 810/860 | Skip | 17 | 100 | 100 | 100 |
| Detected | 730/1010 | All | 46 | 92 | 83 | 99 |
| Detected | 810/860 | All | 29 | 65 | 63 | 78 |
| Detected | 730/1010 | Skip | 32 | 78 | 66 | 80 |
| Detected | 810/860 | Skip | 24 | 54 | 54 | 58 |

No independent-clock trial passed. Two exact independent-clock
trials were unresolved because timestamps coincided. Even counting
both as false alarms would leave at most two per 100. The first-only generator
passed on two detected skip trials at 730/1010 in each column
and zero elsewhere. The original all-issue 95% Wilson intervals
are 9–23% and 6–17% on exact times, 37–56% and 21–39% after
detection. These describe random trials under the simulator,
not uncertainty across whales.

Skipping changed recovery by +11 and +7 percentage points on
the exact marks and −14 and −5 after detection. Paired standard
errors are 4.2, 3.3, 4.0 and 4.4 points. Only the 730/1010 exact clocks
reached the ten-point gain. Recovery there was still just 26/100. After detection the two-gap
schedules yielded 7,262 of 7,421 and 7,583 of 7,848 all-issue
scores. The rest were unresolved. Of 8,726 and 8,869 generated
marks, 157 and 129 were missed.

## How can detection help the pass rate?

The original forward check takes the earliest scored history,
then the next that shares none of its ten marks, and so on.
Two directions can need the same marks. On exact timings **175
of 200** planted all-issue trials retained just one direction.
Both were required. After detection the corresponding count
was 105. Losing a pulse can change which windows survive. The
higher pass rate after detection therefore cannot be read as
more accurate timing. Dropping that check alone left only one
exact-time miss, but 22 of the 100 closer-period detector
trials still failed.

One each replaces the greedy scan with the largest set having
at least one case per direction and at least the original
number of windows. Two each requires two per direction.
Choose lexicographically earliest on ties, using no errors.
Each direction still has half the weight. For all issues, one
each raised recovery by 82 and 74 points on the exact clocks
and 46 and 36 after detection. It missed the 90% bar on the
closer periods in both views. We reject this repair.

Why the search works here follows from the positions used on
each train. Later issues cannot have an earlier fourth mark on
either train. Each history is consecutive through its fourth
mark and uses two further marks if it is focal. If two windows
share no mark, the earlier one must end before the later one
starts **on each train separately**. This makes compatibility
transitive in issue order. For each possible last row and capped
counts by direction, keep a longest chain, then break ties by
row number. This argument would fail for arbitrary skipped
history marks. Coincident samples can also violate distinctness.
Keep such a trial as a non-recovery in this check.

In the old clip the ordinary and skipped comparisons both fail
the gap check. Even though a selected six-window subset can favor
the proposed rule, no subset can change that failure.

## Reproduction

Use the [Pacific environment and WAV](../REPLAY.md) and an empty
X outside the checkout. The WAV option is only for the separate
clip sensitivity. Omit it for the wholly synthetic study.
See [the original clip and rights](../locked/README.md).
No WAV or simulated waveform is written to the repository.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
F=research-notes/intervention
"$P" -B -I "$F/coverage.py" "$X/sets.jsonl" --wav "$WAV"
"$P" -B -I "$F/trial.py" "$X/reference"
"$P" -B -I "$F/fast.py" "$X/cache" --reference "$X/reference"
"$P" -B -I "$F/report.py" "$X/sets.jsonl" --reference "$X/reference" --cached "$X/cache"
```

The full run checked actual cut prefixes. The cached version
agreed on all 600 pressure trials with no fallback. No prefix
check failed. The subset code passed 540 exhaustive checks.
An independent implementation confirmed the exact-time counts
after matching the alternating period assignment. Its pressure
check covered four seeds. A further independent search confirmed
the exact-time subset decisions. The final reference matched all
57 original and seven interim saved results on their common
score fields after the [two check corrections](replay-note.md).
Two exact independent-clock trials had a coincident sample
and received no disjoint recovery credit.
