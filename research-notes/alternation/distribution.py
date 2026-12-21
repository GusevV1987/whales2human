"""Count occupied gaps on an explicit phase grid, without sorting the merged train."""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import sys
from hashlib import sha256
import json

import numpy as np

KEY = "f6c84dbb5407c5fbbf375d1cf35320916d7b139715d93cba1d2d22f558723784"


def cover(d, start, length):
    n = len(d) - 1
    i = start % n
    d[i] += 1
    d[min(i + length, n)] -= 1
    if i + length > n:
        d[0] += 1
        d[i + length - n] -= 1


def grid(a, b, total, tolerance):
    # At any phase each occupied half-open gap contributes two switches.
    switches = np.zeros(total, np.int16)
    blocked = np.zeros(total + 1, np.int16)
    for t, end in zip(a, a[1:] + [a[0] + total]):
        delta = np.zeros(total + 1, np.int16)
        for p in b:
            cover(delta, t - p, end - t)
            cover(blocked, t - p - tolerance, 2 * tolerance + 1)
        switches += 2 * (delta[:-1].cumsum() > 0)
    legal = blocked[:-1].cumsum() == 0

    def hist(a):
        return {int(k): int(v) for k, v in enumerate(np.bincount(a)) if v}

    return hist(switches), hist(switches[legal]), int(switches[0])


def brute(a, b, n, tol):
    s = Counter()
    kept = Counter()
    for i in range(n):
        merge = sorted([(z, 0) for z in a] + [((z + i) % n, 1) for z in b])
        switches = sum(z[1] != merge[j - 1][1] for j, z in enumerate(merge))
        s[switches] += 1
        if all(min((x - y - i) % n, (y + i - x) % n) > tol for x in a for y in b):
            kept[switches] += 1
    return s, kept


def run(code, wav, results):
    if sha256((code / "bombyx.py").read_bytes()).hexdigest() != KEY:
        raise ValueError("Use the published BOMBYX detector")
    if not __debug__:
        raise ValueError("Enable assertions")
    sys.path.insert(0, str(code))
    import bombyx as b

    x = b.read(wav, b.DIGEST[1], 61)

    def get(data, reverse):
        raw = b.peaks(data, b.level(data))
        return b.split(raw, tuple(-k if reverse else k for k in b.PAIR))

    main = get(x, False)
    secondary = get(x[::-1], True)
    added = [main[0], sorted([*main[1], b.Peak(1322675, 0, False)])]
    prior = json.loads(results.read_text())
    for name, v in zip(("primary", "reversed", "extra"), (main, secondary, added)):
        for k, item in enumerate(prior[name]["blocks"]):
            start = (1 + k) * 1000000
            a, c = ([q.t - start for q in side if start <= q.t < start + 1000000] for side in v)
            hist, allowed, n = grid(a, c, 1000000, 750)
            for counts, label in ((hist, "raw_counts"), (allowed, "eligible_counts")):
                p = item["phase"][label]
                assert p["observed"] == n
                assert {str(h): v for h, v in counts.items()} == p["distribution"]
            print(name, k, n, sum(allowed.values()))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for k in ("code", "wav", "results"):
        p.add_argument(k, type=Path)
    a = p.parse_args()
    assert grid([0, 4], [1, 8, 10], 11, 1)[:2] == brute([0, 4], [1, 8, 10], 11, 1)
    run(**vars(a))
