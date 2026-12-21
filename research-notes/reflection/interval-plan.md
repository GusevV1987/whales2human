# Can one direct acoustic path account for the shortest gap?

This is an exploratory diagnostic on the 17 peaks on 10 August 2018.
After the surface test failed, we noticed that the final two of those
peaks were 25.2 ms apart on one channel but only about 22.3 ms apart
on the other. We chose this example after seeing its timing. No new
encounter or blind prediction is claimed. The direct-path hypothesis
concerns the recorded signals, irrespective of whether one or more
animals were present.

[Source and input checks](../repeat/results.md) ·
[NOAA archive](https://doi.org/10.25921/dyh7-sb91) ·
[Field methods and crew](https://doi.org/10.25923/w5xx-jz73)

## Physical model

Two emissions at one point source moving through still water are
separated by time T. The two positive arrival intervals are D0 and
D1. Allow each receiver to move independently. If the source and each
receiver travel no faster than V, and the sound travels on direct
paths at constant speed c, then

    |c (Di − T)| ≤ V (Di + T).

This follows from the triangle inequality on the two endpoint
displacements, one over the emission interval, the other over the
arrival interval. Hence for c > V the larger-to-smaller ratio of the
two arrival intervals is at most ((c+V)/(c−V))². If each measured
arrival has error at most ε, use the conservative ratio

    Q = max(1, (larger interval − 2ε) / (smaller interval + 2ε)).

At least one endpoint would have to move at speed ≥
c (sqrt(Q)−1)/(sqrt(Q)+1) if the assumptions held. A fixed offset
between channels cancels. Path switching, changes in which pulse
within a click is measured, Doppler from moving scatterers or
mistaken matches could all violate these assumptions. More than one
direct source is only one explanation.

If an A pulse led to B hearing and responding on direct paths, the
straight path to either receiver cannot take longer than the route
through B plus the receiver's displacement allowance. The smaller
arrival interval, increased by measurement error and multiplied by
(1+V/c), is therefore a ceiling on any delay **after reception**.
It is conditional on the two pulses being distinct direct emissions
and a reply. It does not show that a response happened.

## Checks before applying to other recordings

Report every consecutive pair on these 17 peaks. Focus on the last
two. Compare the earlier direct timing with correlations from the
native 256 kHz samples in the 3–20 kHz band and separately 22–45 kHz.
Use a 1.5 ms snippet centered from 0.5 ms before the mark, find the
best absolute normalized correlation over ±7.2 ms without using
the expected sign or delay. Require absolute similarity ≥ .5 and a
margin ≥ .10 over peaks more than .125 ms away. Require agreement
with the original lag to .1 ms. Check a lower sensor displaced by
±50 and ±200 ms without wrapping. Do not assume hardware polarity
or infer orientation from a serial number.

Use 1,400 m/s as a conservative sound-speed scenario, and 1,500 m/s
for comparison. Allow 0.1 ms per arrival, then show results at 0,
0.25, 0.5 and 1 ms. Use 10, 20 and 30 m/s as scenarios for both
source and receiver bounds. These scenarios are assumptions, not
measurements of the device or swim speeds. Record the precision
needed to exclude each scenario. Clock scales and interchannel
group delay have not been calibrated here. Treat the arrival as
uncorroborated if its separate band does not pass. No larger trial
will borrow this file as an independent observation.
