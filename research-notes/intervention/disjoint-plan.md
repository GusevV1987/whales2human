# Can we keep both directions without sacrificing a single nonoverlapping window?

21 December 2026. Exploratory follow-up to the [registered local
simulation](plan.md). We have seen the exact-event scores and a
few early pressure trials. The original chronological disjoint
sweep can consume every usable history in one direction. In an
independent calculation that happened in 175 of 200 exact
two-gap simulations. We have not computed the following
replacement or used it to pick any new settings.

## Proposal

Use all scored rows, including a separate run on the schedule
that skips the next opportunity on a path. Preserve original
chronological ordering by the focal fourth pulse. A row reads
four consecutive marks on one path and six consecutive marks on
the other including both returns. Require ten different sample
numbers and no shared sample between selected rows. If different
paths have exactly coincident marks anywhere used by the rows,
report a tie in the input and abstain in this replacement. Count
the trial as a non-recovery. Do not rerun or omit the seed.

Among disjoint subsets containing at least one row in **each**
direction, take one of maximum size. Break ties lexicographically
by the row numbers of the chronologically sorted input, earliest
first. Require at least as many rows as the unaltered forward
method took in total. Otherwise the replacement fails. Do not
look at forecast errors to choose among subsets. A direction
receives half the total weight whether it contains one row or
twenty. Report that support. This is an after-the-record
sensitivity. It cannot decide which click will be detected.

## Claim to test

First, compare whether the two-direction requirement is achievable
without losing a row. Then replace **only** the forward disjoint
requirement of the timing test by the new subset. Retain the
same strict improvement over the median on it. Keep all other
tests. The main comparison is the every-issue rule and the
skipped-issue version is secondary. Use the same 200 paired
seeds, both period sets, exact times and pressure traces, all
three generators. Repeat on the original Mediterranean clip
without changing the verdict. Never read the stored field
waveform in order to set a synthetic threshold.

A useful replacement must increase planted recovery by at least
10 points and reach 90% in **each** period set, at no more than
5% on each alternative. Evaluate this separately on truth and
on the simulated detector, and require both for a positive
reading. Show the effect of simply deleting the disjoint gate.
As a support sensitivity repeat the replacement requiring two
rows per direction, using the same maximum-size tie breaker.

Check exact selection against exhaustive small subsets, and
have an independent implementation check at least the truth
arm. The pressure reconstruction may use an equivalent local
recalculation of the filter's last samples at each decision only
if it reproduces the original full-cut detector trial summaries
on all seeds. For any difference rerun using the full prefix
procedure. The original procedure decides all conflicts.

A pass would concern these controlled schedules only. It cannot
make the field sample independent or establish hearing.
