# After scoring · Try to rescue the two-gap prediction

21 December 2026 UTC. The public [plan](https://github.com/GusevV1987/whales2human/blob/b58979cf5419966ddcda07bf506bbf2a78517009/experiments/bombyx-plan.md) is unchanged.
The first pass, code SHA-256
`d4c77e43e482556305c596d62016fedfef7d657ec7a7bfb548ba625439ab8939`,
issued 47 and scored 45. Repeating the last interval beat the proposed
prediction, 85.391 versus 104.888 ms. Dropping a time block did not
help it. The summed two-gap error also suggests an analytic limit.
The following tests are post hoc.

1. Give the paired clock every advantage. Let x be any real number
   chosen independently after seeing both gaps, keeping their predicted
   sum at twice the previous median P. The two absolute errors sum to
   at least the absolute error of that total. Compare the half-error
   of the endpoint against the same mean loss for repeating the last
   gap. Repeat on the other channel, by role, on date-block omissions,
   and on the disjoint passes. Use integer sample counts. Also restrict
   |x| to 10 ms and count each missing row as favorably as possible to
   the new clock. Do not promote a hindsight choice into a forecast.
2. Does it depend on treating the median as the baseline time? Repeat
   the exact phase formula anchored on B's last gap, using B4 + last
   inside the phase as well. Keep the history, Q and scored rows fixed.
   Compute the corresponding hindsight floor and the 10 ms cap.
3. Challenge the detector on the same samples. Reverse which sensor
   is the reference, negating the centers, with no retuning. For a
   second check, require a match when either sensor starts the search.
   Use reciprocal peak times within 0.4 ms on each channel with the
   same path and a unique counterpart. Rebuild issues from the cut
   audio. Recount nearby narrow peaks without allowing an arrival
   on the other sensor to be shared. Keep unmeasured cases and both
   weaker results. A contradiction weakens generalization without
   changing the registered score.
4. Audit all four blocks and the forecast with the largest change.
   Quantify exposure to overlapping queries, not just the nominal
   number of scored cases. Jitter ±1 ms on every timing mark, keeping
   assignments and affected histories fixed, can change a single
   absolute gap error by at most 4 ms (prior and actual gaps each by
   2 ms). A median of three gaps has the same 2 ms bound. Evaluate
   whether the gap between the endpoint lower bound and last remains
   positive at that tolerance. This does not bound relabeling.

## Published outcome and replay

The [final report](https://github.com/DenisSergeevitch/whales2human/pull/421)
keeps the two-gap loss and the failed controls visible. The
first-pass hash above records the development version. Use the
**final** published hash below with the [locked copy](../locked/README.md).
Set D to an external folder containing the original second WAV as
`2.wav`. P is the Python environment described with the locked files.

```sh
"$P" -I research-notes/bombyx/swap.py "$K" "$D/2.wav" \
  f6c84dbb5407c5fbbf375d1cf35320916d7b139715d93cba1d2d22f558723784
```
