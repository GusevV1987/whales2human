# Why do the two known histories disappear?

After the first mixture replay, all 38 selected excerpt pairs retained both histories when evaluated separately. Only three recovered both histories after mixing. The 38 mixtures drew on 11 recording minutes. Only 18 unique four-mark histories supplied the 76 excerpt slots. This is loss under a deliberately difficult mixture design, not a rate for naturally overlapping whales.

## Post-score checks

Keep the original 38 pairs, level matching, raw excerpts, predicted times and every threshold unchanged. For each original mark map its expected direct and reflected time into the mixture. Check in sequence:

1. Does a detected peak land within 0.5 ms of the direct mark?
2. Is a second detected peak available at an offset that could register the expected echo to 0.1 ms, allowing the half-millisecond registration range?
3. Is there an inverted match within the same timing and lag tolerances?
4. Is it still unique after removing competing arrivals?
5. Does a recovered regular four correspond to all four expected marks, in order?

Record the count of individual matched pulses and the number of mixtures retaining all eight marks at each stage. The final comparison uses actual four-mark histories, rather than eight individually recoverable marks in an unrelated order. Show controls varying only relative amplitude by a factor of two in each direction. Also set the predicted separation to half of B's period instead of 65 ms to test whether loss concentrates near a projected collision. This last comparison is about detectability only. It cannot be a successful near approach. Check whether the apparent signal is lost before or after source assignment. Use the previously fixed shared-mark exclusion, and conserve counts at every stage.

For the constructed path example, verify every predicted time, track, onset and target from the original geometry with the independent, explicit PCM path matcher. Exclude the target from any calculation making its forecast. The geometry can show a false pair even if the 10 ms direction update fails. Never call a constructed numerical source evidence that such a path exists in the release.
