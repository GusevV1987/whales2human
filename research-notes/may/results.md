# The earlier ending forecast split on two later dates

**Inconclusive.** A timing model trained on 2014–16 records
gave slightly higher probability to the observed starts overall
in May 2018. Adding the ending label hurt on 20 May and helped
on 23 May. There are only two dates and the earlier rule requires
at least four. This remains true with two disputed worksheets
included.

21 December 2026 UTC. GusevV1987 with Grok and Codex. We knew
[Takexito’s #516](https://github.com/DenisSergeevitch/whales2human/pull/516)
when we [recorded this comparison](FREEZE.md) locally. That
submission tested recent completed calls on the same sheets.
We applied the [earlier models](../onset/results.md) with **no
fitting on May data**. These dates were outside the 2014–16
fit. Several other studies have used their annotations.

## What information did the ending add?

At time t, rank the wearer's start against other pauses on
the same tag at the same elapsed time since its last annotated
ending. The comparison already knows activity, the ages of
other call starts in eight bands and whether a click labeled
other was recorded in (t−2, t−0.25] seconds. Add whether any
such click ended its call in that window. The model learned
a negative coefficient on the 959 earlier starts. Later clicks
can determine whether a click was final.

| May 2018 | Starts | Recent ending | Recent click without ending | Gain per start |
| --- | ---: | ---: | ---: | ---: |
| 20 May | 105 | 14 | 26 | −0.000983 |
| 23 May | 86 | 6 | 15 | +0.011068 |
| Total | 191 | 20 | 41 | +0.004443 |

Positive gain means lower log loss, in natural logs. The
equal-date gain was +0.005043. The two date rows give the
range after omitting one date. With so few dates a precise
uncertainty interval would be misleading. In particular only
six starts on the better date had a recent ending.

| Added mark and comparator | Per start | Equal date |
| --- | ---: | ---: |
| Any ending in two seconds, activity only | +0.0060 | +0.0057 |
| Ending with a quarter-second lag, activity only | +0.0103 | +0.0102 |
| Same, adding to activity and onset bands | +0.0037 | +0.0039 |
| Same, adding to activity, bands and a recent click | +0.0044 | +0.0050 |
| Quarter-second pause already observable, same comparator | +0.0006 | +0.0007 |
| Onset bands, activity only | +0.0696 | +0.0634 |

The smaller activity-only model with a two-second ending
gained on both dates. The more demanding comparison failed
that consistency check. These conditional rankings cannot
identify a listener, establish perception or rule out shared
activity, recording effects or the wearer's prior call duration.

## Sample and replay

Use the [May plan in #516](https://github.com/Takexito/whales2human/blob/604cad354d2d1a4a8485c8b801e095784512972e/experiments/may-own-cycle-plan.md)
for the sampling rationale. Eight sheets without wearer labels
supply no cases. Three additional views provide a duplicate
screen only. We excluded sw140b sheet 27 and sw143a sheet 8
as in [#88](https://github.com/DenisSergeevitch/whales2human/pull/88).
Of 198 retained pauses, seven were censored. With the disputed
sheets included, 244 pauses yielded 234 starts and ten censored
cases. Gains were −0.001010 and +0.009559 by date, +0.003733
per start. Missing annotation does not establish silence.

Use the [earlier input layout](../onset/results.md#reproduce-it),
including S19A in the folder named S88A. In D/S04 put the 27
original worksheets listed in the [manifest](../../experiments/inputs.sha256).
Put sw140b_Coda_19.xls, sw140b_Coda_21.xls and sw140b_Coda_26.xls
in a separate folder V. Read the first worksheet per file.
[The scorer](transfer.py) checks each digest and stops before
interpretation on a sample-count mismatch. Use Python 3.12
with NumPy 2.4.6 and xlrd 2.0.2. X is a fresh output directory.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
"$P" -B -I research-notes/may/transfer.py "$D/S04" "$V" "$D" "$X/may.json"
```

A separate implementation recounted the May cases and checked
the rankings with the saved coefficients. The release replay
reloaded the two samples separately to isolate mutable flags.
Its JSON matched the original output byte for byte.

Credit the Dominica Sperm Whale Project and Project CETI,
Sharma and colleagues for [S01](../../SOURCES.md#s01-dominica-dialogues),
Assayag and colleagues for [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Gubnitsky, Mevorach, Gero, Gruber and Diamant for
[the May worksheets, S04](../../SOURCES.md#s04-may-recordings).
Versions and terms remain with the sources. No data are included.
