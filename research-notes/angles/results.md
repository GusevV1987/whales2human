# Does one irregular train warn of a break in another?

**The warning failed.** On 501 returns in the 2018 California survey,
adding the earlier path's change in regularity made the next break
forecast slightly worse. It also missed the size of the next change.
A simpler clock beat the prediction about the order of changes on
the *second* return by 37 points. We had too few dates to decide
which path would change first on the **first** return.

These four questions are exploratory. We used the same recordings as
[the California study](https://github.com/DenisSergeevitch/whales2human/pull/279)
and its [extension](../repeat/results.md). We set the
[questions](plan.md), [windows](windows.md) and [scores](scoring.md)
before measuring these endpoints. Two distinct delay histories on
a recorder can be two paths of one underlying sound. No observation
here identifies a caller or a listener.

## What an irregularity means

For each pair of intervals divide the absolute difference by the
longer interval. A change of at least 0.10 is a break. For example,
1000 ms followed by 900 ms qualifies in either order. When this
discrepancy grew on the earlier path A, we forecast that the later
path B would be more likely to break, and that its next two intervals
would differ more. A separate test asked who would change first.

The 137 CCES recordings provided 566 eligible histories in 32 files
on eight UTC dates. We verified the histories again with samples
cut off 20 ms after B's fourth mark. We used B's three previous
intervals alone, then included A's recent rhythm and their timing
difference. Each comparison used 31 neighbors on **other** CCES
dates, with enough training data for every forecast. Every scored
date counts equally. All drifts with a paired forecast here share
one recording system.

| Forecast | Cases | Dates with ≥15 usable cases and required variation | Own history | Shared history | With warning | Shift tail |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Break, log loss | 501 | 5 | .460330 | .454195 | .454488 | .2588 |
| Change size, squared error | 441 | 5 | .041373 | .042361 | .042553 | .5482 |
| B first, log loss | 152 | 3 | .660417 | .675017 | .672105 | .2928 |

Lower loss is better. The primary rules require four supported dates.
The shift comparisons move only the cue inside each recording
and ordered path pair with multiple rows. They use 474, 414 and
128 rows respectively. None made the observed gain unusual.

## What changed by date?

Each cell gives the scored count and 1000 times the reduction in loss
against shared history. Positive favors the proposed change. A dash
means there was no score on that date.

| Date in 2018 | Break | Change size | B first |
| --- | ---: | ---: | ---: |
| 07-31 | 3 (+7.288) | 3 (+0.133) | 1 (+12.446) |
| 08-01 | 60 (+2.004) | 44 (-0.245) | 11 (+38.737) |
| 08-02 | 1 (-12.966) | — | — |
| 08-09 | 35 (-2.813) | 18 (-0.237) | 6 (+4.552) |
| 08-12 | 7 (+3.169) | 5 (-0.821) | 2 (+20.057) |
| 11-10 | 122 (-1.357) | 114 (-0.168) | 45 (-5.761) |
| 11-13 | 78 (+1.970) | 74 (+0.041) | 41 (-33.857) |
| 11-14 | 195 (+0.356) | 183 (-0.046) | 46 (-15.787) |

Omitting one date can move the average break gain from −.00138
to +.00152. The change-size gain stays negative on every omission.
The order comparison looks slightly better than shared history
overall. It loses to B alone and is worse than shared history on
all three supported dates. Treating every unknown return as the
worst possible outcome for the adjustment cannot rescue a claim.

### A limitation even if the strength is chosen after seeing the answers

For log loss with a fixed baseline and an additive shift of its
log odds, the saving is concave in the common coefficient. The same
holds for squared loss with an unbounded additive update. A negative
slope at zero therefore excludes improvement for **every** positive
coefficient on that date. A positive slope rules out every negative
one. This only covers a fixed feature, baseline and scored set.

For break prediction, 1 August has slope +.01244 and 9 August
−.00921. For change size the slopes on 1 August and 13 November
are −.01269 and +.00722. Each date in those two contrasts meets
the support floor. No single coefficient of either sign can lower
loss on every supported date for either endpoint. The
[arithmetic check](arithmetic.py) rebuilds the neighbor comparisons
using exact fractions and rechecks those signs on both sensors.
This says nothing about adding other predictors or using new data.

## The order of two changes

Of 566 first returns under consideration, 72 changed only on A,
66 only on B and 14 on both with clear order. One both-path event
was ambiguous, 92 lacked follow-up and 321 had no qualifying change.
This score conditions on a future change. It cannot flag in advance
which histories will enter the contest.

On the second return, a gap outside a path's three preceding
pre-issue gaps counted as a change. A alone changed in 73 cases,
B alone in 72, both with clear order in 175. One order was
ambiguous, 34 had neither change, and 211 lacked a return.

On those 320 contests, choosing the path with the larger preceding
discrepancy scored **36.43%** against **73.90%** for the earlier
projected second arrival from repeating each path's last gap.
Always B scored 28.48%, and the even guess 50%. Four dates
qualified. The two scans avoiding reused marks each retained 59
rows and scored 28.19% and 42.55%. The shift fraction was .8458
on 301 movable rows. The clock's advantage over the chosen rule
was 25.0 to 45.0 points after omitting one date at a time.

## Other recordings

| Separate sample | Files | Issued | Break | Change size | First order | Second order |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [2016 original](../pascal/record.md), excluding midnight | 17 | 50 | 45 | 21 | 8 | 2 |
| [2016 other dates](../series/results.md) | 17 | 0 | 0 | 0 | 0 | 0 |
| 2016 additional files on previously seen dates | 162 | 14 | 12 | 5 | 1 | 1 |
| [Mediterranean example](../bombyx/plan.md) | 1 | 44 | 43 | 42 | 16 | 35 |

All four transfer samples remain inconclusive. Every scored 2016
forecast came from 23 September and the Mediterranean example has
no verified date. Missing observations do not imply silence.

A descriptive transfer of [the two-gap forecast](https://github.com/DenisSergeevitch/whales2human/pull/421)
to California lowered the two-gap mean error from 104.43 to
104.03 ms. Simply repeating B's last gap gave **96.48 ms**.
Even an oracle splitting the two gaps optimally while preserving
the median-based endpoint could reach only 97.23 ms. The latter
comparison is fragile. Removing one date moved the oracle's
disadvantage between −0.62 and +2.66 ms. These clips cannot
confirm the Mediterranean result on a new animal.

## Replay

Credit NOAA Southwest Fisheries Science Center for
[CCES 2018](https://doi.org/10.25921/dyh7-sb91) and
[PASCAL 2016](https://doi.org/10.25921/nbme-wn64),
the [Adrift team](https://github.com/SAEL-SWFSC/Adrift/tree/b2a26508f8e19e3606fb503770e9b51c05ca07d9) for the archive markers
and [Poupard et al.](https://doi.org/10.1038/s41598-022-05917-1)
for the Mediterranean recording. See the plans for the terms of use.

Use the [Pacific preparation](../series/results.md), including
its linked California, PASCAL, background and repeat-file steps.
D is their common external directory. K contains the pinned
California detector, M the [pinned Mediterranean detector](../alternation/results.md#reproduce)
and WAV the second Mediterranean example. P is the same Python
environment as for the Pacific replay. Set X to a new output directory outside the project. The prefix and extraction checks require raw audio.

```sh
export OPENBLAS_NUM_THREADS=1
"$P" -I research-notes/cross/prefixes.py "$D" "$K" "$X/history"
"$P" -I research-notes/angles/fixtures.py
"$P" -I research-notes/angles/extract.py "$D" "$K" "$X/history" "$M" "$WAV" "$X/angles"
"$P" -I research-notes/angles/score.py "$X/angles/windows.jsonl" "$X/angles/score.json"
"$P" -I research-notes/angles/arithmetic.py "$X/angles/windows.jsonl"
```

The 334-file history ledger had SHA-256
`a07f722778ff6b116463ade14f25a2433a113edd0ca6fb30ff2ac9a967dda57c`.
A separate implementation reproduced all four CCES decisions
and the insufficient coverage on each transfer sample from that
ledger. The scorer was also rerun from the same ledger and matched
the original output byte for byte. Every file here remains part
of the study in which it was first used.

After scoring, the decision function was made to enforce the planned
date-omission check directly, which the original version only printed.
The second-return support count now requires 15 observations per date
as written, without the extra two-label condition used on the primary
binary tests. A synthetic example checks that a single bad omission
prevents a pass. Repeating all five comparisons gave byte-identical
scores, support counts and decisions.
