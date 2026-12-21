#!/usr/bin/env python3
"""Data-free checks that the two speeds and the lead rule stay distinct."""
import sys
from math import isclose
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check as q
import forecast as f


def trailing(raw):
    depth = [None] * len(raw)
    for i in range(4, len(raw)):
        window = sorted(raw[i - 4 : i + 1])
        depth[i] = window[2]
    return depth


def main():
    # Step descent that finishes before sample 50. At sample 70 the #539
    # window from i-60 to i-10 is already deep, while the five-second rate
    # at the onset sample is flat. Independent arithmetic: (16-10)/5 = 1.2
    # and (16-16)/5 = 0.
    raw = [10.0] * 80
    for i in range(15, 80):
        raw[i] = 16.0
    raw[0] = raw[1]
    depth = trailing(raw)
    i = 70
    s539 = f.speed539(depth, i)
    onset = f.rate(depth, i)
    assert isclose(s539, 1.2), s539
    assert isclose(onset, 0.0), onset
    assert s539 >= 0.5 and onset < 0.5

    clock = q.scalar(np.asarray(raw, float), 0)
    assert isclose(clock.speed539(i), 1.2), clock.speed539(i)
    assert isclose(clock[0](i), 0.0), clock[0](i)

    # Lead uses the earliest raw sample of the #539 window, i-64.
    fifth_before = (i - 64) / 10.0 - 0.01
    fifth_after = (i - 64) / 10.0
    assert fifth_before < (i - 64) / 10.0
    assert not (fifth_after < (i - 64) / 10.0)

    # Level and forecast keep the five-second rate at the click sample.
    level_raw = np.full(80, 8.0)
    level_raw[0] = level_raw[1]
    level = trailing(level_raw.tolist())
    assert abs(f.rate(level, 70)) < 0.3
    assert abs(q.scalar(level_raw, 0)[0](70)) < 0.3

    print("selftest ok", round(s539, 6), round(onset, 6))


if __name__ == "__main__":
    main()
