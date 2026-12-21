# Which coefficients count as a rescue?

Clarification after the synthetic checks, before running the midpoint
forecast on recordings. All seven geometries recovered scores on
9/20 closer and 20/20 wider mixtures. No negative simulation issued
a forecast. Of the 191 selected 2016 files, all 17 on other dates
are distinct. On the 15 earlier dates, 12 files overlap an earlier
retained stream by the filename clock and measured duration. Keep
the other 162. The new, same-date and previously scored sets stay
separate. The [one UTC boundary](midnight.md) in the previously
scored set is recorded explicitly.

Let r be the observed gap minus a baseline (P or L) and x be the
observed A time after B minus P/2. Compute on channel 0 on identical
scored rows. At zero, the right directional derivative of absolute
saving for a row is sign(r) times x for nonzero r. At r=0 it is
−|x|. Reverse x for the other direction. For each direction compute
means within date, then across dates. Also require every date's
derivative to be strictly positive for a shared small step to help
all dates. Uniform improvements and gains in the mean are different
questions.

The original unrestricted straight-line calculation is an upper bound
on coefficients that always issue a forecast at or after decision
time. It is **not** an upper bound when forecasts are pushed forward
to decision time. Show three distinct searches, each including zero.

1. Unrestricted linear prediction. Include all r/x breakpoints for
   nonzero x. This is a bound and may predict the past.
2. Linear prediction constrained to the intersection of all legal
   times. Include its finite endpoints, where the prediction reaches
   the decision, and every legal exact-fit breakpoint.
3. Floor each adjusted time at its decision. Evaluate the union of
   exact-fit and floor breakpoints. Check the open pieces as well
   when asking whether all dates can win. Do not extend a concavity
   argument across a floor. Before the first knot and after the last,
   either values are flat or changes can only reduce the saving as
   we go outward.

Use exact rational arithmetic. Small offsets and ties remain in the
primary. Report a sensitivity omitting offsets below 1 ms, and a
separate search on coefficients restricted to ±0.5. No tuned setting
replaces the 0.10 comparison. In addition to the planned within-pair
rotations, also score only the mobile groups with at least two cases,
separate from the all-row tail. Use sorted (filename, A, B), original
time order, independent offsets in [0,n), positive shifts move values
later, 9,999 draws per ordered pair and NumPy default_rng(301).
A stationary lead cannot count as support. Resample whole dates with
a separate RNG, same seed. Preserve dates with fewer than ten cases
and print how many strong dates remain on each deletion.

Test the arithmetic on opposing date slopes, exact ties, a tiny
offset, an anchor shift, a buffer return, singleton groups and a
four-date fixture. Refuse the release of an effect solely created
by a past prediction. If a training or simulation diagnostic fails,
preserve it and investigate before reporting a positive result.
