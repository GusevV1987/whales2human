# How to make the decision without the return

These details implement the [fixed rules](plan.md) before observing
the new phase scores. They are a transfer of a forecast on another
detector. They do not reproduce the Hawaiian or Norwegian measurements.

Use forward labels from the detector in [#279](https://github.com/DenisSergeevitch/whales2human/pull/279).
The order of all calculations is the first recorded channel's time.
At every mark with a label, keep only that label's previous three
marks plus this one. Require the three intervals individually
350–1200 ms and within 12% of their median. Use the most recent
three intervals without searching older marks. Use the detector's
exact label and lag convention on both original and displaced audio.

Keep all comparisons in integer samples until computing losses and
multipliers. A qualifying B ends in [60,118) s on channel 0. Require
enough coverage for the whole return window and margin. A qualifying
A ends in the closed interval [P/4,3P/4] after B and must have a
different label and pass the stated delay, echo and acoustic checks.
Count only candidates with no weak or extra near-lag arrival between
the two most recent A pulses, using the earlier pulse's lag. Require
exactly one candidate after all filters. A more conservative check
also rejects any weak or competing near-lag arrival in any of the
three earlier gaps of either history. This is a separate diagnostic.

The cutoff for usable observations is 3P/4. The decision is 50 ms
later. All comparisons to potentially fractional bounds use integer
cross-multiplication. Refuse an anchor if repeating its last gap
would already predict the past at that decision. For each eligible
B use the first mark, including weak or ambiguous marks, in its lag
window from the anchor forward. Proximity is 4% of the nominal time
for sound to cross the sensors at 1500 m/s, ignoring polarity for
vetoes. A mark by the cutoff (inclusive) cancels the forecast. A mark
during the next 50 ms, or arriving on channel 1 by the decision while
slightly later on channel 0, is early for scoring. On channel 1 apply
the formula to those same selected pulses and floor predictions at
the common issue instant relative to its own anchor. No substitution
for a miss. The processing delay does not establish reception.

For each issued forecast use a second read stopping at the native
sample before issue to rebuild the inputs and require the same label
pair, anchor and source pulse indices and lags. No real target times
are required to rebuild those inputs. The 50 ms buffer is longer than
the detector's look-ahead. Withhold the outcome report if a mismatch
is unresolved. The displaced control advances the lower channel
one second and truncates the other channel to the same length,
without wrapping.

## Simulations

Before the new natural data, use the already reviewed generators
from the California test, seeds 3010–3029 on 4.82, 4.88, 4.89, 5.03,
9.1, 9.9 and 10 m. Score the 12-second numerical trials with B in
[1,10) seconds. Require each spacing to recover a score on at least
12 of 20 wider mixtures (570 and 450 ms) and at least one of the
closer ones (570 and 550 ms). No issued opportunities are allowed
in the solo, constant echo, filtered copy with 16 ms delay change
and filtered moving copy with that change plus jitter. Report keys,
total issues and recovered files. These are simultaneous challenges
at each spacing. Reusing the random seeds does not add observations.
Do not loosen any threshold to obtain a favorable timing result.
