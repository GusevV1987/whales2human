# Freeze: onset versus ending after the wearer's own clock

Status: **exploratory**. Written before any field cue count for this question.
Snapshot pin: `map/snapshots/2026-12-21T094548Z.jsonl`, SHA-256
`0ae814c6c7304170e31087a1f2742f77d0872dcc88c41db84d2005b285db92f0`.
Heads in that snapshot: #465 `82356744f9dd`, #500 `7223b9069f37`,
#516 `604cad354d2d`, #543 `1907361a96aa`, #551 `fbeed0373eb7`.

This file is the rule. Thresholds below are not retuned after scores.
Implementation bugs in parsing may be fixed. These numbers may not.

## What is being challenged

The live later-date positive is #516: on the May 2018 tags, wearer
starts within 2 s after a non-wearer coda's annotated end are less
common than other moments at the same time since the wearer's own
last coda (reported HR 0.676; gates passed). The author corrected
the omitted-view screen (earlier HR 0.640) and reported that without
two uncertain sheets the interval includes 1. The author also left
the time arrow open: the other whale may end when the wearer is
about to stay quiet.

#465, on 2014–2016, passed its own frozen gates and then withdrew
the wording that the residual is consistent with holding back.
Post hoc, the first 0.25 s after an annotated end was an excess
(O/E 1.47), not a shortage. Same-cluster forecast gain was negative.
Removing pulse-similar "other" codas put the hazard ratio on an
interval that includes 1.

#543 reported that the age of another voice's onset saved log loss
on two of three later dates and failed the seven-date rule. Its
separate 200 ms warning lost on all three later dates. The saved
bits sat mostly 1–5 s after the onset. That is not an immediate reply.

#500 is a retired one-second warning. #551 is an unscored draft.
Neither is recomputed here.

Our earlier onset and May notes are context. They are not the claim
of this freeze.

## Held-out dates

Confirmation dates are 20 May 2018 and 23 May 2018 only.
2014–2016 rows may set the prior-gap cut and may be described as
an exposed check. They do not decide the verdict and are not used
to edit this file.

## Sample

Worksheets are excerpts. Time outside an activity cluster is not
silence. A cluster grows while the next onset is at most 30 s after
the latest last click so far. Follow-up stops at 60 s, at the cluster
end, at a blocked span, or at a duplicate-flagged onset. It never
continues into an unannotated gap and calls that gap quiet.

A wearer case runs from the wearer's own last click. The corrected
#516 eligibility is used: a duplicate flag drops the case only when
the flagged row is the origin or meets the 60 s before the origin.
A flagged onset during follow-up censors there. Sheets with any
non-binary role supply no cases and no cues; their rows can still
flag a cross-tag duplicate. The three overlapping views are a screen
only. Uncertain sheets stay in the primary sample. Dropping them is
a sensitivity, not a second chance to pass.

A cross-tag duplicate needs both trains to have at least two clicks,
the same count, and every gap within 2 ms. A one-click pair is not
treated as a match. Echo copies and shared-click doubles are removed
from cues only.

## Cues at absolute time t

Information time is c = t − 0.25 s. Clicks after c are invisible to
the knowable cues.

- **Naive immediate.** An other coda's annotated last click falls in
  (t − 0.25, t]. This uses the finished annotation.
- **Naive delayed.** An annotated last click falls in (t − 2, t − 0.25].
- **Naive pooled.** An annotated last click falls in (t − 2, t].
  This is the #516 window, scored only as a bridge, not as a new claim.
- **Knowable onset.** Another coda's first click falls in (c − 2, c].
  The start is known when it is heard. No later click is required.
- **Knowable ending.** For some other coda, the latest click at or
  before c falls in (c − 2, c − 0.25]. A quarter second of recorded
  quiet, entirely before the decision lag, has already been seen.
  A later click that the annotation eventually adds is not used.

## Competitor

Risk sets are other wearer intervals on the **same tag** that are
still followed at the same elapsed time since that wearer's own last
click. No coefficient is chosen to maximise a score.

The prior-only, caller-independent restriction keeps a competitor
only when:

- the wearer's previous pause is known inside the same cluster
  (a gap that crosses a cluster boundary is unknown, not a long silence);
- that pause is on the same side of the **2014–2016 median** as the
  event's pause;
- the 2 s window ending at c lies entirely inside the cluster;
- the caller-blind bit agrees: at least one click in (c − 2, c] from
  any row except the origin coda, versus none.

If the window starts before the cluster, the bit is abstention, not zero.
The origin coda's own clicks do not count. Role labels are not used
for this bit. A restricted set of size one is not a comparison: it
enters neither O nor E. Unrestricted same-tag sets keep the event
itself, as in the published expected-count definition.

## Verdict, in this order

Support for a ratio requires expected count E ≥ 8. Otherwise that
arm is **inconclusive**.

1. **Arrow, on the confirmation dates, same-tag risk sets, naive cues.**
   - Immediate ratio ≥ 1 and delayed ratio < 1: the exposed age
     pattern transfers. A pooled shortage is not an immediate
     hold-back. This falsifies that reading of #516.
   - Both ratios < 1: the age pattern does not transfer. Immediate
     and later bins agree on a shortage. That reading survives this arrow.
   - Any other pair: **mixed**. Do not promote it.
2. **Competitor, knowable onset versus knowable ending, restricted
   risk sets.**
   - Ending ratio ≤ 0.8 and onset ratio ≥ 1: an ending-specific
     forecast beats this competitor on the point estimates.
   - Ending ratio ≥ 0.9: the knowable ending does not beat the
     prior-only, caller-blind match.
   - Both ratios < 1 and the onset ratio is less than or equal to
     the ending ratio: any shortage sits on the open onset, not
     on the ending.
   - Otherwise: no ending-specific support.

Same-cluster risk sets, dropping the two uncertain sheets, single-cue
hazard ratios, and 99 within-cluster rotations (`Random(20261221)`,
offsets k/1_000_000) are descriptive. They do not move the verdict.

## What a pass would not mean

A ratio is not evidence that one whale heard the other, chose a
response, or produced a signal. Roles can pool animals. Annotations
can split one animal. Missing marks are not silence. Two dates are
not a species result.
