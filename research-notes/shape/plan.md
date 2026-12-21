# Could a nonlinear response to the third click rescue the forecast?

Exploratory, 21 December 2026 UTC. Same observations as
[GusevV1987’s #88](https://github.com/DenisSergeevitch/whales2human/pull/88).
We know that a fixed quarter adjustment lost. We have read
[astandrik’s #346](https://github.com/DenisSergeevitch/whales2human/pull/346)
on allowing new assignments with a linear weight. We have not
calculated the optima or held-date scores below. We ask what
can be done **keeping the actual assignments** and allowing a
nonlinear response. No animal identity follows from these labels.

## A test of *all* monotone corrections

For each of the original 509 opportunities, keep the forecast
time at B's second click. Keep the observed next gap y, the
context forecast b, and the earlier A deviation x. Use
[the original eligibility and split](../../experiments/third-click-plan.md).
Use one additive correction f(x) for all seven dates. Constrain
f(0) = 0. A larger positive deviation should never reduce the
adjustment. Permit arbitrary steps, asymmetry, saturation and
changes of scale. Clip b + f(x) at 15 and 600 ms. Also compute
the optimum with the direction reversed, and both without
clipping. Keep exact ties in x together. Minimize absolute error
with equal weight per date, then equal weight per case within a
date. Give each optimum every answer in advance. If it cannot
save 2 ms against b, this whole family fails that necessary
condition on this table. A ceiling above 2 ms only leaves room.

Generalization matters even if the exact bound falls short.
Learn the primary increasing, clipped rule on all other dates
using their own inner leave-one-date-out context forecasts.
The outer test date must enter neither stage of training. Fit
with equal training-date weights. For each side of zero step
outward in |x|. At ties choose the smallest magnitude at the
furthest knot, then the next furthest, and so on. Carry the
fitted value from the nearest knot of no greater magnitude
on that side, starting at zero. Compare on the outer date
against b, repeating B's first gap, and #88's quarter update.
Show gains by date, equal date, and every one-date omission of
the scores. Require at least 2 ms gain over b, lower error than
both other rules and positive gain after each omission.
Any miss retires this particular learned rule here.
Report 426 clear cases separately as a sensitivity.

## What if the direction can change?

Separately allow any response through zero whose change in size
is limited by |f(x)−f(z)| ≤ L |x−z|, with L = 1/4, 1/2 and 1.
Either sign is allowed on every stretch. Use the clipped score.
Bound each family with full hindsight against the same 2 ms
minimum. It can reverse direction but cannot jump. Neither this
nor any sensitivity can change the primary verdict.

## Three other dates

Apply the seven-date learned rule unchanged to the 106 April
2016 and May 2018 cases in [the transfer](../../experiments/third-click-transfer-plan.md).
Keep the original seven-date context training set. Use the
primary May tag. Also compute separate hindsight ceilings on
the 106 for comparison. Three dates cannot meet the original
four-date support bar. Exclude the birth recording following
[the label correction](https://github.com/DenisSergeevitch/whales2human/pull/159).
Do not use it even to fit a sensitivity.

## Checks

Require the original 509 context, repeat and quarter scores to
round to 22.951, 23.911 and 25.502 ms, respectively. Require
the later counts 22, 51 and 33. Verify every optimizer on small
exhaustive tables including repeated cues, unequal group sizes,
both signs and hitting a limit. Verify the nested exclusions
directly. Credit the archived fieldwork and annotations in the
[source ledger](../../SOURCES.md), S01, S19A and S04. Do not
publish any per-case input table. Report failures and
implementation changes. Original eligible calls are selected
from a completed annotation. Neighbor dependence, reused roles,
timing error and shared activity still limit a social reading.
