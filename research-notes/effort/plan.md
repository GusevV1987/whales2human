# If the harder-working whale buzzes, does the other one take over?

Private exploratory test, 20 December 2026. Rank reversals can
look like a handoff even if only the first animal slows down. We
predict a different observable pattern. Three minutes after the
higher-effort animal alone starts a feeding buzz, the lower-effort
animal should more often overtake it by **increasing its own effort**
than by waiting for the first animal's effort to fall. This is a
test of sensor readings. It does not establish hearing, cooperation
or intent.

Earlier analyses include [#354](https://github.com/DenisSergeevitch/whales2human/pull/354)
on stroke change and [#372](https://github.com/DenisSergeevitch/whales2human/pull/372)
on activity and depth. We have already studied these releases,
including timing and start probabilities. We have seen synthetic
examples of spurious swaps. We have not scored the effort rankings.

## Two different measurements

Use the exact revisions, terms, methods and crew credits from
[the paired 2019 analysis](../recency/plan.md) and
[the 2005 trio](../foraging/plan.md). S160W and S164F are the data
and deployment check by Wensveen et al. and Kvadsheim et al.
S23 and S95T are Isojunno et al.'s archive and Teloni et al.'s
attachment times. Do not use geographic records or share input data.

- Primary. Count fluke strokes in the 2019 minute records. Use
  the same four pairs and the preexisting baseline mask. Only the
  two main wearers per group, no 255d or double deployments.
- Stress test. Use all three 2005 pairings separately, grouped as
  one occasion. Measure overall dynamic body acceleration (ODBA).
  The proposed restriction to rows explicitly marked Baseline
  gives zero records on all three tags. We checked the exposure
  labels before looking at effort. Report that failure. Separately
  use only rows marked post SON 05, with no positive received
  level on either tag in the relevant interval. Never combine
  acceleration and stroke counts or use this as an unexposed sample.

## Forecast and substitutes

Use absolute clocks from the data, with the tag-on times added for
2005. Align the second listed tag to the nearest bin start of the
first, strictly under 30 seconds apart. Do not search for the best
clock. Both endpoints must have measurements and all bins from the
previous minute through the outcome must be covered by the relevant
mask. Use initial depths and the difference from the previous
minute's first depths. The forecast is at the later end of the two
decision bins. The outcomes are the bins with starts 180 s later on
each tag. Their starts are more than 90 s after the decision. They
overlap one another but have different absolute start times.
Later coverage is for scoring only. Never use past-only derived
behavior states or unpublished sound attributes.

The higher current effort is A. Omit initial ties. B is the lower
one. A must have a marked buzz start and B none. Both depths must
be ≥100 m, less than 50 m apart, with both animals changing depth
in the same strictly positive or strictly negative direction. A
lower value is shallower. Predict B will be strictly higher at
follow-up, with a tie counting against this prediction.

Let R be one if B's future effort exceeds A's future effort.
Let D be one if B's *current* effort exceeds A's future effort.
Let U be one if B's future effort exceeds A's *current* effort.
All three compare actual variables, not model predictions.
Assign half of U + R − D to B's change and half of D + R − U
to A's. These are the two possible substitution orders averaged.
They sum exactly to R. Their difference U − D is primary.
It can be negative, and it describes arithmetic rather than causes.

Compare that difference with the same selection on neither marked
and when a paired flag history is moved ten minutes later (at time
t use both tags' flags from t−10 min). Also rotate the two flags
together over the eligible matched times within a pair, using all
relative offsets, retaining each row's actual leader, depths,
movement and outcomes. Compare the true one-sided mean U − D to
rotations with support. This preserves joint starts but can break
shared dive phase. Check a short follow-up of one bin as an
overlapping-window diagnostic only. Because the clocks differ,
it cannot be a clean prospective forecast at this decision.
Report results after omitting each UTC hour. Also show the same
table without the <50 m restriction, unchanged direction, to
indicate how selective the narrow test is.

## Decision

At least three primary pairs need ten leader-only and ten neither
comparisons each. Otherwise the primary test is inconclusive. On
supported pairs use equal weight per pair, then per case. Require
a rank switch on over half the cases, and at least a 10 percentage
point advantage for U over D and over the corresponding U−D in
neither-marked controls. A miss retires the rule for this table.
For a lead also require positive U−D in every eligible pair, a
positive difference after every hour deletion and improvement over
the ten-minute and within-pair rotation controls. Missing controls
cannot support a lead. No replacing a failed group or redefining
the hypothesis on a broader subset. Independent animals can easily
reverse ranks. Show that with a deterministic control where A drops
and B does nothing.
