# First calibration failed before the audio test

21 December 2026 UTC. [First plan](arrival-plan.md). Of 100
artificial trains with a +3,200 ms offset, a slope of +0.002
and ±1 ms of error, **only nine passed**. We stopped at the
calibration gate. We have not scored the field audio.

For example, seed 0 had 56 matches in training on seven tied
lines. Picking the smallest drift gave +3,194 ms and +0.00175.
Six milliseconds of error at the boundary grows to 17.25 ms
after 45 seconds. Only three test matches remained. Good
training coverage alone cannot select the line to extend.

## One repair before opening any field result

Keep the identical grid, count objective and pass conditions.
Among ties, first minimize the sum of absolute timing errors
over matched training pairs. Then apply the original tie order.
Keep the original as a selectable diagnostic on simulations.
Do not score the failed rule as another field test.

Require the repaired rule to pass the original calibration,
plus two fresh sets of 100 planted trains with seeds 100–199
and 200–299. Alternate drift +0.00205 and −0.00180 by set,
offset +3.2008 and −5.3192 seconds respectively, neither
on the grid. Require at least 90 passes in each set, and at
most five in each corresponding independent set. Also require
the pressure and exact search checks in the first plan. Stop
on failure. No further selection by changing the grid, distance
or detection tests.
