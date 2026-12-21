# A timing rule that recovers the birth labels fails on three other tables

20 December 2026 · Local companion to [the birth-label correction](https://github.com/DenisSergeevitch/whales2human/pull/159). This compares measurement systems on previously examined recordings. It introduces no new whale encounters.

The birth annotation number can be generated from intervals and row order alone. One possible explanation is that the same calculation would also reproduce numbers assigned by independently tracking callers. It did not reproduce the other tables, even with an extremely generous advantage. This confines the warning to the particular field we checked. The failure to reproduce a different system leaves its accuracy as a caller identification method unresolved.

## How much information do these intervals contain?

Apply the [overlap rule](../experiments/birth_labels.py) to each recording. The number is one plus the highest number still active, starting over at one if none remain. Count contact at an endpoint. Sort ties by row. Round the first time and each gap to nanoseconds. Use workbook endpoints for the May data.

Let the calculation see the answers and pick the best label for each number in each recording. That gives an upper bound for any fixed conversion of this one number to a label in that recording. Compare that ceiling to simply choosing the most frequent label per recording. No attempt was made to learn a conversion for unseen data.

| Input | Recordings | Rows | Most common | Best possible conversion | On recordings with >1 label | Mean ceiling across dates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [S01](../SOURCES.md#s01-dominica-dialogues), one tag on each of 7 dates | 103 | 2,486 | 1,368 | 1,526 | 1,367 / 2,327 | 68.47% |
| S01, all 13 views of those dates | 153 | 3,023 | 1,725 | 1,911 | 1,640 / 2,752 | 69.65% |
| [S19A](../SOURCES.md#s19a-retagged-deployment), sw103a only | 14 | 134 | 83 | 88 | 77 / 123 | 65.67% |
| [S04](../SOURCES.md#s04-may-recordings), two May dates | 13 | 311 | 200 | 218 | 186 / 279 | 70.93% |
| S04, alternate tag on 20 May | 4 | 88 | 53 | 58 | 58 / 88 | 65.91% |
| [S05](../SOURCES.md#s05-birth-encounter), one birth | 17 | 5,730 | 3,969 | 5,730 | 5,730 / 5,730 | 100.00% |

Every row in the table is a distinct analysis. S01 samples overlap, as do the two presentations of 20 May. The last column gives a date equal weight irrespective of how many observations that day contributed. These are descriptive limits on finite tables. The date count is one for both sw103a and the birth.

## Why exact recovery fails elsewhere

One counterexample rules out a perfect conversion. In each example both rows received the same calculated number, 1. Rows are one-based with headers on row 1.

| Recording | Rows | Original labels |
| --- | --- | --- |
| S01 `sw106a002_9999` | 3130 and 3132 | 1 and 2 |
| S19A `sw103a001_3479` | 3094 and 3096 | 2 and 1 |
| S04 `sw140b_Coda_11.xls` | 2 and 3 | 1 and 0 |
| S04 `sw140a_Coda_15.xls` | 2 and 3 | 0 and 1 |

The two S04 labels distinguish the wearer from the rest. Different label granularity, timing precision and decisions about including overlapping calls all affect this diagnostic. Only 8 S01 rows among 3,023 share exact starts with another row, versus 188 in S05. S04 and the selected S19A deployment have no tied starts.

## Reconciliation and sensitivity

The [plan](specificity-plan.md) called for reporting invalid spans but left zero duration unspecified. Our first implementation excluded zero-duration records. An independent implementation kept them as points. The difference involved seven S01 rows, five of those on the primary tags, and S05 row 1625. Keeping every point gives **5,731 of 5,731** direct S05 matches, which agrees with [the published calculation](https://github.com/DenisSergeevitch/whales2human/pull/159). S01 changes to 1,527 of 2,491 on primary tags and 1,913 of 3,030 overall. All other counts are unchanged outside those two archives. Both implementations agreed on row counts, label counts, majority scores and upper bounds for all 201 recording or worksheet identifiers under the same convention. This resolves the denominator difference without changing the conclusion.

S01 excludes 810 rows outside the seven development dates, S19A excludes 3,799 outside sw103a, and S04 excludes 359 rows in ten sheets. Two sheets have disputed assignments and eight have missing focal information. See the [original input inventory](../experiments/README.md) and [transfer plan](../experiments/third-click-transfer-plan.md). No source files are included.

From the checkout root, set D to the external folder with the four inputs from the transfer experiment. Python 3.12.3 with xlrd 2.0.2 was used. The script checks the input digests and prints the first differing pair in each recording where available.

```sh
python3 -I research-notes/specificity.py "$D" --details
python3 -I research-notes/specificity.py "$D" --details --include-points
```

For this replay and [the missing-beat test](ghost/results.md), save
the [S19A release](../SOURCES.md#s19a-retagged-deployment) as
`$D/S88A/dswp-2014-2016-retagged-maor-2025.csv`. S88A was our
working filename prefix for the same bytes. The SHA-256 check
must match the public ledger.
