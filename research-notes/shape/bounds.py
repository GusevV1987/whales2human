"""Exact equal-date ceilings for responses to one earlier timing deviation."""

from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate, product
from math import lcm
from random import Random
from typing import NamedTuple

import numpy as np
from scipy.ndimage import maximum_filter1d

LOW, HIGH = 15000, 600000


class Row(NamedTuple):
    date: str
    x: int
    base: int
    truth: int


def weights(rows):
    n = Counter(r.date for r in rows)
    unit = lcm(*n.values())
    return {k: unit // m for k, m in n.items()}, unit * len(n)


def cost(r, step, clip):
    z = r.base + step
    if clip:
        z = max(LOW, min(HIGH, z))
    return abs(z - r.truth)


def mean_loss(rows, rule, clip=True):
    w, total = weights(rows)
    return sum(w[r.date] * Fraction(cost(r, rule(r.x), clip)) for r in rows) / total


def monotone(rows, direction=1, clip=True):
    """Fit a single increasing (+1) or decreasing (-1) correction through zero."""
    w, total = weights(rows)
    assert direction in [-1, 1]
    opt = sum(w[r.date] * cost(r, 0, clip) for r in rows if r.x == 0)
    tables = {}
    for side in [-1, 1]:
        groups = defaultdict(list)
        sign = side * direction
        levels = {0}
        for r in rows:
            if side * r.x <= 0:
                continue
            groups[abs(r.x)].append(r)
            levels.add(max(0, sign * (r.truth - r.base)))
            if clip:
                levels.add(HIGH - r.base if sign > 0 else r.base - LOW)
        ordered = sorted(levels)
        knots = sorted(groups)
        history = []
        prev = [0] * len(ordered)
        for x in knots:
            # prev[k] is the least cost ending exactly at level k.
            # Restrict previous levels to those <= the current one.
            prev = [
                best + sum(w[r.date] * cost(r, sign * z, clip) for r in groups[x])
                for best, z in zip(accumulate(prev, min), ordered)
            ]
            history.append(prev)
        opt += min(prev)
        steps = []
        limit = len(ordered)
        for v in reversed(history):
            j = v.index(min(v[:limit]))
            steps.append(sign * ordered[j])
            limit = j + 1
        tables[side] = ([0] + knots, [0] + steps[::-1])

    def predict(x):
        xx, yy = tables[1 if x >= 0 else -1]
        return yy[bisect_right(xx, abs(x)) - 1]

    assert predict(0) == 0 and mean_loss(rows, predict, clip) == Fraction(opt, total)
    return Fraction(opt, total), predict


def smooth(rows, d):
    """Smallest clipped loss for |f(x)-f(z)| <= |x-z|/d and f(0)=0."""
    assert d in [1, 2, 4]
    w, total = weights(rows)
    # The max filter may use binary64 internally. Keep all integer costs exact.
    if (HIGH - LOW) * d * total >= 2**53:
        raise ValueError("Check group weights before allowing float intermediates")
    gain = 0
    for side in [-1, 1]:
        groups = defaultdict(list)
        for r in rows:
            if r.x * side > 0:
                groups[abs(r.x)].append(r)
        v = np.array([0], dtype=np.int64)
        previous = 0
        for x in sorted(groups):
            delta = x - previous
            # v at previous knot is indexed from -previous to previous.
            # Expanding with edge values gives exactly the truncated window.
            v = maximum_filter1d(
                np.pad(v, delta, mode="edge"), 2 * delta + 1, mode="nearest"
            )
            levels = np.arange(-x, x + 1, dtype=np.int64)
            for r in groups[x]:
                y = np.clip(levels + d * r.base, d * LOW, d * HIGH)
                v += w[r.date] * (d * abs(r.truth - r.base) - np.abs(d * r.truth - y))
            previous = x
        gain += int(v.max())
    return mean_loss(rows, lambda x: 0) - Fraction(gain, d * total)


def tests():
    rng = Random(88)
    for _ in range(45):
        # The clipping boundaries are at most three units beyond any base
        # on one side. Both possible directions and tied cues occur.
        extreme = rng.choice([LOW, HIGH])
        sign = 1 if extreme == LOW else -1
        rows = [
            Row(
                str(i % 3),
                x,
                extreme + sign * rng.randrange(4),
                extreme + sign * rng.randrange(4),
            )
            for i, x in enumerate([-1, 0, 1, 1, 2, 3, 3])
        ]
        for direction, clip in product([1, -1], [False, True]):
            fit, f = monotone(rows, direction, clip)
            best = None
            for a, b, c, d in product(range(4), repeat=4):
                if b <= c <= d:
                    t = {
                        -1: -a * direction,
                        0: 0,
                        1: b * direction,
                        2: c * direction,
                        3: d * direction,
                    }
                    value = (mean_loss(rows, t.get, clip), d, c, b, a)
                    if best is None or value < best:
                        best = value
            assert best == (fit, abs(f(3)), abs(f(2)), abs(f(1)), abs(f(-1)))
        for d in [4, 2, 1]:
            opts = []
            for a, b, c, e in product([-1, 0, 1], repeat=4):
                t = {-1: -a, 0: 0, 1: b, 2: b + c, 3: b + c + e}
                opts.append(mean_loss(rows, lambda x: Fraction(t[x], d)))
            assert min(opts) == smooth(rows, d)
    # Explicitly cover wider knot gaps and forecasts crossing both bounds.
    for s in [LOW, HIGH]:
        u = 1 if s == LOW else -1
        rows = [
            Row("a", 5, s, s + u * 8),
            Row("b", 8, s, s + u * 2),
            Row("b", 8, s + u * 3, s),
        ]
        for d in [4, 2, 1]:
            assert smooth(rows, d) == min(
                mean_loss(rows, lambda x: Fraction(a if x == 5 else b, d))
                for a in range(-5, 6)
                for b in range(a - 3, a + 4)
            )
    print("All 321 exhaustive optima matched")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    tests()
