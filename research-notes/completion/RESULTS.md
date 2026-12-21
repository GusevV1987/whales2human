# Results

The shipped program reproduces the 15-addition witness. Counts
from other searches below are notebook diagnostics. The witness
uses the inclusive 0.100 s edge. A different rounding or edge
rule could change it. This is an existence result under the
stated timing convention, with no robustness claim.

Independent rebuild of the retagged development table: 2,462 starts,
1,817 with fewer than two other roles, 274 history fails, 1 missing
second mark, 114 later starts by the decision, 256 issued. Of those
256: 77 paired returns. Recency 47, resemblance 37, lead +10.
Unresolved issued forecasts: 179. Resemblance-disagreeing unresolved:
70. Old issued-set bound: −60 to +80.

Later views: 27 issued, 4 paired, 2 versus 2. Dialogue table on the
same development views: 290 issued, 96 paired, 57 versus 43. Those
panels are baselines. The completion search targeted the retagged
development 77.

## What a shared timeline can do

At most one addition, outcome-only. At most 7 disagreement-unresolved
windows cover any one time. Each newly scored disagreement C-first case
can reduce the difference by at most 1. The original lead is +10, so
one outcome-only addition cannot reverse the comparison. A bounded
outcome-only search of 7,180 placements preserved the 77 orders in
7,038 cases and reduced the lead only to +6.

At most one addition, full rescan. A bounded grid of 12,722 placements
preserved the 77 orders in 10,918 cases. The best remaining lead was
+5, with 3 pick changes. No tie or reversal was found. This is not a
proof that every continuous one-addition placement is impossible.

More additions, outcome-only. A pack of 65 individually feasible
C-first disagreement cases used 129 additions and reversed the
outcome-only score, while leaving the 77 orders scored. Full rescan
rejected that pack: issued forecasts rose to 332, and 6 of the 77
winners changed. Outcome-only reversal is not a physical completion.

History-clean additions. Ten disagreement cases could be completed
without rewriting a later original issued history. That pack kept the
77 orders under full rescan and reduced the original-forecast lead
from +10 to +6. It did not reverse the comparison.

Certified completion, more than one addition, full rescan. Fifteen
added starts in 4 recordings, opening gap 0.2, no time collisions.
All 77 original pairs remain scored with the same B/C, winner, returns
and picks.

- Original 256 forecasts after completion: 101 scored, recency 55,
  resemblance 56, difference −1.
- Full completed annotation: 293 issued, 104 scored, recency 58,
  resemblance 59, difference −1.

The published lead is reversed on both named scored sets. The original
conditional result remains 47 versus 37. The old bound remains −60 to
+80.

An independent recount recovered the same base counts, the same 15
additions and 4 recordings, zero collisions, and the same post-completion
scores and preservation zeros.

`reproduce.py` regenerates that certificate from the pinned tables and
checks the same aggregates. It prints no insertion times.
