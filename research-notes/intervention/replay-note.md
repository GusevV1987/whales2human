# Handling two identical timestamps

The first separate implementation found that the frozen detector’s
disjoint pass expects ten distinct sample times. In exact-event
simulations two known paths can have an event on the same sample.
Before the first pressure run reached those seeds we reproduced
the assertion on independent-clock seeds 421019 and 421190. These
are not independent timestamps.

Retain all the issues. Record any such ambiguity in a bypass-free
timing comparison as a failure to establish recovery, with no
credit for the disjoint scan. Keep the numerical loss separately.
The detector still processes the mixed signal. For a prefix
assertion failure retain the stated unscored clip. Change neither
the seeds nor the simulated schedules. Replay the original start
and compare all already-computed scores.

The independent exact-event run also suggested that the earliest
disjoint sweep can keep marks from only one direction. After
seeing that result we added a count by direction and a score
without this one requirement. That is a diagnostic only. The
original comparison including both directions decides the study.

The ideal-only verification exposed another check on seed
421108. A sum of 103,290 samples was compared to the float
103290.00000000001 after converting a median to milliseconds
and back. We now compare to twice the median rounded back to
its exact integer sample. The clock, generated samples and
scoring rules are unchanged. The interim pressure run was
stopped, its outputs retained for comparison, and all 600
scenarios restarted under the corrected checks.
