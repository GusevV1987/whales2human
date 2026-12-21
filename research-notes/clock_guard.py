"""Use the revised R1/R2 timing screens. R3 forbids scoring behavior from these estimates."""

from fractions import Fraction as F
from itertools import pairwise
from collections import Counter
from pathlib import Path
import argparse
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clock_windows import load, offset, SECOND
from clock_clips import page_windows
from clock_events import EARLY, SHADE, X_ALT, event_times, available

# One tick here is one third of a nanosecond. Thus the two travel-time approximations
# are represented exactly when deciding whether an endpoint qualifies.
SEC = 3 * SECOND
UNCERTAINTIES = (F(0), F(2, 3), F(5, 3), F(2))
RADII = (0, 30, 60, 120, 180, 300)


def place(files, mode="bar"):
    byfile = {}
    for k, times in files.items():
        start = offset(k, times[0])
        if k in EARLY:
            if mode == "edge":
                start = round(((X_ALT[k] - 552) / 6.22 - 0.5) * 60 * SECOND)
            if mode == "shade":
                start = SHADE[k] * SECOND
        if mode == "last" and k == 294:
            start = offset(k, times[0], True)
        byfile[k] = [
            3 * (b + start) for a, b in pairwise(times) if b - a >= 10 * SECOND
        ]
    return byfile


def screen(xs, margin):
    return [
        x
        for i, x in enumerate(xs)
        if (not i or x - xs[i - 1] >= margin)
        and (i + 1 == len(xs) or xs[i + 1] - x >= margin)
    ]


def windows(labels, margin, widen=0, exclude=()):
    # Clip windows are evaluated separately; include any admissible center once.
    clips = [(int(a * SEC), int(b * SEC)) for a, b in labels]
    open_parts = [
        (a + margin - widen * SEC, b - margin + widen * SEC)
        for a, b in clips
        if a + margin - widen * SEC <= b - margin + widen * SEC
    ]
    if not exclude:
        return open_parts
    parts = available([(F(a, SEC), F(b, SEC)) for a, b in open_parts], 0, exclude)
    return [(int(a * SEC), int(b * SEC)) for a, b in parts]


def sweep(xs, clips, radii, spacing=0):
    """Count over all constant-membership regions, including exact endpoints.

    Each shift interval contributes a start and a stop for its onset. Use a
    reference count to avoid double counting a start visible on two clips.
    With spacing > 0 greedily select the maximum separated subset.
    """
    ends = {}
    largest = max(radii) * SEC

    def new(x):
        return ends.setdefault(x, ([], []))

    for t in xs:
        for a, b in clips:
            lo = max(a - t, -largest)
            hi = min(b - t, largest)
            if lo <= hi:
                new(lo)[0].append(t)
                new(hi)[1].append(t)
    for r in radii:
        new(-SEC * r)
        new(SEC * r)
    counts = Counter()
    values = {r: [] for r in radii}

    def total():
        if not spacing:
            return len(counts)
        k = 0
        last = None
        for t in sorted(counts):
            if last is None or t - last >= spacing:
                k += 1
                last = t
        return k

    for x in sorted(ends):
        add, remove = ends[x]
        counts.update(add)
        # Closed intervals include both endpoints.
        on = total()
        counts.subtract(remove)
        for t in remove:
            if counts.get(t) == 0:
                del counts[t]
        after = total()
        for r in radii:
            if abs(x) <= r * SEC:
                values[r].append(on)
            if -r * SEC <= x < r * SEC:
                values[r].append(after)
    assert not counts
    return {r: (min(v), max(v)) for r, v in values.items()}


def count(byfile, labels, u, widen=0, excluded=(), radius=RADII):
    margin = int((20 + 2 * u) * SEC)
    clips = windows(labels, margin, widen, excluded)
    kept = {k: screen(xs, margin) for k, xs in byfile.items()}
    isolated = {k: sweep(ts, clips, radius) for k, ts in kept.items()}
    loose = {k: sweep(ts, clips, radius, margin) for k, ts in byfile.items()}
    all_kept = sorted(t for ts in kept.values() for t in ts)
    assert len(all_kept) == len(set(all_kept))
    common = sweep(all_kept, clips, radius)
    out = {}
    for r in radius:
        maxima = {k: v[r][1] for k, v in isolated.items() if v[r][1]}
        low = sum(v[r][0] for v in isolated.values())
        high = sum(maxima.values())
        relaxed = sum(q[r][1] for q in loose.values())
        assert low <= common[r][0] <= common[r][1] <= high <= relaxed
        out[r] = (
            low,
            high,
            *common[r],
            high - maxima.get(279, 0),
            relaxed,
            relaxed - loose[279][r][1],
            maxima,
        )
    return len(all_kept), out


def report(files, labels, identifiers, exclusions):
    byfile = place(files)
    print(
        "R1 candidates",
        sum(map(len, byfile.values())),
        "277–283",
        sum(len(v) for k, v in byfile.items() if k <= 283),
    )
    print(
        "Scenario U isolated radius | per-file low, high | common low, high | max without 279 | relaxed max, relaxed max without 279 | file contributions"
    )
    for name, view, clips, widen, x in [
        ("published", byfile, labels, 0, ()),
        ("wide", byfile, labels, 12, ()),
        ("id_duration", byfile, identifiers, 0, ()),
        ("events", byfile, labels, 0, exclusions),
        ("edge", place(files, "edge"), labels, 0, ()),
        ("shade", place(files, "shade"), labels, 0, ()),
        ("last", place(files, "last"), labels, 0, ()),
    ]:
        prev = None
        for u in UNCERTAINTIES:
            n, out = count(view, clips, u, widen, x)
            if prev is not None:
                for r in out:
                    assert all(a <= b for a, b in zip(out[r][:7], prev[r][:7]))
            prev = out
            for r, row in out.items():
                print(name, str(u), n, r, *row[:7], row[-1] if r == 120 else "")


def selftest():
    assert place({279: [11 * SECOND, 13 * SECOND]})[279] == []
    assert screen([0, 1, 21, 41], 20) == [21, 41]
    assert sweep([0, 10], [(0, 10), (2, 10)], (0,)) == {0: (2, 2)}
    assert sweep([0, 10 * SEC], [(0, 10 * SEC)], (1,), 11 * SEC) == {1: (1, 1)}
    assert sweep([0], [(-1, -1), (1, 1)], (1,)) == {1: (0, 1)}
    assert sweep([], [], (0, 1)) == {0: (0, 0), 1: (0, 0)}
    assert windows([(F(0), F(48))], 24 * SEC) == [(24 * SEC, 24 * SEC)]


if __name__ == "__main__":
    selftest()
    ap = argparse.ArgumentParser(description=__doc__)
    for k in ("csv", "html", "docx"):
        ap.add_argument(k, type=Path)
    args = ap.parse_args()
    report(load(args.csv), *page_windows(args.html), set.union(*event_times(args.docx)))
