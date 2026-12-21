# Method: future-pair conditioning of two-role order

Exploratory reanalysis of previously studied 2014–16 annotation tables.
Local role labels only. No hearing, identity, response, or animal claim.
A missing mark is unresolved. It is not silence.

## Rebuild target

Public plan text for the both-return order check uses one listed view per
date on the retagged 2014–16 table.

- Development views: sw106a, sw114b, sw119a, sw061b, sw078a, sw085a, sw090a
- Later views: sw091a, sw097a, sw100b, sw103a, sw115b, sw133a, sw134a

Stay inside each recording key. The clock is the stored start time.
Decision time is start + 0.600 s. History is the prior 30 s.

A start is issued only when:

1. two distinct other roles appear in that history;
2. no two history-or-cue starts share a time;
3. every history row has reconstructable intervals and ends at or before
   the cue start;
4. the cue’s second mark is available by the decision;
5. no other start occurs from the cue through the decision.

B is the more recent other role, C the older. Hard recency always picks B.
Hard resemblance picks the candidate whose last opening gap is closer to
the cue opening by absolute log ratio. A tie goes to B.

A pair is scored only when each candidate’s first later marked start falls
0.1–12 s after the decision and the two starts differ by more than 25 ms.
An early return is not skipped.

The dialogue table is a second development check on overlapping views.
It is not pooled with the retagged table and is not an independent
encounter sample.

## Challenge

The both-return pair condition is known only after the decision. The
prior-only opportunity set is every issued forecast.

Order is point-identified only when both marked returns meet the pair
gates. A single marked return would settle order only under verified
coverage of the other role: a continuous record that would have marked a
return had one occurred. A later mark, a recording key, a tag-on clock,
or the annotated span of the table does not verify that coverage. These
tables supply no such record, so a single marked return does not settle
order.

Every issued forecast that is not a scored pair keeps an unresolved
binary order. Under arbitrary unresolved labels, the issued-set
difference (recency hits minus resemblance hits) ranges from the resolved
difference minus the unresolved disagreements to that difference plus
those disagreements. The ranking is identified only if that interval
excludes zero and the opposite sign.

## Necessity

Both marked returns are necessary to point-identify order on a partial
annotation table. Conditioning on both future returns is therefore
necessary for a point score, and it is not sufficient to identify the
ranking on the prior-only issued set.

## Guards

Recording-clock starts are kept. Tag-on wall clocks are not substituted.
Active prior roles, incomplete intervals, and double-labelled times stay
visible. Leave-one-date and conditioning denominators are required.
Synthetic recovery and a null run precede real-table scores. Previous-cue
openings and cyclic opening shifts are controls only.

## Inputs

Retagged table SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Dialogue table SHA-256
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
Retrieve the originals from the credited sources. This package does not
include the tables.
