"""Public supplement 11. Reproduce the two-gap test before examining any new restriction."""

from argparse import ArgumentParser
from bisect import bisect_right
from collections import defaultdict, Counter
from dataclasses import dataclass, field
from datetime import time
from hashlib import sha256
from itertools import pairwise
from math import sin, tau, isfinite
from pathlib import Path
from statistics import mean, pstdev, stdev

from openpyxl import load_workbook

PIN = "c9c05d45a5942838c5317c60002eb5a9da7392ccb6b1b793a41e412d2c286fd2"
EXPECTED = {"20240308": 188, "20240328": 373, "20240409": 634, "20240415": 126, "20240424": 575}


@dataclass
class Block:
    header: int
    file: str
    reference: float
    times: list = field(default_factory=list)


@dataclass
class Group:
    row: int
    file: str
    given: float
    variance: float
    measurements: list = field(default_factory=list)

    def suspect(self):
        return (
            abs(self.given - mean(self.measurements)) > 1e-6
            or abs(self.variance - pstdev(self.measurements) ** 2) > 1e-6
        )


def read(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Use the pinned unmodified XLSX")
    book = load_workbook(path, read_only=True, data_only=True, keep_links=False)
    groups = []
    for n, row in enumerate(book["IPI"].iter_rows(min_row=2, max_col=9, values_only=True), 2):
        if row[3] is None:
            continue
        if row[3] == 1:
            groups.append(Group(n, row[0], row[6], row[8]))
            identity = row[0], row[2]
        r = groups[-1]
        assert identity == (row[0], row[2]) and row[3] == len(r.measurements) + 1
        assert isfinite(row[5])
        r.measurements.append(row[5])
    tracks = defaultdict(list)
    for n, row in enumerate(book["ICI"].iter_rows(min_row=2, max_col=9, values_only=True), 2):
        if row[5] is not None:
            span = row[1]
            seconds = (
                span.minute * 60 + span.second if isinstance(span, time) and not span.hour else None
            )
            key = (row[2].strftime("%Y%m%d") if row[2] else None, row[0], seconds, row[3], row[4])
            current = Block(n, row[0], row[5])
            tracks[key].append(current)
        if row[7] is not None:
            t = round(1e6 * row[7])
            assert not current.times or t > current.times[-1]
            current.times.append(t)
    book.close()
    assert sum(len(x.times) for block in tracks.values() for x in block) == 5157
    assert len(groups) == 75
    return groups, tracks


def period(v):
    if len(v) != 4:
        return None
    low, p, high = sorted(t - s for s, t in pairwise(v))
    if 250000 <= low and high <= 1400000 and 4 * p <= 5 * low and 5 * high <= 6 * p:
        return p


def partner(t, history, others):
    candidates = []
    for a in others:
        j = bisect_right(a.times, t + 20000)
        prior = a.times[max(0, j - 4) : j]
        q = period(prior)
        if not q or not 5000 <= t - prior[-1] <= q:
            continue
        offsets = sorted(s - r for s in prior for r in history)
        if min(map(abs, offsets)) <= 2000 or any(
            y - x <= 5000 for x, y in zip(offsets, offsets[2:])
        ):
            continue
        candidates.append((prior[-1], q, a))
    if not candidates:
        return None
    last = max(v[0] for v in candidates)
    options = [v for v in candidates if v[0] == last]
    return options[0] if len(options) == 1 else None


def issues(tracks):
    counts = defaultdict(Counter)
    cases = []
    for key, blocks in tracks.items():
        day = key[0]
        for b in blocks:
            xs = b.times
            others = [u for u in blocks if u.header != b.header]
            reserved = -1
            for i, t in enumerate(xs):
                flow = counts[day]
                flow["clicks"] += 1
                if not all(key):
                    flow["incomplete"] += 1
                    continue
                if t + 3000000 > key[2] * 1000000:
                    flow["edge"] += 1
                    continue
                recent = xs[max(0, i - 3) : i + 1]
                center = period(recent)
                if not center or (i + 1 < len(xs) and xs[i + 1] <= t + 20000):
                    flow["history"] += 1
                    continue
                choice = partner(t, recent, others)
                if not choice:
                    flow["partner"] += 1
                    continue
                finish, q, a = choice
                last = t - xs[i - 1]
                shift = 10000 * sin(tau * (t + last - finish) / q)
                keep = i != reserved
                if keep:
                    reserved = i + 1
                case = dict(day=day, a=a, b=b, keep=keep, score=None)
                cases.append(case)
                if i + 2 >= len(xs):
                    flow["missing"] += 1
                    continue
                y, z = xs[i + 1] - t, xs[i + 2] - xs[i + 1]
                if min(y, z) < 150000 or max(y, z) > 1500000:
                    flow["outside"] += 1
                    continue
                if any(
                    abs(s - r) <= 2000 for f in others for s in f.times for r in xs[i + 1 : i + 3]
                ):
                    flow["disputed"] += 1
                    continue
                flow["scored"] += 1
                case["score"] = (
                    (abs(y - last) + abs(z - last)) / 2000,
                    (abs(y - last - shift) + abs(z - last + shift)) / 2000,
                    abs(y + z - 2 * center) / 2000,
                )
    for day in sorted(counts):
        print(day, dict(counts[day]))
    assert {d: r["scored"] for d, r in counts.items() if r["scored"]} == EXPECTED
    return cases


def match(block, groups, mode):
    pairs = []
    for g in groups:
        if g.file != block.file:
            continue
        avg = mean(g.measurements) if mode == "recompute" else g.given
        if abs(avg - block.reference) <= 0.010000001:
            pairs.append((g, avg))
    if len(pairs) != 1:
        return None
    g, avg = pairs[0]
    if mode == "clean" and g.suspect():
        return None
    sd = (stdev if mode == "sample" else pstdev)(g.measurements)
    if not isfinite(sd) or sd < 0:
        return None
    return g.row, avg, sd


def check(cases, groups, mode):
    keep = []
    bad = Counter()
    for v in cases:
        if mode in ("skip", "both") and not v["keep"]:
            continue
        if mode not in ("all", "skip"):
            a, b = (match(v[k], groups, mode) for k in ("a", "b"))
            if not a or not b or a[0] == b[0]:
                bad["unmatched"] += 1
                continue
            if abs(a[1] - b[1]) <= a[2] + b[2]:
                bad["separation"] += 1
                continue
        keep.append(v)
    print(mode, len(keep), dict(bad))
    for month in ("202403", "202404"):
        days = []
        for day in EXPECTED:
            if not day.startswith(month):
                continue
            selected = [q for q in keep if q["day"] == day]
            scored = [q["score"] for q in selected if q["score"] is not None]
            avgs = [mean(column) for column in zip(*scored)]
            print(" ", day, len(selected), len(scored), *[round(r, 6) for r in avgs])
            if scored:
                days.append((len(scored), *avgs))
        if not days:
            continue
        n, x, y, z = zip(*days)
        print(
            month,
            sum(n),
            "date averages",
            *[round(mean(r), 6) for r in (x, y, z)],
            "saved",
            round(mean(x) - mean(y), 6),
        )
        if mode == "all":
            reference = (
                (43.095185, 43.657364, 44.978800) if month == "202403" else (42.039, 42.937, 44.150)
            )
            assert all(abs(mean(r) - a) < 0.0006 for r, a in zip((x, y, z), reference, strict=True))
        if month == "202404" and mode in ("skip", "width"):
            verdict = (
                "insufficient"
                if len(days) < 3 or min(n) < 20
                else (
                    "candidate"
                    if mean(x) - mean(y) >= 0.5 and all(p > q for p, q in zip(x, y))
                    else "retire"
                )
            )
            print(" April", mode, verdict)


def main(path):
    if not __debug__:
        raise ValueError("Enable assertions")
    groups, tracks = read(path)
    print("IPI sequences and observations", len(groups), sum(len(g.measurements) for g in groups))
    for mode in ("width", "sample", "clean", "recompute"):
        seen = [match(v, groups, mode) for seq in tracks.values() for v in seq]
        suspect = {g.row for g in groups if g.suspect()}
        print(
            "ICI blocks and unique matches",
            mode,
            len(seen),
            sum(z is not None for z in seen),
            "matched suspect groups",
            sum(z is not None and z[0] in suspect for z in seen),
        )
    cases = issues(tracks)
    check(cases, groups, "all")
    print("G differences", [g.row for g in groups if abs(g.given - mean(g.measurements)) > 1e-6])
    print(
        "I differences",
        [g.row for g in groups if abs(g.variance - pstdev(g.measurements) ** 2) > 1e-6],
    )
    for mode in ("skip", "width", "both", "sample", "clean", "recompute"):
        check(cases, groups, mode)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("supplement", type=Path)
    main(p.parse_args().supplement)
