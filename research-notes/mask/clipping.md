# Does clipping erase the two-neighbor result?

21 December 2026 UTC. This additional check follows the
[first score](https://github.com/DenisSergeevitch/whales2human/pull/437).
Before clipping, 117 lower and 280 upper deductions from the
visible neighbors were correct. We have seen those outcomes and
the earlier [masked experiment](https://github.com/DenisSergeevitch/whales2human/pull/114).
The relevance to the fitted model is uncertain because the
design columns are standardized and clipped. This post-score
sensitivity does not evaluate the fitted model.

Use only features available to the full 90-column design. For
timing retain columns 1–3 (zero-based: time to the next same
number, time to the previous other number and time to the next
other number). For durations retain columns 49 and 70, the log
durations of the preceding and following different-number calls.
Fit a mean and population standard deviation per column on the
326 training masks from the seven original dates, ignoring the
other columns. Reproduce the [published source rules](https://github.com/DenisSergeevitch/whales2human/blob/b909aaf13cf7626e7b73068d01e27c2dc7b4a448/experiments/masked.py)
independently. Use no birth outcomes or test masks to estimate
these parameters. Use the [same S01](../../SOURCES.md#s01-dominica-dialogues)
and [Assayag retag](https://github.com/DenisSergeevitch/whales2human/blob/7a7d7b25/SOURCES.md#s19a-retagged-deployment)
versions. Use the [S05 input and restrictions](../../SOURCES.md#s05-birth-encounter)
for the birth sample. No waveform, per-call or training rows shared.

On each of the 1,419 masks apply clip((x−mean)/sd,−5,5).
Compute the implications from **only** those five clipped entries
and the training transformations. Do not pass the raw fields, row
ID, recording number, role, mask indices or target through. Invert
logs of durations and log1p of start distances in seconds, rounding
to microseconds inside the open interval. At −5 use [0, rounded-up
boundary], at +5 use [rounded-down boundary, infinity). For each
inequality take the least favorable endpoint with the 25 µs margin
unchanged. Keep abstentions, including any lack of numerical
support. Report the number of clipped inputs by column, how many
conclusions survive, and verify that they are a subset of those
before clipping with no errors. Any wrong conclusion breaks this
implementation. Repeat more conservatively by refusing to use any
row clipped on the relevant three entries. Preserve the result
even if the channel disappears. No claim is made that the model
can compute a nonlinear threshold or that any gain was due to it.

## Outcome

The [public replay](https://github.com/DenisSergeevitch/whales2human/pull/437)
kept all 397 original deductions and all 302 additional ones
after the original training transforms and clipping. Only two
of 7,095 examined values hit the clipping limit. One previous and one next duration reached the clipping limit, both on the same original abstention. Discarding clipped rows still kept the 397 original deductions. The count was clipped on 84 masks. The sample itself
still depends on the hidden duration. The model's behavior must be
tested separately from what could be deduced from its inputs.
