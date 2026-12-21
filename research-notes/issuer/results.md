# Was it the wearer, or just someone starting?

**The direct comparison has only one well-sampled date.** Even
when each start can choose whichever recent cues help it qualify,
196 of 205 possible comparisons come from 2 March 2015. At this quarter-second
lead, no other date supplies more than two. We needed five on
each of four dates.

This is a question about identification on a fixed table.
[Takexito's #548](https://github.com/DenisSergeevitch/whales2human/pull/548)
reports an excess of nonwearer starts after a tag wearer starts.
Its model includes recent starts by other voices. We ask a
different question. For the **same local target role**, at the
same elapsed time after its previous ending, how often can we
actually exchange a recent wearer cue for one from a third role?
A tag effect estimated across roles need not be measurable on
such matched histories. The reported association can stand even
when our new test is impossible.

## The direct test

Exploratory work by GusevV1987 with Codex, 21 December 2026.
We knew the original findings. The [first plan](plan.md)
preceded our role comparisons. One equality needed correction
at [the startup check](ties.md). We independently recover
1,774 intervals with 1,617 observed starts and 275 starts
after a wearer onset within one second, against 156.35 expected
at equal elapsed time. We did not refit the published hazard
model. Censoring a flagged target at its start instead of
excluding its interval recovers 1,779 intervals, the same
1,617 starts and an expectation of 156.12. Use that second
set for our comparison.

At the event time t, place each other pause that lasted at
least as long on its own clock at the same elapsed time.
The cue must be the only unflagged start by a different role
between 1.25 and 0.25 seconds earlier, including the younger
edge. Start with equal weights. Give wearer cues 1.5 times the
weight of third-role cues, then normalize within the set. Compare with leaving
the weights equal and reversing the tilt. Count a start once
when its matched set contains both source types.

| Cumulative requirement | Has an alternative | Both sources possible | Dates | Dates with ≥5 |
| --- | ---: | ---: | ---: | ---: |
| Same tag | 280 | 242 | 8 | 6 |
| Same recording and local target role | 213 | 112 | 5 | 1 |
| Same activity cluster | 196 | 66 | 5 | 1 |
| Same half of the cue window | 160 | 48 | 4 | 1 |
| Both sources marked earlier in that recording and cluster | 42 | 16 | 1 | 1 |

Of 1,617 starts, 294 had exactly one cue. At the last step only
86 of those 294 had both kinds of earlier activity. The 16
informative starts included nine wearer cues against 7.42
expected. The gain was 0.02148 natural-log units per start
against equal weights, all on one day. The reversed weight
lost 0.05825. The primary test is **inconclusive**.

Changing the lead to zero or half a second leaves 40 informative
starts on two dates or 21 on one date. Only the looser same-tag
diagnostic has adequate support. It gains 0.00603 per start but
loses 0.01614 per date at the planned lead. The fixed rule
fails there. For the same-role comparison alone 107 of the 112
informative starts come from 2 March. Its gain is negative by
event and positive by date. Four dates with one or two cases
apiece can dominate an average.

For a set of n options with w wearer cues, let z indicate that
the observed alternative has a wearer cue. Multiplying the wearer
weight by exp(b) gives a gain of

    z b − log(1 + (w/n)(exp(b) − 1)).

The derivative at zero is z − w/n. The gain is concave, so
opposing derivative signs on two dates rule out a single
log weight strictly helping both. On 16 April 2014 we saw
one wearer cue against 2/3 expected in the same-role diagnostic.
On 26 March 2015 it was zero against 7/6. Even this impossibility
is fragile because those dates have one and two cases.

In the lead sensitivities we shifted the entire history window
with the cue. In the zero-lead check this puts its left edge
59.75 s before the start. An independent Grok reconstruction
initially held that edge at 60 s. Repeating that convention
yields 41 cases instead of 40. Both give only two dates, one
with five or more. The primary 250 ms result agrees under both
conventions.

## Three attempts to find more dates

These are support bounds chosen after seeing the direct test.
No fitted benefit is claimed at a window chosen from the data.

1. **Change the lead and width per event.** Keep the local
   target, cluster and prior source opportunity. Drop the
   age-half match and allow the whole earlier cluster for
   prior activity. Six dates could reach five if every event
   could choose a different window. This first bound fails to
   exclude coverage. [Specification](windows-plan.md)
2. **Give all events the same window.** Allow any nonnegative
   lead and any positive width. Even granting 2 March, at most
   three dates can reach five. The upper bound drops to two
   inside the preceding two seconds and one with a 250 ms
   minimum lead in that range. Removing the prior source
   opportunity condition leaves the last two bounds unchanged.
   [Specification and later changes](common-plan.md)
3. **Let the event choose any rival and any two marks.**
   Drop the shared cluster, age match, common window, uniqueness
   and prior activity requirements. Keep equal elapsed time
   and the same target role on this recording and tag.
   With marks aged 0.25 to under 2 seconds, only nine starts
   outside 2 March have any qualifying rival. Even allowing
   simultaneous starts gives 16 off that date, with six on
   26 March and at most two on any other. With a 250 ms lead
   the upper edge must exceed 4.757619 seconds to allow five
   comparisons on four dates. At zero lead it must exceed
   4.622900 seconds. These are boundaries of stored timestamps,
   with no claim of microsecond measurement accuracy.

## How to check the bounds

Express cue windows as ages [u,v). Compare the merged non-target
onset ages from two histories. A common window selects exactly
one mark in each if it isolates a consecutive pair from opposite
histories. We also require opposite source types. Neither end
may tie a mark outside the pair. A tie inside the pair is fine.

The previous age must be below u, the younger selected age at
least u, the older selected age below v, and the next age at
least v. Cap v by the age of the first previously observed
mark of each required type on each recording and cluster. Each
pair yields a rectangle of possible (u,v). For a fixed observed
event take the union over alternatives. Slide u up to the first
upper edge among selected rectangles without losing any. At
each candidate u sweep the v edges and count a distinct event
only once, even if many rectangles cover it. Grant the busiest
date unconditionally. Overestimating support is safe here.

For the third check, compute the youngest allowable wearer
and third-role ages for each history separately. For each
pair take the maximum of the wearer age on one side and the
third-role age on the other. Try both orientations. Minimize
over competing pauses. A missing role costs infinity. The fifth
smallest value on a date is its threshold. The fourth smallest
date threshold gives the reported infimum. The two versions
of target censoring give the same support bounds.

## Replay and sources

Use the [onset setup](../onset/results.md#reproduce-it) and
its pinned parser, with X an empty output directory. S19A is
the source name. Use the earlier folder name `S88A` for that file.
The sequence below checks the cohort, 28,224 small paired
histories, 300 exhaustive sweeps and an independent nearest-mark
formulation. All outputs are aggregate.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
F=research-notes/issuer
"$P" -B -I "$F/contrast.py" "$D" "$X/primary.json"
"$P" -B -I "$F/windows.py" "$D" "$X/windows.json"
"$P" -B -I "$F/common.py" "$D" "$X/common.json"
"$P" -B -I "$F/reach.py" "$D" "$X/reach.json"
```

Fieldwork by the Dominica Sperm Whale Project. Credit Assayag,
Gero, Paradise and Diamant for the [S19A retagged annotations](../../SOURCES.md#s19a-retagged-deployment),
and Sharma and colleagues and Project CETI for
[S01 dates](../../SOURCES.md#s01-dominica-dialogues). See
[#552](https://github.com/DenisSergeevitch/whales2human/pull/552)
for a pulse-interval challenge and
[#564](https://github.com/DenisSergeevitch/whales2human/pull/564)
for temporal order. Roles remain local, labels can depend on
later marks, histories need not be independent, and missed
annotations are possible. These analyses do not establish
identity or hearing. The precise missing comparison is the
same independently assigned recipient alternating between two
other identified callers in the same recorded conditions.
