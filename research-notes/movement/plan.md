# Does a feeding-buzz change on A shrink uncertainty of B’s next vertical travel?

Locally recorded falsification plan, 21 December 2026, 00:36 UTC. Frozen before
opening `Supplementary_data.Rdata` values. Outcome rows, depths, strokes
and buzz flags had not been inspected for this check. Prior plans and
public pull-request bodies on these deployments were read as untrusted
claims. This is reanalysis of already used records. The same rows have been studied for other outcomes.

## Question and one outcome

Does the **timing of a feeding-buzz change on A** improve the
**uncertainty** (residual variance, rather than the signed mean) of B’s
imminent vertical travel, past B’s own earlier state and the pair’s
shared activity?

**Predeclared outcome.** At the first depth of B’s minute starting at
`t`,

`Y = depth_first_B(t+60 s) − depth_first_B(t)`

in metres. Positive Y is deeper. This is net endpoint travel over the
next minute. It is path length inside the minute only if the whale
moves in one direction. Stroke-rate is left unscored.

**Primary direction.** A more recent buzz-state change on A is expected
to **reduce** leftover variance of Y after the mean model below. The
rival is that any apparent gain is already present in B’s own last
travel, shared depth, shared activity counts, or a local time shift of
A’s change series.

## Sources, pairs, clocks, roles

Reuse S160W. Paul J. Wensveen, Saana Isojunno, Petter H. Kvadsheim,
Frans-Peter A. Lam, Charlotte Curé, Alexander M. von Benda-Beckmann
and Patrick J. O. Miller (2025), *Distance matters to sperm whales:
Behavioural disturbance in response to both sonar received level and
source distance*, *Marine Pollution Bulletin* 214, 117742,
[doi:10.1016/j.marpolbul.2025.117742](https://doi.org/10.1016/j.marpolbul.2025.117742).
Article CC BY 4.0. No separate file license located. File
[`Supplementary_data.Rdata`](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata)
at archive commit `0a36e4c7cccc514bf19796b3ae5f087bda9d4904`, SHA-256
`aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
S164F. Kvadsheim et al., [2020 cruise report](https://hdl.handle.net/20.500.12242/2766),
FFI-rapport 20/01749, Table 3.1, for same-animal tags. Do not run the
authors’ R, unpickle, copy positions, or redistribute rows.

Four distinct-wearer pairs from the locked recency plan, both
directions, overnight records kept with the experiment.

- experiment 1, `sw19_241a` and `sw19_241b`
- experiment 3, `sw19_244a` and `sw19_245a`
- experiment 8, `sw19_255b` and `sw19_255c`
- experiment 9, `sw19_259a` and `sw19_259b`

Exclude `248a/b`, `250a/b`, `253b/c`, `255d` and `254a`. Never merge
experiments. Use the published GMT clock in integer deciseconds. Do
not infer or refit offsets. Respect each tag’s fractional minute
phase. A zero buzz flag is an unmarked start. Silence is unproven.

Public pull requests #163, #179, #194 and #300 already scored signed
or binary vertical endpoints on these pairs. #354, #228, #367 and
#414 scored strokes. None of those bodies asks whether buzz-change
timing shrinks residual variance of Y. #401 records that only
experiment 1 has evidence of sustained proximity. Distances for
experiments 3, 8 and 9 are uncertain. Do not code a far/near contrast.

## Eligibility and timing

Forecast at B’s minute start `t`. Require `fitBool_baseline`, finite
`depth_first` at `t` and at `t+60 s` on B’s clock, and ten immediately
previous B minutes with eligibility, finite depth and strokes, 0/1
buzz, and finite `DW_2h`, `UPAS_2h` and `TS`.

A buzz-state **change** on a tag is a minute whose 0/1 `BUZZ_pres`
differs from the previous consecutive minute on that tag. A supplies
the ten consecutive full minutes whose last end is the latest end
`≤ t−60 s`. That end is `> t−120 s`. Those ten minutes, plus the one
A minute immediately before them, must be baseline-eligible with
measured first depth, strokes and 0/1 buzz. Do not fill gaps, read
future A records, use fitted `state`, or select on B’s current strokes
or later depth.

No history crosses a tag. Both roles stay in the same held-out
experiment.

## Models, all fit on the other three experiments

Leave-one-experiment-out. Standardize predictors with training means
and population SDs. Replace a constant SD by 1. Ridge uses summed
squared error plus 5 times squared slope norm, with a free intercept.
Newton or equivalent. The intercept stays unpenalized.

**Mean model M0** for Y uses only information allowed at `t`.

- B persistence and motion. Current depth, last signed travel, last
  absolute travel, depth change over three minutes, last strokes,
  three-minute mean strokes, last buzz, ten-minute buzz fraction,
  previous `DW_2h`, `UPAS_2h` and `TS`
- shared depth. A’s latest first depth, latest minus oldest A first
  depth, absolute A−B first-depth difference
- shared activity **counts**. A’s fraction of ten minutes marked,
  A’s fraction of ten minutes with a buzz-state change, A’s
  ten-minute mean strokes. Order is unused here.

M0 leaves out the order or recency of A’s changes.

Residual `r = Y − Ŷ_M0`.

**Variance baseline V0.** On training residuals, fit
`log(r² + 1) = α + β · x_var`, where `x_var` is B’s last absolute
travel, current depth, last strokes, A’s change **count**, A’s buzz
fraction, and absolute depth difference. Predicted residual scale
`s0 = sqrt(max(exp(fitted) − 1, 1e-6))`.

**Primary challenger V1.** Same as V0 plus one timing covariate
`z1 = c_1 − mean(c_1…c_10)`, where `c_k` is A’s change indicator,
newest first. Primary direction. The V1 coefficient on `z1` is
**negative** on training data, so a recent change goes with smaller
leftover scatter. Score held-out Gaussian NLL using each model’s own
`s`.

**Comparisons required beside V1.**

1. Own persistence. Predict Y by B’s last signed travel. Residual
   variance of that error.
2. Motion. M0 without any A terms.
3. Shared depth context. M0 without A activity counts.
4. Local shifts. Circularly rotate A’s change series inside each
   held-out experiment by every offset of at least 10 minutes that
   keeps support. Rebuild `z1`. Apply the frozen V1 coefficients from
   the other experiments. A lead needs the true NLL saving to beat
   at least 95% of usable shifts, counting ties against the lead.
5. Already underway. Restrict to cases where B’s last absolute travel
   is at most the training median, and separately where B’s last
   minute had no buzz. If a primary gain exists only when B’s travel
   was already large, report that the gain was already underway.

Equal weight per eligible minute within an experiment, then equal
weight across the four experiments.

## Support, decision, falsifiers

Each experiment needs at least 30 opportunities, both roles, at least
10 minutes with `z1 ≠ 0`, and residual SD of M0 above 1 m. Otherwise
**inadequate support**.

With support, the primary test **fails** (negative result on this
table) unless all of these hold.

- equal-experiment NLL of V1 is lower than V0 by at least 0.01
- V1 beats V0 on every experiment
- the training `z1` slope is negative on every leave-one-out fit
- V1 beats the 95% local-shift control
- the already-underway restrictions keep the equal-experiment sign

A pass would still be a one-table lead. Hearing and a discovery stay
unclaimed. Do not retune after scores. Sensitivities, with no extra
chance to pass, are absolute Y instead of signed Y, extra 60 s lag,
and experiment-1 only (the sole pair with proximity evidence).

## Independent check

A second formulation, computed from the same frozen opportunities.
Compare median absolute residual of M0 when `z1 > 0` versus `z1 ≤ 0`,
within experiment, after matching on A’s change count. Planted cases
must recover four patterns. (i) variance that truly falls after a
recent change. (ii) a mean shift with unchanged variance, which must
fail to count as a variance gain. (iii) a pure time shift of A.
(iv) a gain already present in B’s last travel. Keep any discrepancy.

No positions, media, live action, public submission, or contact.
