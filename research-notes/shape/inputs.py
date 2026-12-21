"""Hindsight on the cue axis. Interpolate at each allowed input, not at a perturbed target."""

from argparse import ArgumentParser
from collections import defaultdict
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from itertools import product
import json
from pathlib import Path
from random import Random
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bounds import LOW, HIGH, Row, weights, cost, mean_loss  # noqa:E402
from assess import later, to_rows, c  # noqa:E402
import stress  # noqa:E402


def fit(rows, direction, anchor, e):
    w, total = weights(rows)
    assert 0 <= e <= 5000 and direction in [-1, 1] and (HIGH - LOW) * total < 2**58
    levels = {0}
    groups = defaultdict(list)
    for r in rows:
        x = direction * r.x
        groups[x - e].append((r, 1))  # excess at left
        groups[x + e].append((r, -1))  # shortfall at right
        levels.update(t - r.base for t in (LOW, r.truth, HIGH))
    if anchor:
        groups.setdefault(0, [])
    z = np.array(sorted(levels), dtype=np.int64)
    order = sorted(groups)
    dp = np.zeros(len(z), dtype=np.int64)
    history = []
    for x in order:
        dp = np.minimum.accumulate(dp)
        for r, sign in groups[x]:
            dp += w[r.date] * np.maximum(
                sign * (np.clip(r.base + z, LOW, HIGH) - r.truth), 0
            )
        if anchor and x == 0:
            dp[z != 0] = 2**60
        history.append(dp)

    # Construct an attainable solution. Choose a single input per row on
    # the piecewise linear interpolant between the chosen endpoint values.
    limit = len(z)
    knots = {}
    for x, m in zip(reversed(order), reversed(history)):
        j = int(m[:limit].argmin())
        limit = j + 1
        knots[x] = int(z[j])
    if anchor:
        assert knots[0] == 0
    chosen = []
    raw = 0
    for r in rows:
        x = direction * r.x
        left, right = x - e, x + e
        a, b = knots[left], knots[right]
        assert a <= b
        aim = max(a, min(b, r.truth - r.base))
        u = left
        if a != aim:
            j = next(v for v in order if v > left and knots[v] >= aim)
            assert j <= right
            i = order[order.index(j) - 1]
            u = i + Fraction((aim - knots[i]) * (j - i), knots[j] - knots[i])
        assert abs(u - x) <= e
        chosen.append((u, aim))
        raw += w[r.date] * cost(r, aim, True)
    if anchor:
        chosen.append((0, 0))
    chosen.sort()
    for (x, y), (u, v) in zip(chosen, chosen[1:]):
        assert y <= v and (x != u or y == v)
    assert raw == int(dp.min())
    return mean_loss(rows, lambda x: 0) - Fraction(raw, total)


def toy():
    # Choose the individual adjustments directly. Check their ordering on
    # a fine input lattice, independent of the endpoint decomposition.
    rng = Random(499)
    for i in range(12):
        origin = (LOW, HIGH, 300000)[i % 3]
        t = -1 if origin == HIGH else 1
        rows = [
            Row(
                str(k % 2),
                x,
                origin + t * rng.randrange(4),
                origin + t * rng.randrange(4),
            )
            for k, x in enumerate([-1, 0, 1 if i % 2 else 0])
        ]
        w, total = weights(rows)
        for s, a, e in product([1, -1], [False, True], [0, 1, 2]):
            optimum = None
            for z in product(range(-3, 4), repeat=3):
                boxes = [
                    (step, 5 * (s * r.x - e), 5 * (s * r.x + e))
                    for r, step in zip(rows, z)
                ]
                if a:
                    boxes.append((0, 0, 0))
                prev = -999
                prior = None
                for level, lo, hi in sorted(boxes):
                    prev = max(lo, prev + int(prior != level))
                    prior = level
                    if prev > hi:
                        break
                else:
                    val = sum(w[r.date] * cost(r, k, True) for r, k in zip(rows, z))
                    if optimum is None or val < optimum:
                        optimum = val
            assert fit(rows, s, a, e) == mean_loss(rows, lambda x: 0) - Fraction(
                optimum, total
            )
    print("144 tests of input order passed", flush=True)


def check(rows, s, a):
    def select(e):
        return fit(rows, s, a, e)

    gains = {k: float(select(k) / 1000) for k in (0, 100, 250, 500, 1000)}
    assert select(0) == stress.best(rows, s, a, 0)
    lo, hi = -1, 5001
    while hi - lo > 1:
        m = (lo + hi) // 2
        if select(m) >= 2000:
            hi = m
        else:
            lo = m
    if lo >= 0:
        assert select(lo) < 2000
    if hi <= 5000:
        assert select(hi) >= 2000
    return dict(
        direction=s,
        anchor=a,
        gains_ms=gains,
        first_us=hi if hi <= 5000 else None,
        edges_ms={e: str(select(e) / 1000) for e in (lo, hi) if 0 <= e <= 5000},
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    p = ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path, nargs="?")
    args = p.parse_args()
    toy()
    if args.data:
        with redirect_stdout(StringIO()):
            orig = c.opportunities(c.read(args.data / "S01/sperm-whale-dialogues.csv"))
            seven = c.predict(orig)
            extra = c.predict(later(args.data), orig)
        for key, fs in [
            ("seven", seven),
            ("clear", [v for v in seven if v.case.clear()]),
            ("later", extra),
        ]:
            for sign, anchor in product([1, -1], [True, False]):
                print(
                    json.dumps(dict(group=key, **check(to_rows(fs), sign, anchor))),
                    flush=True,
                )
