# Four phones make a prediction, two check it

Local exploratory development, 21 December 2026. The previous
[Hawaii pace study](https://github.com/DenisSergeevitch/whales2human/pull/74)
reported many opportunities in one minute group and no usable pairs
in another. [A later screen](https://github.com/DenisSergeevitch/whales2human/pull/311)
found one apparently usable minute of 23. [The timing check](https://github.com/DenisSergeevitch/whales2human/pull/313)
found the two qualifying runs did not overlap. The method needs to
survive two tests. Do the putative sources survive a fresh look at
two unused microphones? Do they sustain their own pulses at the
same time?

## Data, terms and exposure

S08. NOAA Pacific Islands Fisheries Science Center, Hawaiian Islands
Cetacean and Ecosystem Assessment Survey 2017,
[public release](https://doi.org/10.25921/e12p-gj65)
edited and annotated by the
[2022 DCLDE Oʻahu team](https://www.soest.hawaii.edu/ore/dclde/dataset/).
See the [source record](https://github.com/DenisSergeevitch/whales2human/blob/a7d41ab/SOURCES.md#s08-hawaiian-array)
and the [original volunteer analysis](https://github.com/DenisSergeevitch/whales2human/pull/55).
Retain NOAA attribution and archive limitations. No coordinates,
tracks, audio or survey workbook in the notebook. Species code 46
applies to an acoustic encounter, not to an individual waveform.
Visual counts are independent observations to a degree. A group
size does not label a source or verify that only one whale called.

The metadata workbook, SHA-256
`ab8d868a0ba0c9f9485bf46f5d6c12d98cfba4ef405680c3b5ecbb4c6e43895c`,
has been checked for recording dates, array dimensions, species
codes and linked group estimates. Only the following two previously
studied files are calibration. We know their reported contrast. The
team has not inspected them for this held-out sensor design.
Use [the #74 checksums](https://github.com/DenisSergeevitch/whales2human/blob/a7d41ab/experiments/hawaii-pace.sha256)
on the original FLAC bytes.

| File | Use |
| --- | --- |
| 1705_20171028_204027_033.flac | Pilot, detection 266, previously productive |
| 1706_20170716_035021_568.flac | Pilot, detection 53, previously weak |

## Design

Identify a delay track from the **outer** phones in each three-phone
cluster, channels 1, 3, 4 and 6 (one-based). Predict the time of
each pulse on the other two phones by interpolation with the
published local spacings. Withhold those channels from choice
of tracks, clocks and pilot fitting. Timing may depend on the
source direction, tow motion, receiver response and which part of a
click is matched. Comparing two views of a pulse is verification of
the path assignment, never an additional encounter.

Before evaluating the middle channels, record the proposed outer
matches and predict the outcome and abort criteria. Include false
pairings, shifts and a single-source challenge. Do not assume that
agreement proves two animals or excludes echoes. If this check
works, record a separate date and encounter split before scoring
any other recordings. Keep intervening records and disputed
detections. Do not select a new target file by its number of
successful forecasts.
