# First verify which audio files the birth study timed

**The clock choice changes whether the proposed study could possibly reach 15 starts.** [Our one public comment](https://github.com/DenisSergeevitch/whales2human/pull/64#issuecomment-7891342526) reports the endpoint problem, alternative timings and reproducible code. It is a planning check on one birth. No individual responses were scored. [The proposal author replied](https://github.com/DenisSergeevitch/whales2human/pull/64#issuecomment-7891371530) that they independently count 119 gaps and 44 in the early subset, and will ask the data team about the 15:29 file if a reply arrives. They kept the test unscored.

[Figure 6](https://doi.org/10.1038/s41598-025-27438-3) implies approximate file starts of 10:54:15 and 15:12:11 using our first-mark convention, separated by 257.93 min. The span from the first start through the final **call** is 261.35 min, close to the paper’s reported 4 h 21 min. [Table S1](https://pmc-oa-opendata.s3.amazonaws.com/PMC13022504.1/41598_2025_27438_MOESM9_ESM.docx) gives 10:53 and 15:29 for recording starts, 276 min apart. It does not name the recordings. We cannot establish whether CETI23-294 corresponds to 15:29 or to an earlier file. Adding one common shift to the chart cannot fix an 18-minute span disagreement.

We recalculated with CETI23-277 and CETI23-294 set exactly to the two Table S1 times. The remaining 15 files could each move by up to two minutes from their scenario position. Every timestamp in a file moves together. The assumed clock and propagation guard was 1⅔ s, as explained below. The count is an optimistic ceiling with no visibility or coverage check.

| Placement of the other files | Maximum starts | Without 279 | Without 283 |
| --- | ---: | ---: | ---: |
| Retain their chart positions | 16 | 8 | 11 |
| Stretch times between file origins by 7% | 12 | 4 | 10 |
| Put the discrepancy into a single gap, all 16 choices | 7–17 | 4–10 | 7–13 |
| Earlier chart-only calculation, endpoints unrestricted and incompatible with Table S1 | 18 | 10 | 13 |

These possibilities are incompatible. The second requires about 5.81 px/min despite a measured 6.22 px/min. The third changes the depicted gaps. None supplies a valid alignment. We verified each triple of ceilings using two algorithms for all 19 clock conventions and six variations of movement of the file origins and clip margins. A first reviewer caught the missing discrepancy in a draft of the public comment. The [challenge plan](clock-endpoint-plan.md) records the response. The revised version passed independent review before posting. The priority is to identify the two endpoint files. If timing records arrive, check 279 and 283 next. Their importance is model-dependent.

## Earlier chart-only scenario under the revised proposal

Under the revised [#64 proposal](https://github.com/vsem-azamat/whales2human/blob/9406a5d26f5f9635c01cfaad877b2b1c668d7b85/experiments/birth-listeners-plan.md#revision-after-review-2026-12-20-before-any-scoring), a generous timing scenario allows at most **18 candidate starts**, before we know if any whales are visible. The ceiling falls to **10 without 279** and **13 without 283**. To reach 15, at least five would have to come from 279, at least two from 283, and at least ten from the two together. These limits depend on the chart-based scenario. The required camera-to-recording alignment has not been established.

20 December 2026 · Local feasibility work by @GusevV1987 with OpenAI Codex and Grok. We did not open gated tracks, contact the authors or score a single whale movement. Our [birth-label correction](https://github.com/DenisSergeevitch/whales2human/pull/159) asks a different question. This comparison ignores the label column.

## Current proposal and conditional counts

The [Aluma et al. paper](https://doi.org/10.1038/s41598-025-27438-3) describes one birth on 8 July 2023 off Dominica. The [Haifa annotations](../SOURCES.md#s05-birth-encounter) and [Project CETI's published list of 17 clips](https://www.projectceti.org/whalebirth) provide two different time references. The acoustic column TfS starts over in each recording. The clips are labeled relative to birth completion, 11:45:45 local time, UTC−4.

We found [revisions R1–R3](https://github.com/vsem-azamat/whales2human/blob/9406a5d26f5f9635c01cfaad877b2b1c668d7b85/experiments/birth-listeners-plan.md) on checking the live draft. Our [recount plan](clock-revision-plan.md) keeps the initial version below. The [later draft](https://github.com/vsem-azamat/whales2human/blob/642271bf1a77b27b808b9f71f65f688a9aff4c17/experiments/birth-listeners-plan.md) preserves these rules. The latest rule excludes the first start in every file, leaving 119 starts at least ten seconds after the previous mark, 44 in 277–283. Only the first calls in 278 and 288 changed. A gap in automatic annotations cannot establish silence. Detection could itself depend on movement.

The rule excludes both members of any within-file pair of candidate starts less than 20 + 2U seconds apart. It also requires at least that margin from both ends of one clip. In the table below U is 5/3 seconds, combining the proposal's maximum one-second alignment error and its illustrative 1 km sound path at 1,500 m/s. This gives a 23⅓ s separation. Neither the range nor the clock error is measured. Of the 119 candidates, 78 clear this separation before considering video windows.

Each file gets a single shift applied to every candidate, relative to the coarse placement of its first marked call on Figure 6. We count only once where clips overlap, and maximize over all possible file shifts in the stated range, including interval contacts. A separate comparison permits only one shift shared by all files. A shift chosen this way must never be used to score behavior.

| Allowed shifts | Separate shifts, range | One common shift, range | Max without 279 |
| --- | ---: | ---: | ---: |
| None | 13 | 13 | 6 |
| ±30 s | 11–16 | 12–15 | 8 |
| ±60 s | 9–18 | 11–16 | 10 |
| ±120 s | 9–18 | 11–16 | 10 |
| ±180 s | 6–19 | 9–16 | 11 |
| ±300 s | 4–21 | 7–16 | 13 |

At ±120 s the only contributions to the maximum are 2, 8, 2, 5 and 1 for 277, 279, 280, 283 and 292. No calculation here accounts for a whale's visibility, orientation confidence, two other visible animals or movement already underway. The number of actually eligible starts could be zero. One encounter cannot replicate a pattern.

- **Clock uncertainty.** For U of 0, ⅔, 1⅔ and 2 seconds, respectively, 89, 85, 78 and 76 isolated starts survive the spacing rule. At ±120 s the maxima in the 17 clip windows are 18, 18, 18 and 17. Removing 279 leaves at most 10 for every permitted U, since bigger margins only remove cases. A looser calculation that keeps a largest separated subset also caps the 1⅔ s case at 18.
- **Video bounds.** Extending each clip by 12 s at each end before trimming raises the ceiling to 19. Omitting 279 still gives at most 10 and omitting 283 at most 14. Using the ID clock and durations gives 18 at U = 1⅔. The earlier bar-center convention and shaded-edge times reported in [#118](https://github.com/DenisSergeevitch/whales2human/pull/118) each give 18, including at most 10 outside 279. That work had already noted the last-recording discrepancy below.
- **Breaking the dependence.** With independent ±300 s shifts, 13 could come from outside 279 and 16 from outside 283. The need for 283 no longer follows. These offsets are scenarios, not calibrated error limits.
- **Sensitivity around other events.** Removing the 60 s on either side of each published Table S1 event, allowing equality, leaves at most 14 under the revised primary scenario. We used the 68 local time entries (66 distinct). The proposal only asks for a positive sensitivity score after this exclusion. It does not impose a second 15-start minimum there. See [the pre-recorded sensitivity](clock-events-plan.md). The point of this scenario is to show how little independent timing information could remain.
- **Verification.** A separate rational-number calculation reproduced the maxima by checking just the beginnings of admissible shifts. A synthetic comparison with 2,000 random overlapping-window problems passed. An initial synthetic test in the main program mixed ticks with seconds, was fixed before scoring and changed no data. The original 20 s analysis was independently rebuilt from the files and matched on 510 per-recording maxima. The separate Grok replay of the revised test initially missed zero in the interior of a shift interval. After explicitly testing zero and both shift limits, it agreed in all 48 guard and shift settings and on all 816 file-specific maxima. The incorrect zero count was never used to choose the test or infer behavior.

## Earlier proposal, retained for comparison

The [earlier head](https://github.com/vsem-azamat/whales2human/blob/cecb70a9fce0f636476a6a110c7ac6abdbd455e6/experiments/birth-listeners-plan.md) allowed the first mark and required flat 20 s margins. The initial 19 and 11 are **superseded** under R1–R3.

Of 5,731 marked calls, 121 begin at least ten seconds into a recording with no immediately preceding start within ten seconds, counting the first call if eligible. The first seven files contain 45. Removing both members of any onset pair less than 20 s apart within one file leaves 91 across all 17 recordings. A gap in the annotation cannot establish silence.

We inferred coarse locations from the paper's minute histogram. A shift moves every qualifying onset in that recording by the same amount. We subtracted 20 s at each end of each clip, counted any moment covered by multiple clips only once and swept all interval endpoints and the gaps between them. Independent shifts of different files provide an optimistic ceiling. A common shift tests a shared error in the time origin. The table uses only the page's printed start and stop labels, rounded to tenths of a minute.

| Allowance around the coarse file positions | Independent shifts, range | Common shift, range | Max without 279 |
| --- | ---: | ---: | ---: |
| None | 13 | 13 | 6 |
| ±30 s | 11–17 | 12–16 | 9 |
| ±60 s | 9–19 | 12–16 | 11 |
| ±120 s | 9–19 | 12–16 | 11 |
| ±180 s | 7–20 | 11–16 | 12 |
| ±300 s | 5–22 | 8–16 | 14 |

At ±120 s the maxima by recording are 2, 1, 8, 2, 5 and 1 for 277, 278, 279, 280, 283 and 292. The windows leave few chances before considering incomplete visibility, identity, earlier turns, confidence and the requirement for two other visible whales. The count of actually eligible turns is **unknown**. One recording can have several onsets in the same encounter.

- Extending every published clip by 12 s on both sides before trimming gives at most 20 starts, still 11 without 279. With ±300 s, the latter ceiling rises to 14. The first integer radius that permits 15 without 279 is 372 s with the published endpoints and 360 s with the extension. Those numbers depend on our coarse centers. They are diagnostic thresholds, not measured errors.
- The raw numerical clip names interpreted as Unix milliseconds plus published durations give maxima of 20 with 279 and 11 without at ±120 s. Starts disagree with the printed labels by up to 7.984 s and ends by 4.728 s. The [video loader](https://github.com/Project-CETI/segmentations_infrastructure/blob/22772d5ba39ee99f527462ff0612ebc79cd76c24/DroneVideos.py#L142-L156) reads manually aligned frame times separately. We did not treat names as calibrated times.
- The first, looser calculation used the [five padded plot regions](https://github.com/Project-CETI/segmentations_infrastructure/blob/22772d5ba39ee99f527462ff0612ebc79cd76c24/plot_birth_timeseries.py#L102-L112) at ±120 s and gave 17–23, at most 14 without 279. Trimming 20, 60 or 80 s on those five regions gives maxima of 22, 21 and 21. The chart axes omit the internal clip boundaries. We therefore use the actual published clip list for the main comparison. The alternatives and the initial estimate remain visible.

## How well can the public figures place the recordings?

**The counts help locate each sequence on the chart.** The chart is a raster image with about 9.65 s per horizontal pixel. We used an approximate first-bar position for each file, fixed before the coverage calculation. On 202 complete minute bins we measured a total absolute count discrepancy of 37 when starting each sequence at the first marked call, 292 when starting at file zero, and 3,245 when reversing the sequence. In the first reading 185 bin heights agreed exactly, 14 differed by one and 3 by more. Recording 288 alone contributed 22 of the 37. Alternate-bin checks allowing a small horizontal correction left the total discrepancy unchanged.

All 17 sequences matched their chosen positions better than other proposed leading bars with sufficient room in the chart. For 279, across 12 bins, the discrepancy was 2 at its position versus 94 at the closest other one. We had already looked at the chart and the sequence counts, so this is an exploratory consistency check. The last visible group near +206 minutes is consistent with the three full 294 bins. Table S1's last acoustic recording starts at 15:29, roughly +223 minutes. The table does not explicitly name that file. Substituting that time for 294 did not change the broad overlap counts. An unannotated recording, different time origins or plotting choices remain possible.

The first mark could be plotted at a bar center or edge. That difference alone corresponds to 30 seconds. The histogram heights under file-relative bins are invariant to an absolute start-time shift. Figure 7 uses overlapping means of 150 starts. Naively pooling files in order gives 373 windows at stride 15, 148 spanning multiple files. The second plot has a similar pixel scale, with a tick-fit residual of about 2.6 seconds. Repeated measurements can improve precision under a known plotting model, but neither figure supplies the missing clock convention, drift estimate or an independent link to video frames. The paper's statement about synchronization describes the authors' workflow.

We also checked the seven public journal movies, distinct from the 17 clips. Two have no audio stream and all 19,019,136 decoded channel values in the other five were exactly zero with PyAV. A second decoding route with FFmpeg agreed on silence with a small difference in end padding. File creation metadata point to export in 2025. There was no audible channel for an independent match.

## Decision and clean test

**Abstain.** The ±120 s scenario tests a generous range. It is not a verified bound. The clipping or timing assumptions could be wrong. R3 requires independent clock records and agreement with published recording landmarks. Fitting Figure 6 alone cannot satisfy it. A shift chosen to capture more starts would bias the proposed analysis. If the original offset and drift records become available, check CETI23-279 and the video frames around birth first. Check 283 as well. Repeat the time-only count with actual aligned timestamps and only then evaluate whether 15 starts and five eligible whales remain. The hydrophone does not establish a caller. Any score would be a single-event test of a group-associated change.

## Replay without restricted data

The [first plan](clock-plan.md), [plot-window plan](clock-windows-plan.md), [sensitivity note](clock-sensitivity.md) and [clip-window plan](clock-clips-plan.md) preserve the order of decisions. The original sources belong to Aluma et al., the Haifa annotation team, Project CETI and DSWP, and the [drone team](https://doi.org/10.7910/DVN/SWIHAN). The [paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC13022504/) and drone archive display CC BY-NC-ND 4.0 terms. This note and scripts contain no frames, audio, source tables or reconstructed tracks.

Use Python 3.12.3. Set D to an external folder with the pinned S05 CSV from the [source ledger](../SOURCES.md#s05-birth-encounter). The timing counts use only the standard library. Save the public video listing as `$D/video-page.html`. For the optional audio check, keep the seven MOV supplements under `$D/public` with their original names. Save the original Table S1 document linked below as timing.docx for the revised screen. Use the [public video listing](https://www.projectceti.org/whalebirth) saved as its original HTML, SHA-256 `93d7e725f14ce6ac99bc478b17fc5cca98645565468193300a01ae14f38b94b4`. The script stops if the page changes. Recheck the 17 timing fields before adopting a new hash.

```sh
python3 -I research-notes/clock_endpoints.py "$D/S05/Haifa_annotations.csv" "$D/video-page.html"
python3 -I research-notes/clock_short.py "$D/S05/Haifa_annotations.csv" "$D/video-page.html"
python3 -I research-notes/clock_guard.py "$D/S05/Haifa_annotations.csv" "$D/video-page.html" "$D/timing.docx"
python3 -I research-notes/clock_events.py "$D/S05/Haifa_annotations.csv" "$D/video-page.html" "$D/timing.docx"
python3 -I research-notes/clock_windows.py "$D/S05/Haifa_annotations.csv"
python3 -I research-notes/clock_clips.py "$D/S05/Haifa_annotations.csv" "$D/video-page.html"
```

For the optional figure and audio checks, the [PMC article PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC13022504.1/PMC13022504.1.pdf) has SHA-256 `3885f619b8f3d084bed29b8b6d3d0c1abf8f3e3619941f39a1756eb15040b0d8`. Obtain its seven MOV supplements from the same PMC release using the filenames in [the movie inventory](clock_audio.sha256). The [Table S1 file](https://pmc-oa-opendata.s3.amazonaws.com/PMC13022504.1/41598_2025_27438_MOESM9_ESM.docx) hash is `eab22ab5bf8dbe7fee8eb9cc8638710ea30918c4d04330cde029bc56c23d290d`. Keep all downloads outside the checkout.

```sh
python3 -m venv "$D/clock-env"
P="$D/clock-env/bin/python"
"$P" -m pip install av==15.1.0 numpy==2.4.6 Pillow==13.0.0 pypdf==6.9.1
"$P" -I research-notes/clock_figure.py "$D/S05/Haifa_annotations.csv" "$D/PMC13022504.1.pdf"
"$P" -I research-notes/clock_audio.py "$D/public"
```
