# Evidence gaps and the next test

21 December 2026 UTC. Starting point for review, with public
submissions through [#507](https://github.com/DenisSergeevitch/whales2human/pull/507).
Use the [map](evidence-map.html) for the time of its later
snapshot, the [row list](coverage.csv) for each head and the
[refresh steps](map/README.md) for updates. Links below point
to public work in progress. A new submission may reuse the same
encounter. Check its records and deployment dates before treating
it as replication.

## What is still missing?

We have no demonstrated improvement that identifies both animals,
puts the sound at the recipient before the response, beats its own
prior behavior and the shared context, and survives a new encounter.
The strongest evidence here rules out specific explanations or
shows how an apparent effect could arise.

| Gap | What changed this cycle | What would reopen the question |
| --- | --- | --- |
| Identity | [#159](https://github.com/DenisSergeevitch/whales2human/pull/159) reproduced the birth labels from timing. [#437](https://github.com/DenisSergeevitch/whales2human/pull/437) showed selection depends on the hidden ending. [#497](https://github.com/DenisSergeevitch/whales2human/pull/497) reports a switch flag on one day with a false positive. | A source assignment made independently of timing, tested on known repeats and switches on new days. |
| Arrival | [#455](https://github.com/DenisSergeevitch/whales2human/pull/455) leaves a changing receiver direction viable. Of five [two-station Pacific pairs](overlap/results.md) only one had support. It gave zero later hits. | Overlapping recordings with a documented common clock, measured receiver orientation and verified direct arrivals. |
| Timing | [#346](https://github.com/DenisSergeevitch/whales2human/pull/346) changes cue assignment. [Our bound](shape/results.md) keeps each pairing and changes the response curve. Neither rescue reaches 2 ms on the original seven dates. | New localized calls with a different, prespecified prediction. The existing ceiling need not transfer. |
| Recipient state | [#374](https://github.com/DenisSergeevitch/whales2human/pull/374) limits monotone timing weights on four Norwegian pairs. [#465](https://github.com/DenisSergeevitch/whales2human/pull/465) finds the wearer's own clock explains most of an apparent shortage. [Our ending comparison](onset/results.md) loses by equal date. | A click or pause known before prediction, alongside movement, previous duration, competing sources and the wearer's own rhythm. |
| Sensitivity | [Our simulation](intervention/results.md) missed most planted two-gap responses. [#476](https://github.com/DenisSergeevitch/whales2human/pull/476) reports low recovery on a different reply test. | Measure recovery and false alarms at realistic missing-mark rates before interpreting another failed forecast. |

## Proposed next test on new recordings

**Does a quarter-second gap in A's clicks predict a delayed
restart by B?** First require overlapping sensor records from
two independently assigned animals, retained audio through
follow-up, and a shared time reference accurate to 10 ms or
better. Verify that A's direct arrivals can be detected on B's
recorder. Recording a sound still cannot establish perception.

1. Use receiver arrival time. Select a B pause one second after
   its last recorded coda click, only if B has not restarted.
   Keep one decision per pause. Ignore later completion labels.
   Compare a recent A click followed by an observed quarter
   second without another A click with a continuing A sequence.
   Require verified recording coverage and pre-decision source
   assignment in both conditions.
2. Predict whether B restarts in the next second. Estimate B's
   baseline from its preceding gaps, call duration and activity,
   shared dive state, local noise and other earlier arrivals.
   Add one indicator for the observed gap. The predicted change
   is a lower restart probability.
3. Before reading test outcomes, publish the exact eligibility,
   classifier, error policy, training split and simulation seeds.
   Keep all views of one encounter together. Test detection by
   planting a known 10-point change in restart probability and
   by planting no change. Require at least 90% recovery and at
   most 5% false alarms before interpreting field scores.
4. Use the simulations to set the sample size before scoring.
   Require at least four new dates with at least 20 opportunities
   of each kind per date, and more if recovery requires it. Compare held-date log loss with B alone, shared
   context, and a within-bout rotation that preserves B's clock.
   Require a gain on every date and a rotation tail at most 0.05.
   Report missing coverage separately. A positive score would be
   predictive evidence only.

This is a proposal. No qualifying new sample is claimed here.
The first job on refresh is to check new ledgers for those
records before adding a model to any of the old dates.
