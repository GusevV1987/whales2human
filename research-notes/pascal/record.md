# The 2016 transfer lost on its only scorable date

**Inconclusive.** The other click train increased timing error on the
only date with usable pairs, September 23. This included the alternative
that had looked favorable on two dates in 2018. One station and one
scorable date fall short of the four dates and two stations required.
These are acoustic paths on the recorder. Their identity and species
remain uncertain.

This is a private test of interval timing, separate from
[our 2018 public study](https://github.com/DenisSergeevitch/whales2human/pull/279).
It uses the 2016 recordings in [PR 285](https://github.com/DenisSergeevitch/whales2human/pull/285).
That contributor tested arrival direction. We used the same dates to
ask a different question. The surveys used different selection rules.
We did not pool them.

[Plan and attribution](plan.md) · [2018 forecast and detector](https://github.com/GusevV1987/whales2human/blob/651d4bdb6da000fa6e4b4da74685c94671bdd3f0/experiments/cc-pace-lock.md)
· [Reason to try the last-gap forecast](../cc/last-gap-plan.md) · [Checks agreed before this transfer](../cc/last-gap-challenges.md)

## The comparison

After a change on A, scale B's predicted gap by one tenth of A's
fractional change, capped at a two-percent adjustment. The forecast
is fixed 20 ms after B. The primary clock is file channel 0. Error is
mean absolute error in milliseconds.

| Starting point | No adjustment | Add A | Reverse A | Change derived from B |
| --- | ---: | ---: | ---: | ---: |
| Median of B's last three gaps | 64.054 | 64.960 | 63.916 | 62.365 |
| Most recent B gap | **53.242** | 54.450 | 52.917 | 53.820 |

For the median comparison we use B's latest interval versus its
three-gap median for the own-change benchmark. For the last-gap
challenge, we use its latest interval versus the midpoint of the
preceding two. Reversing that B-only change gave 53.053 ms. None of
these exploratory alternatives was promoted.

The median update improved 20 and worsened 26 of the 46 returns.
It increased error by 0.906 ms on channel 0 and 0.905 ms on the
simultaneous witness. For the five later cases with missing or
uncertain outcomes, any possible underlying gaps would put the mean
saving over all 51 between −1.233 and −0.401 ms. Dropping an entire
path can just reverse the primary sign, with a range of −1.269 to
+0.002 ms. A stricter echo screen retained 36, giving 71.547 ms
before the adjustment and 72.793 after.

Of 46 possible whole-file rotations, 33 did as well as the original
median update. The locked 999-draw check including identity as an
allowed shift gave .723 with its add-one correction. The independent
recount used the opposite circular direction and gave .716. Applying
the two signs to the same draws reproduced both numbers. The complete
set is identical under reversal. The last-gap alternative increased
error by 1.208 ms. Its exact tail was 41/46, with a .752 tail
preserving ordered local pairs on 41 movable cases. Its sign stayed
negative under every single path omission, and taking only 12 cases
that share no marks lost 3.393 ms forward or 2.093 backward.

## What qualified

- NOAA Southwest Fisheries Science Center, [PASCAL-2016 raw audio](https://doi.org/10.25921/nbme-wn64),
  NCEI 2025, accessed December 20, 2026. All 21 object hashes agreed
  with the contributor's pinned manifest. Pressure files and original
  markers remain outside the notebook. This is an observational analysis.
- Three pilot dates were separate. One pilot date, September 9,
  supplied 43 paired scores and a loss of 1.477 ms for the main rule.
  Pilot scores do not fill missing dates.
- The 18 comparison dates cover eight stations, 16 files at 288 kHz
  and two at 192 kHz. The common timing grid was 96 kHz. Each file
  begins a new history. No gap crosses a break in recording coverage.
- Of 27,937 reference peaks, 2,181 passed the broad delay test and
  1,846 passed both band checks. We formed 85 paths and found 308
  regular B opportunities. Without requiring A, 101 returns on three
  dates could be scored. The median missed by 84.253 ms versus 70.563
  for repeating the last gap, weighting the dates equally.
- All 168 paired opportunities were on station 22. Of these, 117
  were early, two had competitors, three had no matched return and
  46 were scored. Shifting the witness by one second left no pairs.
  All seven original synthetic checks passed in the parent study.
- Only five comparison files passed the first-minute mark check.
  The one with paired scores did, at +8 ms. One of its cases was too
  near an edge for the later [marker check](../cc/tag-alignment.md).
  Three distinct markers aligned with the two anchors and target
  within 2 ms in 14/45 cases, versus zero on each of 40 displaced
  lists. All ten marks aligned in 2/45. These markers rely on the
  same waveform and do not verify different animals.
- A separate Grok implementation checked all 21 file digests and
  headers and reproduced the paired and single-track arithmetic for
  all 308 test and 121 pilot opportunities. Eight independent pressure
  spot checks on the scored file found seven reference peaks within
  0.12 ms and channel 1 earlier in all eight. An unresolved peak is
  a reason for caution.

## Replay

Set P to the interpreter from the 2018 environment (Python 3.12.3,
NumPy 2.4.6, SciPy 1.15.3, soundfile 0.13.1). Set K to the
`experiments` directory containing our locked 2018 `cc_pace.py` and
`cc_files.py`. The adapter verifies both script hashes and never runs
another contributor's code. Use a new external directory D. The
first pass retrieves the fixed public objects and keeps only drift
and UTC in the derived mark table. Keep several GB free and allow
time to rerun each decision without later samples.

```sh
export OPENBLAS_NUM_THREADS=1
"$P" -I research-notes/pascal/replay.py "$D"
"$P" -I research-notes/pascal/replay.py "$D" --code "$K"
"$P" -I research-notes/pascal/summarize.py "$D" "$K"
"$P" -I research-notes/cc/last_gap.py "$D/test.jsonl"
"$P" -I research-notes/cc/role_checks.py "$D/test.jsonl"
"$P" -I research-notes/cc/alignment.py "$D/test.jsonl" "$D/timing.csv"
```

The public source report says the PASCAL sperm whale annotations
had not been verified. There is no animal-level test to promote
from this one pressure record. The next useful sample needs independent
source labels across several instruments and dates.
