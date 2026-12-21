# A recording number can reveal part of an ending that was meant to be hidden

On one annotated birth encounter, replacing a call with a one-microsecond placeholder and **then recalculating the numbering** changed the surrounding labels for 664 of 1,419 selected examples. In 530 the original example would no longer qualify. That is a property of the table under the timing rule found in [#159](https://github.com/DenisSergeevitch/whales2human/pull/159). The existing [masked reconstruction study](https://github.com/DenisSergeevitch/whales2human/pull/114) intentionally fixes the original labels for both models. This check does not overturn its comparison or attribute its score to a software mistake.

[The plan](interval-plan.md) was recorded before counting these constraints. We had already seen the annotations. This exercise is a mathematical reanalysis of one recording day, not validation on an independent population.

## A short example

Suppose calls start at 0, 0.4 and 0.9 seconds, numbered 1, 2 and 1. The timing rule gives an incoming call one more than the largest number still open. Contact at a shared endpoint counts. Call 1 must therefore last **at least 0.4 seconds and less than 0.9 seconds**. This follows even if every click after each starting time is hidden. It cannot establish which whale made any of the calls.

## All compatible endpoints

Within one file, order the calls by start time and then row number. For a call with number k:

1. Find the first later row with a number no greater than k. Its start is a **strict upper limit** on the end time of the current call. If there is no such row, the table gives no finite ceiling.
2. Before that row, take the last later start numbered k+1. That time is an **inclusive lower limit** on the end. If none exists, use the current start.

These limits are exact under the timing rule, including when several calls start together. Necessity follows because any still-open k forces the next number above k. Whenever a k+1 starts, an active k must exist. At most one k can be active, so the last eligible k must still be open then. For sufficiency, first check that every number greater than one has such a predecessor and that no interval is empty. At any proposed start numbered j, the upper limits exclude every earlier rank at least j. If j exceeds one, the required predecessor remains open by its lower limit. The largest active rank is therefore j−1. Induction over rows gives every proposed number for any simultaneous choices of ends within the intervals. Any duration constraints from individual clicks would narrow the possibilities further.

This result is conditional on a reconstruction that fits the published annotations. It makes no assertion about which algorithm originally produced them. The [S05 source](../SOURCES.md#s05-birth-encounter) credits Aluma et al., Project CETI, DSWP and the University of Haifa annotation team.

## What the numbers can and cannot reveal

We wrote the intervals from a stripped table containing only file, row, onset and number. Before reading the gaps again we hashed the interval output, SHA-256 `72a42ebee2fe38f226f429e1cccbb9ddcf6eb1987dd8087d16fc8bfa8e33436d`. All 5,731 marks in 17 files were consistent. Choosing every lowest allowed end simultaneously recovered the original labels, as did choosing each largest finite integer end, substituting a late value for unbounded intervals. Sixteen random joint choices per file also passed. Moving a single end just past either bound failed in all 1,654 applicable lower and 5,712 upper checks. Reversing ties made 16 of 17 files inconsistent. Rotating the labels by one row made 16 of 17 inconsistent as well.

- A positive duration floor exists for 1,654 calls. Of 5,712 finite intervals the median width was 1,995.9 ms, and only two were 100 ms wide or narrower. The shortest was 71.2 ms. A constraint rarely gives a precise duration.
- Using one second as the cut, 552 calls must be shorter and 30 must be at least that long. The other 5,149 are unresolved by these intervals.
- There were 1,762 starts numbered above one. Where the last possible predecessor had a click at exactly that instant, we abstained (124). The number alone, together with the earlier click history through that instant, then implies that the predecessor has a later click in each of the other 1,638 instances. All 1,638 checked out across 1,629 earlier series. This is a logical consequence of the retrospective label construction. Giving a forecaster that label as if it were independently measured could give away the answer.

## What changes on the masked sample?

We reproduced the selection in the [accepted masking analysis](https://github.com/DenisSergeevitch/whales2human/blob/b909aaf13cf7626e7b73068d01e27c2dc7b4a448/experiments/masked.py). The original target has a previous and following same-number call and at least one other-number start on each side. No gap to a same-number neighbor exceeds 30 s. Invalid timing and starts within 2 ms are excluded. The sequential exclusions were 186 file or role edges, 339 long gaps, 3,398 missing intervening calls, seven quality failures and 382 close starts. That leaves 1,419 eligible masks.

We changed one target duration at a time after the original quality screen and re-applied the mathematical numbering rule. The number of the target itself never changed. The next call with its number changed 564 times. The 530 lost examples lacked an intervening other-number call on one side. The remaining 34 had a different neighbor. Dropping any one recording, the share with any label change ranged from 44.6% to 48.0%.

For comparison, predict the duration of the nearer same-rank neighbor by start time. Constrain that duration first by the next same-rank start alone, which both original methods can see. Then give it **all** the derived bounds, using all intervening numbers. Both calculations are offline. The latter receives more information. If the true value is inside an interval, projecting a prediction into the interval can only reduce or preserve absolute error.

| Sample | Cases | Any label change | Lost | Neighbor MAE | Next start only | All bounds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All masks | 1,419 | 664 | 530 | 155.63 ms | 154.86 ms | 144.13 ms |
| Greedy non-overlapping windows | 394 | 201 | 176 | 159.98 ms | 159.98 ms | 151.92 ms |
| Windows with two numbers | 754 | 231 | 231 | 148.77 ms | 147.41 ms | 139.02 ms |

Only 88 of 1,419 neighbor predictions moved under the full bounds. The overall gain ranges from 8.70 to 12.78 ms after dropping one file at a time. This is an example of information in additional labels. There is no fair comparison here between that projection and the published regression. Every file covers the same birth. The three non-birth dates of the original transfer are unaffected.

## Independent checks

A second implementation worked only with the stripped start/rank file. It derived the same necessary and sufficient bounds, matched the complete bounds file byte for byte, and found no counterexample in its exhaustive small examples. Another implementation reproduced each of the 1,419 mask identifiers and all 4,257 duration-loss values. Its first comparison used the sharp lower bound even in the looser scenario and stopped looking for the next equal number at an earlier smaller number. We corrected those definitions, and the per-case numbers agreed. The alternative using the full floor and only the loose ceiling gives 147.24 ms error overall.

## Replay

Python 3.11+ with the standard library. Set D to the external input directory containing the original S05 CSV, and X to a new, empty directory outside the checkout. The first stage emits only a local projection and derived bounds. The second reads the gaps and tests the constraints. The scripts check the two source projections and the saved bound digest. Keep detailed rows private.

```sh
python3 -I research-notes/interval_bounds.py --strip "$D/S05/Haifa_annotations.csv" "$X/starts.csv" "$X/bounds.csv"
python3 -I research-notes/interval_check.py "$X/starts.csv" "$X/bounds.csv" "$D/S05/Haifa_annotations.csv" --rows "$X/changes.jsonl"
```
