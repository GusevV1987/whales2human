# Synthetic checks

These checks use constructed recording clocks, not the source tables.
Each case sits in its own recording key. Only the designated cue role
issues a forecast, so later returns are outcomes.

## Recovery

Five issued forecasts:

- three paired returns with known order B, C, B
- two one-return cases that stay unresolved

Hard recency hits 2 of 3 paired cases. Hard resemblance hits 1 of 3.
Verified coverage cases: 0. Single-return orders settled: 0.

## Null

Twenty issued forecasts, both candidates return, winner alternates.
Recency 10/20. Resemblance 10/20.

## Selection probe

Eight issued forecasts. Four paired returns rank recency 3 and
resemblance 1. Four one-return cases have resemblance disagreeing with
recency. Issued-set difference interval −2 to +6, so a reversal is
possible even though the paired subset ranks recency first.

The checker refuses table scores unless recovery and the null pass.
