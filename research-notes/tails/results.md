# The short sound after a click failed as an independent path check

**Retire this particular discriminator.** In the cases where both paths
took both roles, the next click’s trailing sound picked the assigned
path with a balanced score of 52.52%. The [pre-specified target](plan.md)
was 65%. A check with a later slice gave 47.05%. This is a failure of
one acoustic feature. It cannot tell us how many animals were present.

## Design

We took the 102 scored 2018 cases from [PR 279](https://github.com/DenisSergeevitch/whales2human/pull/279)
and the 46 scored cases from the [2016 exercise](../pascal/record.md).
The role and outcome timing were known. The measurement was new.
On channel 0, use the relative distribution of energy 6–12 ms
after each peak. The comparison receives two groups of four profiles
and one new profile, with group order blinded. Choose the more similar
group, then restore the labels for scoring. This tests an acoustic
signature. It does not estimate body size or demonstrate reception.

Only path pairs with at least one example in each direction enter the
primary check. Within a pair, give each direction half the weight,
then average pairs equally within date and dates equally overall.
Coverage passed on three dates across two recorder systems. The two
California dates used the same physical instrument.

| Non-pilot date | Bidirectional pairs | Eligible scores | 6–12 ms after | 12–6 ms before | 60–66 ms after |
| --- | ---: | ---: | ---: | ---: | ---: |
| 23 Sep 2016 | 5 | 26 | 63.33% | 36.33% | 44.33% |
| 1 Aug 2018 | 1 | 9 | 45.00% | 47.50% | 45.00% |
| 13 Nov 2018 | 6 | 75 | 49.22% | 38.67% | 51.82% |
| Equal dates | 12 | 110 | **52.52%** | 40.83% | 47.05% |

Two November paths, 15 and 32, supplied 43 cases by themselves.
Their two-way score was 52.41%. On that recording at sample
8,240,177, the target favored the other path by 0.585 in cosine
similarity. This is the largest test-set error by that margin.
The first August date has one bidirectional pair. The two other
August dates have one paired observation apiece and cannot supply
a two-way comparison.

Pooling without the two-way requirement gives 87 correct out of 148.
The same observations weighted by day give 36.28%. Requiring the
ten marks in each retained example to be disjoint from all previously
retained examples leaves 32 cases in chronological order and 34 in
reverse. Their date-equal scores are 33.57% and 28.00%.
No support window was truncated and no input was flat.
A separate implementation reproduced all 148 test and 61 pilot
assignments and both time-window controls exactly.

There is no reason here to describe the two detected paths as
independent whale identities. Direction, channel response, other
arrivals and the detector's earlier selection still matter. A more
decisive test would compare an independently identified caller with
another simultaneously identified caller, keeping whole sessions
out of training.

## Replay

Follow [the measurement plan](plan.md) for credits and the pulse
definition. Use the same environment as the [2016 replay](../pascal/record.md)
and the 2018 study. Put the original 2016 files and both of its JSONL
outputs in the layout created by the 2016 script under R/pascal.
For 2018 put the pilot audio under R/cces/data, test audio under
R/cces/reserved, and pilot.jsonl and test.jsonl under R/cces/official.
All are external directories. The comparison reads only files with
paired scores. The output includes every comparison, without audio.

```sh
"$P" -I research-notes/tails/measure.py "$R"
```

See R/tails/scores.csv and R/tails/scores.json for the individual
scores, group memberships, denominators and disjoint checks.
