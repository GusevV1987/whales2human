# Frozen challenge: future-pair conditioning of two-role order

Frozen 2026-12-21 before any score from the source tables in this check.
Public claims already read as text: #668 at head e1b384fd reports 47/77 recency
and 37/77 opening resemblance on paired returns, plus reuse bounds among those
77. Those published numbers are not used as inputs.

## Question

#668 scores which of two recent local roles returns first only when **both**
have a marked return 0.1–12 s after a 600 ms decision. That pair condition is
known only afterward. The challenge asks whether the recency-versus-resemblance
ranking on that selected subset is identified for the prior-only opportunity
set, and whether a single earlier marked return can settle order.

## Rebuild target

Independently reconstruct #668 eligibility and hard-pick counts from the
2014–16 retagged table, one listed view per date:

- Development: sw106a, sw114b, sw119a, sw061b, sw078a, sw085a, sw090a
- Later: sw091a, sw097a, sw100b, sw103a, sw115b, sw133a, sw134a

Stay inside each recording key. Local role labels only. Decision clock is the
stored start plus 0.600 s. History is the prior 30 s. B is the more recent of
the two latest other roles. Require A’s second mark by the decision, no other
start from A through the decision, no tied starts in the history window, and
history rows complete before A starts. Score a pair only if each candidate’s
first later marked start falls 0.1–12 s after the decision and the two starts
differ by more than 25 ms. Never skip an early return.

Hard recency always picks B. Hard resemblance picks the candidate whose last
opening gap is closer to A’s current opening by absolute log ratio; a tie goes
to B. Opening gap is the first stored interval.

A history row is complete only when its stored intervals reconstruct the
ending. A reported duration without those intervals does not verify
completeness. This reading was fixed after an attrition mismatch against the
published 2,462 / 1,817 / 274 / 1 / 114 / 256 development cascade, before
adopting the paired-return scores. A duration-only completeness rule is kept
as a sensitivity, not as the rebuild target.

S01 dialogues are a second table on overlapping development views, not a
pooled sample and not independent encounters.

## Prior-only opportunity set

The opportunity is every forecast issued at the decision, using only history
available then. Future returns are outcomes, not eligibility. Report issued,
both-return scored, one marked return in window, no marked return in window,
too early, and too close, with date denominators.

## When a single marked return can settle order

A single marked return of B or C settles which returned first only if the
other role’s window is under **verified coverage**: a continuous record that
would have marked a return had one occurred. A later mark, a recording key,
tag-on clock, or the annotated span of the table does not verify that. Missing
annotation is not silence. On these tables, verified coverage of an unmarked
candidate is absent, so a single marked return does not settle order.

## Sharp bounds

Point-identify order only when both marked returns meet the pair gates.
Every other issued forecast keeps an unresolved binary order. Under arbitrary
unresolved labels, bound recency hits, resemblance hits, and their difference
on the issued set, pooled and equal-date, and after dropping each date.
A reversal is possible when the both-return subset ranks one rule above the
other while the issued-set interval for the difference includes the opposite
sign or zero.

If both-return scores already reverse under leave-one-date or first
non-reused outcomes, record that. Go beyond #668’s reuse interval by bounding
the prior-only issued set, not only disjoint subsets of the 77.

## Necessity

Both marked returns are necessary to point-identify order on a partial
annotation table. Therefore a point ranking of recency versus resemblance
among issued forecasts is unavailable unless unresolved labels cannot change
the ranking. Conditioning on both future returns is necessary for #668’s
point score and is not sufficient to identify the issued-set ranking.

## Guards

- Keep recording-clock starts; do not replace them with tag-on wall clocks.
- Keep active prior roles, double-labelled times, and incomplete intervals
  visible. Do not drop them silently.
- Leave-one-date and conditioning denominators are required.
- Synthetic recovery and a null run before any real-table outcome score.
- Controls: previous A opening, and cyclic shifts of A openings among issued
  forecasts, reported only as controls.
- No response, hearing, identity, or animal claim.
- No inference of silence from a missing mark.

## Failure and stop

The both-return ranking fails to identify the issued-set ranking if the
issued-set difference interval includes a tie or the opposite sign, or if
verified coverage cannot convert one-return cases into settled order.
Stop after the independent recount, bounds, synthetic checks, and the
data-free package. No publication.
