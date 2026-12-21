# Do the same fixed directions still work across overlapping histories?

21 December 2026. Post-score exploration following the
[original plan](https://github.com/GusevV1987/whales2human/blob/97fa80b71c91d0cdeca96060da9a306bc496481c/experiments/rotation-plan.md).
We already know that, with new directions and a new trajectory
allowed in every case, the 1.26°/s turn model fits 99 of 102
California cases and all 45 Mediterranean ones. The three failures
also fail on B alone. An unresolved 100 µs sensitivity on 9 August
has the extreme B delay exactly on the physical limit after granting
the tolerance. A constant receiver should settle that case.

This check keeps the same times, rates, distances, signed delays
and units. It cannot replace or overrule the original result.

1. For every scored case and both 25 and 100 µs, test the simplest
   alternative. Can both path delays be constant? Report a fit if
   the observed intervals, scaled into dot products and clipped
   to [−1,1], have a nonempty common intersection on each path.
   Count physical-limit failures separately. A zero-speed fit
   applies to every positive speed cap.
2. On the cases that fit individually at 1.26°/s and 25 µs,
   connect two in the same file if they share a channel-0 time
   on **each** path in a consistent one-to-one mapping, allowing
   a swap. Identify the same pulse by exactly equal sample, with
   consistent signed lag. Any incompatible mapping, inconsistent
   cycle of swaps, or different observed lags at a repeated time
   makes the component unresolved. Do not choose a subset by its
   apparent geometry. Report singletons separately.
3. Combine all distinct observations in each connected component
   with at least two histories. Test one fixed direction per path
   and one continuous rotation over the union. Count static fits,
   fits within the turn rate, exclusions and abstentions. For each
   exclusion ask if either path alone already fails. A forced
   contradiction that requires both paths is distinct from a
   single path changing too quickly. Check 2.52°/s and 100 µs
   together on the same unions and keep the result separate.
4. Present exact witnesses of feasible or excluded configurations.
   If a search cannot produce a checkable answer, abstain. Use a
   fresh derivation or a separate solver to check the calculation.

This tests the dependence of the alternative on resetting its
parameters, conditional on path assignments made with timing.
Reused marks do not establish physical identity, continuity of
direction, absence of an echo or hearing. Keep the two archives
separate and do not treat the components as independent field
observations.
