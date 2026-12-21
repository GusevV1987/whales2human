# Final lock on the 216-minute receiver check

20 Dec 2026 UTC. Our code and controls precede this lock. I have read the results from the 25 known minutes only, not the waveforms or detector outputs from the 216 remaining files. The full archive is still being retrieved. These parts of one day may capture the same source and conditions. This is a within-recording test of a fixed procedure. It does not confirm any behavior between individual whales.

## What passed and what did not

We reproduced #188's 20,807 peaks, 1,159 retained negative short echoes, 74 regular histories and 27 recent history pairs sharing a mark, with zero intervals eligible for its collision forecast. An independent PCM implementation agreed. The reported sample at 13:50 entered five histories. The extra fifth-mark check has 33/74 middle hits versus 0 and 2 on the flanks in this known portion. Those 25 minutes never enter the new score.

The [synthetic and recorded mixture checks](guadeloupe-methods.md) make two limitations decisive. One emitter gave six false pairs. Only three of 38 deliberately combined excerpt pairs were recovered intact. Therefore never interpret either the presence of two series as a confirmed pair or their absence as evidence that whales did not coordinate. Processing comes from the [registered method](guadeloupe-plan.md) unchanged.

## Fixed interpretation

Run exactly the 216 previously excluded indices, once per primary implementation, then replay independently. Each clip is one processing window. Keep clock intervals in integer samples. Sensor or file differences require an explicit correction, never a different score rule. Include the two false-path screens, exact repeated sample screen, removal of future data, independent tally of marks and eligible cases, block and minute concentrations, and distribution of the individual errors required in the plan. The held-out archive is evaluated as one batch. Do not inspect intermediate scores or use any of it to choose a rule.

Only the original two-history rule can answer the receiver comparison, and only if enough cases survive. The known instruments cannot validate other animals’ reactions, even if the timing score improves. If support fails, report an undefined forecast score. Separately report any continuing regularity under the [fifth-mark comparison](guadeloupe-plan.md#separate-check-for-continuing-pulse-timing). A detection is a compound criterion on measured early and later pulses. Do not treat a missing detection as a silence observation. The primary diagnostic tests the presence of a qualifying mark in each window, separately counting only the first later matched mark as a stricter reading. Retain the existing first-after-anchor implementation. As an additional check report the first mark **after the processing allowance**, since the diagnostic windows start later than the allowance. This distinction cannot promote a failed result.

One alternative is that a signal repeats by copying a mechanical waveform. Measure the four direct waveforms of each measured history without using its fifth. Apply the existing ±0.5 ms match with absolute cosine at least .65 to each of the three adjacent pairs. Report counts and the fifth-mark excess after excluding histories with at least two of three strong matches, without adding a biological interpretation. The level criterion is the detector's existing cutoff. Distinct low correlations cannot distinguish a whale from machinery. This is a transparency diagnostic, independent of the fifth-mark pass criteria.

## Exact replay

Local commits c6e5ffe (plan), 453e915 (controls), d548107 (first detector), a37be6f (synthetic check), 1a2ff9c (separate constant-period input correction), 4726ee6 (mixture), 15d550c (scoring), 0a2db00 (prefix checks), 7a48ec6 (moving source), 6778797 (mixture losses), b390a3e (age check). None of these are submitted as external code. Keep the raw WAVs, case tables and site data outside the checkout. The public study [#188](https://github.com/DenisSergeevitch/whales2human/pull/188) was read for its method and authorship only. No third-party script in it was run.
