# Can the return from the surface check the direct path?

Private acoustic feasibility study. The [six ten-mark matches](../repeat/results.md)
are one cluster of 17 peaks, all in the same two-minute recording.
We know their direct delays and previous forecast outcomes. We use
the whole day of 10 August 2018 for development only. No new
biological replication or test of a response is possible on that
day. No new sound will be transmitted.

## Question

A sound from below should reach a vertical pair's lower sensor
first. A surface reflection should reach the upper sensor first and
have approximately inverted pressure on both. Does a second pair
of peaks with that relationship and a physically possible delay
exist? An echoed pulse is not another animal. Distinct directions
could still reflect different propagation paths from one source.

Use the original [field team, methods and data conditions](../background/plan.md),
the [CCES apparatus](https://doi.org/10.25923/w5xx-jz73), and the
fixed 96 kHz full-band marks on the two sensors. The published
spacing for array 3 is 9.1 m in Table 2 and 10 m in the illustration.
The nominal depth does not give actual hydrophone depth or tilt.
For background see Skarsoulis, Piperakis, Kalogerakis, Orfanakis,
Papadakis, Dosso and Frantzis (2018), [Underwater acoustic pulsed
source localization with a pair of hydrophones](https://doi.org/10.3390/rs10060883).
Use the paper as a reference only. Derive the following checks from
the path lengths. Do not infer a position for any whale.

## Development and controls

1. Simulate direct and single reflected arrivals to vertical sensors,
   also test no echo, the wrong pressure sign, and movement of the
   reflecting or emitting surface as model challenges. Use no animal
   recordings in these initial controls.
2. On the one known example, use a 1.5 ms template around each direct
   peak on its own channel. Look for sign-reversed copies in roughly
   10–195 ms. Test whether the two later arrivals have intersensor
   correlation as well as template similarity. Preserve wrong sign,
   wrong time and single-sensor results. A high peak anywhere in a
   long search is a weak indicator. Compare against displaced waveforms.
3. If the pilot can recover useful simultaneous returns, state a
   rule before testing later arrivals in other recordings. If it
   cannot, measure sensitivity on controlled signals before deciding
   whether a larger study could address this question. Retain failed
   versions. No detection in a search does not establish silence.

## A necessary geometric check

Let the upper sensor depth be h, separation d, source depth z greater
than h+d, and horizontal distance r. Let p>0 be the lead on the lower
sensor for the direct wave, q>0 its lag for the surface return, and
e the time between arrivals on the upper sensor. Assume a stationary
vertical array, flat reflecting plane, a point pulse, straight rays
and a single speed c. Integrate the derivative of

    R(t) = sqrt(r² + (z+t)²)

over three adjacent intervals, [−h−d,−h], [−h,h] and [h,h+d].
The averages of this derivative are cp/d, ce/(2h) and cq/d.
They are ordered because the derivative increases. Furthermore
the derivative is concave for z+t>0. The average in the middle
interval is at least the mean of the averages on the two outside
intervals. Thus q≥p and

    d e / (2 q) ≤ h ≤ d e / (p+q).

For normalized P=cp/d and Q=cq/d with 0<P<Q<1, the cosines of
the bearings to the upper sensor also imply a lower bound on
direct range of c e / (sqrt((1−P²)/(1−Q²))−1). If that lower
bound is reliable, a sharp jump in direct bearing could be tested
against an explicit motion allowance. Quantization, cable motion,
nonvertical sensors, rough sea, noise, additional reflections and
refraction must be considered before using either inequality.
