# Does the middle phone actually lie between its neighbors in time?

21 December 2026 UTC. Exploratory calibration in the [two pilot files](pilots.md).
Channels here are one-based. We have decoded interleaved FLAC frames,
discarding columns 2 and 5, and examined measurements only on 1,3,4,6.
No value or summary on columns 2 or 5 informed these hypotheses.
The objective is to challenge pulse assignment independently of
rhythm. This does not measure one whale's response to another.

## Observation on four channels

The [first pass](outer.py) found 1,330 matched impulses in October
and 143 in July. Each has a signed lag t3−t1, an inter-cluster lag
t4−t1, and t6−t1, each from a full search on that channel. The
workbook puts the local baselines (1 to 3, 4 to 6) near 2 m on
both recordings. The median absolute difference between their
short lags is 0.02 ms in October but **0.63 ms in July**. In July
the median 1→3 delay is 0.63 ms and the median 4→6 delay 1.26 ms.
The latter is close to the end-on delay of a 2 m segment, and the
median 1→4 lag is 24.63 ms on a nominal 38.30 m spacing. The signs
in July are also often opposite for channel 1 versus the others.
This may be a path, hardware or pulse assignment effect.
Hard-coding the workbook geometry cost the earlier
[Hawaii comparison](https://github.com/DenisSergeevitch/whales2human/pull/74)
all of its surviving July opportunities. A controller with a limited
delay search can also lose end-on arrivals.

Original outer match file SHA-256 values on the specified stack

- October d93a5c67c6bb199ad480b1c306f206abc5c8756acbc47551b47de2feaeb6d907
- July afba50de5cacd693f38b1f07fe8bfc3315647569e23192da8fd7affdfde61c70

## What the hidden sensors should show

Before using the remaining columns, lock the following. Let a=t3−t1,
b=t6−t4, and w=t4−t1 in samples at 100 kHz. To separate the
predictions require |a|≥40 and |b|≥40 and the same sign. This is
a calibration subset, not a new source label. Report coverage all
the way from the four-channel set and from this subset.

- In both files, forecast t5−t4 = b times the reported distance
  ratio for phone 5 within the second cluster.
- In October, forecast t2−t1 = a times the reported distance
  ratio 0.98/1.98.
- In July, forecast t2 **outside** the interval from t1 to t3 and
  on the same side as t3. Specifically, predict t2−t1 = a(1.98/0.98),
  as if 2 and 3 exchanged positions. The competing first/second
  swap predicts a(−0.98/1.00). Also compare the listed position,
  and zero, identical to 1 or 3. A hit on the other side defeats
  the signed prediction. Do not choose a swap after seeing the
  hidden results. Another arrangement, missing signal, tow curvature,
  channel delay or local equipment could mimic each relation.

## Checks

Search ±1.8 ms on each center independently, first from channel 1
and then from channel 4 at its measured time for channel 5. Reuse
the same 0.8 ms template, sample grid, causal band, .60 absolute
correlation, .08 margin outside 0.10 ms, and 3× preceding-second
level. Do not center on a spatial prediction. Independently match
from channel 3 back to 2 and 6 back to 5 and require agreement
within 50 µs at each center. Then match 2 directly with 5 on
a full ±32 ms search at the selected center-2 time without a
preferred lag. Require the same acceptance thresholds and
absolute lag agreement within 80 µs. This is a test of the
withheld waveforms, still conditional on the original center time.

Primary set requires all these checks. Report the first matches
alone separately. Also repeat the center-to-center test with a
shifted center-5 channel, by +100 and −100 ms, same controls,
preserving the predicted lag and abstaining without coverage.
For a positive interpretation require ≥30 primary pulses in each
file, ≥3 in each of four 15 s quarters, ≥80% within 80 µs for
**both** predicted centers jointly, and the signed center-2 rule
ahead of each rival by ≥50 percentage points. Every quarter
must favor the same center-2 rule. Neither displaced control may
recover ≥5% of its eligible trials. A measurement failure is
inconclusive. A supported miss rejects the specified geometry.
A result pointing to a swap is a measurement discrepancy, not
evidence that a header should be rewritten.

Use these pilots only to choose the next test. A map that predicts
the withheld channels for multiple arrival directions in another
file could discriminate a permutation from a fixed additive delay.
Do not infer a device fault, an animal or an encounter from delays
alone.
