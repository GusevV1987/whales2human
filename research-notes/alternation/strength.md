# How often can two independent rhythms look like turn-taking?

**At least 23.6561% and 33.3410% of alignments** in the two windows
of the [Mediterranean example](../bombyx/plan.md) match or beat the
observed switch fractions. This holds even if we let an adversary
settle every collision differently at each alignment. It takes just
one consistent choice of louder path to attain both lower bounds.

The simplest check uses only the shifts where **no** peaks come
within 15 ms. Their order survives any collision rule which leaves
separated peaks alone. Count how many of these shifts already match
the observation. Divide by **all** shifts, giving every collision
the worst possible score.

| Seconds | Actual switches on the circle | Shifts with no collision | Of those, at least as alternating | Lower bound out of all 1,000,000 |
| --- | ---: | ---: | ---: | ---: |
| 20–40 | 42/49 | 423,530 | 236,561 | 23.6561% |
| 40–60 | 36/40 | 563,335 | 333,410 | 33.3410% |

Those counts were already present in the
[phase check](results.md). Resolving every collision in favor of
the path near +1 sample gives exactly the same two numerators
in the [peak competition](results.md#if-the-picker-hides-close-peaks).
This attains both minimum **counts**. Another choice might lower
the score at a particular offset without changing whether it clears
the observed fraction. No choice can reduce either count further. Both exceed the original 5% limit.

This is an exploratory result about **alignment**, conditional on
two lists of peaks in a single clip. It also applies if several
different propagation paths from the same animal made the marks.
It cannot say how a real detector responds to adding waveforms,
how many events went unseen, whether either animal heard the
other, or what the rhythms in a new recording would be.

The bound would not extend to arbitrary missing events.
On a circle AABB has two switches out of four. Missing one of
each label leaves AB, two out of two. Conversely ABAB alternates
perfectly but losing one A leaves ABB, two out of three. Thus
a missing event can change the reading in either direction.

## Why is the comparison already so high?

Even before modeling collisions, there is a short formula.
Fix two nonempty trains of distinct integer times on a circle of
length T. Call their lists of circular gaps g and h, with m and n
gaps. Rotate the second train by a uniformly chosen integer offset.
Count switches including the closing transition. Break exact ties
in favor of the first train coming first.

Each half-open gap of the first train that contains at least one
event of the second contributes two switches, one in and one out.
For a gap of length u, the number of rotations which leave it
empty is the sum of max(0, v − u) over gaps v of the second train.
Since those gaps sum to T, the number which fill it is the sum of
min(u, v). Thus the mean switch fraction is

```text
2 Σᵢ Σⱼ min(gᵢ, hⱼ) / [T (m + n)]
    = 1 − Σᵢ Σⱼ |gᵢ − hⱼ| / [T (m + n)].
```

The ordering of either list of gaps disappears from this **mean**.
For regular clocks with periods 450 and 550 ms on a common cycle
it is 2 × 450 / (450 + 550) = **90%**. In fact, every gap of the
slower train then contains a mark of the faster one at every phase.
No response to another source is needed.

| Recorded windows | Observed | Mean from gaps alone | Excess |
| --- | ---: | ---: | ---: |
| 20–40 s | 85.71% | 83.39% | 2.33 points |
| 40–60 s | 90.00% | 86.87% | 3.13 points |

The **tail** still depends on ordering. On a ten-tick circle, put
one train at 0, 2, 5, 7. If the other is at 0, 2, 4, 7 then six
of ten alignments alternate perfectly. Put the second train at
0, 2, 5, 7 instead and eight do. Both comparisons use the same
gap multiset on each side. Both have mean 90%.

## Independent checks on the bound

The [additional calculation](strength-plan.md) was written after
the previous phase and masking results. We also asked for the
largest attainable tail when the detector may choose anew each time.
The smallest within-path gap exceeds twice the collision radius
on both circles. Each collision therefore consists of one isolated
pair. At each pair keep either member, or in the tie sensitivity
also allow both. Preserve the circular order. Track the extreme
switch counts by first label, last label and number of survivors.
Close the circle, then divide by the number of survivors.

| Seconds | Any single winner | Also allow both for a tie |
| --- | ---: | ---: |
| 20–40 | 236,561–480,004 | 236,561–515,872 |
| 40–60 | 333,410–430,384 | 333,410–473,949 |

Entries are numbers of offsets out of one million. The upper ends
allow a different choice at every offset. We make no claim that
one fixed set of peak strengths achieves them. Each block remains
a separate comparison. We do not multiply them as independent odds.

The [solver](strength.py) compares all results on 3,320 small pairs
of circles with literal enumeration, including straddling the seam
and exact ties. On the measured lists the complete pre-competition
histograms agree with the [occupied-gap sweep](distribution.py).
The minimum counts agree with both the separated-shifts argument
and a separate implementation of the fixed stronger-path rule.

## Replay

Use the [same pinned detector and second WAV](results.md#reproduce).
No audio is needed for the synthetic check. Run with assertions on.

```sh
python3 -I research-notes/alternation/strength.py
"$P" -I research-notes/alternation/strength.py "$K" "$D/2.wav"
```
