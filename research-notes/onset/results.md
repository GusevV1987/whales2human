# Did the last click end the call?

**Knowing the annotated ending added almost nothing per start
and lost accuracy when dates counted equally.** We found a
lower fitted rate, but it did not give a reliable forecast on
other dates. The difference matters because an annotation can
reveal what happens after the decision.

Exploratory, 21 December 2026. GusevV1987 with Codex. A separate
Grok implementation rebuilt the cases and main comparison from
the [plan](plan.md) and the two public tables. Both implementations
give the same counts, coefficients and scores to the precision
reported here. These are the same recordings as
[Takexito’s #465](https://github.com/DenisSergeevitch/whales2human/pull/465).
We knew the original result before specifying the added test.
The local plan was fixed before our new fits. It was first posted
with the results.

## What could an observer already know?

At the instant a tag wearer starts a coda, compare other pauses
on that tag that lasted at least as long. Match elapsed time since
the wearer's last annotated ending. Credit a model for assigning
the observed start a higher probability among those choices.
Train on every other date. The two older activity counts and
the eight onset bands are defined in the plan.

Consider a click half a second before the instant being ranked.
Compare two recordings identical through a quarter second before
that instant. In one the call ends at that click. In the other a
further click comes just after the ranked instant. The recent
click indicator C is one in both. With no other recent call, the
recent ending indicator Z differs. Observing a quiet quarter
second on that row cannot resolve the distinction.

We saw 178 starts with a recent click but no recent annotated
ending. **149 of the 178** had at least one of those rows extend
past the wearer's start. This audit used later clicks. All fits
excluded the audit field. Both C and Z cover the same period,
from two seconds before the instant, exclusive, to a quarter
second before it, inclusive.

| Recent evidence | Starts | Dates with a start |
| --- | ---: | ---: |
| No recent annotated other click | 676 | 14 |
| Recent click without a recent ending | 178 | 11 |
| Recent ending, hence also a recent click | 105 | 11 |

With C in the model, Z compares the last two rows. Its fitted
hazard ratio is **0.640** (date jackknife 0.518–0.790).
The ratio for ending versus *no recent click* is 0.881
(0.589–1.317). The ratio for click without ending versus
no recent click is 1.377 (1.100–1.724). These three contrasts
use the same fit. The second is the product of the other two.
An overlap already in progress can therefore make the contrast
against an ending look especially strong.

## Held-out scores

Positive gain means lower log loss. Units are natural logs per
start, averaged either over starts or over 14 date means. Only
dates with at least ten starts enter the last column.

| Added mark and comparator | Per start | Equal date | Dates ahead |
| --- | ---: | ---: | ---: |
| Any end in two seconds, activity only, original #465 | +0.001436 | −0.002904 | 7/12 |
| Z, activity only | +0.004276 | −0.001698 | 8/12 |
| Z, activity and onset bands | −0.000883 | −0.003058 | 7/12 |
| **Z, activity, onset bands and C** | **+0.000008** | **−0.001278** | **7/12** |
| Ending at least half a second earlier, same comparator | −0.001747 | −0.000816 | 6/12 |
| Quarter second of observed pause, same comparator | −0.001609 | −0.001066 | 1/12 |

Support cleared every minimum. Two required gains failed. The
equal-date loss remains a loss on just the 12 larger dates
(−0.001570). Remove 2 March 2015 and repeat the entire fit and
date split. The ratio stays low at 0.641 but the gain over
581 starts falls to −0.000422. The observed pause has a ratio
of 1.035. It also fails on held-out scores.

| Date | Starts | Click without ending | Ending | Gain per start, primary |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 73 | 7 | 1 | +0.003241 |
| 2014-04-24 | 23 | 0 | 7 | −0.035825 |
| 2014-04-29 | 2 | 0 | 0 | +0.000443 |
| 2015-03-02 | 378 | 95 | 66 | +0.000776 |
| 2015-03-19 | 60 | 10 | 6 | −0.001710 |
| 2015-03-26 | 184 | 28 | 9 | +0.002766 |
| 2015-03-31 | 59 | 9 | 0 | +0.007569 |
| 2015-04-01 | 21 | 8 | 2 | +0.017069 |
| 2015-04-07 | 13 | 1 | 2 | +0.013816 |
| 2015-04-10 | 67 | 7 | 9 | −0.011769 |
| 2016-04-12 | 40 | 7 | 1 | −0.003573 |
| 2016-04-24 | 6 | 0 | 1 | +0.000511 |
| 2016-05-12 | 18 | 1 | 0 | +0.002044 |
| 2016-05-13 | 15 | 5 | 1 | −0.013248 |

## A stricter local comparison

After scoring, we repeated the same-cluster comparison suggested
by vezmenov and added in [revision df2c666](https://github.com/Takexito/whales2human/commit/df2c6667ca00cc65738b0fd6ee316b0ede4074e3).
Keep only competitors in the same stretch of activity, separated
from the next by a gap over 30 seconds. Of 959 events, 904 have
a competitor. The others contribute zero gain. We reproduce 135
recent endings against 160.26 expected at equal elapsed time,
a ratio from the original fitted model of 0.739 and a held-out
loss of 0.001190 per start. This is a check of the updated claim.

Adding Z to the more demanding comparator within these clusters
gives a ratio of 0.567 and gains of +0.001168 per start and
−0.001979 per date. Six of 12 larger dates improve. That comparison
also fails to travel consistently across dates.

## Later attribution check in the public review

In [revision 8235674](https://github.com/Takexito/whales2human/commit/82356744f9dd2a83442171f62051976493ed624e),
Takexito reports a second check suggested during review by
siriusfreak. Of 2,302 completed other codas, 805 had pulse
spacing close to the wearer signature. Removing those as cues
moved the original fitted ratio to 0.946, with an interval
spanning one. Similar spacing could reflect misassignment or
a companion with similar anatomy. We did not recompute that
split. Our earlier comparison keeps the original labels, so
it cannot resolve that ambiguity either.

## Reproduce it

Use the [replay setup](../REPLAY.md) with Python 3.12 and NumPy.
Get the retagged table by Assayag, Gero, Paradise and Diamant
from [S19A](../../SOURCES.md#s19a-retagged-deployment). Keep the
original filename in `$D/S88A`. Put the dates table
`DominicaCodas.csv` by Sharma and colleagues in `$D/S01`
from [S01](../../SOURCES.md#s01-dominica-dialogues).
Fieldwork by the Dominica Sperm Whale Project. Both files are
checked by digest. Source terms stay with the archives. Use an
empty output folder X outside this checkout.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
"$P" -B -I research-notes/onset/compare.py "$D" "$X/main.json"
"$P" -B -I research-notes/onset/clusters.py "$D" "$X/clusters.json"
```

There are 23 tag views, 2,353 other rows, 157 rows without a
wearer label and 1,423 wearer rows. Exclude two unknown ends,
372 duplicate-screen cases, six blocked origins and 47 without
follow-up. Of 996 retained intervals, 37 are censored. The
959 starts are on 20 tags. The startup counts are 996, 959,
135 and 105. The decision prints `fails annotation screen`.

The original fixed exclusions, including the next-row duplicate
check, use a completed record. This analysis keeps that sample
to isolate the comparison. It does not implement the later
censoring alternative. No raw audio confirms label completeness,
which animal produced each click or who heard it. A missing
mark cannot establish silence. The next useful test needs
assignments and eligibility fixed before the next click, an
independent date and a recorded recipient with known coverage.
