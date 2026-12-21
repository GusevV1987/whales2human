# Do two July channels share a near-simultaneous component?

Exploratory follow-up after [the signed prediction](center-plan.md)
failed. Of 119 July pulses in the selected geometry subset, 112
placed phones 2 and 3 within one 100 kHz tick. All seven others
fit the reported distances. The predicted swap got zero. In October
all 790 qualifying pulses fit the listed layout. The fifth phone
was consistent on both pilot files. These are linked observations,
selected on strength and on the timing of the three outer lags.
We have not looked at the full native lags in independent bands or
at the background association between these inputs. We have no
basis yet to call this a fault or to move any channel in the data.

[Sources and permissions](pilots.md). Continue with only these
two development files. All source and control data stay outside Git.
There are no new field dates. Keep hydrophones numbered 1 through 6.

## Before the next measurements

One explanation is that input 3 contains both the pulse from its own
phone and a near-zero-delay version of input 2. Another is an
off-axis source, an echo, common contamination, a loose or reversed
section of the tow, or a false choice of which lobe to match. A
near-zero association across quiet intervals would strengthen the
possibility of a common component. Both transducers sharing noise
or being close in space would remain alternatives. Only a documented
calibration could show where such a component entered the signal.

- Work at native 500 kHz, causal order-3 Butterworth designs at
  3–20 and 22–45 kHz separately. Count exact-equal samples and the
  longest contiguous all-equal run between 2 and 3, using intervening
  zeros as ordinary samples. Compare 5 and 6. Compare cross-sensor
  RMS and scale. No interchannel adjustment to the raw files.
- **Predict before refitting on strong pulses.** Estimate a fixed
  linear contribution of the middle phone to the last phone of
  each triplet from the first 30 s, previously unseen low-energy
  windows only. Every 2 ms starting at each whole second + 50 ms
  up to 950 ms, take one 2 ms block. On each second separately
  retain blocks with RMS ≤ twice the median in both microphones,
  for each band. Fit an intercept-free 21-tap filter spanning
  −10 to +10 samples by ridge with penalty 0.001 times the mean
  diagonal of the training Gram matrix. Acausal taps are fine for
  this retrospective sensor test. The shifted control uses the
  other input 0.2 ms later, same fit rules and retained blocks.
  Also test the reverse direction. Freeze all coefficients on
  0–30 s. Measure held-out fractional energy reduction at 30–60 s
  on the quiet samples, pooled and by ten-second block.
- Require in **both** bands at least .10 of quiet energy explained
  in July from 2 to 3, a .05 advantage over the displaced filter,
  a positive advantage in each held block, and at least .05
  advantage over the July 5→6 and October 2→3 controls. Losing
  any test retires this specific quiet prediction. A reverse
  gain would not identify the physical direction of leakage.
- Examine all primary pulses from the [pilot check](centers.py),
  separating the first and second half. At phone 2 or 5's
  original match time, take the same −0.25 to +0.55 ms bandpassed
  waveform. Test phone 3 or 6 in ±1.8 ms. Compare the strongest
  absolute cosine within ±40 µs of zero and ±80 µs of where
  the geometry puts the last phone. For 3 that is the measured
  phone-2 delay from phone 1 multiplied by 1.00/0.98. For 6 it
  is phone 5 relative to 4 times 1.00/0.96. Use signed lags.
  Count both and neither region clearing .55 separately. Show
  the full-search first choice and all ties. Repeat after subtracting
  the quiet predictor and after subtracting the displaced control.
  An improvement in physical-lag matches after subtraction is
  descriptive and cannot rescue failed quiet-window predictions.
  The event list is selected on these channels at lower resolution.
  The high-band and split-time checks cannot supply a new encounter.

If the same effect warrants further work, freeze a transfer across
time, array configurations and a sample of negative controls before
using another minute. Even an apparently successful subtraction
cannot supply missing animals or change the original survey record.
