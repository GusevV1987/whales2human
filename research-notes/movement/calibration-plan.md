# Could a scale correction rescue the movement forecast?

21 December 2026. A post-score challenge using the same four paired
[S160W experiments](results.md). We know the primary score, the
positive fitted slopes and the results in each group. We have not
calculated the following scale comparisons. They cannot change the
primary decision.

Regressing log(1 + squared error) and then undoing the transformation
does not estimate a conditional arithmetic mean of squared error.
The high loss could come from a poorly calibrated spread forecast.
We will first compare each Gaussian score with a **constant spread**
based only on the root mean square of residuals around the fitted
mean in the other three experiments. Preserve every mean, slope,
floor and eligible row in the original test.

For each held experiment, use the training residuals alone to
choose the positive multiplier of the V0 variance that minimizes
Gaussian negative log likelihood. Apply it to both V0 and V1.
Repeat with a separate multiplier for V1 learned the same way.
These are fitted in-sample corrections in the training set. Show
the scores on the held group and the equal-group average. A
positive reading requires a gain of 0.01 or more and a win in every
experiment against corrected V0 and the constant spread. A wrong
training sign would still fail the older claim.

Separately give a shared oracle multiplier full knowledge of the
test scores. Is there *any* common positive multiplier of both
variances, the same across all four experiments, which makes V1
strictly better than V0 in each group? For a variance multiplier
m the gain is A + B / m per experiment. Intersect those strict
inequalities. Treat a result near a numerical boundary as unresolved.
Check with direct scores at m = 1, 2, 4 and 10. This is a descriptive
sensitivity to calibration. Neither test includes a refit of the
mean, new tag pairs, an animal-specific multiplier or a different cue.
