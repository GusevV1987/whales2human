# The narrow effort-rank test stayed inconclusive on the 2019 pairs

21 December 2026 UTC. The primary 2019 comparison fell short of the planned support. Every pair missed the requirement of ten leader-only cases and ten neither-marked cases. The rule therefore stays unscored as a pass or a retirement on that table. A wider diagnostic that drops the 50 m depth-gap restriction switched ranks on 36.3% of leader-only cases, below the required half.

This is an exploratory reanalysis of already studied Norwegian tag records. It scores sensor readings of stroke count in 2019 and overall dynamic body acceleration in 2005. Hearing, cooperation and intent stay outside the tables.

## Frozen prediction

The [plan](plan.md) was frozen on 20 December 2026 at 23:18 UTC. It predicted that three minutes after the higher-effort animal alone starts a feeding buzz, the lower-effort animal would more often overtake it by increasing its own effort than by waiting for the first animal’s effort to fall. A later rank switch counts against a tie. The primary contrast is the rise of the lower animal minus the fall of the leader. The plan required that contrast to beat the same selection on neither-marked minutes by at least 10 percentage points, with a rank switch on over half the leader-only cases.

## Sources and use

Credit Wensveen and colleagues for the 2019 supplement pinned in the [2019 timing plan](../recency/plan.md), SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`. Effort is the fluke-stroke count. The 2005 table is [S23](../../SOURCES.md#s23-norway-sonar-states), CC0, SHA-256 `a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797`, with clocks from [S95T](../../SOURCES.md#s95t-norway-deployment-clocks). Keep source files outside the public tree, link to the archives, and leave archive code unexecuted. Geographic records stay unused. A zero flag means the start was unmarked. Distance between animals is unmeasured.

## Narrow 2019 primary

Use experiments 1, 3, 8 and 9, the two main wearers in each pair. Align the second tag to the nearest minute start of the first, strictly under 30 seconds. Both depths must be at least 100 m, less than 50 m apart, and changing in the same direction. Outcomes are the bins starting 180 seconds later.

| Experiment | Pair | Eligible | Leader-only | Neither | Switches |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | 241a/241b | 49 | 9 | 18 | 4 of 9 |
| 3 | 244a/245a | 3 | 1 | 1 | 0 of 1 |
| 8 | 255b/255c | 0 | 0 | 0 | none |
| 9 | 259a/259b | 6 | 2 | 0 | 1 of 2 |

Support failed on every pair. Experiment 1 came closest, with nine leader-only cases. Experiment 8 kept zero narrow rows. In experiment 8 the other filters left 64 rows, all of which failed the 50 m depth condition. Across the 12 narrow leader-only cases, 5 ranks reversed. One of those 5 would still reverse if the lower animal kept its current effort.

The strongest counterexample is experiment 8. The pair from the earlier timing morning has zero narrow eligible minutes, so the planned primary stays unscored there. Experiment 1’s ten-minute flag history is descriptive, with 7 leader-only cases and a contrast of −0.143.

Worked narrow row, experiment 1, 29 August 2019 at 14:02:16.2 UTC. Tag 241b fell from 8 to 5 after a marked start. Tag 241a rose from 5 to 7 with an unmarked start. Both changes were necessary to switch rank. The decline alone produced a tie, and the rise alone still left the second tag below the first.

## Wider 2019 diagnostic

Dropping the 50 m gap gives support on all four pairs. Equal-pair leader-only means are switch rate 0.363, rise 0.242, fall 0.132, and contrast 0.110. Neither-marked contrast is −0.058. The 10 percentage-point gaps would be met. The switch rate stays below half, and the contrast is negative on experiment 3. Hour deletion stays positive on experiments 8 and 9. This wider table is a diagnostic beside the narrow primary.

| Experiment | Leader-only | Neither | Switches | Contrast | Neither contrast |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 46 | 83 | 18 of 46 | 0.000 | −0.012 |
| 3 | 17 | 22 | 5 of 17 | −0.059 | 0.000 |
| 8 | 30 | 17 | 13 of 30 | 0.167 | −0.059 |
| 9 | 12 | 25 | 4 of 12 | 0.333 | −0.160 |

## 2005 stress test

A Baseline-only mask is empty on 199a, 199b and 199c. Those tags carry the labels `post SON 05` and `SON 05`. The scored 2005 mask is `post SON 05` with received level at or below zero on both tags in the window. That mask is a post-exposure remainder. It is a separate instrument from the 2019 stroke counts.

Narrow 2005 leader-only / neither counts are 4 / 15, 1 / 15 and 0 / 2. Three narrow swaps still happen with the lower animal’s effort held fixed. Wide 2005 equal-pairing contrast is −0.117. Swaps number 15, of which 10 still happen with the lower animal held fixed. Neither-marked contrast is positive on all three wide pairings, the reverse of the leader-only contrast.

Worked 2005 narrow row, 18 July 2005 at 17:52:15 UTC. Tag 199a fell from 35.10 to 20.94 after a marked start. Tag 199b moved from 31.96 to 26.59 with an unmarked start. The rank switched because the leader fell. A synthetic leader falling from 10 to 3 while the other animal stays at 4 produces the same kind of swap.

## Reproduction

Use Python 3.12.3 and the [Norway environment](../norway.md#reproduction). Place the two public tables in a directory D outside Git. Confirm the hashes above.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
"$P" -I research-notes/effort/swap.py
"$P" -I research-notes/effort/swap.py "$D/spermwhale_sonar_state_series.csv" "$D/Supplementary_data.Rdata"
```

A replay on 21 December 2026 matched the earlier JSON, including the inconclusive verdict and the four 2019 pair counts. A separate reconstruction matched the same support failure and the same narrow switch counts.
