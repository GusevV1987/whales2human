# Frozen comparison, before new scores

This file records the question, rivals and pass rules before any assignment score from this check. It does not contain outcomes.

## Claim being checked

Public pull request 636, open, not on the project main branch at the time of this check. No review comments were posted on 636, 589 or 615. The written result says that, given four marks already placed on two interleaved worksheet rows, using pulse shape when received level and rhythm disagree matched 120 of 127 next worksheet rows. On the 36 disagreements the written counts are shape 30, level 22, rhythm 12 and audio from 30 ms earlier 20. Without recorder sw140b the written edge over level is one assignment (37 versus 36 of 38).

The same two May 2018 recording dates were already used for the related public checks 587 and 589. A matching count here is a reproducibility check on those recordings, not a new encounter.

645 is a different question, about how many starts two tags on one animal require. It is not this comparison.

## What is decided before scoring

Source text is the public plan and the public result page for 636. This check does not run that pull request's program.

A mark is one click time on the first worksheet of a launch file. Times are merged in order at 60 kHz. The sample index is the nearest sample, with halves rounding away from zero for positive times. A search of ±2 ms is 120 samples on each side of that index, including both ends. A pulse window is ±1 ms, 60 samples on each side, including both ends (121 samples).

Keep a five-mark sequence only when the first four marks are two rows in the order ABAB or ABBA, A being the row of the first mark; the first-to-fourth span and the fourth-to-fifth span are each at most 600 ms; every successive gap is over 6 ms; and each of the five on-pulse windows is inside the file and has nonzero energy. Keep the earliest such sequence that does not reuse either history row. A fifth mark from any other row is kept and counted wrong. Ties of absolute score difference within 1e-9 abstain and count wrong. No training, no final row length, and no Focal label enters a score.

- Level. Lower mean absolute natural-log difference between the new peak and each history peak. The peak is the largest absolute deviation from the mean inside the ±2 ms search, earliest sample on a tie.
- Rhythm. Lower absolute natural-log ratio of the gap from the row's last mark to the new mark over the gap between that row's own two marks.
- Shape. Demean the ±1 ms window, scale it to length 1, and take the mean over the two history pulses of the maximum absolute dot product at shifts of ±15 samples. Samples outside a window are treated as zero. The dot product is not divided again by the overlap.
- Published rule. Use the row when level and rhythm agree. When they disagree, use shape.

One alternate correlation is pre-declared only as a reproduction diagnostic, because the public text says both "zero padding" and, in the related check, "padded valid" correlation. It divides the overlapping dot product by the product of the overlapping lengths. It is not allowed to replace the primary rule after the scores are known.

## Hard rivals

Each rival below replaces only the disagreement breaker. Level and rhythm stay as defined above.

1. Same volume. On the same 121 samples, lower mean absolute log difference of root-mean-square energy.
2. Scale-included match. The same shifts and windows, but the waveforms are demeaned and not scaled to length 1, so amplitude remains in the dot product.
3. Adjacent pre-click window. The 121 samples immediately before the on-pulse window, with no shared sample, processed as shape.
4. Recording-common shape. Average the unit pulses of at least eight marks that occur earlier in the same file than the four history marks. Remove that average direction from each of the five unit pulses and scale the remainder to length 1. If fewer than eight earlier marks exist, or a remainder has no energy, that sequence is outside this subset.

## Deadline

The declared decision time is 3 ms after the supplied timestamp. Samples at or before that time are available. The ±2 ms search ends about 1 ms before that time, so the centering offset is computed before the deadline. The ±1 ms extract around a late center can still land on a sample after the deadline because of rounding. A causal breaker drops every sample after the deadline, requires at least 30 remaining samples, and repeats the normalized shape score. Shifts never read outside the extracted samples.

A separate sensitivity centers the pulse on the supplied timestamp and does not search for a peak. That asks how much of the result depends on the estimated offset. It is not itself leakage if the search uses only audio available before the deadline.

## When the advantage survives

On the sequences this written rule retains, the published rule survives only if every line below is true.

- It is strictly more accurate than level, than same-volume arbitration, and than the adjacent pre-click window, on the pooled sequences.
- On disagreements, the scale-included match is not strictly more accurate than normalized shape.
- After removing sw140b, and separately after removing the single file with the most retained sequences (alphabetical name breaks a tie), it stays strictly more accurate than same-volume arbitration and than the adjacent window. After removing sw140b it must also stay strictly more accurate than level.
- On the recording-common subset, which must cover at least 80 percent of retained sequences, the residual-shape rule stays strictly more accurate than level and than same-volume arbitration.
- If any published extract reads a sample after the deadline, the causal rule stays strictly more accurate than level both overall and on disagreements. If no extract reads past the deadline, this line is met.
- The centering search itself never reads past the deadline.

Leave-one-file counts other than the largest file are reported as sensitivity and do not add a further pass line. The post-hoc best weight on level plus rhythm is reported only to compare with the published bound of 116. It is not a new rival.

These recordings cannot show who called, who heard the sound, or what either animal did next.
