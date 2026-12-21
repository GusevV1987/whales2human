# At the same point in a pause, is a recent end more useful than a recent click?

21 December 2026 UTC. A new exploratory falsification of the
[own-cycle claim in PR 465](https://github.com/DenisSergeevitch/whales2human/pull/465),
following [the earlier reply comparison](https://github.com/DenisSergeevitch/whales2human/pull/124).
We know the published effects and have seen a second calculation
of the original counts and main coefficients. The other-voice
start can also predict events. We have not calculated the
comparisons below. These are the same previously studied tag days.

## Why shorten the history?

An analyst can tell that a click ended a call by looking at the
rest of the recording. At a pause, an observer may not yet know
whether another click is coming. At each tag-wearer event and
its matched times in other intervals on that tag, give the
comparison the **onsets and clicks** already observed up to a
quarter second earlier. Does knowing from the completed record
which of those clicks was final improve the ranking further?
The prediction under test is a lower instantaneous rate of
starting a new coda after a recent annotated ending. Our rival
is shared activity, including the age of calls already in progress.

Use the [original plan and frozen risk sets](https://github.com/Takexito/whales2human/blob/2162044e5733b64a51860cd06e54ceab48b3efbd/experiments/own-cycle-plan.md).
Use [S19A](../../SOURCES.md#s19a-retagged-deployment) for onsets,
gaps and focal marks and [S01](../../SOURCES.md#s01-dominica-dialogues)
only to match dates. Keep all original censoring and flag rules.
These are retrospective assignments. A coda labeled other does
not establish that the wearer heard it. Do not interpret an
unmarked interval as silence. Reproduce 996 intervals, 959
events, 135 marked within two seconds, and 105 with the quarter
second lag. Stop and explain a mismatch before interpreting
new results.

## Conditional forecasts

Let t be the time being ranked in a risk set, E the wearer's
last annotated ending, and c = t − 0.25 seconds. Keep the
same tag and elapsed time t−E for every risk set. Use absolute
clock times for covariates at each candidate interval's own t.

- Reproduce the published model with counts of other endings
  in (t−60,t−2] and wearer endings in (t−60,t], each transformed
  by log(1+count). Add the published cue E2 for any complete
  other call ending in (t−2,t], then separately the sensitivity
  cue Z for any ending in (t−2,c]. Report both. The latter scope
  is the comparison throughout the new test.
- For a baseline with no recent endpoint indicator, take those
  two activity counts and add eight binary flags for an annotated
  other start in each age band. Edges in seconds are 0.25, 0.5,
  1, 1.5, 2, 3, 4, 6 and 10. Include the younger edge, exclude
  the older. A start is the first click. Use all available start
  times following the same exclusions, regardless of whether
  the row has finished.
- Add **C**, the presence of any recorded other click in (t−2,c].
  Use all available prior clicks, even if the complete sequence
  would continue beyond c. Ignore unmeasured clicks. This is the
  main comparator. Count the entries with C=1 and Z=0. Tabulate
  how often at least one of those sequences later resumes after t.
  That last tabulation is retrospective and never enters a fit.
- Add Z to the main comparator. This is the primary adjustment.
  The new coefficient should be negative. If every recent click
  was final whenever this mattered, the two indicators cannot
  be distinguished. Include a second analysis adding Z to the
  eight flags and activity counts alone, to show the cost of
  denying the comparator the latest click.

Same stratified Breslow log likelihood as the published test,
ridge penalty half the squared norm of all coefficients. Fit
on all other dates, score the event against its held-out risk set,
average in natural-log units per event, and show equal-date means
as well. Keep scoreable dates with ≥10 events separate for the
sign tally. Report the full coefficient, date jackknife, and fit
and gains after leaving out the largest event date. No refitting
thresholds after the results.

## What would change our reading?

At least 20 events with C=1 and Z=0, at least 20 with Z=1,
each spread over at least three dates, and at least 100 events
and four scored dates overall. Otherwise the added contrast
is inconclusive. With that support require a negative Z coefficient,
a date jackknife upper limit below one for its hazard ratio,
positive gain per event and by equal date, gain on more than
half the scored dates, and negative Z coefficient and positive
gain per event without the largest date. If any condition fails
we cannot support the added distinction on this sample.
Even if all hold it is **information in a completed annotation**.
It cannot show a forecast available to a real-time listener.

## Falsifying a real-time reading

Repeat the main fit, replacing Z by a mark that needs no future
completion flag. Require a recorded other click in (t−2,t−0.50]
and no further recorded click on that same row through c. The
last mark by c therefore has an observed quarter-second gap behind
the decision. Compare with the similarly narrowed true end
indicator (t−2,t−0.50]. Keep the original C and onset flags.
This is a sensitivity to timing, never a second chance to pass.
The horizon of observation, the availability of focal labels and
the shared timing of several paths still limit all interpretations.
