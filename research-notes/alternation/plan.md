# When does taking turns beat two clocks?

21 December 2026 UTC. Post-score exploration on the Mediterranean
audio from [T02 / #421](https://github.com/DenisSergeevitch/whales2human/pull/421).
See the [original source and credits](../bombyx/plan.md), [thresholds](../bombyx/decisions.md),
and the [challenge involving a possible extra pulse](../bombyx/challenge.md).
A classification control just showed that guessing the **previous**
path of a pulse was usually wrong on this clip. Guessing the other
one therefore looks promising. We know that outcome. The question
here is whether it could outperform clocks that run on their own.

## What is predicted

At each detected peak plus 20 ms, forecast that the next assigned
peak will come from the other direction. Keep the wide certified
unsaturated marks in the second file, no search for a better path.
Always label sensor lags as acoustic paths. No hearing, identity or
caller claim. Use two separate sections, 20–40 s and 40–60 s.
These are two windows of **one** example. Use consecutive assigned
marks strictly inside each half-open block as the raw ordered pairs.
For prospective accuracy exclude the last mark, and abstain when
the next mark was already on either sensor by the decision,
including its boundary. Use calibration histories to start the
clocks. Freeze the comparison here before calculating any new
alternative. Record all cases, abstentions and the number meeting
an earlier completed-duration restriction (both preceding and
following same-path gaps between 0.25 and 1.4 s) as a descriptive
sensitivity only. Do not use any continuation for the decision.

## Competitors

1. Guess the path with the **earliest projected next arrival**
   using each path's last interval. Separately use the median of
   three recent intervals, and the median of all calibration gaps.
   If a clock is already past the issue point, advance by whole
   periods to the first time strictly after it. Compare a clock
   that instead predicts any overdue source immediately. Score a
   tie as half a hit. Give both block scores and scores on
   disagreements. A shape or identity analysis is not a comparator.
2. Exact phase comparison. Treat each block as a 1,000,000-sample
   circle to preserve both paths' within-block gaps including one
   artificial seam per path. Keep the negative-lag train fixed.
   Translate the near-zero train by every possible integer offset
   on the 50 kHz grid, assigning exact-time ties to negative first.
   The statistic is the number of switches in the circularly
   ordered sequence, including the seam. Report the fraction that
   matches or exceeds the recorded switch count. Count shifts,
   not individual peak pairs, and include identity. Give every
   combinatorial count with no independence p-value.
3. Repeat the full phase sweep with **only** relative phases where
   each opposing pair of marks stays more than 15 ms apart on the
   circle, the radius of the peak picker. A single such phase
   cannot establish a pattern. Report any original separation that
   violates this restriction, especially around the virtual seam.
   A separate linear reading omits the seam in the score. Also
   report the maximum/minimum and the union of feasible switch
   counts. Combine blocks only by the exact product of the two
   sets of shifts. Use the total number of switches as the pooled
   comparison. This is a test of relative alignment on the known
   trains. It cannot undo merging or missing pulses.
4. Challenge the measurement using the channel-1-detected sequence
   and the single suggested competing mark at 26.45350 s, lag zero.
   Distinguish raw patterns from usable forecasts when one future
   event is already within the buffer. The short separation in this
   intervention violates the exclusion radius by design. Do not
   apply that conditional null to a block violating its premise.

A lead here would require ≥20 time-order opportunities per block,
alternation beating each independent clock by ≥5 percentage points
in both blocks, fewer than or equal to 5% of phases at least as
alternating both with and without the detector constraint in each
block, and the same conclusion on sensor reversal. A failure
rejects this simple timing reading on the clip. Unknown phase
distributions, environmental rhythm, detection artifacts and
movement still preclude biological inference. A new recording
would be required even after a pass.
