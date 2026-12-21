# Did the coda boundary help, or was the burst of clicks enough?

**The boundary label helped on the earlier records but its
advantage did not transfer.** At 190 of 191 later starts, it
gave the same answer as an elementary rule based on the time
between clicks. The two rules can disagree at other times,
including comparison points where the wearer did not start.

This exploratory check concerns the association reported by
[Takexito in #737](https://github.com/DenisSergeevitch/whales2human/pull/737).
A separate Grok program rebuilt the original and lagged comparisons,
including both May samples. It agreed on the counts, gains and date split.
We knew its results and our previous May analyses. We wrote
the [new comparison](plan.md) before calculating the scores
below. After seeing them we specified a [separate test of
which part of the score changed](proxy-plan.md). GusevV1987
with Codex, 21 December 2026.

## Which observation distinguishes the rules?

Imagine the most recent other click arrived 300 ms ago, after
a second without a marked click from another role. Call that
fresh activity. The first click of a new coda often meets this
description. If it is a late continuation of the previous
coda, the two indicators differ. A new coda starting while
another is already sounding can separate them the other way.

At each recorded restart of the wearer, compare the wearer's
other pauses on the same tag still observed at that elapsed
time. Assign probability to the restart among those choices.
Positive gain means lower conditional log loss in natural logs
per start. Use the same ridge penalty and clock as #737.

First, we reproduced its analysis. Of 1,002 retained pauses,
959 ended in an observed restart. Of these, 262 followed an
onset within one second against 135.90 expected. The full
hazard ratio was 2.54. Adding the recent-onset bit gained
0.065432 per start when each date was withheld from training,
with positive gain on 11 of 12 dates having at least ten starts.
The cue can include a simultaneous mark.

## Give the comparison the stream, with 200 ms of lead

For the new fits expose only marks through t−0.2, where t is
the time being ranked. Each row of this table adds the same
bit, an annotated other onset aged 0.2 to under one second.
The baseline changes from row to row.

| Information already available | Earlier gain per start | Earlier gain per date | Dates ahead | May gain per start |
| --- | ---: | ---: | ---: | ---: |
| Counts of prior activity | +0.039095 | +0.043039 | 10/12 | +0.068029 |
| Also click count and four 200 ms age bands | +0.017942 | +0.012813 | 11/12 | +0.028153 |
| Also fresh activity after a gap over 0.5 s | **+0.004540** | **+0.002478** | **8/12** | **−0.001156** |

The last row is the primary comparison. A first marked click
in an excerpt is also counted as fresh. All models pool the
nonwearer marks. The earlier sample passed the local screen.
There were 183 starts with a recent onset on 11 dates and 56
with a recent click but no recent onset on nine dates. The
onset coefficient was +0.8383, hazard ratio 2.31 (date
jackknife range 1.81–2.95 using 1.96 standard errors).
After removing 2 March 2015 and refitting, the held-out
gain was +0.001459 per start.

| Earlier date | Starts | Gain, primary |
| --- | ---: | ---: |
| 2014-04-16 | 73 | +0.000816 |
| 2014-04-24 | 23 | +0.003536 |
| 2014-04-29 | 2 | −0.000176 |
| 2015-03-02 | 378 | +0.008095 |
| 2015-03-19 | 60 | +0.008049 |
| 2015-03-26 | 184 | −0.002568 |
| 2015-03-31 | 59 | +0.002521 |
| 2015-04-01 | 21 | −0.006500 |
| 2015-04-07 | 13 | −0.000826 |
| 2015-04-10 | 67 | +0.005695 |
| 2016-04-12 | 40 | +0.021065 |
| 2016-04-24 | 6 | +0.001036 |
| 2016-05-12 | 18 | +0.000656 |
| 2016-05-13 | 15 | −0.006714 |

## Transfer without fitting on either May date

We applied the earlier full fits unchanged to the two May 2018
dates from [#516](https://github.com/DenisSergeevitch/whales2human/pull/516).
We excluded two disputed worksheets first, as in our [earlier
transfer](../may/results.md). Neither date is new to this project.

| Date | Starts | Original #737 contrast | New primary | Both flags on | Only one on |
| --- | ---: | ---: | ---: | ---: | ---: |
| 20 May | 105 | +0.097554 | −0.000805 | 32 | 0 |
| 23 May | 86 | −0.016879 | −0.001585 | 10 | 1 |

The original contrast gained +0.046030 per start. It uses a
different time window and conditioning variables. The primary
contrast lost on both dates. With the two disputed sheets
included there are 234 starts. The original contrast then gains
on both dates, while the primary still loses on both (−0.001392
per start). There is no consistent transfer of the earlier
advantage under our new comparison.

## What the counterexamples tell us

It matters that 190 of 191 actual events agree, but it does not
make the two predictors identical. The likelihood compares each
event to matched choices. The flags differed on 82 of 7,932
choice rows, affecting 76 of the 191 sets. Those rows reuse
the same pauses at many elapsed times. They are not independent
observations.

Use the full model's coefficients and feed it the fresh-activity
flag twice in place of the two separate bits. Relative to that
version, using the true annotation gains 0.004285 per start
on earlier held dates. On 20 May it loses 0.002740 and on
23 May it gains 0.002240. The net effect of changing the fitted
coefficients is also different on the two dates. This explains
why the total comparison can lose on both dates even when the
direct effect of substituting the label changes sign.

**Smaller adjustments remain possible.** Take only 1/64 of the
change in log scores from the frozen click-stream comparator to
the full model. This gains 0.000046 on 20 May and 0.000053 on
23 May. The derivative at zero is positive on each date as
well. This check was specified after seeing the primary loss.
It precludes saying that every positive weight fails and cannot
replace the original model.

## Replay and interpretation

Use the [training layout](../onset/results.md#reproduce-it)
and the [May input and supplemental sheets](../may/results.md#sample-and-replay).
D is the external input root, V the extra worksheets, X an empty
output folder, and P Python 3.12 with NumPy 2.4.6 and xlrd 2.0.2.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
F=research-notes/first
"$P" -B -I "$F/start.py" "$D" "$V" "$X/score.json"
"$P" -B -I "$F/replace.py" "$D" "$V" "$X/score.json" "$X/ablation.json"
```

The programs check the two pinned loaders, the plan's startup
counts and the published coefficient and gain. They also test
timing boundaries, invariance of new features to later clicks,
a null and two opposite planted effects. The second program
reproduces every primary date gain and checks the additive
decomposition. It prints no per-case records.

Credit Assayag and colleagues for [S19A](../../SOURCES.md#s19a-retagged-deployment),
Sharma and colleagues, the Dominica Sperm Whale Project and
Project CETI for [S01](../../SOURCES.md#s01-dominica-dialogues)
and Gubnitsky and colleagues for [S04](../../SOURCES.md#s04-may-recordings).
The worksheet and tag labels, duplicates and observation intervals
are retrospective. The click comparator still needs assigned
nonwearer marks. A new burst may mark shared activity, a split
call or another source. These scores do not establish which
animal called, who heard it or why a restart occurred.

## One more check on the original one-second score

**This is a sensitivity chosen after seeing the 200 ms transfer.**
The [full-second plan](full-second-plan.md) restores the exact
#737 window, including simultaneous marks, and keeps all five of
its fitted coefficients. Change just the recent-onset indicator
to one for a recent other click following a gap over half a
second or the first available mark. This still requires the
retrospective role assignments and the other annotation features.

| Scored records | Actual starts | Onset gain | Gap-rule gain | Same sign on every date with ≥10 starts |
| --- | ---: | ---: | ---: | --- |
| 2014–16, each date held out | 959 | +0.065432 | +0.061444 | No |
| May, disputed sheets excluded | 191 | +0.046030 | +0.048581 | Yes |
| May, disputed sheets included | 234 | +0.036786 | +0.039131 | Yes |

The gap rule retained 93.9% of the gain on earlier starts,
above the 90% mark. But on 19 March 2015 it turned a gain of
0.010570 into a loss of 0.001995. It fails our joint rule for
a practical substitute. Of 262 earlier starts with the recent
onset, 254 also meet the gap rule. No other starts meet it.
Of 191 primary May starts, the flags agree on 190, with 44
positives in common. They differ at 99 of 7,932 matched choices.

A 0.75 s gap passed the same numerical checks in both samples.
The quarter-second version did not. Requiring a prior click
within five seconds reduced the earlier retained gain to 57.8%.
These alternatives cannot replace the primary rule. The data
support a strong association with fresh activity. They leave
open what portion requires knowing an annotated coda boundary.

After the commands above run the following with the same inputs.

```bash
"$P" -B -I "$F/whole.py" "$D" "$V" "$X/score.json" "$X/whole.json"
```

The additional columns are supplied through an optional feature
builder in the earlier scorer. The original two JSON files were
regenerated and matched byte for byte. The replacement check
reconstructs the original gains independently at each date.
