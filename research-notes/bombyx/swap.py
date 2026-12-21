"""Try to rescue the score by detecting on the other sensor. See adversary.md."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import sys

import numpy as np


def independent(b, x, reverse, both, prefix=False):
    first = x[::-1] if reverse else x
    lag = tuple(-v for v in b.PAIR) if reverse else b.PAIR
    groups = b.split(b.peaks(first, b.level(first), prefix=prefix), lag)
    if not both:
        return groups
    second = first[::-1]
    rival = b.split(
        b.peaks(second, b.level(second), prefix=prefix), tuple(-v for v in lag)
    )

    def close(v, r):
        return max(abs(v.t - r.at(1)), abs(v.at(1) - r.t)) <= 20

    def keep(v, g, h):
        match = [z for z in h if close(v, z)]
        return len(match) == 1 and sum(close(k, match[0]) for k in g) == 1

    return [[v for v in g if keep(v, g, h)] for g, h in zip(groups, rival)]


def run(b, x, reverse, both):
    groups = independent(b, x, reverse, both)
    rows = []
    count = Counter()
    for j, g in enumerate(groups):
        for i, v in enumerate(g):
            if not b.CAL <= v.t < 57 * b.FS:
                continue
            count["anchor"] += 1
            past = b.issue(groups, v, j)
            if isinstance(past, str):
                count[past] += 1
                continue
            bound = v.t + 20 * b.MS
            before = independent(b, x[:, :bound], reverse, both, True)
            assert v in before[j] and b.issue(before, v, j) == past
            if any(u.t > v.t for side in before for u in side):
                count["buffer"] += 1
                continue
            more = g[i + 1 : i + 3]
            status = "scored"
            if any(v.t < r.t <= bound for line in groups for r in line):
                status = "late"
            elif len(more) != 2 or not all(
                150 * b.MS <= d <= 1500 * b.MS for d in b.gaps([v] + more)
            ):
                status = "missing"
            count[status] += 1
            rows.append(
                dict(j=j, t=v.t, a=past[0], b=past[1], after=more, status=status)
            )
    rows.sort(key=lambda r: r["t"])
    return dict(
        mode=[reverse, both],
        events=list(map(len, groups)),
        counts=count,
        results=b.analyze(rows),
    )


def verify_identity():
    # Exact 2*loss formula vs integer shifts. Include lopsided cases and ties.
    for a, p, y, z in product(range(4), range(4, 10), range(12), range(12)):
        direct = min(abs(y - p - x) + abs(z - p + x) for x in range(-a, a + 1))
        assert direct == max(abs(y + z - 2 * p), abs(y - z) - 2 * a)
    # Bounds for a clipped and fully unknown pair of gaps.
    for p, last, y, z in product(range(1, 6), repeat=4):
        for a in range(p + 1):
            lead = (
                abs(y - last)
                + abs(z - last)
                - max(abs(y + z - 2 * p), abs(y - z) - 2 * a)
            )
            assert lead <= 2 * max(abs(p - last), a)


def main(code, wav, check):
    script = code / "bombyx.py"
    pin = "f6c84dbb5407c5fbbf375d1cf35320916d7b139715d93cba1d2d22f558723784"
    if check != pin or sha256(script.read_bytes()).hexdigest() != pin:
        raise ValueError("Use the published BOMBYX detector")
    if not __debug__:
        raise ValueError("Enable assertions")
    sys.path.insert(0, str(code))
    import bombyx as b

    x = b.read(wav, b.DIGEST[1], 61)
    assert not np.any(np.isnan(x))
    verify_identity()
    for mode in ((True, False), (False, True)):
        result = run(b, x, *mode)
        scores = result["results"]["score"]
        e = scores["equal"]
        if e:
            e["hindsight_minus_last"] = e["B6"] / 2 - e["last"]
        print(json.dumps(result), flush=True)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("code", type=Path)
    p.add_argument("wav", type=Path)
    p.add_argument("check")
    main(**vars(p.parse_args()))
