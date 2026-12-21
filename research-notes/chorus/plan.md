# If two companions feed in step, does a third whale join them?

Exploratory private test. The target is a marked start of a terminal
echolocation buzz in the next minute. Two companions with the same
number of marked minutes can have their starts bunched together in
time or spread apart. We predict that when their occupied minutes
overlap more than expected from their individual activity, a third
whale will be more likely to start. An alternative is that the three
animals share prey and dive stage. Another is a timekeeping artifact.
Overlap of minute bins never establishes simultaneous clicks.

This question came after the earlier timing results. We have seen
the data used in the [four-pair analysis](../recency/plan.md), the
[earlier trio](../foraging/plan.md), the [one-morning comparison](../norway.md),
and activity summaries in others' work including
[#95](https://github.com/DenisSergeevitch/whales2human/pull/95),
[#199](https://github.com/DenisSergeevitch/whales2human/pull/199),
[#333](https://github.com/DenisSergeevitch/whales2human/pull/333)
and [#372](https://github.com/DenisSergeevitch/whales2human/pull/372).
We know the fixed four-minute update recently failed on the older
day. We have not evaluated this interaction. No new replication
or claim of novelty across the literature is intended.

## Why the interaction is different

At each decision t choose the latest ten complete minutes from each
of two companions A and C ending at least 60 seconds before t. Respect
the fractional clock offsets. In each history replace every 0/1
buzz indicator by its difference from its *own* ten-minute mean.
Form J as the time average of the product of these deviations over
the intersection of the two history windows. Weight each bin pair
by the duration for which it overlaps. Do not round clocks to a
grid or join labels across uncovered time.

The statistic is zero if either donor's indicators are constant.
It averages exactly zero if either list is rotated through all ten
positions, keeping the other fixed. That makes a useful negative
control which preserves each whale's number of marked minutes. The
product captures the joint pattern of marks and unmarked intervals.
It does not eliminate autocorrelation or common causes.

## Two independent field occasions, reused here

Use the original data, SHA-256 checks, terms and training protocols
in [2005](../foraging/plan.md) and [2019](../norway-plan.md).
Teloni and colleagues and the 3S crews recorded the tags. Isojunno
et al. and Wensveen et al. processed the acoustic activity. Use
the cruise report in [S164F](../../SOURCES.md#s164f-double-deployments)
to separate double tags from distinct wearers. No source files
are redistributed. The datasets do not establish interanimal
distance or that any whale heard either of the others.

- In July 2005, hold out sw05_199a, b and c as one shared occasion
  through midnight. Use all three as B in turn, the other two as
  A and C. Keep the 1,964 opportunities in the earlier benchmark,
  including the extra donor-history guard. See that test for the
  exact ten-minute B model. Nine other deployments train it.
- On 12 September 2019 take 255b and 255c in turn as B. The other
  of those two is A and the third distinct wearer 255d is C.
  Use the receiver-only forecast from [the timing check](../recency/plan.md),
  separately trained on 248b, 250a and 253b/c. Require valid B
  predictors, target flag and baseline eligibility, with the
  complete target minute and both full donor histories in the
  common 09:00–12:55 UTC period. Require consecutive baseline
  minutes and measured binary flags for each donor. Do not use
  255d as a recipient because of its broken pressure sensor.
  Do not use its movement fields or any fitted behavior state.
  Use 254a in place of 255d as a same-date comparison on the same
  UTC minutes only, not as a known out-of-range animal.

## Forecast and decision

Clip and round each B-only forecast to millionths as in the
[2019 plan](../recency/plan.md). Add 4 log(1.25) times J to its log
odds. In the special case of synchronized bins with equal numbers
of zeros and ones, perfect agreement raises odds 25%. Reverse the
sign for the competing prediction. Never estimate a time shift.
Compare also with the mean four-minute update from the two donors
in [the earlier transfer](../foraging/plan.md) and that update plus
the same J. The response, first depth and history clocks follow
those plans. Exclude missing prior windows and outcomes. No mark
is not a claim of silence.

Primary loss is natural-log loss averaged within each recipient,
then over recipients within an occasion, then over the two occasions.
Report Brier as a diagnostic. Include zero adjustments. Report
opportunities, sign, target counts, exclusions, paired cases and a
worked example. Require at least ten J>0 and ten J<0, five starts
and five non-starts per recipient. Inadequate support leaves the
comparison inconclusive. With support, retire the proposed increase
if either occasion fails to beat both no change and the reverse
or if the overall gain is under .0001. Keep recipient-level failures
even where the occasion passes. No per-minute significance test.

For any positive interpretation require:

- Positive gain with the individual four-minute effects also in
  the forecast, on both occasions. It must hold after each UTC
  hour or one recipient is omitted from the summary, and after
  requiring three earlier unmarked minutes on B on each occasion.
- A better 2019 score for the actual third wearer than for the
  time-aligned 254a substitute, and the same direction under each
  of the three 2005 start toggles from #181.
- Better than every nonzero relative rotation of the second
  donor history, on each occasion. Use the second donor by tag
  name on the 2005 day and 255d in 2019. Also report the rank among
  all 100 pairs of within-history rotations. These are structured
  rivals and keep the overlaps of the recording clocks. They
  are not 100 different field encounters.

No control can rescue the initial forecast. Show explicitly whether
the minute-level records can distinguish true coincidence and a
sequence of noncoincident starts in those same marked intervals.
The strongest possible claim is predictive structure in coarse
marks, not three-way communication.
