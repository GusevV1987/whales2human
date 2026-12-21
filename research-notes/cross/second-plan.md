# When clocks converge, do the next two pulses keep their separation?

Frozen locally on 20 December 2026. Exploratory. We have inspected
these recordings for other tests, including the B forecasts in
[California](https://github.com/DenisSergeevitch/whales2human/pull/279),
their [replay](../repeat/results.md), [PASCAL](../pascal/record.md)
and [the midpoint rule](../series/plan.md). We have not measured this
two-return contrast. The selected [10 August example](plan.md) missed
its predicted reversal and suggested this follow-up. **Exclude that
entire date.** This cannot confirm what its two paths represent.

[PR 411](https://github.com/DenisSergeevitch/whales2human/pull/411)
proposes repeating a wait after the new A has sounded.
[PR 415](https://github.com/DenisSergeevitch/whales2human/pull/415)
studies late arrivals. Here neither next pulse has arrived when we
issue both forecasts. This question concerns a signed interval and
the separate prediction for B. It does not presume A caused B.

## Test

Use the four spent sets from [the level check](../beam/plan.md),
with the same source terms and integrity checks. NOAA SWFSC CCES
2018, 137 files, is primary. Keep PASCAL 2016's 17 earlier recordings,
17 other-date and 162 seen-date recordings separate. Require the
archival first-minute clock check. Each drift is part of one recorder
history. The two sensors record the same episode.

Keep every paired #279 question (five earlier A marks, four B)
whether or not the original scorer found a return. Lock the query
from the audio prefix at B4 plus 20 ms. Use the analysis grid of
96 kHz for the issue time, previous marks and both guesses. Verify
every retained prefix by truncating the native data. Require on
channel 0

- A5 leads B4 by 20 to 120 ms inclusive.
- Repeating each last gap places both next pulses after issue and
  their predicted arrival times within 25 ms of each other.
- The two guesses about separation differ by ≥10 ms. The observed
  old separation is the guess under preservation. The independent
  guess adds B's last gap minus A's last gap to the old separation.

The unit is the first new arrival per delay family, signed B minus A.
Score absolute error of preserved separation versus the independent
guess and the equivalent guess from the two medians of the last three
gaps. Also compare to zero and a half-step between the two primary
guesses. Separately test the **recipient** prediction. For B to keep
the old lead if A repeats its gap, forecast A's last gap after B4.
Compare with B's own last and three-gap median, and A's three-gap
median. A separation result alone cannot establish that B changes.
Report channel 1 at the same anchors, with its own prior intervals.

## Measurement and bias

Use the [August method](order.py) with the actual native sampling
rate and previously observed correlation signs and lags of the most
recent pulses. The RMS floor is measured in the preceding second
excluding its final millisecond. Use absolute interchannel correlation
and require the predicted sign on the lower frequency band. Scan
from the issue time to B4 + 1.5 s. On each path take the strongest
valid peak in the first 10 ms group. Reject a two-path measurement
on a prior low-band contender more than 10 ms earlier on either
path, a sign reversal on the upper band, or an arrival on either
channel at or before issue. Record all such failures, missing
families, a clipped sample within 0.5 ms of a chosen peak and the
number of earlier low-band alternatives within 10 ms. Compare with
the earliest qualifying low-band peaks, and omit clipped cases.

Check detection bias *per eligible prefix*. Mix prior native
snippets from the last three pulses on each path in an earlier
50 ms background slice. Use all nine combinations, preserving
relative levels and channel offsets. Test separations of −5,
−1, 0, +1, +5 and +25 ms on channel 0. Record recall within
0.5 ms on both peaks and false changes of order. Add single-family
copies 1 ms apart that should never look like two paths. Include
a 50 ms displaced-channel control on the field windows. Report the
full forecast cohort even if these controls fail. No positive
timing interpretation unless every nonzero spacing attains 80%
recall, same-family and displaced controls yield zero accepted
pairs, and the advantage remains if *all* unresolved pairs count
as strongly against preservation as their two predictions allow.
Report the exact-zero blind spot separately. A recovered inversion
on two sensors must exceed 0.5 ms on each, survive the alternative
peak and clipping checks and be independently confirmed. Even
then, only first direct arrivals could contradict an immediate reply.

## Decision

Report each date, pooled cases, a chronological pass without shared
history or target marks and each date deletion. At least 20 resolved
pairs across four dates with ≥3 each are needed. Below that, the
test is inconclusive. With support, retire preservation unless
it beats all four separation alternatives by ≥1 ms on the equal-date
mean and still improves on both sensors, on each date deletion and
on disjoint data. Apply the same support, deletion and 1 ms
requirements against the three rivals to the B forecast. Report
SNR and clock limitations. Multiple dates on one instrument remain
a within-instrument exercise. No species or hearing inference.

Selecting projected convergence favors apparent rebounds under
independent timing noise. Before interpreting a win, challenge it
with a selection-matched independent-clock simulation, then try to
reproduce it on separate equipment. A synthetic example can refute
a claim of identification. It cannot establish the true generator.
