# Will the two-gap test recognize its own response?

21 December 2026 UTC, exploratory control planned after
[the Mediterranean result](https://github.com/DenisSergeevitch/whales2human/pull/421)
and [the endpoint test on another collection](https://github.com/DenisSergeevitch/whales2human/pull/450).
We know those field outcomes. No observation of a whale enters
this new synthetic experiment. We have not measured the following
simulated outcomes.

## Why a real effect might look small

An interval can be the second part of one forecast and the first
part of another. At one issue we ask for a return to schedule. At
the next, the same interval can be asked to move again. We test
whether applying **every** eligible cue dilutes a genuine two-gap
response. A fairer schedule may have fewer opportunities.

## Predictions

Use the [frozen detector and timing code](../locked/README.md)
on two fixed delay paths. Keep its 50 kHz clock, 60 s duration,
20 s calibration, B4 in [20,57) s, 20 ms decision buffer, lag and
preceding-regularity gates. No labels or clocks from field files.
The only controlled variables are two periods, relative start and
the response rule. At a given decision each path uses only earlier
emissions, including a check for an intervening pulse in the decision
buffer. No choice may depend on how much a forecast would gain.

For each of 200 paired trials use a separate seed, 421000 to
421199. Alternate periods (1,010 and 730 ms) and (810 and 860 ms),
100 trials each. Alternate the faster path within each set every
two trials. First pulse times are 100 ms plus an independent
uniform whole-sample phase less than each path's period.
Use NumPy default_rng with those seeds. The baseline repeats the
median of the last three own gaps once available, starting with
the prescribed period. No timing jitter or clock drift.

At and after 20 s, at an eligible turn use the original phase rule
x = 10 ms × sin(2π × (B4 + P − A4) / Q), where P and Q are
the two medians, B is the focal path and A is the earlier one.
Use all moments in the same units. Round the signed shift to
the nearest whole sample. Simulate the following three schedules
with the same initial phases and the same background noise.

- **Independent** uses the baseline without an adjustment.
- **Two gaps** commits P + x and P − x. The intervening mark on
  that path finishes the committed sequence. It cannot initiate
  another response. After that, accept the next eligible cue.
- **First only** uses P + x, with no commitment for the next gap.
  That path can respond again at its next mark. This tests whether
  the method distinguishes an actual return to the old schedule.

## Two views of the same simulation

First use exact event times. Score the published timing comparison
on all eligible issues. Separately, in order on each path, skip any
issue at the immediately following mark after accepting a cue. The
skipped mark cannot reserve anything. Use this **same** rule on
all three schedules and on the detected marks. The latter use their
own earlier detected times. The selection cannot see a future hit
or whether a response was planted.

Next make synthetic stereo pressure samples in memory. Use independent
Gaussian noise (standard deviation .001 on a unit peak scale), a
fresh broadband pulse per event (48 standard-normal samples under
a Hann window, normalized by peak absolute amplitude), amplitudes
.25 and .20 on paths with lags −25 and +1 samples respectively,
identical pulse on both channels with gain .95 on channel 1.
Use a fixed gain per path through the clip. Mix by addition including
near coincidences. Quantize to signed 16-bit units. Rerun the
original wide detector, lag assignment and prefix checks without
giving them the hidden sources. No real audio, playback or saved
waveforms. Report missing marks, unresolved returns and whether
interference changes the verdict. If any cut-prefix assertion
fails, keep that clip as an unresolved failure and disclose it.

## Score and interpretation

Apply the **timing part** of the original test on each simulation.
This does not validate the earlier single-source field controls.
Require ≥8 scores per path across ≥3 of four 10 s blocks, the
fixed .5 ms advantage over the median, last, same-sign, first-only
and opposite-phase forecasts, rotation tail ≤.05, both gaps
improved, missing-case bound positive, and improvements on both
paths, the second sensor, each block omission and the forward
disjoint scan. Unscorable trials count against recovery. Show the
first stage that fails. Report the ordinary timing comparison and
the non-overlapping-response schedule separately.

A diagnostic should recover the two-gap response on ≥90% of
trials and pass on ≤5% of each alternative, separately for both
period sets. Report uncertainty over simulated initial phases
only. We expect that skipping the committed mark will improve
two-gap recovery. Require a gain of at least 10 percentage points
in both period sets with no increase above 5% for the alternatives
before calling it a useful change. Report every outcome whether
or not this expectation holds. Compare the old field clip with
the revised schedule only as an additional sensitivity. No
synthetic result supersedes a prior field verdict or demonstrates
a mechanism in an animal.
