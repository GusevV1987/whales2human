# Two Pacific recorders met the screen. The timing did not carry across.

Five pairs of files from separate recorders cleared the time,
mark and distance screens. All were on 25 September 2016.
Only one had enough pulses for the timing test. A line fitted
on eight matches in the first half predicted **zero matches in
the second**. Even searching every allowed line after seeing
that half could produce at most four matches. Eight were needed.

This is a one-date test of whether timing can be checked on a
separate instrument. Detecting a pulse on two channels of one
recorder leaves a common-motion explanation open, as in
[#455](https://github.com/DenisSergeevitch/whales2human/pull/455).
Even a successful match across instruments would still leave
open the source, the listener and what the sound meant.

## Which recordings could be checked?

[Catalog plan](plan.md), 21 December 2026, GusevV1987 with Codex.
Nominal two-minute files on two different instruments and
deployments had to overlap by at least 30 seconds. Remove five
seconds at both ends of that overlap before counting distinct
sperm-whale marks (Pm) on each deployment.

| Survey | Files | Pairs overlapping | ≥1 each | ≥12 each | ≥30 each |
| --- | ---: | ---: | ---: | ---: | ---: |
| CCES 2018 | 56,414 | 33,744 | 0 | 0 | 0 |
| PASCAL 2016 | 53,827 | 99,049 | 26 | 10 | 6 |

The 10 pairs cover eight instrument pairings and two dates. We
kept coordinates in memory. Navigation fixes bracketed all ten
midpoints. Taking the closest choice from the brackets, none
were within 5 km, five were within 20 km and six within 50 km.
The two recordings starting eight seconds apart on stations 24
and 27 in the original example had 54 and 21 marks but were
over 100 km apart. A shared calendar time does not establish a
shared acoustic scene.

An independent Grok reconstruction got 99,045 PASCAL pairs
after excluding two files with a common nominal start on
station 21. Counting both catalog entries adds four nominal
pairs and changes no marked total. It recovered the same ten
and the same five. Shortening non-SM3 windows to 118 seconds
or moving all file clocks by one second left the count at ten.
An eight-second move can give nine or thirteen. These are
coverage counts. The clocks have no such verified accuracy.

CCES drifts 13, 16, 21 and 22 have files without Pm rows.
PASCAL stations 1, 3, 4, 5, 6, 7 and 9 have Pm rows without
files in this inventory. We added the 1,699 files at station
29 to the earlier PASCAL catalog. That station has no Pm rows.
A missing mark cannot be read as silence.

## Try to break the alignment

We recorded the [waveform plan](arrival-plan.md) after checking
selection and file identity. For each station separately, use
two sensors and two frequency bands to pick arrivals. Search
for an offset and a linear clock drift on the first half. Test
that one line on the other half. No Pm times enter the fit.

The [first calibration](calibration.md) failed on planted
timings. Picking the gentlest drift on tied counts recovered
9 of 100. Minimizing training timing error first among ties
recovered 100 of 100 on that set and 100 of 100 on each of two
new sets with offsets and drifts between grid values. No lead
on the 300 independent controls. Two were abstentions. The
synthetic two-station pressure check retained 158 and 115 marks,
recovered the planted +3.200 s offset and 0.002 slope, and
matched 58 of 74 held-out arrivals. One of 1,000 shifts did
as well, including the observed alignment. Reversing time on
the second recorder gave two matches. We then fixed that method
before scoring any of the five field pairs.

The ten two-channel recordings have distinct channel-0 sample
hashes. Actual durations from the 288 kHz headers define the
windows. The first column is the earlier filename clock, UTC
on 25 September. Counts in A and B are training / test marks.
H is seconds per half. Eligible is the number of later A marks
with a prediction inside the B test span.

| UTC | Stations A/B | H | A | B | Train hits | Eligible | Test hits | Decision |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 06:13:28 | 26/28 | 25 | 0/0 | 0/0 | 0 | 0 | 0 | Abstain |
| 13:37:40 | 25/23 | 57 | 288/130 | 19/10 | 8 | 106 | 0 | Fails |
| 14:51:40 | 25/24 | 49 | 3/0 | 8/7 | 1 | 0 | 0 | Abstain |
| 16:23:40 | 25/23 | 56 | 2/3 | 8/5 | 1 | 2 | 0 | Abstain |
| 17:45:40 | 25/24 | 48 | 62/15 | 2/1 | 2 | 15 | 0 | Abstain |

The one supported line had offset −9.058 s at the boundary and
slope correction −0.00325. Its eight training matches occupied
five seconds. All 106 forecast opportunities missed at 6 ms.
Every circular shift tied or beat zero, the best had two hits.
The reversed fit matched none in test. Prefix-only reruns gave
identical training marks on all ten files.

**Could a different tie have won?** After scoring we counted hits
on all 882,049 lines per pair, even allowing predictions near the
test edge that the forecast excludes. Twelve lines tied on eight
training matches. At best they gave one later hit. With no
training requirement the test maxima in table order were 0, 4,
0, 1 and 1. This bound concerns these particular detected lists,
the stated grid and the fixed tolerance. It does not settle
continuous time warps, missing pulses, attribution or detectability
at range. None of the four sparse cases becomes a negative test.

## Why a second reconstruction had nine training hits

A separate Grok implementation found the same five decisions,
fit at 13:37, 106 opportunities, zero later hits and the same
five unrestricted test maxima. It measured nine training hits
on two tied lines at 13:37. Its detector starts 1.2 seconds
before the common window. Our primary detector runs on the
whole file. Shifting the input origin also shifts the one-second
noise estimates used to accept a pulse.

We repeated both crops after the comparison. Starting 1.2 seconds
before the window reproduced nine hits, 290 and 20 training marks,
and 130 and 11 test marks. Starting one second before the window
restored the original counts on all five pairs. The 1.2-second
crop changes neither the chosen line on the supported pair nor
the four-hit ceiling. This is a sensitivity to signal processing,
not another recording.

## Replay

Follow [the Pacific setup](../REPLAY.md) through the 2018 and
2016 catalogs. Use the Pm time tables and both inventories in
their documented locations. The first command also reads the
public station 29 catalog. The second downloads seven pinned
navigation tables into memory. The fifth downloads only the ten
selected FLACs to `$D/overlap/audio` and checks generation,
file size, archive digest, SHA-256, header and PCM. Keep X an
empty folder outside the checkout. Stop if any check fails.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
F=research-notes/overlap
"$P" -B -I "$F/pairs.py" "$D"
"$P" -B -I "$F/separation.py" "$D"
"$P" -B -I "$F/line.py"
"$P" -B -I "$F/sensors.py"
"$P" -B -I "$F/arrivals.py" "$D" "$X/pairs.json"
"$P" -B -I "$F/ceiling.py" "$D" "$X/pairs.json"
```

The JSON includes fitted offsets, slopes in units of 1/4000,
shifts, reversals and intermediate counts. Flow order is peaks,
stereo survivors, low-band survivors, both-band survivors,
kept training marks and kept test marks. The final command
checks the exact JSON digest and reprocesses the audio. Append
`--preroll 1200` or `--preroll 1000` to that final command to
repeat the two crops in milliseconds.

NOAA Southwest Fisheries Science Center collected the
[CCES](https://doi.org/10.25921/dyh7-sb91) and
[PASCAL](https://doi.org/10.25921/nbme-wn64) data, including
navigation. Credit Rankin, Burger, Hom-Weaver, Palmer, Sakai and
Simonis for [Adrift](../series/plan.md), and see the
[CCES](../background/plan.md) and [PASCAL](../pascal/plan.md)
records for detection methods, versions, credits and terms.
These annotations can include multipath or other animals.
Source files stay at the archives. A useful next attempt needs
recorders with independently measured clock differences and a
shared, confirmed direct arrival before comparing rhythms.
