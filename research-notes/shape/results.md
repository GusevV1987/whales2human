# No monotone timing correction reaches two milliseconds on the original pairs

[The third-click forecast](../../theories/failed/third-click.md)
asked whether one voice being early or late could improve a
prediction of another voice's third click. On the same 509 cases,
**even a monotone curve chosen with the answers in view saves
at most 1.508 ms**. The required saving was 2 ms. Learning the
increasing curve away from each test date made the forecast
0.622 ms worse.

Exploratory analysis by GusevV1987 with Codex. We knew the
outcomes in [#88](https://github.com/DenisSergeevitch/whales2human/pull/88)
and [#159](https://github.com/DenisSergeevitch/whales2human/pull/159).
[astandrik's #346](https://github.com/DenisSergeevitch/whales2human/pull/346)
allows reassignment of cues with a linear weight. Here the
assignment stays fixed and the response can be nonlinear.

## What the limit covers

At B's second click, keep the context forecast b for the gap
to B's third click. Keep A's earlier deviation x from its own
predicted gap, positive for late. Give all cases the same rule
b + f(x). An increasing rule may flatten, jump, have a threshold
or respond differently to early and late cues. It can never
produce a smaller adjustment for a larger x. A decreasing rule
can never produce a larger adjustment. Both allow ties. Clip the
forecast to the original 15–600 ms horizon.

Keep the 15 neighbors drawn from other dates using B's opening,
its earlier rhythm, A's opening, timing and recent activity.
Every score averages absolute errors within a date and then
weights dates equally. The [plan](plan.md) fixed the zero anchor
f(0) = 0 before fitting. The [challenge](challenge.md) dropped
that anchor after seeing the first results.

| Greatest saving with hindsight, ms | 509 original | 426 clear | 106 later |
| --- | ---: | ---: | ---: |
| Increasing from zero | 1.498 | 1.590 | 3.848 |
| Decreasing from zero | 0.137 | 0.137 | 0.218 |
| Increasing, any intercept | **1.508** | 1.612 | 3.849 |
| Decreasing, any intercept | 0.491 | 0.346 | 0.342 |
| Either direction at each step, slope magnitude ≤ ¼ | 1.441 | 1.610 | 1.893 |
| Same, slope magnitude ≤ ½ | 1.920 | 2.130 | 3.220 |
| Same, slope magnitude ≤ 1 | 2.681 | 2.887 | 5.274 |

The last three rows require a zero anchor. They let the curve
reverse direction but limit how far its output can move between
any two inputs. They show where the argument stops. A change of direction can
reach 2 ms on the original table if the slope limit permits it. A
higher ceiling does not show performance on new dates.

Clipping can only reduce error because the true gap is inside
the horizon. Removing it leaves the anchored increasing optima
unchanged to three decimals. For the decreasing rule they become
0.124, 0.120 and 0.218 ms. The 426 cases exclude crowded or
potentially colliding marks using the original retrospective
screen. They share dates and calls with the 509.

## Could small timing errors change the answer?

Move every target by up to 1 ms in the direction most favorable
to each candidate forecast. Permit another fit. Even the best
increasing rule with a free intercept saves **1.725 ms** (rounded)
on the original cases. With a 0.5 ms allowance it saves 1.614 ms.

The first whole-microsecond budget that admits a 2 ms gain is
2,116 µs. At 2,115 the optimum saves 1.999943 ms and at 2,116
it saves 2.000216 ms. On the clear subset that boundary drops
to 1,448 µs. These are exact optimization limits on the rounded
table. They are neither estimates of measurement precision nor
limits on changing earlier inputs, assignments or eligibility.

### Could small errors in the earlier cue change its order?

We added [a separate test of cue error](input-plan.md) after
the target check. A steep step can put two nearly equal deviations
on opposite sides. Let each deviation move anywhere within
1 ms of its recorded value. Even choosing all those movements
and the free increasing curve together, the greatest possible
saving is **1.643 ms** rounded. The first whole-microsecond
allowance to clear 2 ms is 3,922 µs. On the 426 clear cases
it is 1,707 µs. We changed only one axis at a time. Simultaneous
errors, changes in the underlying clicks and refitting neighbors
fall outside both checks.

## What a forecast actually achieved

The training rule starts at zero, increases and clips the result.
Hold out the entire test date, then leave out each inner date
when forming training deviations and context errors. This
prevents the test date from affecting the training targets through
their neighbors. No knots are chosen on the outer date.

| Date | Cases | Context | Learned curve | Repeat opening | Original quarter |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 22 | 8.783 | 10.195 | 11.285 | 18.899 |
| 2014-04-24 | 12 | 27.407 | 23.838 | 30.732 | 18.543 |
| 2014-04-29 | 5 | 17.858 | 18.007 | 12.023 | 22.864 |
| 2015-03-02 | 324 | 31.422 | 36.783 | 30.578 | 38.659 |
| 2015-03-19 | 50 | 29.071 | 29.378 | 38.238 | 30.584 |
| 2015-03-26 | 57 | 24.794 | 25.444 | 23.758 | 26.526 |
| 2015-03-31 | 39 | 21.324 | 21.372 | 20.764 | 22.440 |
| Equal dates | 509 | 22.951 | 23.574 | 23.911 | 25.502 |

Only 24 April improved on context. Gains after dropping one
date from scoring range from −1.321 to +0.167 ms. The curve
beats the original quarter adjustment and repeating B's opening
on the full table. It misses the primary comparison and the
date-omission requirement. We retire this fitted rule here.

For an individual counterexample, consider B on S01 source
row 381, counting the header as one. A was 309.459 ms early.
The context forecast was 405.913 ms and B took 448.264 ms.
Even the anchored increasing curve fitted with hindsight moves
that forecast 2.275 ms earlier. Any earlier guess hurts here.

The later dates are a check against generalizing the bound.
Use 12 April 2016, 20 May and 23 May 2018 (22, 51 and 33 cases)
with the primary May tag. Keep the prior seven dates as the
reference. Applying the learned rule unchanged saves 0.225 ms,
from 41.765 to 41.540 ms. Repetition is better at 39.708 ms.
Only April
improves, by 2.833 ms. The two May dates lose 1.602 and
0.555 ms. Drop one date and gains span −1.079 to +1.139 ms. These three
dates miss the four-date minimum. The birth recording stays out
because its role numbers are generated by overlap timing.

The original labels are local. Reused calls, uncertain sources,
selection and shared activity remain. A different context forecast,
a different sample, a response depending on more than this one
deviation or a change in the pairing can escape this limit.
The next test needs independently localized calls with verified
coverage. Freeze the response before assigning new dates.

[Derivation, data credits and exact commands](method.md)
