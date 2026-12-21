# What does the time to the next arrival actually bound?

Correction to [the interval plan](interval-plan.md), found by an
independent attempt to break the argument. The single-path speed
bound stands. The original response-time formula was too tight
if the responding animal moved after hearing. We first evaluated
that version on the 155 files. We keep it as the special case in
which the responder emits at the place it heard the cue.

Suppose A emits a pulse, B receives it, waits time L and then emits.
For one receiver, let D denote the time between those two **direct**
arrivals. Let sound travel at constant speed c through still water.
Let u bound the speed of the receiver and v bound the speed of B.
Use speeds relative to the water. The path from the emission of A to
the first arrival can be no longer than the sum of:

1. the acoustic path from A to B,
2. B's displacement before emitting, at most vL,
3. the acoustic path from B to the second arrival,
4. the receiver's displacement between arrivals, at most uD.

Rearranging gives L(c−v) ≤ D(c+u). Use the smaller observed gap and
add twice the timing allowance before multiplying by (c+u)/(c−v).
The earlier calculation omitted the second step. With a stationary
receiver and B moving toward it along the ray, a 10 s delay at
10 m/s and c=1,500 m/s gives an observed interval of only 9.933 s.
An upper bound equal to that interval would therefore be wrong.

All corrected results allow 10 m/s independently for B and for
each sensor. Those are scenarios, not observations. With the 10 August
example the resulting ceiling is 22.815 ms instead of 22.652 ms
at 1,400 m/s. No change to the pressure marks, comparisons, speed
test, membership or decisions follows. A ceiling on the latency of
a hypothesized response supplies no evidence of reception.
