# Numerical conventions before reading either held-out segment

21 December 2026 UTC. The [public plan](https://github.com/GusevV1987/whales2human/blob/b58979cf5419966ddcda07bf506bbf2a78517009/experiments/bombyx-plan.md)
takes precedence. These notes make the calibration executable.
We have used only the 20 s prefixes. The full files were hashed.
In the short-radius calibration the apparent second group in clip 1
fell beside main clicks. Both assigned lower-channel times are close
enough to suspect a reused peak.

- Both numerical clocks use exact samples. RMS is a 20-sample
  centered moving square mean followed by a square root. The first
  20 s are processed separately for the common calibration medians,
  so the normalization never looks past 20 s. Maxima are symmetric
  ±750 or ±20 samples. A snippet is [t−30,t+30), ±66 lags inclusive,
  five-sample neighborhood inclusive on both sides. Break ties at the
  earliest lag. Clip any sample with absolute integer value ≥32767
  on either matched snippet. Retain the maximum's place in the
  suppression step even if it fails later checks. Keep all acoustic
  candidates available to audit both successes and exclusions.
- The issue time is t+1000 samples. Require no event with
  t < time ≤ t+1000 in the **confirmed** event stream available by
  that time. With ±750 lookahead and ten further RMS samples, an
  event later than t+240 cannot yet be ruled in or out. To avoid
  using hindsight, apply an additional raw candidate veto for
  confirmed unmerged interference in the final buffer, using the
  observed prefix only. Specifically, reject another above-threshold
  two-sensor, assigned, unsaturated peak that clears ±750 suppression
  *on the available prefix*, no less than 97 samples before its end.
  A later event in the buffer that only becomes observable afterward
  makes the forecast unresolved. Do not silently discard it.
- Simpler implementation of this veto uses the same peak detector
  on the truncated prefix, ending peak search at issue−97 inclusive.
  The final ten unobservable centered RMS samples are excluded from
  the suppression comparison. Every issued frequency label, history
  and prediction must regenerate without later audio. No retiming
  of prior marks from the outcome. Reject a missing or extra scored
  label relative to the prefix at B4 itself. An A prediction never
  needs A's next mark.
- At ±0.4 ms count how many qualified short-radius negative peaks
  (−27 ±6) share a possible channel 1 arrival with a qualified
  short-radius positive peak (+18 ±6) in clip 1. Shared means
  the two times including their lags differ by ≤20 samples there.
  The same rule applies between the two calibrated paths in clip 2.
  Require at least eight negative peaks in held-out clip 1 over
  at least three five-second blocks to claim this artifact repeats,
  with ≥80% sharing. This is a proposed explanation of the
  secondary diagnostic only. A plausible independent group even
  after such overlaps are removed vetoes a positive forecast.
- No two assigned wide-radius peaks may use the same second-channel
  peak within 0.4 ms. A single instance or an additional group
  passing the stated three-block criterion on any 20 s window
  [0,20), [20,40), [40,60) of clip 1 vetoes a positive. For
  unassigned lags count peaks of **both** signs of delay with
  positive waveform correlation, as in the primary detector.
  A group needs ≥8 distinct events on ≥3 blocks at that center.
  Compare raw counts with a second pass collapsing peaks within
  15 ms within each lag family. To count suppressed close events
  between families in clip 2 require channel 1 separation >0.4 ms
  and channel 0 separation ≤15 ms.
- For the shifted diagnostic advance channel 1 by 50 ms, truncate
  the other channel and do not wrap. For a one-source synthetic
  control reuse channel 0, delayed by exactly 18 samples without
  wrap, as the second channel, with the same analysis used for clip
  1. Independent artificial pulse clocks separately check scan,
  jitter and sign. Treat a confident second source in the false-pair
  controls as a failure. Zero markers do not state silence.
- All paired circular shifts means the full Cartesian product of
  shifts of the two scored phase series, including the two identities.
  The score is a mean over each direction, followed by their mean.
  Include ties within 1e−9 ms. Use a chronological disjoint scan
  within the full clip requiring all ten marks distinct across kept
  forecasts. Also show the reverse scan. A missing direction in a
  reduced check cannot verify that check. The all-row lower bound
  gives unresolved opportunities a loss of |x|, counted in their
  own direction. Include a second computation of recorded timings.
