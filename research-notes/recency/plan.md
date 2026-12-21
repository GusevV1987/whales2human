# Could changing the weights rescue a prediction from another tag?

Private exploratory plan, 20 December 2026. Before calculating these
contrasts, we have seen [a one-morning analysis](../norway.md), the
field publications, and summaries of other submissions on these
deployments. We know the published studies include failed and mixed
forecasts. This is a new mathematical question about existing records.
It cannot supply another independent encounter.

## What would be new?

An [older proposal](https://github.com/DenisSergeevitch/whales2human/pull/160)
added two older minutes to a log-odds forecast. A [depth test](https://github.com/DenisSergeevitch/whales2human/pull/273)
hid the order of the other animal's marks. [Comparisons to substitutes](https://github.com/DenisSergeevitch/whales2human/pull/340)
and [to other categories of animal](https://github.com/DenisSergeevitch/whales2human/pull/339)
use particular updates. We ask a narrower question with a stronger
failure condition. If A had the same number of marked feeding-buzz
minutes, but those marks fell later, could **any one fixed set of
decreasing weights** make log loss lower on *each* of the four pairs?
We mean an additive change of log odds and test both signs separately.
A newer mark is expected to increase the chance of a marked start in B.
The alternative is shared dive stage and the persistence of feeding.
A decline in activity could give the opposite direction.

## People, tags, and clocks

Reuse the [study and provenance](../norway-plan.md) including the
data conditions. Wensveen, Isojunno, Kvadsheim, Lam, Curé, von
Benda-Beckmann and Miller (2025), [study and Tables 1–2](https://doi.org/10.1016/j.marpolbul.2025.117742),
collected and analyzed 3S-2019-OPS records with the field team.
The field study used photo-identification. Acoustic audits marked
starts of terminal echolocation buzzes on the wearer. Use the
[fixed supplement](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata)
at SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
Article CC BY 4.0, no separate file license located. Do not run the
authors' code or distribute data, positions or per-minute extracts.
Kvadsheim et al., [2020 cruise report](https://hdl.handle.net/20.500.12242/2766),
Table 3.1, distinguishes two wearers from repeated tags on one animal.

Use experiments 1 (241a, 241b), 3 (244a, 245a), 8 (255b, 255c),
9 (259a, 259b), both directions, keeping overnight recordings and
all common dates together. These are not the two tags on one whale
in experiments 4 or 5. Never merge overlapping experiments. Use the
published GMT clock in deciseconds. Do not infer or refit offsets.

At the first depth in B's minute t, predict B's BUZZ_pres during
[t,t+60 s). Require inclusion in fitBool_baseline, measured first
depth, ten immediately previous fully measured B minutes as in
[the earlier model](../norway.py) and a measured response. Earlier
minutes need eligibility and finite depth, stroke count, exposure
flags and 0/1 buzz. A contributes the ten consecutive full minutes
whose last end is the latest end ≤ t−60 s. That end is > t−120 s.
Respect fractional offsets. Require baseline inclusion and measured
first depth, strokes and 0/1 buzz for all ten A minutes. Do not
fill gaps, read future A records, infer silence, use fitted behavioral
state or select on B's current stroke or end depth.

The shared tags do not establish received sound, range or a known
bound on clock errors. Minutes pool any number of starts. A zero
means no marked start during that minute. The study's baseline mask
also contains periods after exposures. Closely overlapping histories
are dependent and a positive finding could reflect shared prey.

## Fixed baseline

Use a training-only estimate for B based on 248b, 250a, 253b and
253c from [norway.py](../norway.py) (SHA-256
`3fa81cc27b91a73504a8f5cb7a55080b84d9f7e961b3cc9d0fa2f8f3ba6e7459`).
The latter two deployments belong to one animal. No history crosses
a tag or clock break. Check the same 3,499 training cases. Predictors
are B's current and earlier depth, its earlier strokes, buzz flags
and past exposure indicators. Fit the same logistic model with summed
natural-log loss plus five times squared slope norm and a free intercept.

For each held-out experiment, leave B's fitted log odds fixed as an
offset. Fit an intercept and five slopes on the three other experiments,
one weight per training minute, the same penalty as above. In input
order, use A's fraction of ten minutes marked, A's latest first depth,
latest minus oldest first depth, ten-minute mean strokes, and absolute
difference of A's latest and B's current first depth. Use training
means and population SDs, constant SD replaced by one. Neither model
uses the order of A's buzz starts inside those ten minutes. All
quantities fitted from these experiments are fitted again for each
omission. Use the resulting baseline probability rounded to nearest
millionth, ties to even, clamped to [0.000001,0.999999] before scoring.
This makes the subsequent sign calculation exactly checkable.

## The whole family and the decision

Let x1 through x10 be the mark indicators on A, newest first. For
each k from 1 to 9, let z_k be the mean of the first k x's minus
the mean of all ten. Add s times the sum of w_k times z_k to the
baseline log odds. Each w_k is nonnegative with no upper bound.
Test the common signs s=+1 and s=−1 separately. One vector must
work on every experiment. This is every linear nonincreasing
zero-sum weighting of these ten marks for s=+1, since a drop between
weights k and k+1 is w_k/k. Count effects, delayed peaks, changes of
sign over lags, interactions and animal-specific parameters are
outside the family.

Work in natural-log loss. Within an experiment give every eligible
minute equal weight across both roles. The group derivative of the
saving at zero in coordinate k is mean((y−p) z_k). A direction with
strictly positive derivative on all four groups is necessary by
concavity and sufficient for a small positive step by continuity.
Verify either a single nonnegative direction giving four strictly
positive derivatives, or a nonnegative mixture of groups summing to
one whose signed derivatives are nonpositive for every k. Use a linear
program to propose witnesses, then check **exact rational arithmetic**
against the defined rounded probabilities. Show the witnesses. A
failed numerical search alone cannot rule out a direction. Require
at least 30 opportunities, five starts, five non-starts and ten
minutes with varying A marks per group, both roles represented.
Otherwise limit the result to the available table.

If a sign is ruled out, retire that entire family for simultaneous
improvement on this particular table. If the sign is possible, show
a finite improving step (halve from one with sum of w equal to one).
Such a direction was found after seeing outcomes and cannot count as
a working prediction. No universal or biological inference follows.

## Forecast and falsifiers

Independently of the feasibility calculation report two fixed
forecasts made without tuning weights. Add log(1.25) times z1 for
the expected sign and subtract it as the rival. Show log loss,
Brier error, and group savings from the baseline, with equal weighting
across experiments. Give direction and count summaries, examples
and effects after omitting each experiment from the summary. The
fixed forecast fails if log loss is not lower than baseline and
the reverse sign in *each* experiment. A fitted direction cannot
rescue it.

Repeat the existence and fixed-score checks with B's original
forecast alone, with a full extra minute of lag (rebuild and refit),
and in the subset with B at least 100 m deep and no marked start
during B's previous two minutes (restrict before fitting the paired
model, leave the training-only B forecast unchanged). Repeat the
derivative check with unrounded probabilities as a numerical check.
These are sensitivity analyses, not extra opportunities to pass.
Request an independent reconstruction and verify artificial examples
where opposite gradients make improvement impossible, a weighted mix
can improve despite no single component doing so, ties, sign reversal
and decisecond clock boundaries. Retain any discrepancy.
