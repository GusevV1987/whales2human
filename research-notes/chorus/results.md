# Two companions’ overlapping minutes left a small gain that failed the planned defenses

21 December 2026 UTC. On 18 July 2005 and 12 September 2019 the coarse overlap forecast lowered average natural-log loss on both occasions. Lower is better. The gain was **0.000265**. The planned defenses then failed. A later check of closer start times on the 2005 day raised loss, so that finer increase is retired.

These are exploratory reanalyses of already studied Norwegian tag records. They score marked starts of rapid feeding buzzes. Hearing, distance, recording coverage and a species-level pattern stay outside the tables.

## Frozen predictions

The [coarse plan](plan.md) was frozen on 20 December 2026 at 22:48 UTC. It predicted that when two companions’ occupied minutes overlap more than their own activity would suggest, a third tagged whale would more often show a marked start in the next minute. The forecast adds 4 log(1.25) times that overlap score to the recipient’s own log odds. The reverse sign is the competing prediction.

The [precise plan](precise-plan.md) was frozen the same day at 22:56 UTC. It predicted that, with occupied minutes held fixed, archived starts within 10 seconds would lower loss relative to the coarse forecast.

## Sources and use

Credit Isojunno and colleagues for [S23](../../SOURCES.md#s23-norway-sonar-states), CC0, SHA-256 `a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797`, and Teloni and colleagues for [S95T](../../SOURCES.md#s95t-norway-deployment-clocks). The 2019 supplement is pinned in the [2019 timing plan](../recency/plan.md), SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`. The 2005 event table is Data Sheet 1 from Isojunno and Miller (2018), ZIP SHA-256 `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5`. Keep source files outside the public tree, link to the archives, and leave archive code unexecuted. A zero flag means the start was unmarked. Distance between animals is unmeasured.

## Coarse overlap

Training used nine other 2005 deployments (7,182 rows) and four 2019 tags (3,499 rows). Each 2005 wearer is the recipient in turn. In 2019 the recipients are 255b and 255c. The third wearer 255d supplies donor history. Tag 254a is a same-minute comparison.

| Occasion | Recipient | Minutes | Starts | Own loss | With overlap | Reverse |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2005 | 199a | 654 | 60 | .253959 | .253272 | .254676 |
| 2005 | 199b | 652 | 140 | .262891 | .263046 | .262753 |
| 2005 | 199c | 658 | 140 | .164345 | .164210 | .164487 |
| 2005 | equal wearers | 1,964 | 340 | .227065 | .226842 | .227305 |
| 2019 | 255b | 223 | 70 | .436767 | .435747 | .437860 |
| 2019 | 255c | 223 | 93 | .274063 | .274466 | .273698 |
| 2019 | equal wearers | 446 | 163 | .355415 | .355107 | .355779 |

Support passed on every recipient. Constant donor lists leave the overlap score at zero on 570, 531 and 525 rows in 2005 and on 133 and 132 rows in 2019. Of 2,626 possible 2005 target minutes, 30 lacked own history and 632 lacked donor coverage. In 2019, 23 donor histories were incomplete and one 255b target minute after 12:55 was incomplete.

The four-minute update plus overlap beat that update alone on both occasions. Hour omissions, quiet subsets, the 2005 start toggles and the 254a substitute all left the occasion gains positive.

The strongest counterexample is recipient-level. Wearers 199b and 255c scored worse with overlap than with their own history alone. Dropping 199a reversed the 2005 gain to −0.000010. Dropping 255b reversed the 2019 gain to −0.000403. A rotation of the second donor beat the observed alignment on both occasions. Observed rank among 100 joint rotations was 11 of 100 in 2005 and 27 of 100 in 2019. Minute bins leave a true coincidence indistinguishable from a sequence of starts inside the same marked minutes.

Worked 2005 row, 199a at 17:41:47 UTC, unmarked, own probability 0.004863, overlap −0.085879. Worked 2019 row, 255b at 09:11:43.2 UTC, unmarked, own probability 0.115017, overlap −0.03.

## Precise starts on the 2005 day

The same 1,964 opportunities entered the finer check. Twenty-eight histories were dropped for the two known archive mismatches on 199a. Another 1,570 lacked a start on at least one donor. The kept set is 366 forecasts, 112 / 130 / 124 by wearer, with 21 / 12 / 26 starts. Those histories reuse 363 distinct archived starts. They are repeated views of one shared day.

| Forecast | Equal-wearer loss | 199a | 199b | 199c |
| --- | ---: | ---: | ---: | ---: |
| Coarse overlap | .252152 | .426734 | .271001 | .058722 |
| Closer starts | .252525 | .427786 | .271124 | .058664 |
| Reverse sign | .251789 | .425692 | .270893 | .058782 |
| Own history | .253402 | .430747 | .270522 | .058936 |

The closer-start gain versus the coarse forecast is **−0.000372**. Wearers 199a and 199b lost. Wearer 199c gained 0.000058. The reverse sign scored better than both the coarse forecast and the proposed increase. The 5 second threshold kept the negative sign. The 20 second threshold flipped the pooled gain to +0.000180. One-hour deletions on kept hours stayed negative. The coherent named-tag tail was 0.847 of 216,000 arrangements.

Worked row, 199a at 17:41:47 UTC, donors with 1 and 13 starts, 0 of 13 pairs close, closer-start score −0.000449.

## Reproduction

Use Python 3.12.3 and the [Norway environment](../norway.md#reproduction). Place the three public files in a directory D outside Git. Confirm the hashes above. Save the 2018 ZIP under a local name and pass that path. Optional case tables stay outside the checkout.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
"$P" -I research-notes/chorus/check.py
"$P" -I research-notes/chorus/check.py "$D/spermwhale_sonar_state_series.csv" "$D/Supplementary_data.Rdata"
"$P" -I research-notes/chorus/precise.py
"$P" -I research-notes/chorus/precise.py "$D/spermwhale_sonar_state_series.csv" "$D/Data_Sheet_1.ZIP"
```

A replay on 21 December 2026 matched the earlier scores, including 2,410 coarse rows. A separate reconstruction of the finer check matched the same 366 forecasts.
