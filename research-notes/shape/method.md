# Checking the timing limit

The calculation takes x, the signed error in predicting the
earlier A gap, and pairs it with B's context forecast b and
observed gap y on each original case. All are integer microseconds.
Each date has n cases. Give every case on it weight M/n, where
M is the least common multiple of the date counts, then divide
the final loss by M times the number of dates.

## Why a finite table covers every real monotone correction

For a correction z the loss is

    | y − clip(b + z, 15000, 600000) |.

This is linear between three breakpoints, the two clipping
offsets and y−b. Take the union across cases and add zero. Equal
inputs x must share a single z, so sum their weighted costs.
Limit the search to this grid. Values beyond the extreme knots
can be moved inward without increasing loss. Between adjacent
knots, round a block of ordered values up or down using the same
uniform random threshold for every member. Order is preserved,
each value keeps its mean, and the expected cost is unchanged
by linearity. At least one such rounding is no worse. This also
works without clipping by using the target breakpoints and zero.

Sort the distinct x and let D(i,k) be the least cost through
the first i groups ending at knot k. Add the current cost to
the least D(i−1,j) for j ≤ k. A running minimum gives that
quantity for the whole row. Reverse x for a decreasing fit.
For a zero anchor, the two sides are independent. From zero,
fit correction magnitudes against distance from zero on each
side. Trace back from the smallest minimizing final magnitude
and keep the smallest feasible predecessor on ties. Between
observed x values, carry the adjustment from the nearer-to-zero
knot on the same side, as specified before fitting.

For example, suppose two positive deviations in order have
desired adjustments 4 and 2 ms with equal weights and no
clipping. Every common adjustment between 2 and 4 ms costs
2 ms in total. The tie rule takes 2 ms at the second knot
and 2 ms at the first. A new deviation between those knots
also gets 2 ms. A smaller positive deviation below the first
knot gets zero.

## Favorable target errors

Hold the cue, context, membership and comparison forecast fixed.
Allow y to vary in its error window inside the forecast horizon.
The saving for a fixed upward move is the difference of two
absolute errors. It is constant below both guesses, increases
between them, then stays constant. The largest allowed y therefore
maximizes it. For downward moves choose the smallest y. At zero
adjustment the saving is zero for either endpoint.

Put both possible target offsets, the clipping offsets and zero
on the grid. Use cumulative maxima for saving in place of minima
for loss. This simultaneously chooses the most favorable allowed
target for every case and the best monotone function. Increasing
the allowance never removes an option, so binary search finds
the first whole-microsecond allowance that reaches the threshold.
The script checks the two neighboring budgets directly.

## Uncertainty about the cue

For the separate input challenge, put x in the closed interval
[L,R] for each case. Let p(t) be b plus the correction at t,
clipped to the horizon. Any increasing correction gives a loss
at least

    max(0, p(L) − y) + max(0, y − p(R)).

The two terms cannot both be positive. The first is unavoidable
overshoot and the second unavoidable shortfall. Sort all interval
endpoints and fit the correction at each distinct point, charging
only those terms. Keep a common value at any shared endpoint.
The same finite table proof works because each term is piecewise
linear. Insert a fixed zero knot for the anchored version. Negate
all x values first for the decreasing version.

This lower bound is attainable. Interpolate the fitted corrections
linearly between successive endpoints. Each case can independently
choose a real input in its interval where the forecast is as close
as possible to its target. Continuity ensures all values between
the two forecasts are reached. The code constructs a rational
input and correction for each row, checks the order and recomputes
the score. At radius zero it agrees with the target solver at
zero allowance.

## Why the changing-direction calculation is exact

For slope limit 1/d, work in units of 1/d microseconds. The
anchor is zero. If consecutive cue magnitudes are a units apart
on one side, the allowed output step in scaled units is at most
a. The two sides join at zero. The triangle inequality gives the
required bound across opposite sides as well.

Every optimum can be matched on the integer grid. Apply the same
random fractional rounding to all scaled corrections. Differences
bounded by an integer stay within that bound, and every loss is
linear between adjacent integers because its scaled breakpoints
are integers. Again, some rounding is no worse. At each cue the
reachable levels run from −|x| through +|x|. At a proposed level,
take the highest prior saving within a units and add the current
saving. Repeating the two endpoint values outside the old range
gives the same maximum as truncating the window at the edges.

The sliding maximum operates on integer scores. Even a binary64
intermediate represents them exactly here. The program checks
d × 585000 × M × number of dates < 2⁵³ before using it.
The remaining arithmetic for ceilings uses integers and fractions.
Only the displayed summaries and ordinary held-date means use
floating point.

## Reproduction

Use the [original setup](../../experiments/README.md#third-click-on-four-other-dates)
for S01, S19A and S04. The two CSV paths within D are
`S01/sperm-whale-dialogues.csv` and
`S88A/dswp-2014-2016-retagged-maor-2025.csv`. The latter is the
S19A file. Use the S04 worksheet paths in
[the manifest](../../experiments/inputs.sha256). The scripts
verify the tables and the original third-click code. No S05,
video or sound file is read. Source dates, releases, authors
and terms are in [S01](../../SOURCES.md#s01-dominica-dialogues),
[S19A](../../SOURCES.md#s19a-retagged-deployment) and
[S04](../../SOURCES.md#s04-may-recordings). Credit Sharma and
colleagues, Project CETI, the Dominica Sperm Whale Project,
Assayag and colleagues and Gubnitsky and colleagues.

Run from the repository root. P is a Python 3.12 interpreter with
NumPy 2.4.6, SciPy 1.15.3 and xlrd 2.0.2. Set X to an empty
directory outside the repository. The method has no random
choices in the data analysis.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
F=research-notes/shape
"$P" -B -I "$F/bounds.py"
"$P" -B -I "$F/assess.py" "$D" "$X/scores.json"
"$P" -B -I "$F/stress.py" "$D"
"$P" -B -I "$F/inputs.py" "$D"
```

Expect 321 optimizer checks and 144 comparisons against explicit
perturbations on each of the two axes. The startup row has 509 cases and errors 22.951,
23.911 and 25.502 ms, followed by 106 transfer cases. The output
lists context, repeat, quarter and learned scores in that order.
For each ceiling it also gives a fraction in milliseconds. The
stress test lists each direction (1 increasing, −1 decreasing)
with and without an anchor, at 0, 500 and 1,000 µs allowances.
A missing first threshold means no allowance through 5,000 µs
worked. The input test gives the corresponding results at 0, 100,
250, 500 and 1,000 µs of input uncertainty.
