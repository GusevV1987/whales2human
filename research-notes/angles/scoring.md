# Scoring details fixed before seeing the new table

The [plan](plan.md) specifies the primary endpoints, exclusions and
directions. The [window note](windows.md) adds one secondary question.
Use these implementation details before reading the new outcomes.

- Common scale in seconds. A time or lag at integer grid sample t
  is t divided by the file's declared analysis rate. Use integer
  samples for comparing thresholds and for the L1 neighbor search.
  Scale to put the two sample rates (96 kHz, 50 kHz)
  on a shared 2.4 MHz grid as appropriate. The factor is 25 at
  96 kHz and 48 at 50 kHz. For the dimensionless feature D use
  the exact fraction for comparisons, then convert to float. For
  distances add in the order listed, quantize only the final sum
  to 1e−12 seconds and resolve ties by date, name and B time.
- For contest order, use the declared common stop time and take
  changes in each source's *own* next gap. Keep the same class
  membership on channel 1, recalculating D, times, forecasts and
  medians there. For the channel 1 break score also recalculate Y
  on that channel, with the original measurement completeness.
  For variation recalculate V. No forecast depends on the observed
  arrival of the other path on either sensor.
- A break compares the single gap with B's immediate prior gap.
  Count a gap of 900 ms after 1000 ms as a change, not a tie.
  For leadership, abstain on contests with an arrival missing or
  neither side changing. If both change we need at least 20 ms of
  separation on channel 0 and the same order on both sensors.
  The separate second-return study uses >20 ms as written.
  Retain same-file anchors across all scores, including marked
  cases whose missingness prevents one or more targets.
- Compare date-equal score differences. For circular controls retain
  all rows in file and ordered pair groups of size ≥2. Use the order
  in the input, sorted by date, filename and timestamp. Shift z by a
  uniform 0 to n−1 places per group using NumPy default_rng with
  seeds 42101, 42102, 42103, 42104 in endpoint order. Ties within
  1e−12 count against a win. Use 4,999 rotations and (1+b)/5,000.
  The bound with missing outcomes holds fixed the forecasts learned
  on other dates. Score the shared-minus-adjusted gain using the
  worse of labels 0 and 1 for unresolved numeric values. For the
  conditional contest show a sensitivity treating all unknowns as
  contests against the update. The observed denominator would change
  if some unknowns were non-contests. It is not an identification
  bound for a selected subset. Keep the choice of whether a target
  exists distinct from its value.
- Make an earliest-first and latest-first disjoint pass per file.
  At either order retain a complete row if **none** of the required
  histories and outcomes have already been used on that pass. Score
  the same predictions as the main comparison. Keep original training
  sets in all post-fit sensitivities. In the timing diagnostic a
  perfect after-the-fact split still has mean error at least half the
  absolute error in predicting the two-gap sum. A pooled timing gain
  must not change the status of the three tests.
