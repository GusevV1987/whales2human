"""Learn an arrival time map in the first half only, with integer agreement tests."""

import numpy as np

HZ = 96000
Q = 4000
STEP = 192 * Q
EPS = 576 * Q
GRID = 9000
SLOPES = range(-24, 25)


def line(a, b, grid=GRID, slopes=SLOPES, first=False):
    # For slope j each pair votes for one contiguous interval of offsets.
    # Accumulate first and one-past-last offset votes, then one cumulative sum.
    total = 2 * grid + 1
    best = None
    ties = 0
    for j in slopes:
        diff = np.zeros(total + 1, dtype=np.int64)
        for i in range(0, len(a), 128):
            delta = (Q * b[None, :] - (Q + j) * a[i : i + 128, None]).ravel()
            lo = np.maximum(grid - ((EPS - delta) // STEP), 0)
            hi = np.minimum(grid + ((EPS + delta) // STEP), total - 1)
            ok = hi >= lo
            diff += np.bincount(lo[ok], minlength=total + 1)
            diff -= np.bincount(hi[ok] + 1, minlength=total + 1)
        counts = np.cumsum(diff[:-1])
        n = int(counts.max())
        ix = np.flatnonzero(counts == n) - grid
        if best is not None and n < -best[0]:
            continue
        if best is None or n > -best[0]:
            ties = 0
        ties += len(ix)
        cost = 0
        if n and not first:
            # Nearest B is unique inside the matching radius. Work in integer ticks.
            costs = []
            v = np.r_[-(10**13), Q * b, 10**13]
            for start in range(0, len(ix), 128):
                y = (Q + j) * a[None, :] + STEP * ix[start : start + 128, None]
                u = np.searchsorted(v, y)
                dist = np.minimum(v[u] - y, y - v[u - 1])
                costs.extend(np.sum(np.where(dist <= EPS, dist, 0), axis=1))
            cost = int(min(costs))
            ix = ix[np.array(costs) == cost]
        k = int(ix[np.argmin(abs(ix))])
        key = (-n, cost, abs(j), abs(k), j, k)
        if best is None or key < best:
            best = key
    return -best[0], best[-2], best[-1], ties


def matches(y, b):
    # The comparison is inclusive at both ends.
    return np.searchsorted(b, y - EPS, "left") != np.searchsorted(b, y + EPS, "right")


def spread(a):
    return len(np.unique(a // HZ))


def one(a, b, h, first):
    u, v = a[a < 0], b[b < 0]
    n, j, k, ties = line(u, v, first=first)
    target = (Q + j) * u + STEP * k
    train = u[matches(target, v * Q)]
    assert len(train) == n
    u, v = a[a >= 0], b[b >= 0] * Q
    period = h * HZ * Q
    target = (Q + j) * u + STEP * k
    eligible = (target >= EPS) & (target <= period - EPS)
    target = target[eligible]
    test = u[eligible][matches(target, v)]
    span = 0 if not len(test) else int(test[-1] - test[0])
    counts = []
    for i in range(1000):
        shifted = np.sort((v + i * (period // 1000)) % period)
        counts.append(int(matches(target, shifted).sum()))
    assert counts[0] == len(test)
    tail = sum(t >= len(test) for t in counts)
    support = n >= 8 and spread(train) >= 4 and len(target) >= 8 and len(v) >= 8
    success = (
        support
        and len(test) >= 8
        and spread(test) >= 5
        and span >= 8 * HZ
        and tail <= 10
    )
    return dict(
        train=n,
        train_seconds=spread(train),
        tied_lines=ties,
        j=j,
        offset_ms=2 * k,
        eligible=len(target),
        available=len(v),
        hits=len(test),
        misses=len(target) - len(test),
        seconds=spread(test),
        span_samples=span,
        tail_per_1000=tail,
        largest_shifted=max(counts[1:]),
        supported=support,
        passes=success,
    )


def check(a, b, h, first=False):
    a, b = [np.sort(np.array(r, dtype=np.int64)) for r in (a, b)]
    limit = h * HZ
    for r in (a, b):
        assert np.all(np.diff(r) > 1920) and np.all(abs(r) <= limit - 4800)
        assert np.all(abs(r) >= 4800)
    direct = one(a, b, h, first)
    reverse = one(a, np.sort(np.where(b < 0, -limit - b, limit - b)), h, first)
    status = (
        "abstain"
        if not direct["supported"]
        else ("lead" if direct["passes"] and not reverse["passes"] else "no lead")
    )
    return dict(forward=direct, reversal=reverse, status=status)


def plant(seed, shared, h=45):
    rng = np.random.default_rng(seed)

    def train():
        return -h + np.cumsum(rng.uniform(0.35, 0.75, 300))

    a = train()
    slope, offset = [(1.002, 3.2), (1.00205, 3.2008), (0.99820, -5.3192)][seed // 100]
    b = slope * a + offset + rng.uniform(-0.001, 0.001, len(a)) if shared else train()
    b = b[rng.random(len(b)) >= 0.2]

    def window(x):
        z = np.rint(x * HZ).astype(np.int64)
        return z[(abs(z) >= 4800) & (abs(z) <= h * HZ - 4800)]

    return window(a), window(b)


def oracle():
    for seed in range(40):
        rng = np.random.default_rng(seed)
        a = np.array([-20000, -15000, -9000, -5000], np.int64)
        b = a + rng.integers(-900, 900, len(a))
        if seed == 0:
            b = a + 576
        if seed == 1:
            b = a[:0]
        keys = []
        for j in range(-3, 4):
            for k in range(-6, 7):
                errors = [
                    abs(int(y) * Q - int(x) * (Q + j) - STEP * k) for x in a for y in b
                ]
                err = [v for v in errors if v <= EPS]
                keys.append((-len(err), sum(err), abs(j), abs(k), j, k))
        for first in [True, False]:
            t = min(keys, key=lambda k: (k[0], *k[2:]) if first else k)
            assert line(a, b, 6, range(-3, 4), first) == (
                -t[0],
                t[-2],
                t[-1],
                sum(k[0] == t[0] for k in keys),
            )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    oracle()
    for first, start in [(True, 0), (False, 0), (False, 100), (False, 200)]:
        for shared in [True, False]:
            calls = [
                check(*plant(i, shared), 45, first)["status"]
                for i in range(start, start + 100)
            ]
            n = calls.count("lead")
            print(
                "First" if first else "Revised",
                start,
                "Planted" if shared else "Independent",
                n,
                calls.count("abstain"),
                flush=True,
            )
            if first:
                assert n == 9
                break
            assert n >= 90 if shared else n <= 5
