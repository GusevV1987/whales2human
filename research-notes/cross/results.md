# The predicted crossing failed. The preservation test lacked enough cases.

**The 10 August crossing was rejected. The later preservation test is inconclusive.** Nine resolved California pairs on three dates fall short of 20 pairs on four dates. Every issued prefix also failed the close-pulse calibration. A reversed signed interval is a timing event at the recorder, not evidence of two animals.

We recorded separate plans for [crossing](plan.md) and [preservation](second-plan.md). See also [California](../cc/plan.md), [PASCAL](../pascal/record.md), [other 2016 dates](../series/results.md).

## Sources

NOAA SWFSC 2018 CCES audio, [doi:10.25921/dyh7-sb91](https://doi.org/10.25921/dyh7-sb91), Simonis and colleagues, [SWFSC-630](https://doi.org/10.25923/w5xx-jz73). NOAA SWFSC PASCAL 2016 audio, [doi:10.25921/nbme-wn64](https://doi.org/10.25921/nbme-wn64), Keating and colleagues, [BOEM 2018-025](https://www.boem.gov/sites/default/files/environmental-stewardship/Environmental-Studies/Pacific-Region/Studies/BOEM-2018-025.pdf). Rankin and colleagues, [Adrift](https://github.com/SAEL-SWFSC/Adrift/tree/b2a26508f8e19e3606fb503770e9b51c05ca07d9), Pm times and dates only. The locked California detector is the frozen [PR 279](https://github.com/DenisSergeevitch/whales2human/pull/279) code in `research-notes/locked/`. These surveys are not independent confirmations of each other. No recording, position or marker table is included here.

## First test: predicted crossing on 10 August

The known file is `SM3-3_0_1_20180810_043200.flac`. Paths 12 and 14 were already in use. The frozen guesses, on the 96 kHz grid, were 6,843,686 and 6,843,799. Path 12 was predicted 1.177 ms before path 14 on channel 0, and path 14 1.760 ms before path 12 on channel 1.

The earlier-pulse gate passed: 15 of 17 recovered, both latest recovered, 65 of 72 planted crossings recovered, and 0 of 72 false reversals on the 8 ms and same-path controls.

The next pair did not cross. Channel 0 arrivals were native samples 18,244,500 and 18,251,055, lags −637 and −1,387. Path 12 led path 14 by 25.605 ms on channel 0 and 22.676 ms on channel 1. Path 12 missed its guess by −20.818 ms; path 14 missed by +3.611 ms. A miss beyond 10 ms, or a clearly different order, rejects the prediction. The reversed-order rival also failed: both sensors kept path 12 first.

A separate measurement, blind to the guesses, found the same two lag families and the same order. Channel 0 times in that excerpt were 455.910 ms and 476.438 ms. Channel 1 times were 453.422 ms and 471.020 ms. Family B on channel 0 was clipped. Later candidates sat about 5 ms after each first pair. Those intervals do not restore a crossing.

This file stays out of the second test.

## Second test: keep the old signed gap?

Signed separation is B minus A, in milliseconds. Preservation repeats the old gap. The independent guess adds B’s last gap minus A’s last gap. The median guess uses each path’s last three gaps. Zero and the half-step between the two primary guesses are the other rivals. Channel 1 uses its own prior intervals. The B forecast says B should wait A’s last gap after B4 if the old lead is kept.

History rebuild, excluding 10 August:

| Set | Files | Clock pass | Issued | Resolved |
| --- | ---: | ---: | ---: | ---: |
| CCES 2018 | 137 | 136 | 13 | 9 |
| PASCAL earlier | 17 | 5 | 1 | 1 |
| PASCAL other dates | 17 | 7 | 0 | 0 |
| PASCAL seen dates | 162 | 30 | 1 | 1 |

CCES exclusions among counted pairs: 573 lead, 109 apart, 1 similar. Unresolved issued pairs: 1 missing, 1 one-band, 2 high-band sign reversals. No accepted pair was clipped. The 50 ms channel shift accepted 0 pairs.

Support fails: 9 resolved CCES pairs on 10, 13 and 14 November, with only 2 on 13 November. Calibration fails on all 15 prefixes. Nonzero planted spacings miss 80% recall. Two prefixes accepted same-family copies. Exact-zero mixtures are a separate blind spot: one prefix accepted 9 of 9 with 0 hits.

On the 9 CCES pairs, equal-date channel 0 error was 74.205 ms for preservation, 44.621 ms independent, 64.380 ms median, 51.004 ms zero and 54.009 ms half-step. Preservation lost on both sensors, after each date deletion, and on the first query of each file. Using the earliest peak instead of the strongest 10 ms peak left 74.238 vs 44.562 ms. Counting every unresolved pair as strongly against preservation left 85.268 vs 29.118 ms. Four of the nine pairs reversed the old B-minus-A order on both sensors. That reversal is not a species or identity result.

The B keep-lead forecast lost to B’s own last gap, 72.026 vs 21.920 ms, and to B’s three-gap median, 27.232 ms.

The single PASCAL earlier pair had preservation error 34.576 ms and median error 5.476 ms. The single seen-date pair kept the old gap within 1.458 ms. Neither set meets support, and neither is pooled with CCES. Other 2016 dates issued nothing.

Unresolved pairs were left unscored. They were not treated as preserved gaps.

## Replay

Use the [Pacific inputs](../series/results.md#checks-and-replay) under an
external directory D. Start with the [10 August check](../reflection/pilot.md)
to produce `$D/reflection/pilot.json`. The two [pinned detectors](../locked/README.md)
share the directory K. Use the same Python environment P as in the
Pacific replay. Keep all derived ledgers in a new directory X.
The first Python command rebuilds the histories.
You can instead reuse the identical four ledgers in the
[334-file comparison](../angles/results.md#replay).

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
"$P" -I research-notes/cross/prefixes.py "$D" "$K" "$X/history"
"$P" -I research-notes/cross/pair.py "$D" "$K" "$X/history" "$X/calibration.jsonl" calibration
"$P" -I research-notes/cross/pair.py "$D" "$K" "$X/history" "$X/field.jsonl" field
"$P" -I research-notes/cross/order.py "$D" calibration > "$X/first-calibration.json"
"$P" -I research-notes/cross/order.py "$D" resolution > "$X/first-resolution.json"
"$P" -I research-notes/cross/score.py --test \
  --history "$X/history" --field "$X/field.jsonl" --calibration "$X/calibration.jsonl" \
  --first-calibration "$X/first-calibration.json" --first-resolution "$X/first-resolution.json"
```

The [scorer](score.py) itself needs only Python 3.12. On 21 December
we first rebuilt the scores from existing ledgers, then repeated
the selection and pulse measurement from the recorded files.
The rebuilt field and calibration ledgers were byte-identical.
The complete text of the score also matched. A later test needs
unseen dates, a detector that can resolve 1 ms spacings, and a
second instrument. Selecting projected meetings can favor apparent
rebounds even when clocks are independent.
