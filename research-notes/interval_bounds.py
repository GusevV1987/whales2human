"""Infer sharp end constraints without reading any gaps. See interval-plan.md."""

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

S05 = "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"
NS = 10**9
STRIPPED = "01706355f71cb8d614d0511da59c293d20ad762ddb84e0a1b4429aa78df660d4"


@dataclass(frozen=True)
class Entry:
    row: int
    t: int
    k: int


@dataclass
class Interval:
    low: int = 0
    high: int | None = None


def strip(src, dest):
    if sha256(src.read_bytes()).hexdigest() != S05:
        raise ValueError("Expected pinned S05")
    with src.open(encoding="utf-8-sig") as stream, dest.open("x", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(("row", "recording", "start_ns", "rank"))
        for i, row in enumerate(csv.DictReader(stream), 2):
            w.writerow(
                [
                    i,
                    row["Recording"],
                    round(Decimal(row["TfS"]) * NS),
                    int(row["SegmentWhale"]),
                ]
            )


def read(src):
    if sha256(src.read_bytes()).hexdigest() != STRIPPED:
        raise ValueError("Wrong stripped table")
    result = defaultdict(list)
    with src.open() as f:
        for d in csv.DictReader(f):
            result[d["recording"]].append(
                Entry(int(d["row"]), int(d["start_ns"]), int(d["rank"]))
            )
    return {k: sorted(v, key=lambda r: (r.t, r.row)) for k, v in result.items()}


def solve(records):
    """The stack stores possible witnesses, whether still active or not."""
    stack = []
    limits = {}
    parent = {}
    flaws = Counter()
    for r in records:
        limits[r.row] = Interval()
        if r.k < 1:
            flaws["nonpositive"] += 1
        while stack and stack[-1].k >= r.k:
            old = stack.pop()
            here = limits[old.row]
            here.high = r.t - old.t
            if here.low >= here.high:
                flaws["contradiction"] += 1
        if r.k > 1:
            if not stack or stack[-1].k != r.k - 1:
                flaws["missing witness"] += 1
            else:
                w = stack[-1]
                parent[r.row] = w.row
                limits[w.row].low = r.t - w.t
        stack.append(r)
    return limits, parent, flaws


def summarize(intervals):
    cells = list(intervals)
    widths = sorted(d.high - d.low for d in cells if d.high is not None)
    return dict(
        n=len(cells),
        finite=len(widths),
        positive=sum(r.low > 0 for r in cells),
        short=sum(r.high is not None and r.high <= NS for r in cells),
        long=sum(r.low >= NS for r in cells),
        **{
            f"width_at_most_{v}ms": sum(w <= v * 10**6 for w in widths)
            for v in (10, 100, 500)
        },
    )


def collect(files):
    bounds = {}
    parents = {}
    for name, rows in files.items():
        here, links, errors = solve(rows)
        if errors:
            raise ValueError((name, errors))
        bounds.update(here)
        parents.update(links)
    return bounds, parents


def write(bounds, dest):
    with dest.open("x", newline="") as stream:
        w = csv.writer(stream, lineterminator="\n")
        w.writerow(("row", "lower_ns", "upper_ns"))
        for i, b in sorted(bounds.items()):
            w.writerow((i, b.low, b.high))
    return sha256(dest.read_bytes()).hexdigest()


def tests():
    seq = [
        Entry(i, t, k)
        for i, (t, k) in enumerate([(0, 1), (0, 2), (2, 3), (4, 2), (5, 1)])
    ]
    b, p, e = solve(seq)
    assert (
        not e
        and b[0] == Interval(4, 5)
        and b[1] == Interval(2, 4)
        and p == {1: 0, 2: 1, 3: 0}
    )
    assert solve([Entry(0, 0, 1), Entry(1, 0, 1)])[2]
    assert solve([Entry(0, 0, 1), Entry(1, 2, 3)])[2]
    assert solve([Entry(0, 0, 1), Entry(1, 2, 2), Entry(2, 2, 1)])[2]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--strip", type=Path, help="first make a projection without interval data"
    )
    ap.add_argument("projection", type=Path)
    ap.add_argument("bounds", type=Path)
    args = ap.parse_args()
    tests()
    if args.strip:
        strip(args.strip, args.projection)
    files = read(args.projection)
    bounds, parents = collect(files)
    print("Bounds only SHA-256", write(bounds, args.bounds))
    print(
        "Files", len(files), "witness links", len(parents), summarize(bounds.values())
    )
    for name, items in files.items():
        print(name, summarize(bounds[r.row] for r in items))
    for mode in ("reverse_ties", "shift_labels"):
        failures = []
        for rec, entries in files.items():
            if mode == "reverse_ties":
                altered = sorted(entries, key=lambda x: (x.t, -x.row))
            else:
                altered = [
                    Entry(r.row, r.t, entries[i - 1].k) for i, r in enumerate(entries)
                ]
            if solve(altered)[2]:
                failures.append(rec)
        print(mode, "infeasible", len(failures), "of", len(files))
