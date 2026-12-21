# Are starts inside overlapping minutes unusually close together?

Exploratory falsifier chosen after the [two-donor comparison](plan.md).
The 2005 and 2019 comparisons both showed a small gain, but omitting
one recipient per day erased it and misaligned alternatives sometimes
did better. We know the 2005 archive totals from [#181](https://github.com/DenisSergeevitch/whales2human/pull/181)
and have read only the header of the additional event table for
this check. We have not compared precise joint timing with B's outcomes.

## What can be resolved

Use the [earlier trio's S23 and S95T clocks](../foraging/plan.md). Add
S101B by Saana Isojunno and Patrick J. O. Miller (2018). [Movement
and biosonar behavior during prey encounters](https://doi.org/10.3389/fevo.2018.00200).
Credit the original acoustic and motion audits, Mark Johnson, Peter
Madsen, the 3S programs and field crews. [Data Sheet 1](https://public-pages-files-2025.frontiersin.org/articles/417124/file/Data_Sheet_1.ZIP/417124_supplementary-materials_datasheets_1_zip/1)
SHA-256 `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5`.
Use only the `IsojunnoMiller_2018_btab.csv` member as data.
Do not run archive code. Article CC BY, no separate file license
assumed. No source rows or tag tracks bundled. This research uses
the same wearers and occasions as the earlier check.

Use the archived start seconds after tag-on, rounded to nearest
millisecond, and all listed events irrespective of class. Confirm
the same two discrepancies with the minute flags as #181 before
comparing tags. The archive filters and retrospective choices may
remove or merge events. Do not use an absent record as evidence
of silence. Tag clocks have unknown residual errors, and the release
does not establish that the animals were near one another.

## Test with the occupied minutes held fixed

Keep the same B targets and all ten complete earlier minutes on
each of A and C as in the 2005 overlap test. Abstain if either donor
has any discrepancy between archives in that history. Require at
least one marked start from each donor. Use their start times only.
No end, duration, intensity, type or future labels enter the cue.
Call a pair close when their recorded starts are within **10 seconds**
of each other inclusive. Count the fraction of all cross-donor pairs
in that history that are close. This permits multiple starts without
letting the most active window dominate the score.

Hold each start in its original tag minute. Add a common shift of
0–59 s to all starts from the first donor modulo their own bin, and
independently to the second donor. Use all 3,600 shift pairs. The
observed fraction minus its mean under these shifts is J*. This
removes the coincidence available from minute occupancy, also
keeping counts inside each occupied minute and circular spacing
of repeated marks within a bin. Wraps can change between-minute
gaps. The reference is a falsification check, not new observations
or a claim that all clock errors are uniform.

The baseline for this diagnostic is B's forecast including the
coarse overlap J. The alternative adds log(1.25) times J* on the
log odds. Expect lower log loss than that baseline, the reversed
sign and B alone. Average over targets within each recipient, then
over recipients equally. For the null, use one common pair of
shift indices at all targets (A and C ordered by tag ID within
recipient). Also score a second null in which each named tag is
given a coherent shift for the whole day. Enumerate all 60³
arrangements using the pairwise sums. Use the weak upper fraction
counting differences up to 10⁻¹² as ties.

Require ten histories with nonzero centered adjustment, five
marked B starts and five other outcomes per recipient. Without
this support the result stays unresolved. At adequate support
require a positive gain for every recipient over the coarse
baseline and an equal-recipient gain of at least .0001. A failure
retires this increase on this occasion. A candidate must also beat
the two other forecasts on average, reach a coherent tail ≤.05,
hold after one-hour deletions, and keep its sign at 5 and 20 seconds.
Report the effect of subtracting or adding one second to one tag's
event times, without altering the association with the original
minute. Failure of any defense rules out a firm timing claim.

Even passing would show temporal specificity on one day at best.
Earlier click activity can be part of an ongoing dive. One-minute
labels in the 2019 release do not support this finer check.
