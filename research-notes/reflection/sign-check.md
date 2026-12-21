# Avoid accepting the side of a positive peak as a negative copy

The first simulation searched for the highest negative similarity.
With 40 known negative copies it recovered 39, but **7/40 positive
copies** also gave a candidate above 0.50. The selected waveform
shift can move one half-cycle away and reverse the correlation.
Noise without a copy gave zero. Moving the virtual reflecting
surface three metres in the calculation gave 38/40.

Prior to opening the pilot's later windows, require the upper-channel
similarity to be the strongest in **absolute value** within ±24 samples
of the hit. Require the strongest absolute lower-channel template peak
in that neighborhood to have the right sign and be within two samples
of the delay derived from the two later waveforms. Keep the previous
condition as the legacy option. Check fresh seeds 801–960, with copies
at quarter amplitude relative to the earlier signal. Reuse the 0.50
minimum of all three signed similarities. To test the pilot approach
require at least 80% of correct copies returned to within two samples
on both delays, and at most 5% passing on each of positive copies
and background. A false match in a simulated time series is a detector
error. Failure of a weak simulated copy does not prove real absence.
