# One receiver trajectory can fit long stretches of reused marks

**Every connected group of previously feasible histories still has
a joint fit.** In the largest California group, 43 overlapping
tests reduce to 79 distinct marks. Two fixed incident directions
and a single turning axis suffice for the entire group. Resetting
the directions at every question was unnecessary for these cases.

[Earlier question and limitations](https://github.com/DenisSergeevitch/whales2human/pull/455)
· [Additional plan](extension-plan.md) · [Clock and data assumptions](https://github.com/GusevV1987/whales2human/blob/97fa80b71c91d0cdeca96060da9a306bc496481c/experiments/rotation-plan.md).

This is a **post-score** check on the same marks. We deliberately
asked about the cases that already fit individually. That excluded
the three California failures. They remain failures of B alone.

Before combining histories, constant projections at a 25 µs
allowance suffice for 80 of 102 California cases and all 45 in
the clip. In California two exceeded the maximum propagation
delay. At 100 µs the 9 August lag touches that maximum exactly.
An interval check confirms a fit, resolving the numerical
abstention. Only 2 August remains outside. The clip's 10 µs
worst error equals half of a 50 kHz sampling interval.

## Keep a direction through repeated use

Connect two trials within the same file when they reuse at least
one measured sample in each of the two paths. Allow the A and B
names to swap. Require consistent labeling for repeated marks.
Deduplicate by exact sample. There were no conflicting assignments.
Count each connected group once. Unlinked cases do not enter a
combined fit.

| Sample | Individually feasible | Unlinked | Groups of at least two | Fit with no turn | Fit at up to 1.26°/s |
| --- | ---: | ---: | ---: | ---: | ---: |
| California | 99 | 5 | 13 | 6 | 13 |
| Mediterranean | 45 | 1 | 3 | 3 | 3 |

All four groups on 1 August and two of nine on 13 November
fit with no turn. The primary allowance is 25 µs per lag.
At 100 µs every group in both regions fits a stationary receiver.
This is not a measurement of how much the receiver turned.

The largest Mediterranean group combines 38 questions and
54 marks. In that clip a simpler [independent observation](https://github.com/DenisSergeevitch/whales2human/pull/455#issuecomment-7900930961)
allows a stronger statement. Even the separate groups and the
singleton fit **one stationary geometry** over all 85 selected
marks. We confirmed the two lag ranges. The best maximum error
is 10 µs. Two other marks in the same detected band make that
reading unsafe to extend to the full recording.

## Check the construction without trusting optimization

The [program](linked.py) represents each adjacent pair of receiver
axes together with the same two source vectors. Consecutive
four-vector matrices agree on their three shared vectors' inner
products. Such local representations can be joined by isometries
on the shared span. As in the [original proof](https://github.com/DenisSergeevitch/whales2human/pull/455),
place every component perpendicular to the two directions on
one common ray. No required turn increases.

Each accepted construction must pass the original integer checks.
A [second calculator](recheck.py) reads the integer triples with
65-digit decimal arithmetic. It independently normalizes every
vector, projects the sources and checks every turn against a
conservative cosine bound. All 32 constructions across the two
settings passed. This is a check on mathematical feasibility,
conditional on the detector. An echo path can also persist.

## Replay

Follow the [input instructions at the reviewed revision](https://github.com/GusevV1987/whales2human/blob/adb700b7b943cfe948f35cd0745f92fbdeea9712/experiments/README.md#rotation-with-two-fixed-directions)
with Python 3.12, NumPy 2.4.6, SciPy 1.15.3, SoundFile 0.13.1 and
Clarabel 0.11.1. Use a fresh external directory D. The five
[method files](method) are identical to that revision. Substitute
`research-notes/rotation/method` for `experiments` in those Python
commands to produce `$D/lag.json` and `$D/checks` from this tree.
For the detector imports use the supplied [K directory](../locked/README.md).
Keep generated files outside Git.
The grouping step never reads the original recordings.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
R=research-notes/rotation/method
for site in California Mediterranean
do
    "$P" -I research-notes/rotation/unions.py "$D/checks/$site.jsonl" "$D/$site.union.json"
    "$P" -I research-notes/rotation/linked.py "$R" "$site" "$D/$site.union.json" "$D/$site.linked.jsonl"
done
"$P" -I research-notes/rotation/recheck.py "$D"
```
