# Does the timing on one instrument persist on a second?

21 December 2026 UTC, after the [catalog screen](plan.md),
before scoring waveforms. This exploratory check has only one
date and cannot establish a behavioral effect. A stable train of
pulses reaching independent devices would give a stronger timing
check than repeatedly using two channels of one instrument.

## Known beforehand

Five file pairs passed, on 25 September 2016. We know the
catalog counts, nominal intersections, coarse distance bands,
digests, rates and frame counts. We decoded each channel-0 stream
for an identity hash. None of these ten files was in our earlier
PASCAL or extended timing samples. Other researchers have used
this date and some files appear on public rosters. Use all five
pairs, even when one side looks poor. Keep unresolved cases.

## Two stations, four channels

Call the earlier-starting file A. Use the central part of the
exact intersection on the filename clocks. Set its left edge at
the later start plus two seconds, its right edge at the earlier
file end minus two seconds (take the minimum of the two actual
finish times). H is half this length rounded down to whole
seconds. Use two consecutive H-second windows from the left edge.
Measure times t in seconds from the boundary between windows.

At each recorder use the [locked resampling and pulse tests](../locked/cc_pace.py)
of the California timing study with spacing 10 m. Apply exactly
one change in detection. Omit the requirement of a negative lag
of at least 30% of nominal endfire because distant sources can be
near horizontal. Keep the entire ±10 m / 1400 m/s search, both
frequency bands, the uniqueness and loudness checks. Suppress
events within 20 ms of a stronger retained event by taking highest
relative channel-0 level first, then earliest for a tie. Suppress
separately inside each half, retaining only marks at least 50 ms
from its edges. Rerunning on audio truncated at the boundary must
give the same training events. Neither Pm alignment nor a file
clock correction enters this test.

## Blind second half

On the first half only choose the line
B = A + offset + slope × A. Try offsets every 2 ms in [−18,18] s
at the boundary, and slopes j/4000 for integers −24 through 24.
This allows motion, clock error and travel time. Count matches
within 6 ms inclusive with both marks in the training half.
Select the most matches, breaking ties by smallest absolute
slope, smallest absolute offset, then signed slope and offset
ascending. The separation between retained marks makes matches
one to one within this tolerance.

Lock that line. In the second half score all A marks whose
predicted B time is at least 6 ms from either test edge. Count
how often an actual B mark is within 6 ms. Compare with all 999
nonzero circular shifts of the second B list by kH/1000 seconds,
with the line still fixed. Count ties and include the observation
in the denominator and numerator. This is a measure of specific
alignment against preserved rhythms. Nonstationary timing could
also give a low tail. No individual-pulse significance test.

A candidate requires eight matches in training across four or
more occupied A seconds and at least eight scoreable A and eight
B pulses in test. Otherwise abstain. Require eight test hits
across at least five A seconds spanning at least eight seconds
from first to last, and a shift fraction at most 0.01 (five pairs).
Compute occupied seconds as floor(t) on the A clock. Reverse B
time within each half and redo the entire search. A passing
reversal vetoes the candidate. Always show individual pair
counts, fitted drift and offset, competing alignments and failed
predictions. A pass is a lead for a waveform check, with neither
an animal assignment nor an inference about hearing. A failure
rules out only this particular alignment check with adequate
detected pulses. Unknown offset, nonlinear travel, faint distant
arrivals and beam direction can hide a real source.

## Before field scoring

Check the search against exhaustive enumeration on small lists.
On each of two artificial schedules run 100 seeds 0–99 with
H = 45 s. Make A a jittered half-second train with independent
gaps uniform from 0.35 to 0.75 s. For the planted case copy it
with a +3.2 s offset, slope 0.002, and independent timing errors
uniform within ±1 ms. For the decoy use an independent train
with the same gap law. In each case lose 20% of B at random.
At least 90 planted cases and at most five decoys must pass.
Also test two stereo pressure streams with a known shared train
through the detector. Stop on any failed calibration. Pin the
implementation and keep failed attempts visible before opening
field results.
