# The two misplaced noise references are real in one recording

**Do not shift the archive clock.** In a November 2023 recording, four
buoys picked up two noise signatures that appear under later trial keys
in the released file. None of 45 fixed January comparisons showed the
same two-entry displacement. We have no evidence of a general timing
error. No whale behavior is scored here.

## Why this matters

A coded source with independently known timing is useful for checking
whether several hydrophones can distinguish different paths through
the water. A noise template under the wrong trial key can make a
correct receiver look wrong. Match the actual reference first.

[WhaleSonic](https://doi.org/10.3929/ethz-b-000722140) was released by
Jörg Rychen and colleagues at ETH Zürich under CC BY 4.0. The
[data descriptor](https://doi.org/10.64898/2026.11.02.763576) describes
a common 21-second sequence with separately generated noise per
transmission. The source carries a recorded voltage and four nearby
hydrophones on the rig. The drifting buoys carry other hydrophones.
The [software documentation](https://gitlab.switch.ch/cetacean-communication/expeditions/whalesonic/whalesonic)
and recording metadata distinguish these channels. No third-party code
or notebook was run. All matches and interpretations below are ours.

We found no current receiver forecast using these November trial keys.
The published Norway studies we checked use other excerpts. The
November example belongs in the local notebook until it affects a
specific public measurement. The data cannot tell us how the keys
were assigned.

## November 27, 2023

The four voltage records and four buoy tracks use the original 100 kHz
grid. The table reports the largest absolute normalized correlation for
the 100 ms noise snippet starting 6.5 s into each voltage. Search **all**
1,657 seconds on buoy B, with no timing or position constraint. A
candidate must reach .20 and reproduce on separate noise and receiver
checks under the [full-record protocol](full-record-plan.md).

| Voltage filed under, UTC | Highest correlation | Confirmed trial start on the buoy timeline | Buoy B, sample of first snippet |
| --- | ---: | --- | ---: |
| 21:44:25 | .101 | Unresolved | — |
| 21:49:28 | .105 | Unresolved | — |
| 21:52:35 | .614 | 21:44:25 | 52,854,618 |
| 21:55:17 | .659 | 21:49:28 | 83,152,369 |

Each of the last two rows had exactly one candidate region. All four
reversed templates fell below .114. The file starts at 21:35:43 UTC.
For the third stored voltage, the snippet arrived 528.54618 seconds
into the recording. Subtract 6.5 s to get 522.04618 s, which is
46.18 ms after the first listed trial started. For the fourth, the
corresponding delay after the second start is 23.69 ms. The listed
trials differ by 490 and 349 seconds respectively. One constant
clock correction cannot produce both differences.

Three checks guard against extracting the wrong data.

- A full-file read reproduced the four voltage and sixteen buoy
  windows obtained from byte ranges. Both full HDF5 files passed
  their advertised SHA-256 checks. All 55 local voltage records
  were identical to the corresponding records in the catalog.
- More than one noise segment and all four buoy tops agreed on
  both matches. The four **rig** waveforms filed with each of the
  last two voltages also matched the respective earlier times at
  the buoys. No other rig-to-buoy pairing passed. Each of those
  rig records matched its own accompanying voltage at a lag of
  about 2.02 ms. This is consistent with a discrepancy in the
  association of records. It does not locate its origin.
- The shared sound pattern was present around each expected time,
  yet the pulses did not separate the keys. None of the 180
  archived voltages identified either of the last two buoy trials
  with sufficient support. This is a failed match under a specific
  procedure, not evidence that nothing was emitted.

The four November transmitter position tracks have another difference.
The first UTC value is three seconds later than the stated start.
All 84 horizontal position rows matched the ship series by the
per-row UTC, none by the start attribute. No such conflict appeared
on the 1,071 January positions or the buoy track times. No timing
column was altered.

## Does moving two slots work elsewhere?

The [registered comparison](reference-plan.md) held back the January
12, 2024 data. Use the first 15 trials in each file so a candidate
two keys later exists. Select on three receivers at two times, then
require confirmation at a third time and on a fourth receiver. An
unmatched case remains unassigned.

| January file start, UTC | Nominal | Two slots later | Unassigned |
| --- | ---: | ---: | ---: |
| 07:45:06 | 15 | 0 | 0 |
| 09:40:29 | 12 | 0 | 3 |
| 11:16:58 | 15 | 0 | 0 |

The specific shift is retired. The nominal advantage was 93.3
percentage points, still 90–100 points when dropping one file.
All three 16th trials matched their own references. All three
17th trials were unassigned. That makes **45 nominal out of 51**
overall, with zero confirmed matches to another key. Reversed and
150 ms early controls did not recover a key. Searching all 180 keys
separately did not change any assignment.

The [frozen Python filter](reference.py) uses SciPy's butter order
parameter 4 for a bandpass, producing four second-order sections.
An independent two-section implementation initially dropped the
second trial of the file starting at 11:16:58 UTC. Its
selection median was .181. In time order the three files retained
15, 12 and 14 of their first 15 trials in that calculation.
All three still met the 12-trial minimum.
Using the four-section implementation gave .20036 against a .20
cut and reproduced all 51 assignments, with selection medians
agreeing to within 2 × 10⁻¹⁶. This is a borderline case and a
reason to specify the actual filter. No choice changes the verdict.

## Can a single source mimic two widely separated paths?

The [spatial check](path-lock.md) was specified before January
measurements. It uses the first 16 trials per file as a proxy for the
reported 48 grid trials. It does not assume that mapping is proven.
The complete archive check found support on at least three of the four
rig hydrophones in exactly those 48 January records, with no such
support in the three 17th records. A total of 158 of the 180 catalog
keys passed the near-field check and zero passed its reversed control.

Primary noise peaks repeated on all three search buoys in 44/48
trials (15, 14 and 15 by site) and passed on the held-out buoy in
those same 44. Two trials contained repeated later peaks on all three
search buoys. **Neither changed the inter-buoy delay vector by 12 ms.**
For example, in the second trial of the first site, the first
secondary lags on B, C and D were 9.91, 6.55 and 8.98 ms. The largest
change relative to B was just 3.36 ms. The artificial 20 ms
differential passed, and the equal-delay control failed as intended.
No real counterexample met the specified test. This one day and
source design cannot certify that any set of paths is two animals.

## Reproduce

Read [the original scope](../array-source-plan.md), [reference
selection](reference-plan.md), [navigation check](clock-plan.md),
[spatial decision](path-lock.md) and [full sweep](full-record-plan.md).
The four recording filenames and archive digests are in [archive.py](archive.py).
Use the [ETH archive](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/)
for inputs. Create an empty D outside the repository. Either supply
the four complete files under D/Recordings or let the reader retrieve
only the necessary ranges. In the latter case the archive listing
identifies the release, but does not verify bytes that were never read.
Full file verification here covered the complete November recording
and the catalog, not the three complete January recordings.

Use Python 3.12.3, NumPy 2.4.6, SciPy 1.15.3, h5py 3.16.0 and curl.
Allow about 18 GB for the extracts, two complete files and metadata
if using byte ranges. The default scripts read only local cached outputs
once retrieved. The initial range requests can take tens of minutes.

```sh
export OPENBLAS_NUM_THREADS=1
A=research-notes/array
for i in 0 1 2 3; do
  "$P" -I "$A/windows.py" "$D" "$i" --sound
  "$P" -I "$A/reference.py" "$D" --file "$i"
  "$P" -I "$A/paths.py" "$D" --file "$i"
done
"$P" -I "$A/summarize.py" "$D"
```

For the additional full-file checks, place the complete
`2023-11-27--21-35-43--00-27-37.hdf5` under D/whole/Recordings
and the complete `emissions.hdf5` under D/whole. The code verifies
both against their original digests before reading samples.

```sh
"$P" -I "$A/global_codes.py" "$D"
"$P" -I "$A/full_record.py" "$D" whole
"$P" -I "$A/full_record.py" "$D" rig
```

An instrument-based forecast should match each reference by a
distinctive waveform on independent receivers before assigning paths.
An unverified reference is a reason to abstain, not to shift a clock
until a biological interpretation appears.
