# Fixing the spread changes the sign, with little change in forecasting skill

**The average improvement is tiny and split across pairs.** In the
[original test](results.md) a recent change in the other tag's
feeding-buzz record made the Gaussian score .001206 worse. After
calibrating the spread on training records, including that cue made
it **.000348 better**. The requirement was at least .01 and an
improvement on all four experiments. Experiments 1 and 8 still lost.

We did this [additional test](calibration-plan.md) after seeing
the first result. A common problem with forecasting uncertainty is
that averaging log squared errors and undoing the log can give a
variance much smaller than the average squared error. Here the
original scores around 5.84 even lost to the simplest comparison,
a constant spread around the same predicted movement.

## Fit calibration without using a held experiment

Keep all 3,821 cases, the fitted mean depth changes and both
predicted variances. For each held experiment, in the other three
divide each squared residual by its fitted variance. The average
of those ratios is the variance multiplier that minimizes the
training Gaussian loss. Use the baseline multiplier on both models.
A sensitivity learns each multiplier separately. Also test a
constant variance equal to the mean training squared residual.

| Held experiment | Baseline multiplier | Constant | Calibrated baseline | With cue, same multiplier | With cue, own multiplier |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 4.511 | 4.972273 | 4.924583 | 4.926058 | 4.925953 |
| 3 | 4.224 | 4.823484 | 4.777212 | 4.776209 | 4.776201 |
| 8 | 4.248 | 4.931321 | 4.934500 | 4.935423 | 4.935265 |
| 9 | 4.307 | 4.897780 | 4.931896 | 4.929109 | 4.929121 |
| Equal weight | | 4.906215 | 4.892048 | 4.891700 | 4.891635 |

Lower is better. On experiments 8 and 9 even a constant spread
beats both calibrated versions. None of these corrections changes
the sign of the previously fitted slopes. The prediction was that
a recent buzz change reduces uncertainty. All four training slopes
pointed the other way.

## Can a different multiplier manufacture a win everywhere?

Yes, if we choose it **after** looking at the scores. Apply one
positive multiplier m to every predicted variance in both models,
keeping all means fixed. Write v₀ and v₁ for the fitted variances
and e for the error in predicted depth change. In each experiment
the reduction in average Gaussian loss is

```text
A + B/m
A = mean[log(v₀ / v₁)] / 2
B = mean[e² (1/v₀ − 1/v₁)] / 2
```

It follows directly by cancelling the common log multiplier.
A strict gain means A m + B > 0. Intersecting the four inequalities
gives approximately **7.087 < m < 9.794**. The tight lower boundary
comes from experiment 1 and the upper boundary from experiment 3.
This range is well above all four training multipliers.

Even that hindsight choice cannot reach the required average gain.
The equal-experiment mean A is about .000755 and the mean B is
negative, so the gain is always less than .000756. This bound
applies only to rescaling the two fitted variances together.
It cannot rule out another mean, a different dependence on prior
activity or new observations.

## Replay

Use the same [credited S160W supplement and environment](results.md#replay).
The [calculation](calibration.py) checks the four scores at several
multipliers and the strict-inequality logic on small examples.

```sh
OPENBLAS_NUM_THREADS=1 python3 -I research-notes/movement/calibration.py "$D/Supplementary_data.Rdata"
```
