"""How much could loud-peak selection change apparent turn taking?"""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from itertools import pairwise, product
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from turns import T, RADIUS, KEY  # noqa:E402


def switches(word):
    return sum(x != y for x, y in pairwise(word))


def choices(events, h, r, n):
    # This reduction depends on windows being disjoint AND potential
    # hidden marks on the same chain being far enough apart. Check both.
    if any(b - a <= 2 * r for (a, _), (b, _) in pairwise(events)):
        raise ValueError("Overlapping possible hidden windows")
    groups = [[t for t, j in events if j == k] for k in (0, 1)]
    if any(b - a < h + 2 * r for group in groups for a, b in pairwise(group)):
        raise ValueError("Coupled hidden choices require a different solver")
    options = []
    for t, j in events:
        batch = [((j,), None)]
        for sign in (-1, 1):
            for k in range(1, r + 1):
                trial = t + sign * k
                if 0 <= trial < n and all(abs(u - trial) >= h for u in groups[1 - j]):
                    batch.append(((1 - j, j) if sign < 0 else (j, 1 - j), (trial, 1 - j)))
                    break
        options.append(batch)
    return options


def hidden(events, h, r=RADIUS, n=T):
    if any(b - a < h for j in (0, 1) for a, b in pairwise(t for t, k in events if k == j)):
        return {"valid": False}
    opts = choices(events, h, r, n)
    states = {(None, 0, 0): []}
    for choices_i in opts:
        updated = {}
        for word, pulse in choices_i:
            for (prev, k, s), history in states.items():
                score = s + switches(word) + int(prev is not None and prev != word[0])
                candidate = history + ([pulse] if pulse else [])
                updated.setdefault((word[-1], k + int(bool(pulse)), score), candidate)
        states = updated
    table = {}
    for (prev, k, s), path in states.items():
        restored = sorted(events + path)
        for j in (0, 1):
            assert all(b - a >= h for a, b in pairwise(t for t, i in restored if i == j))
        assert s == switches([j for _, j in restored]) and len(path) == k
        table.setdefault(k, []).append((s, path))
    bounds = {k: [min(v)[0], max(v)[0]] for k, v in table.items()}
    vals = [
        (Fraction(s, len(events) + k - 1), k, s, path) for k, pairs in table.items() for s, path in pairs
    ]

    def show(record):
        q, k, s, p = record
        return dict(fraction=str(q), insertions=k, switches=s, extra=p)

    return dict(valid=True, lower=show(min(vals)), upper=show(max(vals)), counts=bounds)


def compete(visible, shift, mode, r, n):
    line = sorted(((t + j * shift) % n, j, p) for t, j, p in visible)
    result = []
    for t, j, p in line:
        erase = False
        for x, k, q in line:
            if min((t - x) % n, (x - t) % n) > r:
                continue
            if q > p if mode == "rms" or k == j else k == mode:
                erase = True
                break
        if not erase:
            result.append(j)
    if not result:
        return None
    return Fraction(switches(result + result[:1]), len(result))


def circular(visible, mode, r=RADIUS, n=T, brute=False):
    a, b = ([t for t, p, _ in visible if p == j] for j in (0, 1))
    # No actual same-source collision crosses either seam.
    for seq in (a, b):
        assert all(v - u > r for u, v in pairwise(seq + [seq[0] + n]) if v > u)
        assert n + seq[0] - seq[-1] > r
    ref = compete(visible, 0, mode, r, n)
    knots = {0, n}
    for x, y in product(a, b):
        knots.update([(x - y + e) % n for e in (-r, 0, 1, r + 1)])
    dist = Counter()
    for left, right in pairwise(range(n + 1) if brute else sorted(knots)):
        val = compete(visible, left, mode, r, n)
        dist[val] += right - left
    assert None not in dist and sum(dist.values()) == n
    return dict(
        observed=str(ref),
        count=sum(q for value, q in dist.items() if value >= ref),
        smallest=str(min(dist)),
        largest=str(max(dist)),
        distribution={str(f): v for f, v in dist.items()},
    )


def test():
    for j in range(5):
        example = [(0, 0, 1.0), (7, 1, 9.0), (13, 0, 3.0), (18, 1, 1.0), (24 + j, 0, 9.0)]
        for mode in ("rms", 0, 1):
            assert circular(example, mode, 2, 37, True) == circular(example, mode, 2, 37, False)
    events = [(2, 0), (10, 1), (17, 0), (27, 1), (36, 0)]
    for h in (5, 7, 9, 11):
        ref = {}
        for moves in product(range(-2, 3), repeat=len(events)):
            extra = [(t + dt, 1 - j) for (t, j), dt in zip(events, moves) if dt]
            trial = sorted(events + extra)
            if any(t < 0 or t >= 39 for t, j in trial):
                continue
            if any(v - u < h for j in (0, 1) for u, v in pairwise(t for t, i in trial if i == j)):
                continue
            q = switches([j for t, j in trial])
            ref.setdefault(len(extra), []).append(q)
        ans = hidden(events, h, 2, 39)
        assert ans["counts"] == {k: [min(v), max(v)] for k, v in ref.items()}
    print("Masking fixtures passed", file=sys.stderr)


def run(code, wav):
    if sha256((code / "bombyx.py").read_bytes()).hexdigest() != KEY:
        raise ValueError("Use the published BOMBYX detector")
    if not __debug__:
        raise ValueError("Enable assertions")
    sys.path.insert(0, str(code))
    import bombyx as b

    x = b.read(wav, b.DIGEST[1], 61)
    _, levels = b.signal(x)
    groups = b.split(b.peaks(x, b.level(x)), b.PAIR)
    result = []
    for lo in (T, 2 * T):
        data = sorted(
            (r.t - lo, j, float(levels[0, r.t]))
            for j, g in enumerate(groups)
            for r in g
            if lo <= r.t < lo + T
        )
        ans = {str(mode): circular(data, mode) for mode in ("rms", 0, 1)}
        for h in (150, 250, 400):
            ans[str(h)] = hidden([(t, j) for t, j, p in data], h * 50)
        result.append(ans)
    return result


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Enable assertions")
    p = ArgumentParser(description=__doc__)
    p.add_argument("code", type=Path, nargs="?")
    p.add_argument("wav", type=Path, nargs="?")
    args = p.parse_args()
    test()
    if args.code:
        print(json.dumps(run(**vars(args)), indent=2))
