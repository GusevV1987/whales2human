# A missing beat did not predict the next entry

No. On seven development dates the last prefix gap does not place another label's next entry, so the prediction is retired. Transfer stays inconclusive. A label is local to one recording, not a wearer. A missing mark is not an absence.

## Gate

Fences are in the [plan](plan.md). Primary cases need |P−Q| at least 20 ms, equal date weights and hits within 10 ms. Competitors are t+Q, B's Q clock, t+P/2 and t+1.5P. Under 20 entries or 3 dates, stay inconclusive. Otherwise retire unless t+P saves 5 ms and 10 hit-rate points against both B competitors, beats both phases, and beats Q after every one-date deletion. A lead must also beat the next same-call A mark, be closer than that mark, keep that count in both subsets, have rotation tail at or below 0.05, and agree on transfer.

## Pins and replay

Use the same [input paths](../specificity.md) as the role check,
including the S88A directory for the Assayag table.

[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues) (2024, [10.1038/s41467-024-47221-8](https://doi.org/10.1038/s41467-024-47221-8)), revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e`, [sperm-whale-dialogues.csv](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv), SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`, CC BY 4.0, no code-repository license found. [Which recordings count](../../experiments/README.md#which-recordings-count) keeps tags 106a, 114b, 119a, 061b, 078a, 085a and 090a on 16, 24 and 29 April 2014 and 2, 19, 26 and 31 March 2015. Keep 2,491 of 3,840 rows and 13,973 marks. Exclude 1,349 later-date rows.

[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment) (2026, [10.1080/09524622.2026.2684665](https://doi.org/10.1080/09524622.2026.2684665)), revision `aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, Apache 2.0 code, no dataset license identified. Only tag 103a on 12 April 2016, focal assignment, recording, start and intervals, placed at `S88A/` per the [third-click replay](../../experiments/README.md#other-recordings). That is 134 calls in 14 recordings. Leave 3,799 of 3,933 rows unread.

[Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings) (2025, [10.1038/s41598-025-97009-z](https://doi.org/10.1038/s41598-025-97009-z)). Match [experiments/inputs.sha256](../../experiments/inputs.sha256). All pinned sheets matched. xlrd 2.0.2 reads sheet one, times from column five. Kept calls are 171 for 140b, 140 for 143a and 88 for 140a. Tag 140a only replaces 140b. Skip `sw140b_Coda_27` and `sw143a_Coda_8` (116 rows) and eight blank-role 140b sheets (243 rows). Do not use an S05 number as a role.

From the clone root, with Python 3.12, NumPy 2.4.6, xlrd 2.0.2 and `$D` outside the clone, run

```sh
python3 -B -I research-notes/ghost/handoff.py "$D" --rows "$D/ghost-cases.csv"
python3 -B -I research-notes/ghost/rotation.py "$D/ghost-cases.csv"
```

Plan `4678897c`, scorer `9fe85412` and exact rotation `6094cb3d` were not edited later. One core under 46 MB printed these counts.

## Development

Primary entries are 52, on 7 dates and 31 recordings. Equal-date errors in ms are P 126.354, Q 120.306, Q clock 140.257, half gap 128.293 and 1.5 gap 164.758. Hits are 4.42, 1.19 and 5.61 percent (3, 1 and 4 of 52). Two more miss P by 10–20 ms. The same-call A sham is 1,079 marks, 17.099 ms and 49.95 percent hits. P is 6.048 ms worse than Q and 13.903 ms better than the clock, but the clock hits 1.19 points more often. The hit gain against Q is 3.23 points. Half and 1.5 both lose. Every one-date deletion leaves P worse than Q by 2.803–11.139 ms.

N, P, Q, clock in ms, then P hits. 2014-04-16, 3, 159.955, 142.329, 177.347, 0/3. 2014-04-24, 1, 52.424, 26.908, 140.912, 0/1. 2014-04-29, 2, 220.354, 225.658, 218.885, 0/2. 2015-03-02, 21, 189.267, 186.762, 202.142, 0/21. 2015-03-19, 6, 76.207, 100.709, 86.883, 0/6. 2015-03-26, 12, 72.290, 67.055, 56.863, 2/12. 2015-03-31, 7, 113.980, 92.724, 98.764, 1/7.

The only Q hit is 1/12 on 26 March. Clock hits are 3/12 that day and 1/7 on 31 March. Of 13,973 marks, 1,738 are primary and 995 similar-rate. Drops are 4,969 early, 2,501 prefix, 1,233 unstarted, 890 bad B gap, 857 no other label, 703 outside 50 ms to 20 s, 72 within 2 ms, 12 tied anchors and 3 tied B times. On 20 continuation entries the later A mark is 25.072 ms from t+P and the entry is 77.887 ms away, with A closer on 19. No split row is removed. Similar-rate error is 105.093 against 102.486 ms.

## Rotation and transfer

Ties are dropped, including 4 anchors on transfer and 4 on the 140a swap. Cycling P within recording and role pair, delays fixed, draws 9,999 shifts from NumPy `default_rng(431)`, allows zero, and uses an add-one lower tail. On 20 movable entries and 4 dates, error is 102.442 ms against a 96.712 ms mean, tail 0.9229. Exact cycles are 1,152, with 1,056 at least as close and 96 ties, tail 0.9167. Phase rounding moves under 0.0001 ms. Another draw order gives 0.9095. No later commit changes a count.

Tag 103a on 12 April 2016 issues no forecast. Tag 140b on 20 May 2018 has all 16 primary entries in 3 recordings, 188.996 against 161.952 ms, hits 0 and 1. All 84 cycles of 14 movable entries are at least as close, 4 tied, tail 1. Tag 143a on 23 May has no primary entry. Its 6 entries and 4 from 20 May are similar-rate only. Replacing 140b with 140a leaves 9 entries, 81.862 against 65.999 ms, exact tail 0.2 (2/10, 1 tie) and sample tail 0.2039. Both stay under the gate.

## Counterexample

On 29 April 2014, `sw119a001_3559` row 3448 is click 3 of label 2, gap 220.567 ms. Row 3447 is click 5 of label 1, gap 136.775 ms. Row 3449, label 1 click 1, follows 42.575 ms later, missing t+P by 177.992 ms and t+Q by 94.200 ms. A's later mark is 71.775 ms from t+P. Echoes, attribution, travel time and annotation rules remain open. This is not reception, copying or an answer.
