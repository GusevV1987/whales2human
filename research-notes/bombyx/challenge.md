# The pulse another researcher found

21 December 2026 UTC. After the primary outcome, @vezmenov
[reproduced the path counts and flagged a possible missing pulse](https://github.com/DenisSergeevitch/whales2human/pull/421#issuecomment-7897338917).
We saw their waveform results. Their note did not score outcomes.
The [original protocol](https://github.com/GusevV1987/whales2human/blob/b58979cf5419966ddcda07bf506bbf2a78517009/experiments/bombyx-plan.md)
still decides the test. The following is a post-score falsification.

1. Reproduce the suggested autocorrelation on both channels. Main
   reading uses the original causal passband. Also compute it on
   raw pressure and on demeaned windows. Verify pulse counts and
   lag in every block. The 20 s blocks share peak assignments.
   A repeated peak in an averaged waveform can be a device or
   propagation feature. It cannot establish an individual's size.
2. At native sample 1,322,675 in clip 2, check the supplied full
   and 40-sample correlations, nearest maxima, competing lags and
   clip status. Include a wrong-channel-time comparison. Also test
   the alternate short search from channel 1 in clip 1.
3. Grant the proposed mark its strongest interpretation. Add one
   event at exactly 1,322,675, lag 0, on the +1 path. Rerun every
   anchor, before both original and later prefixes as appropriate.
   Apply the same 20 ms veto, including on the −26 path, even if
   the insertion invalidates that query. Require truncated-prefix
   identity after inserting the extra event when available.
   Count gains, losses and changed cases. Score the endpoint
   bound as well. This intervention uses a hindsight annotation.
   It is not a replacement for causal identification.
4. As a sensitivity among assignments, enumerate the same insertion
   at each channel 0 sample within 0.4 ms, even if that sample
   itself would have failed the detector. Give each the same lag.
   Hold out all broader waveform reinterpretations. Report any
   change in recovery of 0.5 ms over all rivals or coverage.

[The scored report](https://github.com/DenisSergeevitch/whales2human/pull/421)
records this additional assignment separately. The two-gap
rule still lost to repeating the last gap.
