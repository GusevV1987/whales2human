# Is a new call more useful than its recent clicks alone?

21 December 2026 UTC. Exploratory. Known before this check are
[Takexito's #737](https://github.com/DenisSergeevitch/whales2human/pull/737)
and its 2.54 hazard ratio, [#465](https://github.com/DenisSergeevitch/whales2human/pull/465),
the earlier [ending analysis](../onset/results.md) and its
[May transfer](../may/results.md). Another check is transferring
the original first-click model separately. The analysis below
asks what the onset label adds after matching the *click stream*.
We have not measured its scores. The recordings are reused.

If B is more likely to restart during a fresh A coda, the
designation of A's first click might matter. But a recent
cluster of any clicks, new activity after a long gap and a
shared bout can all be predictive. The role called A here
pools all nonwearer annotations on the tag.

## Cohort and clock

Reconstruct [#737's original risk sets](https://github.com/Takexito/whales2human/blob/8d1340bd8a12710b91f77e7d995826f4755ed192/experiments/wearer-join-plan.md).
Check 1,002 retained wearer pauses, 959 recorded restarts, 262
with an onset in the last second, and an expected 135.90 at
equal elapsed time. Require the published log gain within
0.0001 of 0.0654 before interpreting new results. Follow the
original tie, duplicate and censor rules. Compare only within
tag at the same elapsed time from B's last end. For the
transfer, use the corrected May implementation in this notebook,
including its per-file histories, with both uncertain sheets
excluded first (191 starts), then included (234). Disclose
any disagreement. All views of a date stay together.

## Forecast and rival

Rank wearer starts at time t using marks through t−0.2 seconds.
The primary cue is any first click of an unflagged other call
in (t−1,t−0.2]. Comparator features, fixed with no fitting of
cutoffs, are as follows.

- log(1+n) for wearer endings in (t−60,t−0.2], other onsets in
  (t−60,t−1] and all other clicks in (t−60,t−1]. Only the
  first of those three uses annotated ends.
- Four indicators of any other click in successive age bands,
  with edges 0.2, 0.4, 0.6, 0.8 and 1.0 s, younger edge included
  and older edge excluded. Also use log(1+n) for all such clicks.
- A fresh activity indicator. At least one of those recent
  other clicks follows a gap of more than 0.5 s in the pooled
  other stream, or is the first available mark. Equal-time
  marks count as one instant for this flag only. Absence of
  earlier marks does not prove silence.

Fit the same ridge-penalized conditional log likelihood as #737,
penalty half the squared norm of slopes. Compare the full rival
with and without the onset bit. Separately remove the fresh
activity indicator to see whether that flag explains the gain.
Report the activity-only rival of three count features with
and without the onset bit. No current other ending is needed
in these new comparisons. Fit on all other dates, test on
the held date. Refit after dropping the largest date. Apply
the full earlier fits unchanged on both May dates. Calibration
must check the cut edges, future click invariance and a planted
positive and no-change conditional score before data.

## What would count?

At least 20 actual starts with a recent onset and 20 with a
recent click but no onset in the window, each on at least four
dates. Otherwise the added distinction is inconclusive. Require
a positive onset coefficient, gain above zero by event and by
equal date, positive gain on more than half the dates with ten
or more events, and positive event-weighted gain after dropping
the busiest date and refitting. Any miss retires that particular
added cue on this table. Show a date jackknife and all date
gains, including the smaller dates. A lead that reverses on
either of the two primary May dates has no consistent transfer.
Two May dates alone can never confirm a result. Keep the
completed-annotation and missing-coverage limitations throughout.
