# Frozen held-stream test, before those scores

Launch recount on the 27 public files is already done and matches the published assignment counts. No score on `sw140b_Coda_19`, `sw140b_Coda_21` or `sw140b_Coda_26` has been read. Rules below stay fixed.

## What is retained

The official test is a hard row choice on five supplied marks, not a fitted probability. The retained benchmark is the published count: level and rhythm when they agree, otherwise normalized pulse shape, 120 of 127, against level 112, rhythm 102, shape alone 114, same-window volume 117 and the adjacent pre-click window 117. Decision time remains 3 ms after the supplied timestamp. Ties within 1e-9 count wrong. A third-row target counts wrong. No coda length and no Focal label is used.

The 30 ms control is not a pass line here. Repeating the ±2 ms peak search at the timestamp minus 30 ms, then taking ±1 ms, matches the published 110 and 20 of 36. Shifting the already chosen on-pulse window back 30 ms without a new search scores 107 and 17. That difference was settled on the launch files. The held test does not use either control to choose a rule.

## Official decision, unchanged

Merge first-sheet arrival times, column 5 onward, at 60 kHz. Nearest sample, halves away from zero, after snapping a value within 1e-6 of an integer. Keep the earliest five-mark window whose first four rows are ABAB or ABBA, each span at most 600 ms, every successive gap over 6 ms, and neither history row already kept. Peak: largest absolute deviation from the mean in ±2 ms, earliest tie. Shape: demean ±1 ms, scale to length 1, mean over the row's two pulses of the maximum absolute dot product at shifts of ±15 samples, zeros outside, not divided by overlap. Level: lower mean absolute natural-log difference of those peak deviations. Rhythm: lower absolute natural-log ratio of the new gap to the gap between that row's own two marks. Same-window volume: lower mean absolute log difference of root-mean-square level on those same 121 raw samples. Pre-click blank: the 121 samples immediately before that window, no shared sample, scored as shape.

## Deadline used for the held claim

A sample is available when its index is at most the floored index of the timestamp plus 3 ms, with the same integer snap. The primary held shape and the primary held volume drop later samples and need at least 30 samples left. The peak search itself ends about 1 ms earlier and is not trimmed. The pre-click blank is already earlier than the on-pulse window. The full 121-sample shape and volume are reported only as the published-window replay.

## Gates fixed before the held scores

Coverage abstains. If the ±2 ms search, the on-pulse window, or the pre-click window is outside the file or has zero energy, or the causal on-pulse piece has fewer than 30 samples, the window is not scored. It is not a miss.

Timing-only blank. ABAB assigns the next mark to A and ABBA to B. This uses only the supplied row order.

Reuse across streams, May 20 only. A held coda row with at least two clicks is a reused coda when a launch row from `sw140a` or `sw140b`, or a row from an earlier held file in the order 19, 21, 26, has the same click count and every gap differs by less than 2 ms. A one-click row is not comparable. A kept window is inadmissible if its four gaps each differ by less than 2 ms from a kept launch window on 20 May, or from a kept window of an earlier held file, or if any of its five marks sits on a reused coda row. Inadmissible windows are a replay, not a confirmation.

Symmetry. Swapping the two history scores must swap the chosen letter. Row letters are local to the file. A gap match does not identify a caller across recorders.

Sparse reporting. Counts only. No rate and no interval. Per-letter hits are reported for A and B. Their unweighted mean is reported only when both letters occur, and it is not a pass line. X stays a separate miss.

## When these views would support the attribution

Support requires at least one admissible disagreement, and on those disagreements the causal shape choice strictly ahead of level, of causal same-window volume, of the pre-click blank and of the timing-only rule. The causal combined rule must also be strictly ahead of level and of the volume, pre-click and timing-only combined rules on the whole admissible set. Meeting that bar is still `apparent_success_not_replication`.

Otherwise the verdict is `abstain_no_independent_shape_test` when no admissible disagreement remains, or `no_shape_advantage_on_held_views` when one remains and the strict lead fails.

## What an apparent success could mean

These three names are recorder sw140b on 20 May 2018, the recorder and date already inside the 127, omitted by the public launch list as overlapping views. A high score can be the same codas, the same annotator cues, loudness in the analysis window, the ABAB/ABBA alternation, or a handful of dependent windows. It cannot replace the comparison with sw140b removed, and it is not a new encounter, a listener or a response.

Anything not written here, including a gap threshold other than 2 ms, is post hoc if it is reported later.
