# Letting the second beat finish did not rescue the prediction

**Repeating the last interval still won on all three April dates.**
In the original comparison its average error was 42.04 ms, compared
with 42.94 ms for the proposed adjustment. When the next eligible
click could finish the previous response before starting a new one,
the comparison was **42.25 vs 43.14 ms**.

This is an exploratory follow-up to
[@vezmenov’s transfer](https://github.com/DenisSergeevitch/whales2human/pull/450)
of the [two-gap prediction](https://github.com/DenisSergeevitch/whales2human/pull/421).
The initial scores were known. Our [two restrictions](plan.md)
and [spread convention](width-plan.md) were recorded before
computing the new scores. No parameters were refit.

## Why the earlier test could miss a response

Suppose the last gap is L. The forecast moves the next click by
a small amount x, using the other train’s phase, then returns to
the original schedule. The two predicted gaps are L + x and L − x.
Issuing the same rule at the next click can give the second gap
two different predictions. To prevent this, reserve the next
position on a train whenever it issues a forecast. This also applies
if the forecast later turns out to be unscorable.

| April 2024 | Original scored | After reservation | Repeat L, ms | Move and return, ms |
| --- | ---: | ---: | ---: | ---: |
| 9 April | 634 | 346 | 31.570 | 32.885 |
| 15 April | 126 | 72 | 56.734 | 57.095 |
| 24 April | 575 | 309 | 38.443 | 39.426 |
| Equal-date mean | 1,335 total | 727 total | 42.249 | 43.135 |

There were 782 issues on these dates after reservation. Of these
55 lacked a usable pair of returns. Both March scores also favored
repetition after reservation, with 299 usable out of 322. The
planned improvement of 0.5 ms failed. This schedule stops adjacent
issues on the same train. It can still reuse histories and other
trains. It does not make 727 independent observations.

[The original calculation](https://github.com/DenisSergeevitch/whales2human/pull/450)
of the endpoint comparison agrees with both our replays.
If the prediction must keep the two intervals' sum at twice
the **median** P, even choosing x after observing both future
gaps y and z cannot beat |y + z − 2P| / 2 in mean absolute error.
This follows from the triangle inequality. That lower bound on
the original April cases was 44.150 ms, already worse than L.
For the reserved set it is 44.712 ms.

## Do the labels agree with another sound feature?

The interval between pulses within a click (IPI) is a different
measurement from the interval between successive clicks (ICI).
We looked for two trains with mean IPIs separated by more than
the sum of their within-train standard deviations. We kept the
original partners or abstained. We did not look for replacements.

With the spread requirement alone, 760 scored issues remain in
April. **Every 24 April issue drops out**, leaving only two dates.
The comparison is inconclusive. On the two supported dates the
errors are 43.193 vs 44.059 ms. Using sample rather than population
standard deviations, rebuilding means from the visible sequences,
or excluding anomalous summaries did not change these counts or
scores. Applying both restrictions leaves 418 scores on the
same two dates.

A successful separation could not establish independent identity.
The [article’s acoustic analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC12269786/)
says the people annotating trains used click shape, ICI and IPI.
The IPI measurements also include observations later in a recording.
We used this screen only to challenge the assignments retrospectively.

## A spreadsheet check for future reuse

The IPI sheet has 736 numeric pulse measurements in 75 sequences.
Use the annotation counter in column D and verify the recording
and label within each run. Four values in G differ by more than
0.000001 ms from the mean of F across those rows. G27 is a
constant. G35 and G348 omit the first measurement of their
respective groups. G179 averages F179 through F195 while the next
label starts at row 189 in the same recording. The difference from
the ten-row average is −1.265625 ms.

The H cells are squared contributions. The sum in I has squared
units. Nine stored sums differ from the population variance by
more than 0.000001 ms². We do not assume which observations the
authors intended to retain. Under the specified lookup, 30 of 36
ICI blocks match a unique IPI group. None of those 30 uses a
discrepant group. The spreadsheet check gives no reason to
change the earlier forecast scores.

## Credit and replay

S424M · Séréna Laurent, Marion Poupard, Célia Ortolé, Céline Valin
and Benjamin de Montgolfier, [PeerJ 13 e19614](https://doi.org/10.7717/peerj.19614),
2025, [supplement 11](https://doi.org/10.7717/peerj.19614/supp-11),
CC BY 4.0. Credit Aquasearch and the original human annotators.
Only the timing and grouping columns are used. The [replay](check.py)
checks the original digest, reports the count at each gate and
stops if the earlier five scored dates do not reproduce. It does
not evaluate spreadsheet formulas. To check the cell ranges,
inspect G27, G35, G179 and G348 in the original IPI sheet.

Use Python 3.12.3 with openpyxl 3.1.5. Put the original sheet
outside the checkout. Do not run any macro.

```sh
D=$(mktemp -d)
curl -q --proto '=https' -fsSL --max-filesize 286508 \
  'https://pmc-oa-opendata.s3.amazonaws.com/PMC12269786.1/peerj-13-19614-s011.xlsx' -o "$D/table.xlsx"
python3 -I research-notes/martinique/check.py "$D/table.xlsx"
```
