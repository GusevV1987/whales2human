# Does the two-receiver contradiction recur on another date?

Exploratory extension of the [interval model](interval-plan.md).
In the selected 10 August 2018 example the final two pulses were
25.229 and 22.292 ms apart on the two receivers. Conditional on
one direct path and at most .1 ms error per pressure mark, that
requires at least 37.405 m/s from one of three moving endpoints.
Both pulses agreed in both native bands. All 17 marks passed that
check, with none passing the four lower-channel time displacements.
We chose the example after looking at the direct delays. We have
already studied the other files for the earlier forecasts. We have
not compared the two-receiver gap constraint or the native upper
band there. This tests a physical assumption, not whether adding
another voice improves a timing rule.

## Population and controls

Use the existing CCES [original 21 test files](https://github.com/DenisSergeevitch/whales2human/pull/279),
[91 other files](../repeat/results.md) and
[38 new-date case files](../background/results.md).
Exclude the entire 10 August 2018, and the earlier development
files and dates as in those studies. No adding a stronger example
later. Analyze the [18 PASCAL test files](../pascal/record.md)
separately, with their own marked-event and equipment limitations.
Follow the exact input terms and credit in each linked record.
Keep all individual detections, recordings, depths and locations
outside the repository. Pm is a retrospective annotation channel
derived from the source audio. It carries no proof of emitter or species
at the individual pulse level.

Apply the pinned first-minute clock check without refitting in minute
two. Use only passing files. Count consecutive distinct **archived**
second-minute Pm marks from the file, in increasing order, both 0.6 s
or more from the minute and file edges. Both must have exactly one
full accepted 96 kHz direct candidate within ±2 ms, accounting for
the original first-minute offset, and the two candidates must be
different. They need not be consecutive in the raw signal. Never move
to another mark if a check fails. Use the original detector and
the spacings in the associated reports, including 4.89 m for drift
18 and 10 m in PASCAL. No train assignment or future behavior filter.

Take only pairs 20–100 ms apart on channel 0, inclusive, as measured
at 96 kHz. Check both pulses using the new native 22–45 kHz band
and a reference 3–20 kHz band, [as fixed before the pilot](interval-plan.md).
Any failure means abstain, including no later interval on channel 1.
Use the older 96 kHz pulse positions for both times on both channels,
with the signed cross-correlation lag on channel 1. Equal time shifts
of its entire direct series cancel. As a false-match control, rerun
the native waveform check with just the other channel displaced by
−200, −50, +50 and +200 ms. For each shift count how many **same**
pairs pass it, including rejections from the real native check.
Report coverage by UTC date, hardware, deployment and file. Count
overlapping pairs as observations from the same group.

## Test

Primary contradiction if the lower speed bound in the interval
model exceeds 20 m/s at c=1400 m/s and ε=.1 ms per time mark.
Require two dates on at least two recorder systems and zero such
corroborations in every displaced-audio check to call this a repeated
counterexample within a survey. Also show pooled coverage across
surveys but no joint decision. A single constrained pair can refute
this single-direct-path model for that example. If nothing qualifies,
report no evidence, with no interpretation of unmarked minutes.

Compare the 10 and 30 m/s thresholds, change ε to zero, .25, .5
and 1 ms, and bound the delay from reception to response in a
hypothetical direct reply (10 m/s receiver, ε=.1 ms). Recheck the
primary speed threshold using each native lag measurement as a
sensitivity. Preserve all failures. Name the narrowest conditional
claim and an alternative explanation. Do not infer an animal count,
biological latency, bearing or measured motion.
