# Plot coverage after allowing for figure padding

The first scenarios put the ceiling at 23 isolated onsets with independent shifts up to 120 s per recording. In this scenario, 9 opportunities are from CETI23-279, so the upper bound without that file is 14. This is conditional on rough plot positions and assumes ideal coverage within five chart axes.

This post-score check asks whether that bottleneck depends on the counting method. The published [plotting helper](https://github.com/Project-CETI/segmentations_infrastructure/blob/22772d5ba39ee99f527462ff0612ebc79cd76c24/plot_birth_timeseries.py#L433-L495) defaults to adding 60 s before and after groups of frames and rounding outwards to minutes. Its printed regions can extend beyond the footage. Repeat with 60 s and 80 s removed per edge, the latter including the separate 20 s exclusion. This assumes the axes were generated with those defaults and cover all relevant video. We cannot verify this from the plot alone.

Also try ±180 s and ±300 s shifts, specifically to break the apparent need for 279. Report the first radius at which 15 observations become possible without it. An interval sweep gives the exact maxima under these assumptions. Keep all versions and distinguish them from evidence of valid timing or from observed whale movement.
