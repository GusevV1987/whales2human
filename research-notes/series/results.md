# A short-lived midpoint gain did not transfer

**Inconclusive on the planned new dates.** In 17 Pacific recordings
on six dates outside the earlier sample, only seven passed the
archive timing check. They produced one candidate anchor and
**no forecast** with both histories. No amount of tuning can turn
an unobserved return into a test.

[First plan and researcher credits](plan.md) · [Choices before scoring](choices.md)
· [Exact bound](bound-plan.md) · [Boundary correction](midnight.md)
· [Related comparison by BlckLvls and collaborators](https://github.com/DenisSergeevitch/whales2human/pull/301)

## A forecast made during the gap

Let P be B’s previous three-gap median and a the time from B’s
latest pulse to a new pulse from A. At three quarters of P plus
50 ms, the forecast for B’s next gap is P + 0.10(a − P/2).
An A pulse later than the expected midpoint predicts a later return.
Candidates must still be open and distinguishable. The unit is
a pair of paths on a recording. No independent caller labels,
position or proof of hearing are available.

| Sample | Files | Clock passes | Issued | Scored | P | Adjustment | Last gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Other 2016 dates | 17 | 7 | 0 | 0 | — | — | — |
| More files on previously seen 2016 dates | 162 | 30 | 8 | 8 | 55.74 | **47.85** | 50.95 |
| Earlier 2016 test set | 18 | 5 | 5 | 5 | 78.31 | 91.03 | **50.54** |
| 2018 California, excluding the pilot date | 137 | 136 | 236 | 212 | 32.38 | 32.77 | **27.11** |

Numbers are mean absolute errors in ms, giving each scored UTC
date equal weight. This is an exploratory transfer. No set passed
the prior minimum of ten scores on each of five dates and two
recorder systems. Both 2016 score rows come from **23 September,
station 22**. In one file the adjustment helped five times in
eight tries. In the other it lost all five. The first file had
no case clear of the six-gap interference check. It is evidence
against calling the eight-case result a replication.

The 2018 cases cover six dates and 16 files, all from the same
recorder deployed twice. Values below show the day-level
comparison. No score-bearing date is hidden.

| 2018 | Issued | Scored | P | Adjustment | Last gap |
| --- | ---: | ---: | ---: | ---: | ---: |
| 31 July | 2 | 1 | 12.13 | 9.07 | 20.81 |
| 1 Aug | 18 | 12 | 32.33 | 33.77 | 14.82 |
| 9 Aug | 8 | 7 | 28.67 | 33.12 | 25.37 |
| 10 Nov | 58 | 54 | 37.14 | 37.25 | 29.86 |
| 13 Nov | 41 | 36 | 33.82 | 31.42 | 28.59 |
| 14 Nov | 109 | 102 | 50.21 | 51.96 | 43.18 |

Of 5,386 anchors, 2,885 had already returned or were disputed,
2,262 had no qualifying A and three had several. Of 236 issued,
18 had no verified return, five were ambiguous and one was early.
The 212 scores reused 759 distinct marks. The update won 104
and lost 108. The other channel also lost 0.35 ms. Shifting one
channel by a second produced zero forecasts. Strict echo screening
gave a 0.53 ms loss. First and last disjoint scans each kept 68
scores. Savings were +0.42 and −0.09 ms. The date bootstrap range
was −2.38 to +1.67 ms. Assigning unresolved outcomes favorably
or unfavorably gives a separate range of −1.85 to +0.86 ms.
The phase rotation fraction was 0.6066 overall and 0.6982 for
187 movable rows.

## Could the sign or scale be wrong?

We tested every common real coefficient on the same scored
California rows. For absolute error, the optimum occurs at an
exact fit, a decision-time boundary or a flat segment. Enumerating
these pieces exactly gives an optimistic bound, including when
the forecast is prevented from falling before issue time.

Even the best score chosen **after** seeing the outcomes saves
only **0.0692 ms** over P or **0.0599 ms** over the last gap
using the same phase discrepancy. The goal was 0.5 ms. No single
coefficient improves every date. Removing all phase differences
under 1 ms leaves respective maxima of 0.0685 and 0.0595 ms.
A separate exact calculation matched all 48 nonempty searches
(two baselines, all or larger offsets, four boundary conventions
and three score-bearing samples). The statement concerns one
family of corrections on the 212 resolved cases. It does not
cover the missing returns or a different way to forecast B.

## Checks and replay

The 2016 catalog had 52,128 entries. We checked 191 selected
files and dropped 12 overlaps. Among the 179 kept, 142 failed
the first-minute clock screen. Two of the 302 initial same-date
anchors were too near a file edge to be eligible. A separate
implementation counted 300 after that cut and reproduced all
eight issued rows, both clocks, paths, error and statuses. The
17 other-date files had one eligible anchor and zero issues in
both implementations. For every issued case we truncated the
native samples at the decision and rebuilt the histories.

Use the Pacific working layout from [the first 2016 replay](../pascal/record.md)
and [the California inputs](../repeat/results.md), including the
[background files](../background/results.md). D is the common Pacific
directory, so the first 2016 set goes in D/pascal. K contains
the three [frozen California programs](https://github.com/GusevV1987/whales2human/tree/651d4bdb6da000fa6e4b4da74685c94671bdd3f0/experiments)
and their manifest. P is Python 3.12.3 with NumPy 2.4.6, SciPy
1.15.3 and SoundFile 0.13.1. Run with a fresh external destination
for a clean replay. Catalog changes stop acquisition at the
version check. The controls recover 9/20 close mixtures and
20/20 widely spaced mixtures at each spacing, with no issued
forecast on any of the four single-source controls.

```sh
export OPENBLAS_NUM_THREADS=1
"$P" -I research-notes/series/inventory.py "$D" --catalog
"$P" -I research-notes/series/acquire.py "$D"
"$P" -I research-notes/series/controls.py "$K" "$D/series/simulations.jsonl"
"$P" -I research-notes/series/measure.py "$D" "$K" other-date seen-date pascal cces
for part in other-date seen-date pascal cces
do
    "$P" -I research-notes/series/results.py "$D/series/phase/$part.jsonl"
done
```

The [second-band check](../reflection/results.md) uses these
same 179 recordings. It does not supply new encounters.
