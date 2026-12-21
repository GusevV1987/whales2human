# Does a projected clash change just one beat?

**20 December 2026 UTC.** Local plan before opening the sound.
A new recording for this notebook. Only the paperwork and file
headers have been checked. We know that simple avoidance lost in
[Hawaii](https://github.com/DenisSergeevitch/whales2human/pull/205)
and a single forecast of an order change failed in
[California](../cross/plan.md). This example uses different acquisition
equipment and a different ocean region. A single demonstration is an
opportunity to disprove a rule, not an independent population sample.

## Mechanism and alternatives

If A and B have internal clocks, B could nudge its very next pulse
away from a predicted A pulse and then pay back the time on its
following interval. This predicts a signed shift on B5 and the
opposite shift on the gap B5 to B6. In contrast, a clock reset lasts
into B6, a permanent rate change doubles the displacement by B6,
and two uncoupled clocks need neither shift. A first-click gain
without the correction on the next interval misses this question.
We freeze *both* guesses before B5. The two intervals' errors share
a central timestamp. Treat them as one observation and test whether
simple peak jitter can manufacture this pattern.

## Source M-BOM

M. Poupard, M. Ferrari, P. Best and H. Glotin, 2022,
[Passive acoustic monitoring of sperm whales and anthropogenic noise using stereophonic recordings in the Mediterranean Sea, North West Pelagos Sanctuary](https://doi.org/10.1038/s41598-022-05917-1),
Scientific Reports 12, 2007. BOMBYX team recordings and annotation.
See [equipment and manual track review](https://pmc.ncbi.nlm.nih.gov/articles/PMC8821711/)
and [supplement, p. 2](https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-022-05917-1/MediaObjects/41598_2022_5917_MOESM3_ESM.pdf)
(SHA-256 0c6e6b8fc809540c980573bfeec132754ac637360c231ce7faeb12335d0911f2).
The authors describe [example 1](https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-022-05917-1/MediaObjects/41598_2022_5917_MOESM1_ESM.wav)
as one individual and [example 2](https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-022-05917-1/MediaObjects/41598_2022_5917_MOESM2_ESM.wav)
as two. The article is CC BY 4.0. No separate audio terms found.
Do not redistribute the files. Retrieve original WAVs anonymously
and pin by whole-file hash. The headers give stereo 50 kHz PCM16
and about 60 seconds each. No click labels, UTC or date in the
supplement. No animal contact, playback or site information needed.

Hydrophone spacing 1.83 m, nominal depth 25 m. The western sensor
had problems on some sessions. Test both channels. The paper uses
arrival delays to assign tracks. Our delay groups can therefore
check reproducibility with another method. They cannot independently
prove the authors' count, identity, position or acoustic access. No
species attribution of an individual peak follows from the caption.

## Assignment before scoring

The first 20 seconds in each clip are the only calibration data.
Lock the detector and its numerical criteria before the remaining
samples are examined. Identify impulsive sounds from frequency,
strength, and the relative time delays between channels. Use solely
acoustic information up to the decision time for assignment. Do not
use regular gaps, anti-phase structure or proximity to an anticipated
time to select the next click. Seek two separated, persistent delays
in the second clip and just one in the first. Require each delay
mode to contribute at least eight distinct calibration impulses and
appear in three 5 s blocks. Require their centers to differ by
≥0.15 ms. A credible split in the single-whale control bars a
positive reading. A missing mode, clipped or inactive channel,
ambiguous arrival, near copy or insufficient coverage can produce
an abstention. Show delays on shifted-channel and single-path
controls as well as the original samples. Have a second analyst,
blind to the captions and predictions, independently recover the
number and locations of acoustic tracks. If no pair is measurable,
preserve the failed gate and document the obstruction.

## Forecast

Use channel 0 arrival times from the locked rule. At 20 ms after B4
for each of the two directions, take the four most recent B marks
and the most recent four A marks ending no later than B4. Keep
anchors at 20–57 seconds. No mark younger than the decision is
available for selecting histories. Require all three intervals on
each path in [0.25,1.4] s within 20% of their respective medians,
and A4 no more than one A median before B4. Reject an intervening
mark on either path within the 20 ms buffer. Require that both
paths saw a distinct earlier arrival, including on the second
channel, with A4 at least 5 ms before B4. Retain the first two
subsequent B detections without matching them to a predicted time.
If the first interval exceeds 1.5 s or either of the next two gaps
is below 0.15 s or above 1.5 s, count an unresolved forecast and
never try a later mark. Include all forecasts in the flow.

Let P and Q be the B and A medians, in seconds. Predict B5 at
B4 + P + x and B6 at B4 + 2P, where

    x = 0.010 sin(2π (B4 + P − A4) / Q).

A B pulse projected slightly after an A pulse should move later.
One projected just before A should move earlier. No estimated
coefficient, lag, threshold or phase. Compare errors on the two
successive intervals, using their mean absolute error. Own-median
predicts (P,P), own-last repeats B's last gap twice, sustained
shift uses (P+x,P+x), reset uses (P+x,P), and reversed uses
(P−x,P+x). Report B5 and B6 absolute times separately as a check.
B6 absolute error must tie own-median by construction. Check the
other sensor using the same marked events on its clock. Preserve
prior movement of the two clocks by replacing each A phase with
a circular displacement of its sequence within the same B direction.
Report the exact fraction of all two-direction displacement choices
that tie or improve on the observed result, including identity.

## What would survive?

A single-clip screen needs at least eight scored forecasts in each
direction, contributing across at least three of [20,30), [30,40),
[40,50), [50,57) seconds. Weight the two directions equally. Without
this support remain inconclusive. With support, retire this paired
interval forecast if it fails to save at least 0.5 ms over *each*
comparator, if either individual interval is no better than median,
or if the displacement fraction exceeds .05. A provisional lead must
also beat median in each direction, on channel 1, on omission of
each block, and in a chronological scan that never reuses any
history or return pulse. Count unresolved forecasts at full cost of
the maximum possible loss relative to the median (|x|) in a further
lower bound. Require it to remain positive. Report controls without
replacing the primary result. No result on this one clip can show a
whale was responding or establish a general gain.

A timing difference of the two even if robust could be unrelated
clock drift, one animal and a reflection, structured interference
or selection by the detector. A complete turnaround requires a
different date with separately localized whales and an independent
measure of emissions or movement.
