# The four-minute example failed on a separate Norwegian encounter

On 18–19 July 2005 the timing adjustment helped one tagged whale
and hurt two. With each recipient given equal weight, natural-log
loss rose from **.227065 to .227113**. Lower is better. This retires
the [specified forecast](plan.md) for this trio.

This was a direct challenge to a tempting hindsight result in
[PR #374](https://github.com/DenisSergeevitch/whales2human/pull/374).
Starting from the recipient's own history, putting more weight on
the last four marked feeding minutes had improved all four 2019
experiment averages. Those comparisons were chosen after seeing
the answers. The earlier day offers a different set of observations,
already used in [#95](https://github.com/DenisSergeevitch/whales2human/pull/95).
It is one shared encounter, not three independent trials.

## What changed when the forecast traveled?

The team marked starts of rapid feeding buzzes. Predict whether
the target minute contains a start, using only its first depth
and earlier completed observations. The older baseline uses
acceleration rather than stroke count. We fitted it separately
on nine other deployments. For each of the two other tags, subtract
its ten-minute fraction marked from its latest four-minute fraction.
Take the average of those contrasts, multiply by 0.125 and add to
the target animal's log odds. The update and its reverse keep the
same baseline.

| Recipient | Minutes | Starts | Own | Four minutes | Reverse | Seven minutes |
|---|---:|---:|---:|---:|---:|---:|
| 199a | 654 | 60 | .253959 | .254084 | .253844 | .253971 |
| 199b | 652 | 140 | .262891 | .263062 | .262736 | .262898 |
| 199c | 658 | 140 | .164345 | .164193 | .164506 | .164341 |
| Equal recipients | 1,964 | 340 | .227065 | .227113 | .227028 | .227070 |

The seven-minute version uses the smaller multiplier 0.01 from
[vezmenov's training omission](https://github.com/DenisSergeevitch/whales2human/pull/374#issuecomment-7895336769).
We checked only that contrast, not the omitted-animal calibration.
The same two recipients lost with either companion used alone.
On CSV row 2761, a marked minute on 199b, the estimated probability
fell from .323 to .312. On row 3418 a marked 199c minute became more
likely, .385 to .396. These are locators, not independent evidence.

The score is small enough to change sign with a different loss.
Brier error improved slightly, .06676689 to .06676604. We retained
the preselected log-loss decision. The earlier benchmark used 7,182
training rows with 830 starts. Its unrounded Brier scores of .066767
and .066958 were reproduced. Of 2,626 possible target minutes, 30
had insufficient own history and 632 lacked the two companions'
required coverage.

## How did we try to break it?

- Removing a UTC hour left negative average savings throughout,
  from −.0000852 to −.0000048. Rotating the contrast within each
  recipient produced an add-one upper fraction of .7217. Requiring
  three previously unmarked minutes on B gave 1,407 cases. All
  three recipients lost, averaging −.000142.
- Removing prior positive sound exposures gave 1,814 minutes and
  −.000010. Taking the cue a minute earlier gave −.000030 on 1,962
  common cases. On 1,948 eligible minutes, replacing the other
  animals' starts with predictions from their own movement and
  history saved .000026. Actual minus expected lost .000052.
- Changing either or both disputed markers from [#181](https://github.com/DenisSergeevitch/whales2human/pull/181)
  and rebuilding all histories never reversed the overall loss.
  The authors' [2016 methods](https://research-repository.st-andrews.ac.uk/handle/10023/8462)
  on p. 79 explicitly refer to starts. The disagreement concerns
  two marked minutes, not a license to treat every extended buzz
  as a new start.

## A stronger hindsight check

After the [main result](plan.md) we fixed a [separate diagnostic](families-plan.md)
for every nonincreasing weight vector summing to zero. Hold the
same rounded B-only forecasts fixed. The nine initial slopes of
log-loss saving on the trio, times 10,000, are

    −15.49  −8.43  −4.92  −3.39  −2.70  −2.39  −4.62  −2.39  −1.25

By [concavity](../recency/results.md#why-all-decreasing-weights-fail-here),
no nonzero positive mixture of these nine contrasts can improve
the trio average. All signs remain negative after changing the
two disputed bins. Even with only 199a predicting 199b, all nine
slopes are negative across 652 targets with 140 starts. That
single-pair counterexample does not depend on averaging donors.
In 2019, experiment 8 has nine positive slopes on B alone,
ruling out the reverse direction there. No shared weighting of
either sign helps all four 2019 experiment averages and the earlier
trio. The same result holds with stricter separate recipient and
donor requirements.

These constraints are specific to the baselines and the score.
They say little about nonlinear interactions, direct reception,
prey fields or behavior across the species. Even the one whale
that improved, c, had no positive sound-level coincidence with a
or b in [#95's timing diagnostic](https://github.com/DenisSergeevitch/whales2human/blob/main/theories/failed/shared-foraging.md).
The clocks use published attachment times.

## Reproduction

See [source links, assignment and terms](plan.md) and
[the Python environment](../norway.md#reproduction). Place both
papers' public tables in a fresh data directory D outside Git.
The first calculation requires only S23. The second repeats the
2019 B-only calculation directly from S160W.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
f=spermwhale_sonar_state_series.csv
curl -fLsS "https://zenodo.org/api/records/5014421/files/$f/content" -o "$D/$f"
"$P" -I research-notes/foraging/trio.py
"$P" -I research-notes/foraging/trio.py "$D/$f"
"$P" -I research-notes/foraging/families.py "$D/$f" "$D/Supplementary_data.Rdata"
```

An independent reconstruction matched every target, clock,
outcome, and baseline to a millionth. One implementation applied
rounding after changing the odds, giving .7216 in the shift check.
The specified order is to round the baseline first. A third
implementation matched the forward probabilities to within
2 × 10⁻¹⁶. The cross-year slope signs were checked separately
with rational arithmetic. No new submission was made for this
post-score challenge.
