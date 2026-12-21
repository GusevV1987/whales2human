# Could the same window work across four dates?

Exploratory follow-up. We have seen the [per-event relaxation](windows-plan.md).
Its limit **does not rule out four dates**. Six dates can have
at least five informative events if every event can choose
a different window. One of them, 2 March 2015, has 525 such
opportunities. We have not yet required a common window across
observations.

Give 2 March five or more comparisons unconditionally. On every
other date retain the same recording, voice, cluster and prior
source opportunity conditions as in the relaxation. Allow the
entire earlier recording and cluster for prior evidence, any
window width and no age-half match. Require exactly the same
nonnegative lead u and maximum age v for every comparison.
Each cue age must be in [u,v). A comparison is still counted
only once per observed start, even with many alternatives.

Count the greatest number of dates that could reach five under
this relaxation. Count it first for v ≤ 2 seconds, both with
u ≥ 0.25 seconds and with no lead requirement, then for all
possible windows through the entire recorded history. Also find
the infimum v that would allow three non-dominant dates, if any.
Enumerate exact boundary changes and check small examples.
If only two or fewer other dates can ever reach five, even
granting the dominant date cannot supply four. Otherwise this
bound fails to exclude support. This is a coverage calculation
only. Do not fit a response score on the best window.

## Weaken the history condition

After finding an upper bound of three dates over unrestricted windows
and two over the most recent two seconds, try removing the requirement
that both source types had previously been active. Keep the recording,
target role, cluster, one cue and elapsed-time conditions. Limit the
window to the most recent two seconds. Count with zero or 250 ms
minimum lead. Four or more possible dates would limit the earlier
claim to the stated prior evidence condition. No test of a response
on a selected window.

## Drop even the common window

After the common-window analysis we counted a still more generous
alternative. Keep only the same local target voice, different pauses
at the same elapsed time and one eligible onset of each source type
on opposing sides. We looked at the counts outside 2 March 2015 for
ages under two seconds, without imposing the cluster criterion,
and found nine starts with a quarter-second lead. This observation
motivates a further question. How far back would one need to allow
onsets to get five comparisons on four dates? We have not computed
that boundary.

Use the wearer or any nonwearer other than the local target,
anywhere on the same tag, with repeated or simultaneous marks
allowed. For each event and source type find the youngest eligible
onset age, at least 250 ms. For a pair of pauses, either direction
is allowed. Take the smaller of the two maxima of opposing onset
ages. Then minimize over every alternative at risk. The fourth
smallest date's fifth such value is the infimum of the maximum
age. Keep exact equality at the young edge and exclusion at the
old edge, and report the zero-lead counterpart. Every comparison
can use a different window in this calculation. It bounds support,
not the older theory's association or the benefit of any fit.
