# Does B get louder one pulse before a predicted clash?

Private exploratory test, 20 December 2026. What if another source's
rhythm forecasts a change in **level** even when it does little for
timing? We predict a slightly louder B pulse when the *following* B
pulse is projected to fall close to A. By measuring one pulse early,
we can challenge the obvious alternative that coincident waveforms
simply add at the recorder.

## Prior exposure and credits

We have seen the [California prediction](https://github.com/DenisSergeevitch/whales2human/pull/279),
the [additional timing results](../repeat/results.md), the
[first Pacific transfer](../pascal/record.md), the 2016
[second sample selection](../series/plan.md), some forecasts from a
different midpoint test, and the direct timing and native frequency
checks in the [interval study](../reflection/survey-plan.md).
The pressure data have been processed for detection. Peak strength
enters the detector. We have not scored this forecast of future level.
This is reanalysis. The direction is an unverified idea, not evidence
of deliberate signaling.

The [Mauritius test](https://github.com/DenisSergeevitch/whales2human/pull/195)
used the other track's past intensity. The [Hawaii test](https://github.com/DenisSergeevitch/whales2human/pull/205)
predicted a timing correction near another pulse. This study uses a
different cue–outcome combination. Use the NOAA field reports, equipment,
licenses, exact hashes and transformations in the [2018 plan](../background/plan.md)
and [2016 plan](../pascal/plan.md). No recordings, positions or raw
sensor measurements redistributed. Field observers identified events,
not these two putative animals. Older PASCAL species labels were
unverified. Nothing here measures source level at the animal or what
a whale heard.

## Selection and projection, before target levels

1. Use the [original #279 detector and timing rule](https://github.com/GusevV1987/whales2human/commit/651d4bdb6da000fa6e4b4da74685c94671bdd3f0).
   Primary CCES sample is the 137 earlier nondevelopment recordings,
   excluding all of August 10. Keep the 18 older 2016 files and
   the other 17 and 162 PASCAL files separate. Require a passed
   first-minute clock check. No tuning on a low-coverage group.
   Whole UTC dates, no new independent animals implied. Exclude the
   old September 24 midnight-crossing file as in [the boundary note](../series/midnight.md).
2. At B's fourth or later pulse plus 20 ms, take the most recent A
   path and B history exactly as in the paired question (five A,
   four B). Use only samples through that decision. B's period L
   is its last gap, A's period P the median of its three most
   recent gaps. In first-channel time, project B at L and 2L after
   its anchor. Project A every P after its last mark. Abstain if
   the first projected A is already at or before the decision,
   or if the second projected B cannot fit with a 200 ms margin.
3. Let D1 and D2 be the absolute differences from B's two projected
   times to their respective nearest projected A, measured in ms.
   Require D1 ≥ 100. **Near** if D2 ≤ 50, **far** if D2 ≥ 150.
   Ignore the middle. No observed later mark enters this choice,
   especially not whether the two arrivals actually coincided.
4. Keep the first compatible B return by 1.5 s with the original
   echo, delay, ambiguity, early and missing-return rules. Preserve
   unresolved opportunities. Do not interpret absence or compare
   incomplete windows. This is an error score conditional on a
   measurable pulse.

## Level, scores and reasons to reject the idea

Use the original native sample clock of each file. Use a third-order
causal Butterworth bandpass (22–45 kHz), with at least 1 s of earlier
signal to initialize. Measure 10 log10 of mean squared signal in
[−0.5,+1) ms around the nearest sample to each B pulse. Use the
estimated lower-sensor lag to repeat on channel 1. The detector used
3–20 kHz. Frequency bands still share sound and noise. Keep weak
nonzero readings, flag clipping on either channel (absolute sample
≥ .999) and separately report results excluding clipping. Omit
exact zero energy with a count. A gain change or a turn could affect
both sensors. No conversion to absolute sound level.

Forecast the next measured B level in the near group as its most
recent level **plus 1 dB**. Compare absolute error against repeating
that level, subtracting 1 dB, B's four-pulse median and the last
level plus half its change from the penultimate. Report the gain
from applying +1 dB in the far group as a placebo. Compare like
dates with ≥5 scores in each group. Weight dates equally and scores
equally within date. Show sparse dates separately. Never treat
overlapping windows as independent trials. Keep exact counts.

Require at least three such dates on two recorder systems for
transfer, or at least three on one system for a narrower
within-instrument check. Below that leave the question inconclusive.
With support, reject the rule on that sample if it saves under 0.1
dB on either channel, fails to beat every other near forecast on
the primary channel, fails to beat the far-placebo saving, or the
sign reverses after dropping one date. Leave a signal unconfirmed
unless the controls below also hold. These are sensitivity limits
for a detector experiment, not hearing thresholds.

- Repeat on 3–20 kHz and a 10 ms *earlier* noise window in the high
  band. A noise-window gain as large as the pulse gain undermines
  the interpretation. Check signal strength at least 6 dB above the
  earlier window on both preceding and outcome pulses.
- Exclude a case if another full or partially matched high-energy
  peak was within 20 ms of either measured B pulse. Also test the
  original stricter echo guard. Alternate greedy chronological
  and reverse-order disjoint sets using all ten marks. Keep the
  same qualifying dates and report loss of support.
- Compute date-equal gain on all near trials and its lower bound
  conditional on a missing return using −1 dB for each unresolved
  case. Report per-device and file omissions. As a nonparametric
  diagnostic compute the median within each date of B's level
  change. If any is nonpositive, no positive constant level
  increment can strictly lower absolute error on every such date
  (use the exact right derivative in case of ties).
- Use generated noise and isolated short pulses with known amplitude
  changes to check signs, bounds and units. Mix an interfering pulse
  at the forecast clash and show how scoring that pulse could
  manufacture an increase. Check the actual one-pulse-early window
  does not change under that future addition. Preserve failed
  versions. No playback or publication.
