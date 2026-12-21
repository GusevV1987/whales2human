# File duration check

Before scoring, the input script stopped at file 61. Its upper bound
of exactly 120 seconds for a nominal two-minute recording was an
implementation assumption. The object digest was right, and the header
reported 69,120,608 frames at 576 kHz, 608 frames beyond 120 seconds.

Keep every original frame. The last permitted anchor is strictly before
118 seconds. A full 1.5 seconds of follow-up plus a 20 ms processing
margin must fit. Check actual file extents for overlap and midnight
crossings at the native rate. Do not discard or replace any instance
based on its score. The start-time matching, measurement window and
all thresholds on the signal and forecast are unchanged.
