# Can merged arrivals change the turn-taking conclusion?

Private post-score challenge, 21 December 2026. Fixed before
calculating the detector-aware reference or missing-mark sets.
Use the [same two time blocks, input and assignments](plan.md).
We already saw 42 switches among 48 transitions, then 35 in 39.
In a synthetic example with two independent trains, a peak picker
made 2/3 into either zero or one by hiding opposite members of
colliding pairs. Restricting a phase reference to collision-free
offsets is a different experiment. Check both of the following.

## Reapply the competition

On the same one-million-sample circular shifts of the two observed
paths within each block, remove any mark that has a **strictly
stronger** opposing mark within 750 samples, counting wraparound.
Compare peaks on the original list once, no iterative suppression.
Use filtered channel-0 RMS at the selected center in the public
detector, then vary the louder family to always be −26, then +1.
Before comparing to each other also suppress any weaker same-family
neighbor when wrapping places its original marks that close. Report
identity and normalized circular alternation after selection, using
number of surviving marks as denominator. A tie of equal strengths
retains both, then negative-lag first for exact times. Compute the
entire reference exactly. The earlier five-percent requirement
remains for a surrogate challenge, not a new chance to pass.
This acts on observed marks only. No assumption that pressure adds
linearly in the detector. The strength of a coincident waveform
need not be the sum of its separate peak strengths.

## What if the observed list was already censored?

A separate, abstract sensitivity on the actual **linear** sequence,
independent per block. Each visible mark may have covered at most
one weaker opposing mark at an unknown integer time from 1 to
750 samples before or after the visible one. Require that event
to stay inside the same block and that all events of its family
stay ≥0.25 s apart. This floor is an assumption about regular trains,
not a property of all sperm whale sounds. If original gaps violate
it report infeasible and repeat at 0.15 s. No maximum gap constraint.
Require the picker to keep the original observations and drop
every inserted one. Iterate the same test at 0.40 s as a stricter
rhythm scenario. Do not allow two hidden marks to take the same
cell or two slots at once. No hidden event can be stronger than any
visible one.

For each number of additions find the least and greatest fraction
of alternating transitions under these assumptions. The observed
switch count changes only when the word of source labels changes.
Inserted pulses within a gap can never reduce the *number* of
switches along the original path. The *fraction* can fall. Check
endpoint and ordering feasibility exactly and validate small cases
by full enumeration. Give one concrete lower witness. Do not use
this to count missed clicks, assign cause or recover an animal.
