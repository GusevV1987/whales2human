# Would the favorable Norway example have worked on the earlier trio?

20 December 2026. Private exploratory transfer. The four-minute
example in [#374](https://github.com/DenisSergeevitch/whales2human/pull/374)
was chosen in hindsight on four 2019 pairs. A [separate check](https://github.com/DenisSergeevitch/whales2human/pull/374#issuecomment-7895336769)
found another example after leaving out a training animal. Those
calculations cannot validate their own choices. Here we ask about
a different team of wearers on 18–19 July 2005. We know earlier
summaries of those recordings, including [#95](https://github.com/DenisSergeevitch/whales2human/pull/95)
and [#181](https://github.com/DenisSergeevitch/whales2human/pull/181).
We have read the articles, catalog, benchmark specification and
variable definitions. We have not calculated these forecasts on
the 2005 trio. This is a different encounter from 2019, already
analyzed in other studies. No public submission.

## Inputs

- S23. Saana Isojunno, Charlotte Curé, Petter H. Kvadsheim, Frans-Peter
  A. Lam, Peter L. Tyack, Paul J. Wensveen and Patrick J. O. Miller.
  [Ecological Applications 26, 77–93 (2016)](https://doi.org/10.1890/15-0040).
  [Article at St Andrews](https://research-repository.st-andrews.ac.uk/handle/10023/8462)
  p. 79 explains scoring buzz **starts** in one-minute bins.
  [Dryad](https://doi.org/10.5061/dryad.241m4), CC0, lists the first
  depth and seconds since tagging.
  [Data file](https://zenodo.org/api/records/5014421/files/spermwhale_sonar_state_series.csv/content),
  SHA-256 `a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797`.
- S95T. Valeria Teloni, Mark P. Johnson, Patrick J. O. Miller and
  Peter T. Madsen (2008). [Field study](https://doi.org/10.1016/j.jembe.2007.10.010),
  Table 1 in [the author-hosted PDF](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/04/teloni_et_al_2008a.pdf).
  Use observed UTC attachment times and keep the entire shared
  span in one group. Neither a shared prey field nor the arrival of
  an individual click at B is observed. Use article facts and links
  only. Credit the original field and annotation teams.
- Use the [earlier training specification](https://github.com/DenisSergeevitch/whales2human/blob/main/experiments/shared-foraging-plan.md)
  from vezmenov's T-95. A separate implementation will not run any
  contributor's code. Keep all raw records outside the checkout.

## Decision

Take B in turn as each of sw05_199a, b and c. Their UTC tag-on times
are 13:05:47, 14:43:15 and 16:57:12. Add rounded seconds since tag-on,
never reset at midnight. Predict whether B has a marked buzz start in
the minute beginning at t, knowing B's first depth. Require the other
two tags' last complete minutes to end in (t−120, t−60] seconds.
No signal from a later or partial source minute. Preserve the #95
sample by requiring complete baseline inputs for each of the two
most recent eligible minutes on each donor. Each requires its own
past ten minutes. No silent filling. A zero refers to absence of a
marked start, not a silent animal.

Fit B's own forecast on all nine other recording days together.
Use depth, changes from one and three minutes before, absolute
one-minute change, indicators at 50, 200 and 600 m, previous log(1+
ODBA) and its preceding three-minute mean, fraction outside Baseline
and any positive RL during the preceding ten minutes, and B's
previous one, three and ten-minute buzz fractions. Use only complete
prior windows, mean/SD from training, population SD, replace a zero
SD by one, intercept free, summed log loss plus five times squared
slopes. Expect 7,182 training rows. Hold out the whole trio, expecting
1,964 test rows, 340 positive. Recheck #95's baseline Brier .066767
and their half-strength update using the mean of the four donor
residuals (.066958). Resolve material discrepancies before interpreting.

For each donor A, use its most recent four indicators' mean minus
the mean of all ten, newest ending at the time defined above.
Add **0.125 times the mean contrast over the two donors** to B's log
odds. Thus two whales give one forecast, with unchanged weight scale.
Use B-only, no new fitting on the trio. The log odds use the #374
convention of clipping and rounding the probability to millionths.
For checking the historical #95 scores alone keep unrounded values.
Report the seven-minute, 0.01 version as a diagnostic of the cue,
without claiming to transfer the omitted training animal or the
paired calibration from #374.

Mean natural-log loss over minutes within each B, then equal weight
to each B. Brier is secondary. Retire the fixed four-minute transfer
on this encounter if any recipient misses either B alone or the
reversed sign in log loss. Require at least 100 opportunities and
10 starts per recipient before deciding. For an additional challenge
use the individual donors, whole UTC hour deletions and a time shift. A positive lead would need ≥.0001
mean saving, positive after deleting each UTC hour, and an add-one
tail ≤.05 among 9,999 shifts (default_rng 374), rotating the combined
contrast as one series within each B's eligible rows in time order,
with independently uniform offsets by B including zero. Count ties
within 10⁻¹². This reference is descriptive on one shared day.

Additional checks have no authority to rescue the primary. Keep
the same full-day split. Check the same cue after no marked B starts
in the past three minutes, after excluding prior positive RL on
any tag in its used ten-minute activity history, and after moving
A windows each a full minute earlier, comparing on common rows.
For each of the two disputed minutes on 199a in [TeaOwl's #181](https://github.com/TeaOwl/whales2human/pull/181),
rows 1792 and 1796 counting the header, try zero in place of one
separately and together. Recompute all outcomes and histories affected.
This tests uncertainty. It does not correct or redefine the source.

Compare the effect of A's recent starts to A's earlier changes in
expected activity. Use only the common rows where the training model
can compute each donor's predicted probability at all ten prior times.
Apply the same four-minute rule to those predicted values, then to
the residuals. Describe win/loss counts, abstentions and examples.
Do not infer hearing or causation. Agreement across three recipients
here cannot make one calendar encounter a replicate of itself.
