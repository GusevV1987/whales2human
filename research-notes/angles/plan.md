# Three questions about instability

21 December 2026 UTC. Private exploratory extension. We are looking
for something a point forecast can miss. An earlier source may warn
of a change without saying which way the recipient's next interval
goes. Does it predict a **break**, the **size of a change between
two future gaps**, or **which source changes first**?

These questions differ from forecasting an empty detection window
in [PR 241](https://github.com/DenisSergeevitch/whales2human/pull/241),
overall coda regularity in [PR 264](https://github.com/DenisSergeevitch/whales2human/pull/264)
and the signed rhythm difference in [PR 271](https://github.com/DenisSergeevitch/whales2human/pull/271).
We will preserve the [BOMBYX](../bombyx/plan.md) two-gap comparison
as a fourth, separate transfer diagnostic. None is a translation.

## What we know and what we will freeze

We have extensively processed these recordings including single
interval outcomes in [California](https://github.com/DenisSergeevitch/whales2human/pull/279),
the [other files from those dates](../repeat/results.md), pressure
levels, the [converging clock test](../cross/second-plan.md), the
[2016 sample](../pascal/record.md), additional
[2016 windows](../series/plan.md), and [BOMBYX](https://github.com/DenisSergeevitch/whales2human/pull/421).
The new three forecasts have not been computed. There is no claim
of fresh field evidence. Scores may reflect signal selection, an
echo or shared movement. A recorder mark isn't a known transmission
and can never demonstrate a particular receiver heard it.

The primary test reuses the 137 NOAA SWFSC CCES files from the
[level study](../beam/plan.md), excluding the entire 10 August day.
Transfer descriptions keep all three NOAA PASCAL groups separate
(17 original, 17 other-date, 162 same-date files). Use the same
permissions, source versions, credits and exclusions as the
[prior surveys](../series/plan.md). Adrift Pm markers support an
alignment screen only. Do not exclude a file because of its later
score. Withhold every nonaligned file. Track 4 and 17 in CCES as
one recorder, not two. No audio or coordinates in Git.

The fifth group is the one second BOMBYX WAV discussed in
[the earlier test](../bombyx/plan.md), one example only. Keep the
wide original peaks and saturation rule frozen in public commit
`74a816a5ab58989705cf8c7de4f4c90315479b3a`. Use original channel 0
labels at both channels, 20–57 s anchors, the same fixed centers.
No intervention on the competing peak. The equipment, detector and
clock differ from the Pacific groups. No date assigned.

## What is visible at issue

Pacific arrivals use only the [original detector](https://github.com/GusevV1987/whales2human/commit/651d4bdb6da000fa6e4b4da74685c94671bdd3f0)
and fixed four- and five-mark histories, **including** its unresolved
cases. Use every paired question whether or not #279 found a return.
Rerun on a prefix cut in native audio at B4 + 20 ms to verify every
issued history with no later samples. Exclude if there is a later
mark near either active lag already in the buffer, if A's latest
mark is not earlier on both sensors, or if either source's last
gap repeated would arrive by issue. For BOMBYX require four B and
five A distinct marks through B4. Use the same 20 ms lower limit on
the lead, upper limit of the median of A's three older gaps and
the same regularity restrictions (0.35 to 1.30 s, within 20% of
median on the three B and three older A gaps, newest A within the
same absolute bounds). Apply the available-prefix buffer veto from
[these notes](../bombyx/decisions.md). An event recognized only
later inside the buffer makes the corresponding outcome unresolved.

Take the first new marked arrival of A, and the first two of B
independent of any prediction. On Pacific tracks require next
event on the same running label within 1.5 s of its predecessor
and across-channel sign preserved. Reject any intervening rival
or incomplete mark within the original 0.04 nominal lag tolerance,
without skipping to a nicer return. For B's second return reanchor
that tolerance on B5. On BOMBYX take the next confirmed peak of the
same role. All three potential returns must have gaps 0.15–1.5 s,
individually, and be after issue on both sensors. A missing return
only removes the endpoints it actually prevents scoring. Never
treat an unobserved mark as silence or evidence of a break.

## Predictions and alternatives

Time in seconds on channel 0. Denote A's four preceding gaps by
a1 to a4, B's three by b1 to b3. Define discrepancy
D(u,v) = |u−v| / max(u,v). Define

    z = clip((D(a4,a3) − D(a3,a2)) / .10, −1, 1).

Larger z means A has become less predictable compared with its
own latest change. Noise gives the same sign regardless of the
direction of acceleration. The prediction is **more** disruption
on B. Every observation has these three locked endpoints.

1. Break Y = 1 when D(B5−B4,b3) ≥ .10. A sudden change in A
   raises the log odds of a break by 0.25 z. Score log loss.
2. Variability V = D(B6−B5,B5−B4). Forecast a larger difference
   between B's next two gaps by adding 0.015 z to the comparison.
   Score squared error. Keep unconstrained forecasts for the exact
   slope check. Also report clipping forecasts to [0,1].
3. Among pairs in which at least one of the two next intervals
   breaks the respective last gap by D ≥ .10, forecast whether B
   breaks first. If only B changes the label is 1, only A is 0.
   If both change, earlier new arrival wins, abstain if separation
   <20 ms or order differs between sensors. Forecast at issue and
   explicitly condition the score on this later contest occurring.
   Compare to the unconditional four-way counts of neither, both,
   A only and B only. Add 0.25 z to the log odds. The rival is
   momentum in A itself, in which case the opposite sign may win.

For each endpoint, make an own-history estimate from training rows
on **other CCES dates**. Use the 31 nearest neighbors in unweighted
L1 distance on (b1,b2,b3), each in seconds. A second estimate, the
shared comparison, uses the same distance plus the mean of a1–a3,
D(a3,a2), and the B4−A5 lead. For the leadership contest also include
a4 and the signed difference of independent last-gap projections in
the shared distance. Equal distances use increasing (date, filename,
anchor). For binary events use (ones+1)/(n+2). For variability use
their mean. With fewer than 31 neighbors abstain. All non-CCES tests
train only on the full CCES pool for the same endpoint. No held-out
label, offset search or within-group normalization enters training.
Add the stated cue to the shared forecast, compare to own, shared,
opposite and substituting D(b3,b2) − D(b2,b1) on the same scale.
For leadership also compare to predicting the projected earlier
arrival with probability .60, ties .50. Test both sensors with
their own intervals and the original membership.

The year, recorder and phase of the shared situation could dominate.
On each date show gains and the score saved per unit weight at zero,
mean of z(Y−p) for binary endpoints or 2z(V−p) otherwise.
A nonpositive derivative blocks **all** positive common strengths
from improving that date under the corresponding unbounded update
and loss. A nonnegative one blocks all negative strengths. A positive
derivative is only a necessary check for the finite step.

## What we will accept

Report every exclusion and weight each UTC date equally within a
set. A scored endpoint needs four dates with ≥15 cases each and
both levels on at least four dates for a binary contest. Otherwise
inconclusive. No combining cohorts to improve support. With support
retire the specified forecast unless it beats each comparator on the
date-equal mean, saves ≥1% of the shared loss and helps against shared
on every supported date. To advance a candidate it must also beat
shared on channel 1, on dropping each date, in a greedy disjoint
scan using all histories and target marks, and on the stricter
moving-echo comparison. For each endpoint use 4,999 independent
circular shifts of z within file and ordered paths, only groups with
≥2 rows, add-one tail ≤.05/3 for the three parallel questions.
Require ≥50 movable rows on ≥4 dates. Keep a failed case visible.
Unconfirmed movement or identity keeps even a win exploratory.
An angle that predicts only detection quality stays a detector result.
Replace missing labels by the most damaging allowable outcome as a
bound when the missing-data rate permits. No redefinition after scores.

The separate two-gap timing diagnostic applies the formula of
[#421](https://github.com/DenisSergeevitch/whales2human/pull/421)
to these same histories with A's latest three gaps. Show the
phase-correction score, median, last and hindsight floor. This is
descriptive and cannot decide or rescue any of the three questions.
