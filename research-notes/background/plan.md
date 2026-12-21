# Does an earlier archive mark lead to more usable two-path tests?

Private plan, 20 December 2026. The main [California forecast](https://github.com/DenisSergeevitch/whales2human/pull/279)
and a [follow-up on its dates](../repeat/plan.md) have already been
examined. Every scored pair on those dates used one recorder. A new
date is a useful stress test, even though it may repeat the hardware,
crew or animals. No judgment here changes the main sample or verdict.

The question is whether first-minute activity in the archived
sperm-whale channel enriches the *following* minute for scored pairs
relative to a nearby file on exactly the same recorder. This tests a
prerequisite for finding recipient observations. Both methods might
simply favor a loud, persistent source or the same detection conditions.
There is no evidence here that A is distinct from B as an animal.

## What has and has not been seen

We read the field report, inventory and first-minute timestamp counts,
including the fact that 38 files clear the alignment minimum on dates
outside the first study. We saw the earlier 21 dates and the first
independent summary of 91 more files on those dates. Before this plan
we did not study second-minute outcomes or either waveform in the new
comparison. Archive annotations can be assigned retrospectively from
a whole file. This is a file-selection diagnostic. It is unsuitable as
a real-time forecast from the annotation list.

## Inputs and pairing

Use the pinned [CCES audio, Adrift mark table and methods](https://github.com/GusevV1987/whales2human/blob/61e48c2a396105cdf9ce6df39322a448c32a545c/SOURCES.md#s279a-california-current-audio).
NOAA Southwest Fisheries Science Center collected the [audio](https://doi.org/10.25921/dyh7-sb91).
Simonis et al. describe the equipment, detection and review in
[the survey report](https://doi.org/10.25923/w5xx-jz73), Tables 1–2
and sections 2.2, 3.3 and 4.2. Rankin and collaborators compiled the
[Adrift records](https://github.com/SAEL-SWFSC/Adrift/tree/b2a26508f8e19e3606fb503770e9b51c05ca07d9)
(CC0). Retain only the UTC, Pm and deployment information and keep
all original data outside the repository. NOAA terms remain in force.

Omit pilot deployments 10, 14 and 19. Exclude the union of the
previous pilot and test UTC dates on all drifts, including any file
whose nominal end at 120 seconds touches those dates. Also drop any
file straddling a UTC date in its half-open 120 seconds. A case has at
least 20 distinct Pm millisecond timestamps in [2,58) seconds, which
is the earlier detector's minimum for a time check. Controls have
zero archived Pm marks in [0,60). Negative labels are unavailable.
Never interpret an unmarked interval as verified absence.

In start order per drift, take the nearest unused control on the
same date and drift, between 120 seconds and one hour away by start
time. Break ties toward the earlier file. Do not rematch. Report
unpaired cases and both time directions. Verify identities, headers,
the lack of time overlap within drift, channel-0 PCM duplicates and
the published object fingerprints. If a pair is incomplete, duplicated
or unreadable, omit that pair with a reason, keeping the earliest use.
Display all matched dates and deployments. Drifts 4 and 17 use
recorder 3, drift 12 uses G, and 18 reuses pilot 10's array E.

## Measurement and decision

Reuse the [locked code](https://github.com/GusevV1987/whales2human/commit/651d4bdb6da000fa6e4b4da74685c94671bdd3f0)
for 96 kHz analysis, delay checks, track formation, pre-decision
prefix checks and return verification. Use Table 2 spacings. Add
drift 18 at 4.89 m, the same value as its earlier deployment. No
change to any acoustic threshold. Do not use future Pm marks to
form or score pairs. A file contributes a one if any eligible B at
60–118 s has a valid earlier A and a verified return by 1.5 s.
Otherwise it contributes zero, including a missing return. This
describes the availability of a measurement. A lost return has no
timing error and says nothing about cessation of clicking.

Count case minus control in each match, average within UTC date
across all deployments then equally across dates. Report date,
instrument and file omissions, a paired table, and the exact fraction
at least as large under swapping case and control within every whole
date independently. This reference summarizes sensitivity to the
directions of dates. The assignment was observational. The dates need
not be independent. Use integers or exact fractions to include ties.

Require at least 20 complete matches on 5 dates on 2 distinct
instruments. For a useful filter require an increase of at least
0.10, positive differences after dropping any date and any instrument,
a date-swap fraction ≤ .05, and no paired forecasts when shifting the
second channel by one second. Otherwise drop this filter as a route
to dependable paired sampling in this survey if coverage suffices.
If coverage fails, leave it unresolved. This rule does not reject the
existence of communication.

For diagnosis only, compare the rates of any scored B, an eligible A
and B even without verified follow-up, and paired scores using the
10 m SM3M geometry or the strict echo screen. Repeat after dropping a
match if its *case* fails the first-minute alignment check. Do not
discard cases from the primary comparison using that check. Controls
lack enough timestamps by design.

Separately report the existing [last interval forecast](../repeat/plan.md)
on the new case files alone, including unmatched ones if present.
Keep its original comparison, timing, support and shifted-cue rules.
Require distinct recorder systems for independent coverage. Count
neither matched controls nor other previously seen files toward that
decision. No new model, identification of an animal, or deployment.
