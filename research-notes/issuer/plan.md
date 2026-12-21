# Does the caller's role matter after matching the time of the cue?

21 December 2026 UTC. Exploratory check of
[Takexito's #548](https://github.com/DenisSergeevitch/whales2human/pull/548).
We have seen the reported excess after a wearer onset, the
other-onset coefficient and the post hoc pulse-interval checks.
We have not counted the matched alternatives below. The original
tag days and annotated roles have already been used many times.
See also [#493](https://github.com/DenisSergeevitch/whales2human/pull/493)
and [#465](https://github.com/DenisSergeevitch/whales2human/pull/465).
The question here concerns comparisons that can actually exchange
a recent wearer onset with a recent third-voice onset.

## Prediction

At a candidate restart time t of a local nonwearer role B, use
the second ending a quarter second earlier, (t−1.25,t−0.25].
Among histories with one onset from a different role, predict
that B is more likely to start when the onset is the wearer's.
The strongest alternative is an active bout increasing everyone's
start rate. An opportunity for a third voice to call can depend
on the recording, on which other roles were labeled and on how
long the conversation has been going.

Rebuild the [original cohort](https://github.com/Takexito/whales2human/blob/36fade3cb71c2c0f436b6e0739323cee3e2998b8/experiments/join-cycle-plan.md)
using the [S19A table](../../SOURCES.md#s19a-retagged-deployment)
and [S01 dates](../../SOURCES.md#s01-dominica-dialogues).
Use exact tag times, original clusters, local voice keys, endpoint
and flag conventions. Require 1,774 intervals, 1,617 starts,
275 wearer-cued starts and an equal-time expectation rounding to
156.35 in the original one-second window. Explain any mismatch
before proceeding. Use the review correction censoring flagged
targets for the new primary, with the original exclusion as a
sensitivity. All other exclusions remain unchanged. A completed
annotation may still influence role labels, duplicate status and
whether a pause can be observed at all.

## Comparison

At an observed B start, collect alternative pauses with at least
the same elapsed duration since their own ending. Each alternative
is evaluated at that same elapsed duration on its own clock.
Include the observation itself. Keep a contrast only if both
possible source types remain. In every comparison use unflagged
onsets only, ignore B's own rows and require exactly one other
onset in the specified second, including on the event row.
Use the role attached to the interval being evaluated as B.
Never use future duration or eventual click count as a cue.

Count what remains in the following nested screens. Keep these
as support diagnostics even if the main comparison fails.

1. Same tag, any eligible pause.
2. Also same recording and same local B role.
3. Also same pre-existing activity cluster.
4. Also same cue-age half, with ages [0.25,0.75) and [0.75,1.25).
5. **Primary.** Also require both a wearer and at least one
   nonwearer other than B to have started in (t−60,t−1.25]
   on this recording and cluster in each history. This ensures
   both kinds of competitor were marked before the cue window.

For each informative set of n pauses with w wearer cues, the
comparison assigns 1/n to each. The alternative puts weight
1.5 on a wearer cue and 1 on a nonwearer cue, then normalizes
within that same set. Compare also with 2/3 in place of 1.5.
Count observed wearer starts against sum(w/n). Report conditional
log score gain per start and by equal date, the date breakdown,
and the most adverse leave-one-date-out gain. A null set with
no source variation can gain nothing whatever from a weight
on this bit alone. For a stronger falsifier, give the single
weight both signs and any magnitude. The saving derivative in
log weight at zero is observed minus expected. It decreases
with log weight. Opposite signs on two dates preclude strict
improvement on every date for any one common weight.

Require 40 informative starts, at least four dates each with
five or more, and at least ten observed starts of each type.
Otherwise this comparison is inconclusive. With support require
a gain over uniform and reverse by both averages and positive
gain over uniform on every date with at least five comparisons.
Failing any of these tests retires this fixed weight. Never use
a larger screen to replace the primary. A pass is a lead for
testing independently known callers only. Sets share pauses and
activity. No independent-trial p-value or evidence of perception
is claimed.

## Before interpreting field scores

Check exact ties, cutoff membership, intervals censored at
the event, zero signal when every source is the same, a planted
1.5 ratio and an exchange of the two source names. Then rerun
at zero and half a second of lead, with the same one-second cue
window and corresponding shifted history edges. Report whether
earlier decisions or exclusions change the support verdict.
