# What would invalidate the interpretation of the sign check?

After seeing the [four-pair comparison](plan.md), 20 December 2026.
We know that on the paired baseline the gradients for experiment 8
are all positive and those for experiment 9 are all negative. Either
direction therefore loses somewhere. We also know the recent-mark
direction is possible on B alone and with earlier A windows. Do not
use any of the checks below to change those scores or turn a hindsight
weight into a prospective forecast.

## Test the baseline first

The extra paired calibration actually raised average log loss over
the B-only model, from 0.369451 to 0.373167. A flexible update could
be diagnosing that calibration. Do the following.

- Keep the exact primary rows. Repeat the calculation after recalibrating
  the intercept alone on the other experiments, after adding A's count
  alone, and with all four movement terms but no count. Keep B's offset,
  standardization, penalty and splits unchanged. Show where the two signs
  are possible.
- Form a probability average, not a log-odds average, of the original
  B-only and the full paired predictions. For sensitivity hold each
  weight in {0, .25, .5, .75, 1} constant over experiments. Use the
  already rounded endpoint probabilities and exact rational mixtures.
  Separately derive the smallest share of full calibration above which
  9 by itself has no positive prefix derivative. Test the reverse
  direction on 8 over the whole interpolation. This does not characterize
  every permissible baseline.
- To test the consequences of selecting the baseline before evaluation,
  train a convex averaging weight separately inside each training fold.
  For each of those three experiments refit the paired correction on
  the other two and predict the third. Minimize average of three
  experiment-mean log losses over a probability mixture in [0,1]
  by derivative bisection, choose the smaller weight on a tie. Use
  unrounded probabilities to learn the weight. Mix the outer test
  probabilities with that weight and only then round to millionths.
  No tuning on the outer test. Show each weight and the loss on its
  group. This whole check was conceived after the primary experiment.

## Check leverage and clocks

Using the frozen out-of-group predictions, omit one recorded target
minute at a time, and separately omit both wearers' target times in
each UTC ten-minute or one-hour block. Withdraw one target stratum
at a time, leaving the fixed forecast and each other stratum's rows
unchanged. Do not re-fit for this influence test. Ask whether a
positive or negative weighting becomes possible, and whether the
fixed update beats the benchmark and its opposite on all four pairs.
Record groups that lose support. Perform the derivative calculation
first by ordinary arithmetic, then verify each nontrivial sign
certificate with exact fractions. Avoid interpreting removal of
individual minutes as a new independent sample.

Evaluate a single direction per deployment as a robustness check.
Use the same held-out probabilities trained with both directions of
the other groups. Take the first tag listed in each pair as recipient
in one table, and the second in the other. Report the extreme common
clock shifts that preserve all joins, with no attempt to infer a
correct shift. The extra-minute-old comparison already tests a
different ordering.

A failure to survive any of these challenges limits portability.
There is no empirical reason to call these four specimens a population.
