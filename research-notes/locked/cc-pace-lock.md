# T02 · What qualifies as a California timing forecast?

[First plan](cc-pace-plan.md) · [PR 279](https://github.com/DenisSergeevitch/whales2human/pull/279) · [File versions](cc-pace-files.tsv)

20 December 2026, before examining the 21 reserved sound files or the
new simulation seeds. The four pilot files were used for instrument
and detector decisions, including the number of possible histories.
We have not evaluated the adjustment's timing error on those files.
A successful comparison can support a prediction of a recorded
arrival. The geometry cannot establish individual identity or hearing.

## Which files and which clock?

The public inventory and Pm timestamps reproduce the first plan's
21 files. A separate implementation found the same filenames and
first-minute counts. Removing duplicate timestamps also kept the same
files. The 1,251 pilot-day exclusions include three nominal intervals
ending exactly at midnight at the start of an excluded date. Counting
by start date alone excludes 1,248 and preserves the selection.

Use each file's header. The two drift-10 pilots are 288 kHz despite
the 576 kHz value in Table 1 of the [survey report](https://doi.org/10.25923/w5xx-jz73).
Use the element spacings in Table 2, including 9.1 m on drifts 4 and 17.
For sensitivity, change those two to 10 m as in Figure 2 and keep
all other spacings unchanged. Channel 0 is
the reference. A pulse must reach channel 1 first, consistent with
the reported upper and lower element order and an arrival from below.
There is no calibration here of array tilt or a source position.

Check time alignment on the first minute only. For at least 20
distinct mark times in [2, 58) s, choose the strongest common offset
on alternate marks and check the others. Try integral milliseconds
from −1,000 to +1,000. Use local channel-0 power peaks as specified in
[alignment](cc_pace.py), independent of the path assignment. Require
the chosen offset in the best 20 of 2,001 on the check marks and a
gain of at least .25 over their median offset score. This is a check
of file association. No clock correction enters a gap. Two pilots
gave +7 ms, one −92 ms and one lacked first-minute marks. No common
offset can be assumed across files.

## Detect and assign before forecasting

The [implementation](cc_pace.py) fixes rounding, filtering and ties.
Resample to 96 kHz. Use three causal Butterworth bandpasses, 3–20 kHz
for detection, then 3–9 and 9–20 kHz to check delay. Peaks are maxima
of 24-sample RMS over ±5 ms, at least four times the preceding full
second's median. Compare 1.5 ms of signal at all lags within the
spacing divided by 1,400 m/s. Require absolute normalized correlation
at least .65, a .10 lead over rivals more than 12 samples away and
a channel-1 peak at least three times background. The delay magnitude
must reach 30% of spacing divided by 1,500 m/s. This is an approximate
direction screen, not a reconstruction of the analysts' angle cut.
Require agreement within eight samples, same sign and at least .40
correlation in each check band. These views share the same recording.

Join by signed delay and correlation polarity alone. Use the most
recent delay on each path for up to 1.5 s. Allow a change of 4% of the
nominal travel time across the sensors. On a tie between paths, end
both histories. Treat same-path pulses within 40 ms as possible repeats.
Require every delay in one history to differ from every delay in the
other by at least 10% of nominal. Between-history median similarity
must be lower than within-history similarity for both waveform and
spectral shape.

For each path require three gaps of .35–1.30 s within 20% of their
median. A also needs its additional gap in the same absolute range.
Use the latest qualifying A ending at least 20 ms before B and
younger than its earlier median. The [adjustment](cc-pace-plan.md#prediction)
is unchanged. B's own-change comparator uses its last gap divided by
its three-gap median with the same clip and weight.

## What failed during development?

A fixed echo can duplicate an entire rhythm. Reject three cross-path
offsets within 5 ms of one common observed offset. On simulated
reflections whose extra delay increased by 6, 8 or 10 ms per pulse,
this still left 2, 3 and 1 false pairs at both initial spacings
(4.89 and 9.1 m).

Consider every order-preserving match of three pulses on each path.
For each of its two intervals x and y use seconds throughout.

- The strict test rejects an alignment when both interval pairs
  satisfy |x−y| ≤ .004 + .02(x+y). It caught the moving copies but also
  excluded both independent series at 570 and 550 ms in the first
  simulation. These are sensitivity limits, not measured speeds.
- Requiring matching pulse shapes as well restored 16 close-rate
  forecasts. But with a filtered reflection, the 8 ms test gave
  18 false pairs. Halving both timing tolerances for a timing-only
  safeguard blocked those. It still admitted 16 false pairs when
  the extra delay grew by 16 ms per pulse.
- Within the strict range, the final rule rejects a match when the narrower
  timing limit holds for both gaps, the median of aligned waveform
  similarities reaches .65, or the two middle marks align to within
  1 ms after linearly matching the endpoints. For gaps a, b and c, d,
  use |ad−bc| / min(a+b, c+d). The last check allows
  a steady change in path delay. Also show results that survive the
  original strict test.

At 4.89 m with ten development seeds (30–39), the final rule gave no pairs
on the 8, 12 or 16 ms filtered reflections. It recovered some of
the close-rate pair on only five seeds. The wider 570 and 450 ms
pair gave returns on all ten. The final rule therefore selects against
closely matched clocks and cannot test exact synchrony. The four real
pilots supplied 0, 19, 0 and 0 potential pairs before follow-up. An
independent detector using higher frequencies did not establish two
animals. We cannot generalize from a simulated signal to an animal.

## When is a forecast usable?

At B plus 20 ms on channel 0, all prior marks must be available.
Recheck each paired prediction after removing all later resampled
data. Score only anchors from second 60 to strictly before second
118, allowing a full 1.5 s search and 20 ms for detection. Take the
first later pulse in B's delay range. Abstain if its signal on either
channel had reached the recorder by forecast time, it lacks B's unique
assignment or a competing intervening mark failed the two-band check.
No mark in range means unverifiable. Bound the possible saving on
unverified forecasts in either direction by the size of the update,
excluding early cases, conditional on an underlying gap existing.

Every date with at least one score counts equally, including dates
below 20. Use the [first plan's support and decision rules](cc-pace-plan.md).
Require first-minute alignment for every contributing date and zero
pairs when channel 1 is advanced by one second without wrapping.
A pre-score review found that the original simulation sweep covered
only 4.89 m. Both development and [fresh simulations](cc_controls.py)
now cover 4.82, 4.88, 4.89, 5.03, 9.1, 9.9 and 10 m. At **each**
spacing separately, use fresh seeds 240–249 and require no
pairs from one source with a filtered, changing reflection and added
arrival jitter. Require a verified return in at least one of ten
close-rate mixtures and eight of ten wider mixtures. Record the SHA-256
of the fresh results. Failure at any one spacing bars a conclusive verdict even if all errors can be measured.

In chronological date order, use 999 independent circular displacements
per file of A's fractional update among scored rows, including zero,
NumPy generator seed 23. Compare the unchanged B history, actual return
and date weights to the displaced updates. Count ties against the
prediction and include the original in the tail. Omit each date, drift
and local path in turn. The 0.1 ms margin comes from the Norway test.
It spans 9.6 grid samples, yet is smaller than our path joining
tolerance. It is an operational threshold only. For a candidate, also
require at least .1 ms saved on the second channel for the very same
events. Do not count the second channel as another trial.

## Replay after the lock

Use Python 3.12.3 with curl and a new external directory D. Installation
and storage are local. The optional inventory replay fetches the
catalog listings again. A changed catalog fails its checksum. The
fixed 25-file list can be used independently. Do not put the data or
the output files in a contribution.

```sh
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.4.6 scipy==1.15.3 soundfile==0.13.1
export OPENBLAS_NUM_THREADS=1
"$P" -I experiments/cc_files.py "$D" inventory
"$P" -I experiments/cc_controls.py "$D/fresh.json"
"$P" -I experiments/cc_files.py "$D" pilot
"$P" -I experiments/cc_pace.py "$D" pilot "$D/pilot.jsonl"
"$P" -I experiments/cc_files.py "$D" test
"$P" -I experiments/cc_pace.py "$D" test "$D/test.jsonl" --checks "$D/fresh.json"
```

The source list and attributions are in the [first plan](cc-pace-plan.md#sources).
The inventory should report 112 qualifying files and 21 matches.
A timing verdict depends on the controls, not just a successful run.
