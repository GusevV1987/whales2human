# Changing the timing weights cannot help all four pairs under the same forecast

**A limit on a family of forecasts.** In 3,838 eligible minutes,
putting more weight on a companion's recent feeding buzzes helped
one Norwegian pair and hurt three. Even after seeing all the
answers, there is no set of steadily decreasing weights that would
improve the fixed comparison on all four pairs. Reversing the
direction does not solve it.

The conclusion has a sharp limit. The simpler forecast using the
recipient alone already did better on average. Starting there allows
a small improvement on all four pairs with weights chosen after
scoring. Two individual target minutes can also change what is
possible. **This result cannot show that feeding whales ignore one
another.** It identifies which revisions of this forecast are worth
testing on fresh records.

[Original plan and source credits](plan.md) · [Post-score checks](stress-plan.md) · [Field study](https://doi.org/10.1016/j.marpolbul.2025.117742) · [Cruise report](https://hdl.handle.net/20.500.12242/2766)

## What could B do next?

The field teams identified the wearers separately from their rhythm.
They marked starts of rapid echolocation bursts associated with
feeding. We predict whether B's next minute contains such a start.
A zero means the start was unmarked. We cannot infer silence, prey
capture, the reach of A's signal or a response to hearing it.

B's first depth at the start of that minute and ten earlier minutes
of motion and activity enter a model trained on other deployments.
The paired comparison adds A's earlier activity count and movement
and the difference in first depths. It is trained separately for each
held-out experiment, leaving both directions of that experiment out.
The latest of A's ten complete minutes ended 66.2–113.8 s before the
forecast. No individual clicks were timed. These are four previously
studied groups across six UTC dates. Weights are equal per minute
within a group and equal across groups. There are 1,142 marked B
minutes. Do not treat 3,838 predictions as 3,838 independent trials.

Starting from 8,774 B minutes, 1,669 failed current eligibility or
depth, 252 earlier B coverage, 2,809 A time coverage and 206 the
remaining checks on A. Of the 3,838 included, 2,175 have variation
in A's ten indicators. The order of an all-zero or all-one history
cannot affect the tested update.

## A direct forecast and its opposite

Subtract the fraction of ten A minutes marked from the newest
indicator. Multiply the difference by log(1.25) and add it to B's
predicted log odds. All three columns show mean natural-log loss.
Smaller is better.

| Experiment · tags in 2019 | Minutes | Starts | Paired baseline | Newer matters more | Opposite |
|---|---:|---:|---:|---:|---:|
| 1 · 241a/b | 1,906 | 521 | .335157 | .335614 | .335466 |
| 3 · 244a and 245a | 546 | 108 | .411609 | .411796 | .412102 |
| 8 · 255b/c | 925 | 309 | .346174 | .344110 | .348667 |
| 9 · 259a/b | 461 | 204 | .399728 | .401411 | .399224 |
| Four groups equally | 3,838 | 1,142 | **.373167** | .373233 | .373865 |

The corresponding equal-group Brier errors are .125379, .125406
and .125615. Across the four ways of leaving one group out of the
summary, the log-loss saving ranges from −.000776 to +.000473.
The fixed update fails the rule requiring a win over both alternatives
in each experiment.

## Why all decreasing weights fail here

Take the average of A's newest k indicators and subtract the whole
ten-minute average. Call the result z(k). A shift in log odds made
of any nonnegative combination of z(1) through z(9) favors recent
marks. It holds the contribution from total count fixed. Conversely,
if a set of weights on the ten indicators sums to zero and never
increases from most recent to oldest, put k times the drop from
weight k to weight k+1 on z(k). That recovers the original weights.
Changing the sign reverses the preference.

For outcome y and fixed predicted probability p, the derivative of
the saving at zero for each z(k) is the average of (y−p)z(k).
The table shows these slopes multiplied by 10,000, rounded for reading.

| Pair | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | −3.3 | −27.0 | −29.0 | −21.0 | −20.9 | −8.5 | −5.5 | −0.6 | 2.7 |
| 3 | 6.9 | 53.7 | 46.3 | 29.7 | 21.8 | 15.5 | 11.8 | −0.5 | −1.6 |
| 8 | 102.1 | 92.6 | 80.0 | 69.4 | 49.1 | 32.3 | 17.5 | 8.2 | 7.2 |
| 9 | −49.0 | −92.7 | −22.5 | −4.6 | −11.4 | −14.2 | −1.6 | −1.2 | −4.3 |

**Pair 9 rules out every positive combination. Pair 8 rules out
the reverse.** The saving is concave in the log-odds shift, so it
cannot ever rise above a tangent with a nonpositive slope from
zero. This covers large changes too. No search over weights or
assumption of independent minutes is needed for that conclusion on
this fixed table.

The [solver](cone.py) also handles groups whose rows contain mixed
signs. It verifies both sides of the optimal minimum slope with
fractions computed from the exact millionth-rounded probabilities.
The largest worst-group slopes with weights summing to one are
−0.00012249 and −0.00071968. Either sign is unchanged with unrounded
probabilities. Rounding including the possible clamp can change
each slope by at most 0.0000009. The test says nothing about nonlinear
interactions, delayed peaks, fitting a new intercept or deciding
which animal to help.

## How we tried to undo it

The [planned variants](plan.md) are all from these records. When a
common direction exists we can find a finite improving change after
seeing the outcomes. That is a diagnostic of what was possible.
The original forecast failed in every variant.

| Baseline or restriction | Minutes | Baseline loss | Fixed update | Could some favorable weights win all four? |
|---|---:|---:|---:|---|
| B alone | 3,838 | .369451 | .368972 | Yes |
| A information one minute older | 3,824 | .372520 | .372782 | Yes |
| B at least 100 m deep, no start in its past two minutes | 1,106 | .454736 | .452688 | No |

The opposite sign fails on all three tables. In particular, starting
from B alone, a mix of 26.7% on z(1) and 73.3% on z(4) with overall
scale 0.25 reduced loss in every group by .000077 to .002183. The
weights were selected using the answers. They require a fresh test.

[After seeing the scores](stress-plan.md), we changed the comparison
one part at a time. Recalibrating just the intercept or the intercept
plus A's count permits an improving combination. Using only the extra
movement terms as well as B excludes one. Mixing the two forecasts
in proportions learned inside training also permits an improvement.
The blocking pair alone suffices for all mixtures putting at least
81.94% (exactly 11855195/14468041 at the boundary) on the full paired
baseline. The earlier tested share of 75% did allow improvement.
These are limits on the analysis, not estimated biological thresholds.

Keeping the issued forecasts fixed, the positive direction becomes
possible after 2 of 3,838 individual removals, 2 of 200 ten-minute
block removals or 2 of 41 hour removals. The reversed direction never
becomes possible under these removals. Using only the second
recipient listed in each row permits the reverse. The fixed rule
wins all four in none of these checks. A common shift applied to A's
timestamps in each comparison strictly above −6.2 through +6.2 s
would preserve the selected windows. That range is not an estimate
of the actual clock error.

## Reproduce

Use Python 3.12.3 and the [Norway environment and input](../norway.md#reproduction).
With D the directory outside the checkout containing the pinned
supplement and P its Python, run at the root.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
"$P" -I research-notes/recency/cone.py
"$P" -I research-notes/recency/score.py
"$P" -I research-notes/recency/score.py "$D/Supplementary_data.Rdata"
"$P" -I research-notes/recency/stress.py "$D/Supplementary_data.Rdata"
```

The training count is 3,499. The result includes exact gradients,
integer flags for support and both certificates. The optional
`--rows` output stays outside the checkout. A separate implementation
from the plan matched all 12,606 forecast rows across the four runs,
including both clocks, outcomes, input indicators and probabilities
to the millionth. A second check examined the proof and deliberately
constructed counterexamples. In the first influence-check run an
assertion stopped the calculation because nine equal prefix contrasts
can still differ from zero if only the oldest mark differs. The
corrected check uses variety in the ten original marks and agrees
with checking for any nonzero contrast. The primary result is
byte-identical before and after the additional checks.

This study reuses public observations. New paired deployments with
verified clocks and received levels would allow a prospective test
of a specified recent-mark prediction against B alone and an equally
well-calibrated shared-context model.
