# Two hours apart in one table, 109 seconds apart on the tags

**Do not add this pair to a recipient test simply by subtracting a
constant.** The 52 call records on Jocasta’s tag differ by exactly
7,446.3355 seconds between two public time columns. The same records
give 4 versus 50 calls at depths over 20 m if their printed times are
used directly. The tags also captured nine matching patterns in two
short episodes. Neither clock convention aligns those patterns at
equal timestamps.

This private audit checks a [community claim](https://github.com/DenisSergeevitch/whales2human/pull/295).
[PR 325](https://github.com/DenisSergeevitch/whales2human/pull/325)
excluded this date. We agree that the date is unsuitable for a
verified two-tag forecast on this evidence. None of the recorders
in our original seven-date [third-click test](https://github.com/DenisSergeevitch/whales2human/pull/88)
is one of these two. Shifting every time within one recording by a
constant preserves its within-recording order and gaps.

## Which record agrees with which?

We used the [fixed matching rule](plan.md) on Sharma et al.'s
[dialogues](../../SOURCES.md#s01-dominica-dialogues), Gero and the
Dominica Sperm Whale Project's [clock and pulse workbook](https://drive.google.com/file/d/1inSyh4nKBb7OMDxmoIfLDGprkYoWH37f/view),
and the [Assayag et al. reannotation](../../SOURCES.md#s19a-retagged-deployment).
The three copies reuse observations. A vote of two to one cannot
identify which origin is right.

The dialogue table has 3,840 rows. The workbook has 3,948 dated call
rows, including one truncated interval vector. The retagged table has
3,933. Require identical recording, count and ordered gaps rounded to
a microsecond, with a single match in both directions. Of 2,803
dialogue-to-workbook matches, all 2,751 outside sw133a have identical
times. All 52 sw133a pairs differ by +7,446.3355 s. All 52 also
match the retagged table with the same difference. On sw133b, 158
match the workbook and 157 the retagging. The latter omits a one-click
entry. A failed exact match elsewhere need not imply a different event.

The workbook's Name field associates sw133a with Jocasta and sw133b
with Jonah. Its TagOnTime column is empty on every sw133a record,
the only such tag in 23. Jonah's value reads 09:48:56 with no
demonstrated common UTC reference. The [Tønnesen et al. paper](https://doi.org/10.1007/s00265-018-2570-y),
[Table 1 and page 10](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/09/tonnesen-et-al-2018.pdf),
describes adult and calf deployments on that date. The authors did
not find calf-like pulse spacing in the codas on Calf J's tag. The
wearer is not automatically the emitter.

All 27 [Jacobs et al. tag files](../../SOURCES.md#s06-depth-and-posture)
passed the Mendeley v2 metadata checksums. Their internal sample
frequencies are 10 Hz except sw16_133bprh13 and sw16_134aprh13,
which are 12.5 Hz. For a time t, indexing a 12.5 Hz record at 10t
looks up a time near 0.8t. The nine variables in the relevant MAT
files contain no absolute clock. Pressure can show large artifacts
near recording boundaries.

| sw133a, assuming pressure sample zero is the same epoch | Dialogue times | Workbook times |
| --- | ---: | ---: |
| Onsets in file (29,965.8 s total) | 52/52 | 52/52 |
| After the last sample over 20 m at 23,709.3 s | 45 | 0 |
| At depth over 20 m | 4 | 50 |
| First onset in seconds | 7,733.3445 | 287.0090 |

The count after the last deep sample and the deep-onset counts are
unchanged at 10 and 30 m. After 23,800 s the median pressure depth
is −0.09 m. That conflicts with a naive interpretation of continuing
deep calls but cannot prove tag release or identify all emitters.
The numerical suffixes of recording names are also much closer to
workbook times. They are not a calibrated clock.

## What can the shared calls resolve?

Match the two tags using only click counts and intervals. Nine unique
candidates at 1 ms tolerance span 13,532.95 s in two recording blocks
per tag. All nine survive 0.5 and 2 ms, with no reversed-pattern links.
For the workbook, A minus B ranges from 109.2366 to 109.3769 s.
For the dialogue file it ranges from 7,555.5721 to 7,555.7124 s.
The 0.1403 s spread stays the same. This is consistent with a common
set of events observed on separate clocks. Matching patterns cannot
determine sound travel time, sensor origin or a specific hearer.

Related problems are already discussed in [PR 168](https://github.com/DenisSergeevitch/whales2human/pull/168)
and the [lead-run plan](https://github.com/DenisSergeevitch/whales2human/blob/9e34065c596c6a47053e7c827fdc1c4e63ca8518/experiments/lead-runs/PLAN.md).
For example, the named tag starts and acoustic differences disagree
by about an hour in magnitude for sw078a/c and sw090a/b. No inferred
offset is silently applied here.

## Was the motion already underway?

This is a [conditional look back](approach-plan.md). We had already
seen depths near the events. Each candidate is labeled focal on
Jocasta's side and role 2 with an empty focal flag on Jonah's. All
nine first-to-fifth intervals on B were 1.498–1.609 s. None enters
the fast class under 0.5 s. There is no fast-versus-slow comparison.

Use the recorded onset on B itself and its 12.5 Hz pressure record.
The question is whether depth fell in the five seconds from 6 to
1 second before the mark. Negative rates indicate shallowing. The
offset ranges below exhaust the sample-index changes in each interval
and are scenarios, not precision estimates for these tags.

| First mark of each burst, workbook row on B | Nominal m/s | ±2 s range | ±10 s range |
| --- | ---: | ---: | ---: |
| 3765 | −1.33 | −1.41 to −1.26 | −1.41 to −0.35 |
| 3901 | −0.20 | −0.47 to +0.15 | −0.95 to +0.76 |

All nine nominal rates were negative. Eight keep that sign throughout
±2 s, seven throughout ±10 s and none throughout ±30 s. Using the
wrong frequency makes the first rate nearly zero. In the first burst,
an ascent was already underway over a range of possible timings. Even
a modest shift makes the second burst ambiguous. Neither supports a
claim of an ascent initiated by the incoming signal.

Independent code reproduced the 52 records, 27 sample rates, nine
cross-tag matches, depth comparisons and directions. It used the
actual time between the chosen samples (4.96 or 5.04 s) rather than
the planned nominal five seconds. This changes the median from
−1.182 to −1.173 m/s. Recomputing both versions confirmed the difference.

## Replay

Use an empty directory D outside the checkout, curl and a Python P
with SciPy 1.15.3, NumPy 2.4.6 and openpyxl 3.1.5. The [data plan](plan.md)
has credits, conditions and checksums. Set S01 to the dialogue CSV
path and RETAG to the retagged CSV path. The public ZIP reader uses
the original directory and checks each MAT against its CRC and SHA-256.
No sharing rights for the workbook are assumed.

```sh
"$P" -I research-notes/tagclock/get.py "$D"
"$P" -I research-notes/tagclock/audit.py "$D" "$S01" "$RETAG"
"$P" -I research-notes/tagclock/approach.py "$D"
```

A decisive check would use the two original deployment logs and
a common audible reference tying each sensor clock to a waveform.
That evidence was not found in this release.
