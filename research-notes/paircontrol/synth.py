#!/usr/bin/env python3
"""Synthetic checks for the same-wearer recency cue. No study rows."""

from math import log

STEP = 600
GAIN = log(1.25)


def latest_end_scan(starts, t):
    chosen = None
    for start in starts:
        end = start + STEP
        if t - 2 * STEP < end <= t - STEP:
            if chosen is None or end > chosen:
                chosen = end
    return chosen


def latest_end_formula(origin, t):
    threshold = t - STEP - STEP
    start = threshold - (threshold - origin) % STEP
    return start + STEP


def z1(flags):
    return flags[0] - sum(flags) / 10.0


def reverse_keep_count(flags):
    return tuple(reversed(flags))


def rotate(flags, k):
    n = len(flags)
    k %= n
    return flags[-k:] + flags[:-k] if k else flags


def check():
    # Identical clocks: a same-minute copy would use the target minute.
    origin = 0
    t = 20 * STEP
    end = latest_end_scan(range(0, 30 * STEP, STEP), t)
    assert end == t - STEP
    assert end <= t - STEP and end > t - 2 * STEP
    # The target minute starts at t and must not enter the window.
    newest_start = end - STEP
    assert newest_start + STEP <= t - STEP
    assert newest_start != t

    # Formula and scan agree, including a 35.2 s phase.
    phase = 352
    starts = [phase + i * STEP for i in range(40)]
    for t in (phase + 20 * STEP, phase + 20 * STEP + 100, 25 * STEP):
        scan = latest_end_scan(starts, t)
        formula = latest_end_formula(phase, t)
        if scan is None:
            continue
        assert scan == formula
        assert t - 2 * STEP < scan <= t - STEP

    # A 60 s lag cannot read the target minute even when phases match.
    assert latest_end_formula(0, 15 * STEP) == 14 * STEP

    # Constant histories give z1 = 0, so the recency update is idle.
    assert z1((0,) * 10) == 0.0
    assert z1((1,) * 10) == 0.0
    assert abs(GAIN * z1((0,) * 10)) == 0.0

    # Newest mark raises z1; oldest mark lowers it.
    newest = (1, 0, 0, 0, 0, 0, 0, 0, 0, 0)
    oldest = tuple(reversed(newest))
    assert z1(newest) == 0.9
    assert z1(oldest) == -0.1

    # Order reversal preserves the mark count and changes z1 when order varies.
    flags = (1, 1, 0, 0, 1, 0, 0, 0, 0, 0)
    rev = reverse_keep_count(flags)
    assert sum(rev) == sum(flags)
    assert rev != flags
    assert z1(rev) != z1(flags)

    # Circular shift preserves the A count.
    series = (0, 1, 0, 0, 1, 1, 0, 1)
    shifted = rotate(series, 3)
    assert sum(shifted) == sum(series)
    assert shifted != series

    print("synthetic checks passed")


if __name__ == "__main__":
    check()
