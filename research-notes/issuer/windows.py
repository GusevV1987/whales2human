"""Isolate two opposite source labels anywhere in two histories, allowing arbitrary windows."""

from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import combinations_with_replacement, product
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contrast import prepare  # noqa:E402


def roles(a):
    counts = Counter(t for t, k in a)
    return {k for t, k in a if counts[t] == 1}


def feasible(a, b, limit):
    # sorted union of ages for non-target marks. Older starts covered by
    # the prior requirement cannot be placed in either cue window.
    union = sorted(
        (t, side, kind)
        for side, rows in enumerate((a, b))
        for t, kind in rows
        if t < limit
    )
    for i in range(len(union) - 1):
        i0, k, w = union[i]
        i1, j, z = union[i + 1]
        if k == j or w == z:
            continue
        if i and union[i - 1][0] == i0:
            continue
        if i + 2 < len(union) and union[i + 2][0] == i1:
            continue
        # [i0,i1+1) includes exactly these two. All times are integer ticks.
        return True
    return False


def exhaustive(a, b, limit):
    # Integer data admit integer edges even when windows can be real.
    for u in range(limit):
        for v in range(u + 1, limit + 1):
            left = [k for t, k in a if u <= t < v]
            r = [k for t, k in b if u <= t < v]
            if len(left) == len(r) == 1 and left != r:
                return True
    return False


def test():
    marks = list(product(range(3), [False, True]))
    lists = [z for n in range(4) for z in combinations_with_replacement(marks, n)]
    n = 0
    for a, b, h in product(lists, lists, range(4)):
        assert feasible(a, b, h) == exhaustive(a, b, h)
        n += 1
    assert feasible([(1, True)], [(1, False)], 2)
    assert not feasible([(1, True), (1, True)], [(1, False)], 2)
    assert not feasible([(1, True)], [(1, False)], 1)
    print(n, "exhaustive small checks", flush=True)


def scan(tables):
    totals = defaultdict(Counter)
    for day, rows, intervals in tables:
        result = totals[day]
        groups = defaultdict(list)
        for p in intervals:
            groups[p.voice, p.cluster].append(p)
        for (key, g), group in groups.items():
            result["starts"] += sum(p.hit for p in group)
            if len(group) < 2:
                continue
            before = {}
            for t, voice, rec, cluster in rows:
                if voice != key and rec == key[0] and cluster == g:
                    before.setdefault(voice is None, t)
            if len(before) < 2:
                continue
            threshold = max(before.values())
            marks = [
                (t, voice is None)
                for t, voice, rec, cg in rows
                if t > threshold and voice != key
            ]
            stamps = [t for t, k in marks]

            def history(t):
                # If the second source has not yet occurred no cue is possible.
                return [(t - s, k) for s, k in marks[: bisect_right(stamps, t)]]

            for p in group:
                if not p.hit:
                    continue
                t = p.origin + p.length
                a = history(t)
                if not a:
                    continue
                ra = roles(a)
                free = False
                for q in group:
                    if p is q or q.length < p.length:
                        continue
                    u = q.origin + p.length
                    b = history(u)
                    if not b:
                        continue
                    if not any((not k) in ra for k in roles(b)):
                        continue
                    free = True
                    if feasible(a, b, min(t, u) - threshold):
                        result["common"] += 1
                        break
                result["independent"] += int(free)
    assert sum(x["starts"] for x in totals.values()) == 1617
    return {
        d: {k: z[k] for k in ["starts", "independent", "common"]}
        for d, z in sorted(totals.items())
    }


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable checks")
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path, nargs="?")
    p.add_argument("report", type=Path, nargs="?")
    args = p.parse_args()
    test()
    if args.root:
        assert args.report and not args.report.exists()
        result = {
            k: scan(prepare(args.root, flag)[0])
            for k, flag in [("censor", True), ("exclude", False)]
        }
        for key, rows in result.items():
            print(
                key,
                [
                    (d, z["independent"], z["common"])
                    for d, z in rows.items()
                    if z["independent"]
                ],
            )
        with args.report.open("x") as f:
            json.dump(result, f, indent=2)
