# T02 · Can another click train improve timing on the California Current survey?

20 December 2026 · @GusevV1987 with OpenAI Codex and separate Grok checks.
Transfer the [Norway forecast](https://github.com/GusevV1987/whales2human/blob/651d4bdb6da000fa6e4b4da74685c94671bdd3f0/theories/current/array-pace.md) from
[PR 29](https://github.com/DenisSergeevitch/whales2human/pull/29) to a
different archive. See [shared rhythm](https://github.com/GusevV1987/whales2human/blob/651d4bdb6da000fa6e4b4da74685c94671bdd3f0/theories/current/shared-rhythm.md)
and the [Hawaii timing study](https://github.com/DenisSergeevitch/whales2human/pull/205).

## Prediction

After regular clicks on two distinguishable acoustic paths, a speed-up
on A should predict a smaller speed-up on B. A slowdown should have the
opposite sign. Repeated echoes, missed pulses and a shared search for
prey are strong alternatives. A vertical pair of hydrophones gives one
arrival difference. Different paths could come from one whale. We can
test arrivals at the recorder without demonstrating a listener, hearing
or a response.

At a B pulse plus a fixed processing delay, predict the next verified
arrival on B within 1.5 seconds of that pulse. M is the median of B's
last three regular gaps. On A, g is the last complete gap and H the
median of the three gaps before g. A's most recent pulse must precede
the B anchor by less than H. Use the most recent eligible A once per B.

Multiply M by 1 plus one tenth of A's fractional change, g/H − 1,
clipping the change to [−0.20, 0.20] first. The predicted update
therefore cannot exceed 2% of M in either direction.

Compare absolute error in milliseconds on identical outcomes against
M, the last B gap, the opposite update and B's own recent fractional
change. Displace A's updates among opportunities in the same file,
holding B and its return fixed. Use only information available by the
forecast for source assignment. Score the first unambiguous return on
that path, even if irregular. Abstain on a return already underway,
uncertain assignment or missing follow-up. Report all exclusions and
a bound on missing-case effects. A missing mark cannot establish silence.

## What we have seen

A local plan fixed the split and comparison before our waveform checks.
A scout had seen the detection inventory, examples and mark counts.
Development uses only four files on drifts 10, 14 and 19. On drift 10
the two headers say 288 kHz while the study table gives 576 kHz.
One file showed two different bands of arrival delays. The alignment
of marks to pressure peaks differed by about 0.1 seconds between pilot
recorders. We have explored peak detection, clock offsets, candidate
delays and gap distributions on these four files. No timing forecast
has been scored. The 21 reserved dates below were selected by metadata
and first-minute counts only. No reserved sounds have been analyzed.

The [CCES survey report](https://doi.org/10.25923/w5xx-jz73), Simonis,
Trickey, Barlow, Rankin, Urbán, Rojas-Bracho and Moore (2020), describes
two-minute events. Analysts considered angle and repetition rate.
They kept sperm whale events when a direct signal arrived from more
than 20° below horizontal. A later table contains individual time marks.
We do not assume each row independently verifies a direct sperm whale
click. Use marks to find files, never to assign the two tracks. The
analysis is conditional on a file already selected for activity and on
the survey's retrospective screening.

## Fixed file selection

Exclude all of drifts 10, 14 and 19 and the three pilot dates. Among
the other files in the public listing, require at least 50 Pm rows in
the first 60 seconds from the filename clock, excluding the right
endpoint. Take the earliest qualifying file per drift per UTC date.
Keep all views of a date together. The cap of 120 drift-days did not
bind. No replacements. Of 56,414 filenames, 8,873 belonged to the
three excluded drifts, 1,251 more were set aside around pilot dates
and 112 of the remaining files qualified. This left 21 dates on six
drifts after taking one file per drift-day. Dates need not be different
animals or independent encounters.

Start with a two-channel check of physical delay, waveform agreement
on different parts of each signal and competing arrivals. Separate
paths before measuring regularity. Reject possible copies. Challenge
the procedure with displaced channels, one moving source, echoes and
two known inputs. Require histories confirmed on both channels before
the forecast. Fix the detector, processing delay, ambiguity rules,
additional source checks, displacement test and controls in a second
commit before examining reserved sound. Record failed versions.

Build histories from the start of each file. Score B anchors only at
elapsed times from 60 to strictly less than 118 seconds, with coverage
for the whole forecast. No gaps across files. Keep the whole file and
the date together. Give dates equal weight, including all with scores.
Show drift and date omissions, influential trains, errors and misses.

A candidate requires 20 verified returns on each of at least four
reserved dates, at least two drifts and a working source check. It
must save at least 0.1 ms over M on average, improve every scored
date, survive each date and drift omission, beat the other comparisons
and have a displacement tail at most .05. A nonpositive average saving
with adequate support retires this rule. Otherwise a miss is
inconclusive. Separately check M against B's last interval on paths
that do not require A. A successful continuity check cannot substitute
for a paired prediction. Independently reconstruct the decisive counts.

## Sources

- NOAA Southwest Fisheries Science Center (2025).
  [California Current Ecosystems Survey - Passive Acoustics Survey Raw Audio](https://doi.org/10.25921/dyh7-sb91).
  NOAA National Centers for Environmental Information. Accessed 20 Dec 2026.
  Follow the [distribution and use conditions](https://data.noaa.gov/waf/NOAA/NESDIS/NGDC/MGG/passive_acoustic/iso/xml/SWFSC-CCES_Raw_Audio.xml).
  Use FLAC headers, object generations and content hashes. No audio or positions included.
- Rankin, Burger, Hom-Weaver, Palmer, Sakai and Simonis (2024),
  BOEM 2024-047. [NOAA Adrift compendium](https://github.com/SAEL-SWFSC/Adrift/tree/b2a26508f8e19e3606fb503770e9b51c05ca07d9),
  US government work, CC0 1.0. Use only the drift, species and time
  columns for selection. SHA-256 of AllDetections_wGPS.csv is
  4722f87af5fb01470adfab5a3a988a8ac84a95f44df38029fee2d720b0698386.

## File list

The four development basenames are 1208786975.181019040658.flac,
1208786975.181019042658.flac, 1208791071.181011030104.flac and
1678016538.181112175312.flac.

| Reserved drift | Filename | First-minute marks |
| ---: | --- | ---: |
| 4 | `SM3-3_0_1_20180801_003600.flac` | 54 |
| 4 | `SM3-3_0_1_20180802_041600.flac` | 97 |
| 4 | `SM3-3_0_1_20180809_223600.flac` | 52 |
| 4 | `SM3-3_0_1_20180810_023200.flac` | 82 |
| 4 | `SM3-3_0_1_20180812_170400.flac` | 55 |
| 4 | `SM3-3_0_1_20180813_200800.flac` | 174 |
| 7 | `1208791071.180814174750.flac` | 63 |
| 4 | `SM3-3_0_1_20180816_042800.flac` | 51 |
| 4 | `SM3-3_0_1_20180818_015600.flac` | 84 |
| 7 | `1208791071.180902222750.flac` | 74 |
| 12 | `1544081436.180915185844.flac` | 78 |
| 8 | `1678016538.180922001804.flac` | 72 |
| 8 | `1678016538.180927173804.flac` | 72 |
| 17 | `SM3-3_0_1_20181107_172000.flac` | 53 |
| 17 | `SM3-3_0_1_20181109_072800.flac` | 62 |
| 17 | `SM3-3_0_1_20181110_070000.flac` | 433 |
| 17 | `SM3-3_0_1_20181113_000000.flac` | 255 |
| 17 | `SM3-3_0_1_20181114_042400.flac` | 59 |
| 17 | `SM3-3_0_1_20181116_050800.flac` | 90 |
| 17 | `SM3-3_0_1_20181120_011600.flac` | 770 |
| 23 | `1208791071.181130102824.flac` | 60 |
