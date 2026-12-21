# What part of the transferred score really uses the first-click label?

Exploratory sensitivity added after the first fits. We know that
the first-click indicator added to clicks, band counts and a
half-second gap flag gained on the earlier records and lost
on both later dates. We have not counted disagreements between
the label and the gap rule or scored the following decomposition.

Let B be the frozen click-stream comparator and A the frozen
augmented model. Construct G by using A's coefficients unchanged
but replacing its annotated onset bit Z with the already available
fresh-activity bit F. This gives F two coefficients. It is a
sensitivity to refitting and shrinkage, not a new trained model.

1. Count Z-only, F-only and both among actual starts. Count the
   matched sets where Z−F varies across the available choices,
   and how many actual events or alternatives contain a difference.
   If Z−F is constant in a set, G and A rank it identically.
2. With the same earlier fits on both later dates, split the
   A minus B log gain into G minus B and A minus G. Show directions
   by date. Drop neither discordant nor coincident cases.
3. Consider a fixed fractional step along each of B to A and
   G to A in log scores, holding the earlier coefficients fixed.
   Evaluate the score derivative at zero by subtracting the
   risk-weighted average step from the observed step. A negative
   value excludes improvement by any positive fraction on that
   date by concavity. Treat magnitudes below 1e-10 as unresolved
   unless there is an exact constant contrast. A positive slope
   shows only a possible sufficiently small step. Test steps
   1/64 and 1 on the same scales and show the later sample
   including uncertain sheets separately. Do not refit on 2018.
4. Look for the same calibration and label distinction in
   earlier out-of-date predictions. This cannot change the
   [registered local decision](plan.md) or establish a response.

Before doing this check, confirm the decomposition and derivative
on tiny sets with all labels equal and with opposite signs.
