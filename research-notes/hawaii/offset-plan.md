# Can a single channel correction explain both peaks?

A challenge after [the public test](https://github.com/DenisSergeevitch/whales2human/pull/433).
Only July 16 had 25 or more primary anchors. The near-zero counts
were 85 and 57, against 16 and 42 for the nominal spacings. July
15 had only 18 anchors and they all fit the nominal prediction.
The registered comparison therefore stays inconclusive.

Suppose the three phones were equally responsive and approximately
collinear with a locally plane incident sound. Allow an arbitrary
fixed delay on each. Write m for time on 2 minus time on 1. Let k
be the nominal spacing 2–3 divided by spacing 1–2. Then predicted
time on 3 minus time on 2 is k m + c. All three fixed offsets enter
through a single constant c. We are not assuming any of these are
the actual clock errors.

On all non-pilot July 16 matches, allow c to be chosen with hindsight
to fit as many as possible within the original ±8 ticks at 100 kHz.
For each file separately and jointly, report the minimum misses even
after that choice. Treat unresolved matches as missing and also give
a maximally generous version counting them all as compatible. Repeat
for the last triplet with the other withheld phone, guarding against
a trivially impossible delay model. Repeat for widths 4 and 16 ticks
without redefining the windows. Print the closest pair in time in
one file with identical m and an observed lag difference over 16
ticks. One point in each of the zero and nominal windows is required.
Report absolute correlations and channels four and six as checks.
Use earliest time and filename to break ties. The measured m values
are quantized. A waveform match can be the wrong part of a pulse.
The exercise is about compatibility on selected marks only.
