# Can a gap finish one response before it begins another?

21 December 2026 UTC. Exploratory follow-up to
[the new Martinique test](https://github.com/DenisSergeevitch/whales2human/pull/450)
of the [Mediterranean endpoint bound](https://github.com/DenisSergeevitch/whales2human/pull/421).
The earlier full results are known. An independent implementation
already reconstructed them. We have not measured the following
subsets. The [synthetic test](../intervention/plan.md) is running.

Use the same frozen two-gap eligibility on the same five scored
dates, separating March and April as before. Rebuild from the
original ICI click-time column. No paths or raw pressure samples are
present. These are manually labeled trains. Timing, pulse spacing
and click shape helped determine their assignments.

**First restriction.** Only permit a mark to start a two-gap response
if the immediately preceding mark in the same train did not itself
start one. For each train, scan the eligible issues in time order.
An unresolved return still reserves the following mark. A skipped
one reserves nothing. This test uses no follow-up quality to make
the choice.

**Second restriction.** The published IPI sheet gives variation in
the gap between pulses inside one click. Try keeping only uniquely
matched pairs whose estimated mean IPIs differ by more than the sum
of their standard deviations. Match on recording filename and
within 0.01 ms of the ICI block's IPI. Require exactly one matching
mean for each side and a finite nonnegative SD. Use the original
partner only. Never find a new one because the first failed. This
is a retrospective check. The mean uses the entire clip and cannot
serve as a forecast input. If either value is missing, abstain.
A sensitivity first enforces the timing restriction then applies
the IPI restriction.

Reproduce 188 and 373 scored cases on 8 and 28 March and 634, 126
and 575 on 9, 15 and 24 April. Stop on disagreement. For each
subset show the absolute two-gap error averaged equally over
dates, for repeating B's last gap L and for the ten-millisecond
sine rule centered on L. Also show the median interval endpoint
lower bound, the best possible absolute error with predicted total
2P. More than one window may still use the same history. Keep
misses and abstentions. A candidate must have at least 20 scored
returns on each of the three April dates, save at least 0.5 ms
on average over repetition and improve on every April date.
The combined filter is descriptive only. March is a diagnostic.
On insufficient coverage do not classify a prediction as failed.
Even a numerical pass would require new encounters and independent
assignment. No measure here verifies hearing.
