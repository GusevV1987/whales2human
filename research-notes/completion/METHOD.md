# Method

We fixed the question and acceptance rules before our reconstruction.
We already knew the 47–37 comparison. The deterministic search
order used for the witness was chosen after seeing results. This is
an exploratory example of what is possible. Only local role labels
are used.
Stay inside each recording key. The clock is the stored start time.

## Rebuild

Development views: sw106a, sw114b, sw119a, sw061b, sw078a, sw085a, sw090a.
Later views: sw091a, sw097a, sw100b, sw103a, sw115b, sw133a, sw134a.

Decision = start + 0.600 s. History = prior 30 s. Issue only with two
distinct other roles, no tied history-or-cue starts, reconstructable
history intervals ending at or before the cue start, cue second mark by
the decision, and no other start from cue through decision.

B is the more recent other role. Hard recency always picks B. Hard
resemblance picks the closer last opening by absolute log ratio; a tie
goes to B. Score a pair only if each candidate's first later marked
start falls 0.1–12 s after the decision and the starts differ by more
than 25 ms. Never skip an early return.

History completeness requires reconstructable intervals. Duration-only
completeness is not used.

## Estimands, kept distinct

1. Original conditional score on reconstructed both-return pairs.
2. Old issued-set bound: independent binary labels on unresolved issued
   forecasts.
3. Shared timeline, frozen issued set, outcome-only additions: original
   B/C labels and hard picks stay fixed. Added marks act only as later
   returns.
4. Shared timeline, full rescan: added marks may enter later histories,
   change eligibility, B/C, openings, or the issued set. The original
   paired orders must remain the same winners on the same cue starts.
5. Cardinality: at most one added start, versus more than one.

A comparison changes when recency hits minus resemblance hits is no
longer the original positive lead, or when resemblance is strictly
ahead. A tie is a change of the published lead.

## Completion rules

Additions are starts on the recording clock. An added start may not
share a time with an existing start. An added start used as a later
history row is complete: two clicks, duration equal to the opening gap,
opening gap positive.

One added start of a role is one event. Every earlier decision whose
first later start of that role is replaced is updated together.
Overlapping 12 s horizons are not independent clips. Recording keys do
not share events.

The 77 observed paired orders are unchanged only if each of those cue
starts remains a scored pair with the same winner. The certificate also
requires the same B/C, the same first-return times, and the same picks.

No verified-coverage assumption is added. Uncompleted cases stay
unresolved. Missing annotation is not silence.

## Search

Reconstruct eligible and paired sets first. At most one addition is
checked by a bounded grid of feasible single starts, not by a free
continuous search. More additions: first try independent C-first
completions of resemblance-disagreeing unresolved cases; then a bounded
greedy cover that keeps the 77 orders. Prefer a small noninterfering
certificate over a large optimizer.

Outcome-only scores are reported separately from the full rescan.
Only the full rescan is treated as a physical completion.

## Deterministic regeneration

`reproduce.py` rebuilds the certificate from the pinned tables. It does
not read a saved insertion list.

Issued forecasts are rebuilt in the published development-view order.
Candidate cases are then considered in that same list, starting at
sw090a and wrapping through the remaining views. For each unresolved
resemblance-disagreeing forecast that is not an early return, the
regenerator proposes a C start at decision + 0.100 s. If B has no
usable later return that would leave C first, it also proposes a B
start at decision + 0.200 s. A proposal is kept only when a full
recording rescan preserves all 77 observed paired orders, labels,
returns and picks, and the named score improves. After the lead
reverses, unused insertions are dropped while the reversal and the
strict preservation check still hold.

The proof is the final full rescan of the regenerated insertions, not
the search path.
