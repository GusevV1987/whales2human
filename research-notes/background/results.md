# An active first minute rarely led to a usable two-path forecast

**Drop this filter for finding paired examples in these recordings.**
One of 38 files with at least 20 eligible early marks and none
of their 38 matched controls had a verified pair in the second minute.
The difference of ten percentage points after weighting dates equally
comes entirely from one of the ten dates. In 512 of 1,024 whole-date
swaps the difference was at least that large.

This is a check on file selection, separate from the [California
forecast](https://github.com/DenisSergeevitch/whales2human/pull/279)
and [timing follow-up](../repeat/results.md). Our [plan](plan.md)
includes the source links, permissions, matching rule and decision
thresholds. The 76 files cover ten dates outside those two samples.
All three recorders had appeared before. A missing Pm annotation in
a particular minute cannot establish silence or absence of a whale.

## Which files?

Start with the same 56,414 recordings. Drop 8,873 on pilot drifts,
13,844 touching a used date and 86 crossing midnight. Of the
remainder, 33,285 had no first-minute marks, 288 had some without
reaching the clock-check minimum and 38 reached it. For each of
the 38 take the nearest unused file with no marks in minute one on
the same drift and date, no more than an hour away. The earliest
case got first choice. All were matched, 19 earlier controls and 19
later. The offsets ranged from −30 to +28 minutes. Neither the audio
nor the second minute's annotations determined the match.

All 76 files passed the generation, hash, two-channel, duration and
sample checks. At file 61 an initial assertion assumed an exact upper
limit of 120 seconds. Its [header](header.md) described 608 extra
frames. We checked actual extents and retained every frame before
scoring. There were no overlapping intervals on a drift, duplicate
clips or cross-date files. All cases passed the first-minute clock
check. The controls lack those marks by design.

## What changed after matching?

A one denotes at least one eligible observation of that kind in the
second minute. Differences are percentage points, cases minus controls,
with each UTC date counting once.

| Observation | Both files | Case only | Control only | Neither | Difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| Any B with return | 8 | 3 | 4 | 23 | +7.69 |
| A and B, return optional | 1 | 0 | 0 | 37 | 0 |
| A and B with verified return | 0 | 1 | 0 | 37 | +10.00 |

The only paired returns came from one July 31 file,
`SM3-3_0_1_20180731_225200.flac`. There were six paired
opportunities in that case file and one in its control. The case
gave four returns, one miss and one competing mark. The control
had a competing mark. No paired opportunity survived shifting
one channel by one second. The stricter echo screen left the
same one scoring file.

The plan required .10 and several other checks. The date-swap
fraction was .50 against .05 required. Removing July 31, that
one file pair, or recorder 3 left zero difference. Using 10 m for
recorder 3 still gives one case. That represents 1/8 on the modified
instrument alone or 1/10 retaining the other two dates unchanged.
The counts on unmodified devices must stay in the primary denominator.

On the four returns, the separate last-interval comparison gave
240.411 ms error by repetition and 241.855 ms after the cue. There
are too few recordings to decide it. This study does not infer the
number of sources from the number of tracks.

## Replay

Use P, D and K from [the preceding replay](../repeat/results.md#reproduce)
with its inventory, earlier audio, version list and fresh simulation
output. Allow 4 GB more for the new audio. Keep downloaded data
outside the checkout.

```sh
export OPENBLAS_NUM_THREADS=1
"$P" -I research-notes/background/sample.py "$D" "$K" select
"$P" -I research-notes/background/sample.py "$D" "$K" fetch
"$P" -I research-notes/background/sample.py "$D" "$K" measure
"$P" -I research-notes/background/compare.py "$D/background/all.jsonl"
"$P" -I research-notes/repeat/summary.py "$D/background/case.jsonl" "$D/cces/official/fresh.json"
```

Expected selection digest (SHA-256 of `input.json`)
`430705ada58f620aab74c724ee172e97d6ae49cf11332737d5eac7b771938a93`.
The version manifest digest was
`04fd4adceda23147fbb6f020303699e7c41f623e6996ffbba804cc6584811a9d`.
The independent match reconstruction agreed on every file and
offset. The second detector recovered all 447 B opportunities, 261
scorable returns, 1,582 predictions on both sensors together, all
four paired returns and the 422 alternative-geometry opportunities.
Both scoring implementations found the same one decisive recording.
The same sample on this survey can be reproduced. Interpretation
requires stable attribution across new instruments.
