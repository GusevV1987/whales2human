# A boundary check before the role comparison

Our first reconstruction stopped at 1,616 events instead of 1,617,
with all 1,774 intervals present. We had censored an interval if
another row blocked it **at** the observed start. A text comparison
with the methods code pinned in
[#548](https://github.com/Takexito/whales2human/blob/36fade3cb71c2c0f436b6e0739323cee3e2998b8/experiments/join_cycle.py)
showed that only a strictly earlier interruption censors a start.
The block at a pause origin is half open. A flag on the target
itself still excludes that interval in the older definition and
censors it under the review correction. We matched those conventions
and added simultaneous-time examples before computing the comparison.
No role threshold, lead, outcome criterion or choice of control changed.
