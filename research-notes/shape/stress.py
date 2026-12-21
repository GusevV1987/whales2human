"""Exact monotone ceilings with free intercepts and favorable errors on the target only."""

from argparse import ArgumentParser
from collections import defaultdict
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from itertools import combinations_with_replacement, product
import json
from pathlib import Path
from random import Random
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bounds import LOW, HIGH, Row, weights, monotone, mean_loss  # noqa:E402
from assess import later, to_rows, c  # noqa:E402


def bounds(r, e):
    return max(r.truth - e, LOW), min(r.truth + e, HIGH)


def best(rows, sign, anchor, error):
    w, total = weights(rows)
    assert total * (HIGH - LOW) < 2**58
    groups = defaultdict(list)
    levels = {0}
    for r in rows:
        groups[sign * r.x].append(r)
        levels.update(p - r.base for p in [LOW, HIGH, *bounds(r, error)])
    z = np.array(sorted(levels), dtype=np.int64)
    v = np.zeros(len(z), dtype=np.int64)
    for x in sorted(groups):
        # Signed cue order turns both directions into nondecreasing fits.
        v = np.maximum.accumulate(v)
        for r in groups[x]:
            lo, hi = bounds(r, error)
            target = np.where(z > 0, hi, lo)
            forecast = np.clip(r.base + z, LOW, HIGH)
            v += w[r.date] * (abs(target - r.base) - abs(target - forecast))
        if anchor:
            if x <= 0:
                v[z > 0] = -(2**60)
            if x >= 0:
                v[z < 0] = -(2**60)
    return Fraction(int(v.max()), total)


def bracket(rows, sign, anchor):
    def f(n):
        return best(rows, sign, anchor, n)

    scores = [f(n) for n in (0, 500, 1000)]
    if anchor:
        assert scores[0] == mean_loss(rows, lambda x: 0) - monotone(rows, sign)[0]
    lo, hi = -1, 5001
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if f(mid) >= 2000:
            hi = mid
        else:
            lo = mid
    if hi <= 5000:
        assert f(hi) >= 2000
    if lo >= 0:
        assert f(lo) < 2000
    return dict(
        gains_ms=[float(v / 1000) for v in scores],
        exact_ms=[str(v / 1000) for v in scores],
        first_us=hi if hi <= 5000 else None,
        edge_ms={e: float(f(e) / 1000) for e in (lo, hi) if 0 <= e <= 5000},
    )


def brute(rows, sign, anchor, e):
    xs = sorted(set(sign * r.x for r in rows))
    w, total = weights(rows)
    out = 0
    for seq in combinations_with_replacement(range(-5, 6), len(xs)):
        if anchor and any(
            (x <= 0 and y > 0) or (x >= 0 and y < 0) for x, y in zip(xs, seq)
        ):
            continue
        fit = dict(zip(xs, seq))
        score = 0
        for r in rows:
            yhat = min(HIGH, max(LOW, r.base + fit[sign * r.x]))
            lo, hi = bounds(r, e)
            score += w[r.date] * max(
                abs(t - r.base) - abs(t - yhat) for t in range(lo, hi + 1)
            )
        out = max(out, score)
    return Fraction(out, total)


def tests():
    rng = Random(346)
    for _ in range(12):
        b = rng.choice([LOW, HIGH, 300000])
        side = -1 if b == HIGH else 1
        rows = [
            Row(str(i % 2), x, b + side * rng.randrange(4), b + side * rng.randrange(4))
            for i, x in enumerate([-1, 0, 0, 1, 1])
        ]
        for way, locked, e in product([-1, 1], [True, False], [0, 1, 2]):
            assert best(rows, way, locked, e) == brute(rows, way, locked, e)
    print("144 comparisons passed", flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    p = ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path, nargs="?")
    args = p.parse_args()
    tests()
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
            for sign, a in product([1, -1], [True, False]):
                print(
                    json.dumps(
                        dict(
                            group=key,
                            direction=sign,
                            anchor=a,
                            **bracket(to_rows(fs), sign, a),
                        )
                    ),
                    flush=True,
                )
