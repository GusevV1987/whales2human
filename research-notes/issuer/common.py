"""Coverage bound on every common continuous window, granting the busiest date."""

from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import product
from fractions import Fraction
import json
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contrast import D, prepare  # noqa:E402

BUSY = "2015-03-02"


def boxes(a, b, limit):
    """Ages increasing, tick units. Return (x0,x1] × (y0,y1] rectangles."""
    marks = sorted((t, k, z) for k, h in enumerate((a, b)) for t, z in h if t < limit)
    for i, (age, k, w) in enumerate(marks[:-1]):
        older, j, later = marks[i + 1]
        if k == j or w == later:
            continue
        prev = marks[i - 1][0] if i else -1
        ceiling = marks[i + 2][0] if i + 2 < len(marks) else limit
        if age > prev and ceiling > older:
            yield prev, age, older, ceiling


def collect(tables, require_prior=True):
    result = defaultdict(set)
    for day, rows, intervals in tables:
        if day == BUSY:
            continue
        starts = [t for t, k, r, g in rows]
        for p in intervals:
            if not p.hit:
                continue
            targets = [
                q
                for q in intervals
                if p is not q
                and q.voice == p.voice
                and q.cluster == p.cluster
                and q.length >= p.length
            ]
            if not targets:
                continue
            prior = {}
            for z, k, r, g in rows:
                if k != p.voice and r == p.voice[0] and g == p.cluster:
                    prior.setdefault(k is None, z)
            if require_prior:
                if len(prior) != 2:
                    continue
                cutoff = max(prior.values())
            else:
                # This alternative is only defined for a maximum age of 2 s.
                cutoff = min(x.origin for x in [p] + targets) + p.length - 2 * D

            def ages(t):
                return [
                    (t - z, k is None)
                    for z, k, r, g in rows[
                        bisect_right(starts, cutoff) : bisect_right(starts, t)
                    ]
                    if k != p.voice
                ]

            t = p.origin + p.length
            a = ages(t)
            if not a:
                continue
            found = set()
            for q in targets:
                u = q.origin + p.length
                found.update(boxes(a, ages(u), min(t, u) - cutoff))
            if found:
                result[day, len(result)] = found
    return result


def recount(regions, u, v, minimum):
    counts = Counter()
    for (d, i), group in regions.items():
        if any(lo < u <= hi and a < v <= b for lo, hi, a, b in group):
            counts[d] += 1
    return sum(x >= minimum for x in counts.values())


def sweep(regions, start, cap, minimum=5, needed=3):
    # Move the shared lead right to the smallest upper lead of any witnesses.
    # The same maximum age still covers all those witnesses.
    leads = sorted(
        {
            hi
            for group in regions.values()
            for lo, hi, a, b in group
            if hi >= start and (cap is None or a < cap)
        }
    )
    peak = 0
    threshold = None
    witness = None
    for u in leads:
        events = defaultdict(Counter)
        for key, group in regions.items():
            for lo, hi, a, b in group:
                if lo < u <= hi and (cap is None or a < cap):
                    events[a][key] += 1
                    events[b if cap is None else min(cap, b)][key] -= 1
        active = Counter()
        byday = Counter()
        edges = sorted(events)
        for i, v in enumerate(edges[:-1]):
            # The upper edge remains eligible at equality. Evaluate just above v.
            for key, delta in events[v].items():
                prev = active[key]
                active[key] += delta
                assert active[key] >= 0
                byday[key[0]] += int(active[key] > 0) - int(prev > 0)
            count = sum(t >= minimum for t in byday.values())
            if count > peak:
                peak = count
                witness = (u, Fraction(v + edges[i + 1], 2))
            if count >= needed and (threshold is None or v < threshold):
                threshold = v
    if witness:
        assert recount(regions, *witness, minimum) == peak
    return dict(other_dates=peak, dates_at_most=peak + 1, infimum_age_ticks=threshold)


def direct(a, b, h, u, v):
    if v > h:
        return False
    x = [k for z, k in a if u <= z < v]
    y = [k for z, k in b if u <= z < v]
    return len(x) == len(y) == 1 and x != y


def toy():
    rng = Random(548)
    for _ in range(150):
        cases = {}
        for key in product(range(3), range(4)):

            def marks():
                return [
                    (rng.randrange(7), rng.randrange(2))
                    for _ in range(rng.randrange(7))
                ]

            cases[key] = [(marks(), marks(), rng.randrange(1, 9)) for _ in range(3)]
        regions = {
            k: set(box for a, b, h in histories for box in boxes(a, b, h))
            for k, histories in cases.items()
        }
        for start, cap in [(0, 8), (2, 5)]:
            result = sweep(regions, start, cap, 2, 2)
            truth = {}
            for u in range(start, cap):
                for v in range(u + 1, cap + 1):
                    byday = Counter(
                        k[0]
                        for k, rows in cases.items()
                        if any(direct(a, b, h, u, v) for a, b, h in rows)
                    )
                    truth[u, v] = sum(n >= 2 for n in byday.values())
                    assert truth[u, v] == recount(regions, u, v, 2)
            assert max(truth.values()) == result["other_dates"]
            assert (
                min((v - 1 for (u, v), n in truth.items() if n >= 2), default=None)
                == result["infimum_age_ticks"]
            )
    print("300 exhaustive window sweeps passed", flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path, nargs="?")
    p.add_argument("out", type=Path, nargs="?")
    args = p.parse_args()
    toy()
    if args.root:
        assert args.out and not args.out.exists()
        result = {}
        for k, f in [("corrected", True), ("original", False)]:
            rects = collect(prepare(args.root, f)[0])
            summary = Counter(day for day, i in rects)
            assert sorted(summary.values()) == [1, 6, 6, 9, 23, 24]
            result[k] = {
                name: sweep(rects, x, y)
                for name, x, y in [
                    ("prior", D // 4, 2 * D),
                    ("recent", 0, 2 * D),
                    ("any", 0, None),
                ]
            }
            alternative = collect(prepare(args.root, f)[0], False)
            result[k]["without_history"] = {
                str(lead): sweep(alternative, lead * D // 1000, 2 * D)
                for lead in (250, 0)
            }
            print(k, sum(map(len, rects.values())), result[k], flush=True)
        with args.out.open("x") as g:
            json.dump(result, g, indent=2)
