# A forecast on which the two recorders should disagree

20 December 2026, 23:35 UTC. An exploratory, selected example from
[NOAA SWFSC's CCES audio](https://doi.org/10.25921/dyh7-sb91).
The [17-peak cluster](../repeat/results.md) was found by comparing
the waveform with the Adrift Pm marker table. This file has already
been processed in full for other experiments. Its direct intervals,
earlier bands, frequency checks and part of its later signal are
therefore used data. We have not inspected or resolved the **next
two individual peaks for this order prediction**. This is not an
unseen recording. Neither the original institutional label nor two
acoustic directions establish who emitted a sound. Read the
[original version, use terms and credits](../repeat/plan.md).

## Risky prediction, before resolving the next peaks

Name the two acoustic paths by their earlier local track numbers.
At each new pulse, predict its next arrival by repeating its own last
interval, keeping the same intersensor delay. At 20 ms after the last
pulse of the cluster, these are the times, in samples on the original
analysis grid of 96,000 per second.

| Path | Previous two upper-channel samples | Predicted channel 0 | Predicted channel 1 |
| --- | --- | ---: | ---: |
| 12 | 6,743,452 and 6,793,569 | 6,843,686 | 6,843,448 |
| 14 | 6,748,183 and 6,795,991 | 6,843,799 | 6,843,279 |

Path 12 should arrive **1.177 ms before** 14 on channel 0. Path 14
should arrive **1.760 ms before** 12 on channel 1. This particular
case attracted attention because the two predictions nearly met.
Use the first qualifying new pulse of each path, not the combination
closest to the proposed order. No timing correction and no replacement
trial. Give both sensor intervals, errors and projection misses.

If both direct orders were corroborated, one of the two emissions
could not be a simple acoustic reply to the other. In fact either
direction of an immediate direct reply would be excluded. A response
triggered by a signal that had to travel through water cannot arrive
before that trigger on any receiver reached by the shortest direct
path. An older cue, reflection, missed arrival or incorrect match
can invalidate that interpretation. The observation would not prove
prearrangement or even the number of animals.

## Measurement

Use only the development file `SM3-3_0_1_20180810_043200.flac`,
SHA-256 `7ad315bc809ad00a52f41d2791dde518a2aedeca8b87e1d1e408b9336e2760a6`.
Analyze at its native 256 kHz, both channels. Search channel 0 from
the decision at sample 6,795,991 plus 20 ms to that anchor plus
800 ms, times converted to native samples. Include 20 ms of later
support for detection at the edge. Search *all* this time on each
path. No outside marker timestamps used for this measurement.

Use a third-order causal Butterworth bandpass at 3–20 kHz and a
separate 22–45 kHz check. Find maxima of 0.25 ms RMS within ±0.25 ms.
Require four times the median RMS of the preceding full second before
the decision. Compare 0.5 ms centered snippets across sensors, finding
the strongest absolute cosine within ±7.2 ms before consulting the path
lags. Require ≥.65 on the first band, ≥.5 on the second and a .10
margin against competing peaks farther than .125 ms on both. Require
the first-band polarity to agree with the earlier negative correlation.
In the cluster 15/17 high-band signs were negative. Record high-band
sign mismatches and withhold a positive interpretation on any mismatch.
Require the two band lags to agree within .1 ms. Each must be within
.12 ms of its path's prior lag, −238 or −520 samples on the 96 kHz
grid. Require lower-sensor RMS at least three times background near
its arrival. Collapse near repeats within 10 ms on the same path,
keeping the strongest channel-0 peak in the first such group.

A hit requires both stated orders with ≥0.5 ms of separation on
each channel, both path arrivals on channel 0 within 10 ms of the
forecasts, consistent band polarities, and no possible earlier
competing first-band hit on either path outside those groups. A
clearly measured different order or timing miss rejects this
prediction. Missing signal, disagreement or an unresolvable ambiguity
leaves it inconclusive. Test the reversed order as a rival and verify
a positive result with a separate analyst blind to the prediction.

## Ability to resolve crossings

Before the first target-specific read, use only the 17 earlier
pulses. Require the shorter method to recover at least 13 of 17,
including both latest. Combine snippets around previous direct
pulses at the forecast separation on channel 0, preserving their
native interchannel lags and relative levels. Test all 8 × 9
choices of one earlier pulse per path. Show recall of the two
arrival orders for all 72. Also plant instances 8 ms apart and copies
at the same lag. Require ≥80% correct reversed orders on the
two-path mixtures and zero false reversals on each negative control
before interpreting the field signal positively. A calibration miss
keeps the failed tests visible. Do not infer a behavioral null from
an inability to detect close pulses.
