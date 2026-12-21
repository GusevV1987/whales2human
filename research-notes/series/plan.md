# If another pulse splits a regular interval, does its timing help?

20 December 2026 UTC. Private, exploratory transfer. Our previous
[California forecast](https://github.com/DenisSergeevitch/whales2human/pull/279)
looked at A's recent change when B's last pulse arrived. Here we wait
for an A pulse *inside* a B interval that is still open. BlckLvls and
collaborators proposed that test in [PR 301](https://github.com/DenisSergeevitch/whales2human/pull/301)
on other recordings. We transfer their midpoint prediction and ask
whether tuning the size or sign could change the answer. We do not
use their code or claim the procedures are identical.

## Exposure, samples and source terms

We know #301's published findings, the earlier sensor and phase checks
in [#205](https://github.com/DenisSergeevitch/whales2human/pull/205),
our 2018 results, [the first 2016 transfer](../pascal/record.md) and
the [10 August 2018 signals](../reflection/interval-plan.md). We have
seen the other PASCAL names, file sizes, header examples, UTC markers
and counts used for selection. We have not analyzed the pressure
data of the 191 selected files. No pairing or phase scores on these
files have been examined. No changes to prior forecasts or public PRs.

- NOAA Southwest Fisheries Science Center (2025), [PASCAL 2016 audio](https://doi.org/10.25921/nbme-wn64).
  Use the terms, metadata and researchers in [our previous plan](../pascal/plan.md).
  Keating, Barlow, Griffiths and Moore (2018),
  [BOEM 2018-025](https://www.boem.gov/sites/default/files/environmental-stewardship/Environmental-Studies/Pacific-Region/Studies/BOEM-2018-025.pdf)
  describe a 10 m two-element array. Sperm whale detections were
  annotated but not verified. Use only archival data, no positions.
- Rankin, Burger, Hom-Weaver, Palmer, Sakai and Simonis, [Adrift](https://github.com/SAEL-SWFSC/Adrift/tree/b2a26508f8e19e3606fb503770e9b51c05ca07d9),
  2024, BOEM 2024-047, CC0. Retain Pm times in UTC and station only.
  Keep downloads and individual cases outside Git. [PR 285](https://github.com/DenisSergeevitch/whales2human/pull/285)
  supplies the previous dates and file exclusions.
- NOAA 2018 CCES and Simonis et al. (2020), as [credited before](../background/plan.md),
  used for development and a separate descriptive comparison.

Use [the catalog](inventory.py) of 52,128 public 2016 files in
stations 1–28. SHA-256 of pascal.tsv
`4da646b97155d30686360e3d883e21e318f635b4dc672af032478681013f7abc`.
The initial parser stopped on SM3 files with plus signs and a duplicated
nominal start. We added the documented clock pattern and exclude both
objects at station 21 starting 2016-09-05 06:14:34. Exclude every
#285 input, the entire pilot stations 18, 20, 27, and all of 9, 13
and 25 September. Require ≥20 distinct Pm UTC timestamps in [2,58)
seconds of a file. This is the preceding alignment minimum, chosen
before new audio. The first minute selects, the second evaluates.
Use **all** selected files and no replacement. Verify object generations,
MD5, headers, SHA-256 and raw channel 0 sample digests. Drop duplicate
streams and overlapping intervals on the same station after the first,
prioritizing the 21 earlier files over new ones. Exclude files crossing
UTC midnight. Analyzable files must pass our locked first-minute clock
check. Never use a mark from the second minute to select a forecast.

1. Primary test on the 17 candidate files on six other UTC dates, six
   recorder name prefixes.
2. Separate reproducibility challenge on 174 new files sharing 15
   earlier UTC dates. A different file is not a new encounter.
3. Separate exploratory checks on the 137 CCES files from the
   [physical diagnostic](../reflection/survey-plan.md), and on the
   earlier 18 PASCAL test files. All of 10 August 2018 and original
   PASCAL pilots are for development only. No pooling into the primary
   result. Keep each whole date together. Also report by station and
   filename recorder prefix, including limits of this grouping.
4. As an independent measurement check, apply the already fixed
   [two-receiver interval test](../reflection/survey-plan.md) separately
   to sets 1 and 2. This check has its own assignment and decision rules
   and cannot qualify or disqualify midpoint forecasts. If a case uses
   an estimated response-delay ceiling, include motion of the responding
   source during the latency as specified in the motion note.

## Decision and forecast

Use the [frozen 2018 pressure detector](https://github.com/GusevV1987/whales2human/commit/651d4bdb6da000fa6e4b4da74685c94671bdd3f0)
and [PASCAL reader](../pascal/replay.py), resampling to 96 kHz. Original
spacings and delay screens unchanged. A path is built forward in time
by intersensor lag and polarity. It is not an animal. Keep earlier
ambiguous detections and possible echoes as reasons to abstain.

- At B's fourth or subsequent pulse in [60,118) seconds, take its
  latest three gaps. Require all in 350–1200 ms and within 12% of
  their median P. The first and last samples of every scored interval
  must fit, with a 20 ms tail for measurement. Set that B pulse at 0.
- Use the first three quarters of P, inclusive. Require exactly one
  eligible other path pulse A between P/4 and 3P/4 inclusive, time a.
  The latest four pulses on its path, **including that cue**, must
  have the same stability by their own period. Require the original
  paired separation tests on the two four-pulse histories, using the
  2018 moving-copy guard. Do not accept an intervening near-lag
  competitor. Repeat with the stricter moving-copy test as a diagnostic.
- Measure up to 3P/4, allow another 50 ms, then forecast B's next
  arrival. A later-than-midpoint cue predicts a later B return.
  Compare P to P + 0.10(a − P/2). Rebuild the candidate set with
  raw future samples withheld at issue. Compare to the simultaneous
  second channel using the same pulses. No adaptation from outcomes.
- For B, stop at the first acceptable or disputed lag-compatible
  mark. If B was back or an earlier ambiguous match occurred by
  3P/4, abstain. If it appears during the 50 ms buffer, count as
  early. Verify a clear return only through min(1.5P, 1.5 seconds).
  The absolute cap follows the detector's natural path expiry.
  Track switching, a competing weaker mark and no follow-up remain
  unresolved. Never use an absence as a zero interval. Do not score
  any forecast whose last-gap comparison is already past at issue.

## What could defeat it?

Two rhythms drifting independently, moving recorders, changing
detection and one source on different paths all compete. Test these
without selecting a rule after seeing which comparison wins.

- Report MAE in ms and wins, ties, losses. Average within UTC date
  then equally across scored dates. Include sparse groups. Compare
  P with the fixed adjustment, the opposite sign, B's last gap L,
  penultimate gap, the mean of P and L, L plus the same correction
  and an anticipated-A correction using the preceding A arrival plus
  the average of its preceding two intervals in place of a. Also
  show an innovation based on measured minus anticipated a. Any
  comparator that predicts the past is floored at issue for scoring.
- Report each date's deletion, recorder and station omissions,
  chronological earliest and latest disjoint subsets of the nine
  pulses in a case, and bounds on missing-case savings (absolute
  adjustment size, excluding returns already early). Resample whole
  dates 9,999 times, seed 301, showing 2.5th and 97.5th percentiles.
  Rotate phase offsets within each ordered pair of paths in a file
  for 9,999 replicates, independent RNG seeded 301, zero allowed.
  Include all singleton groups unchanged and report movable support.
  Use an add-one upper fraction, ties within 10⁻¹⁰ ms.
- Require at least five dates with ten scores each, two recorder
  prefixes and both signs. A timing lead needs ≥0.5 ms saved on
  both channels, lower error than repetition, middle, penultimate,
  anticipated and reversed controls, positive after every date and
  instrument omission, positive bootstrap lower bound and upper
  rotation fraction ≤.05 with at least 20 movable cases. Also
  require a successful two-clock simulation and no qualifying
  pairs from a single-path delayed-copy simulation or moving just
  one channel by one second. At adequate support a miss retires
  the rule for this sample. Otherwise the timing decision remains
  inconclusive.
- **Weight bound.** For both P and L, check whether *any* common
  coefficient, of either sign, times (a − P/2) could improve every
  scored day. Use one-sided derivatives of total absolute saving
  at zero, counting exact matches as losses for a nonzero change.
  Bound best date-equal saving by the maximum over all exact-fit
  breakpoints, including zero. Include even invalid past times
  in the unconstrained line search to bound that linear family.
  This comparison is diagnostic, never a fitted forecast.

All positives remain conditional on detectable returns. Physical
hearing, species, echo assignment and biological independence need
other measurements. A shifted cue could already follow the start of
an unseen signal. No playback, animal contact or interpretation as
a message is implied.
