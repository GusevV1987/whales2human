# The next source was predictable. Alternation still lost its test.

In a Mediterranean example, guessing that the other acoustic path
would go next was right **77 times in 87**. Giving each path a
clock that simply repeats its own last interval was also right
**77 times**. Roughly half of the relative alignments of the same
trains in each 20 s block were at least as alternating as the
recording. We do not have a reason to infer turn-taking from this.

[Plan and disclosure](plan.md) · [Poupard et al., original audio](../bombyx/plan.md)
· [Rules for assignment](https://github.com/DenisSergeevitch/whales2human/pull/421)

## How this clue turned up

Can the part of a click after the main peak reveal which direction
it came from? The two paths have different average internal structure
on filtered audio. On the first 20 s we trained a classifier on
the **shape** of a tail from one microphone. It skips the first
1.5 ms, sums raw squared samples in twenty 0.5 ms bins and divides
by their total. We standardize on training data, shrink pooled
within-class covariance halfway toward identity and use a linear
discriminant with equal class weights. These are separate checks
on the same recordings. We already knew the averages.

| Test | 20–40 s | 40–60 s |
| --- | ---: | ---: |
| Correctly classified −26 path | 11/21 | 4/20 |
| Correctly classified +1 path | 25/28 | 17/20 |
| Mean of the two recall rates | 70.8% | 52.5% |
| Total tail energy alone | 61.3% | 60.0% |
| Use a window 30 ms later | 50.0% | 35.0% |
| Same sample times in clip 1 | 44.6% | 40.0% |
| Repeat the previous label | **10.7%** | **10.0%** |

All 138 assigned peaks, 49 for training and 89 for later tests,
had coverage and none lay within 15 ms of another assigned peak.
The classifier missed the 75% target in both later sections.
Reversing the order of the bins and refitting gave the same answers.
A second implementation reproduced the confusion tables exactly.

That last row suggested the opposite prediction. It measures
balanced classification including transitions **into** a new test
block. We then fixed a separate test on pairs strictly inside
each block. We had already seen a very high alternation rate.
This is a test of a rival explanation on known observations.

## Predict before the next arrival

At each peak plus 20 ms, choose which path comes next. A path
clock repeats its most recent gap, its three-gap median, or its
calibration median. Advance an overdue clock by whole periods.
The immediate variant treats an overdue clock as due now.

| Correct forecasts | 20–40 s, 48 | 40–60 s, 39 |
| --- | ---: | ---: |
| Always switch | 42 | 35 |
| Last gap | 44 | 33 |
| Three-gap median | 39 | 32 |
| Calibration median | 37 | 35 |
| Immediate last gap | 44 | 33 |
| Immediate three-gap median | 41 | 33 |
| Immediate calibration median | 42 | 36 |

All 87 next arrivals were after the decision at both hydrophones.
On the eight disagreements with last-gap projection, alternation
won four. Neither block cleared a five-point advantage over every
clock. The scan that required ordinary preceding and following gaps
kept 48 and 36 transitions, with 42 and 33 correct. It uses a later
gap, so it cannot replace a real forecast.

## Preserve both rhythms and slide one clock

For each section displace the entire +1 sequence relative to −26
by every possible offset on a circle of one million samples. Count
the final-to-first seam as well. Alternation is already inevitable
when two perfect clocks have the same period and do not coincide.
Here both real trains change pace, so we can count how much
alternation their own histories allow.

| Block | Observed circular switches | Mean under displacement | As high or higher | Subject to >15 ms separation |
| --- | ---: | ---: | ---: | ---: |
| 20–40 s | 42 | 40.86 | 490,326 / 1,000,000 | 236,561 / 423,530 |
| 40–60 s | 36 | 34.75 | 468,906 / 1,000,000 | 333,410 / 563,335 |

There is a simple way to check the enumeration. Each circular gap
of the stationary train containing at least one moving peak gives
exactly two switches. For a stationary gap of length g, the number
of occupied offsets is the sum over moving gaps h of min(g,h).
This follows by placing the first eligible moving point inside the
half-open stationary gap, with no preceding moving point inside it.
[One implementation](turns.py) checks only offsets where orders,
seams or collisions change and weights each by its length.
[A second](distribution.py) marks occupied intervals on every sample.
They agree on every histogram. Two hundred small examples also
matched full enumeration.

On the product of the two phase grids, 23.0% match or exceed the
observed total. Restricting relative phase to avoid cross-path
contacts within the detector radius gives 33.1%. Dropping the seam
in the score gives 17.2% and 25.6% respectively. These are fractions
of allowable arrangements, **not** probabilities of communication.
Shifts preserve each circular pattern, including missed detections.
They cannot recreate an unmarked source or correct a moving device.

Reversing the starting sensor gave 40/47 and 35/38 correct by
alternation, with circular fractions 53.0% and 46.6%. Granting the
[additional peak](../bombyx/challenge.md) gave 41/48 and 35/39.
The extra arrival itself falls inside a decision buffer and violates
the separation screen. We do not apply the screened null there.

## Reproduce

Use Python with the NumPy and SciPy versions in the
[original replay](https://github.com/GusevV1987/whales2human/blob/74a816a5ab58989705cf8c7de4f4c90315479b3a/experiments/README.md#bombyx-two-gaps).
K contains that revision of bombyx.py. D holds the two original
WAVs and an output directory. Keep the files outside the checkout.

```sh
"$P" -I research-notes/alternation/tail.py "$K" "$D/1.wav" "$D/2.wav"
"$P" -I research-notes/alternation/turns.py "$K" "$D/2.wav" > "$D/turns.json"
"$P" -I research-notes/alternation/distribution.py "$K" "$D/2.wav" "$D/turns.json"
```

## If the picker hides close peaks

The [masking challenge](masking.md) reintroduced the peak competition
on all one million offsets in each block. A mark loses to a stronger
one within 15 ms. The score is now the number of switches divided by
the number of survivors on a circle. At the observed alignment the
scores are 42/49 and 36/40.

| Strength used to settle a collision | Shifts tying or beating 42/49 | Shifts tying or beating 36/40 |
| --- | ---: | ---: |
| Measured RMS at each peak | 296,481 | 424,006 |
| Negative path always louder | 475,305 | 425,507 |
| Other path always louder | 236,561 | 333,410 |

The observed second block even attains the maximum under the last
rule. So do 333,409 other shifts. A maximum can be common.

What if the recordings already lost weak peaks? Allow at most one
unobserved mark on the opposite path within 15 ms of each visible
mark. Keep every original mark and require each path to respect
a minimum gap. We vary the number, order and position of these
extra marks, requiring the picker to drop every added mark.
For this question we count ordinary transitions, without joining
the endpoints of the block.

| Assumed minimum gap | Extra marks allowed in 20–40 s | Smallest switch fraction | Largest |
| --- | ---: | ---: | ---: |
| 150 ms | 0–35 | 42/82 | 81/82 |
| 250 ms | 0–23 | 42/70 | 65/67 |
| 400 ms | 0–7 | 42/54 | 46/50 |

For example, 22 additions can leave all 42 original switches in
place. One such insertion is a negative-path pulse at sample
62,895 of the block, one sample before a visible positive-path
pulse. The full placement is in the output. In the second block
two positive-path peaks are only 2,090 samples (41.8 ms) apart.
All three rhythm assumptions already fail on the visible sequence.
We report no interval for it.

The insertion windows are separate. Possible insertions on the
same path have enough space that their choices cannot conflict
in block one. The program checks these conditions before reducing
each window to a choice of order. At each step retain the last
label, number added and switch count. A second enumeration agreed
on the six phase counts and every attainable insertion count's
minimum and maximum. These are sensitivities on two assigned
trains. There is no estimate of how many marks were actually lost.

```sh
"$P" -I research-notes/alternation/masking.py "$K" "$D/2.wav"
```

[How much can any choice of stronger peak change the result?](strength.md)
