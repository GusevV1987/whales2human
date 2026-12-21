"""Time-only feasibility scenarios for #64. No video or track data."""

import argparse
from collections import defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import pairwise
from pathlib import Path

PIN = "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"
# Plot units in seconds relative to birth. Public plot region limits include padding.
PLOTS = [(-3780, -3120), (-2280, -1680), (-480, 900), (1320, 2160), (10380, 10740)]
# First bar centers, read approximately in the journal PDF. See clock-windows-plan.md.
CENTERS = dict(
    zip(
        [*range(277, 284), *range(285, 295)],
        [
            232,
            370,
            520,
            600,
            637,
            675,
            719,
            794,
            897,
            996,
            1121,
            1241,
            1400,
            1525,
            1569,
            1706,
            1836,
        ],
        strict=True,
    )
)
SECOND = 1_000_000_000


def load(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Wrong annotation release")
    files = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            k = int(row["Recording"].removeprefix("CETI23-"))
            files[k].append(round(Decimal(row["TfS"]) * SECOND))
    if set(files) != set(CENTERS):
        raise ValueError("Unexpected file ids")
    return {k: sorted(files[k]) for k in sorted(files)}


def candidates(times):
    return [
        t
        for i, t in enumerate(times)
        if t >= 10 * SECOND and (i == 0 or t - times[i - 1] >= 10 * SECOND)
    ]


def isolated(onsets):
    return [
        t
        for i, t in enumerate(onsets)
        if (i == 0 or t - onsets[i - 1] >= 20 * SECOND)
        and (i + 1 == len(onsets) or onsets[i + 1] - t >= 20 * SECOND)
    ]


def thin(onsets):
    # Earliest finish maximizes the count of equal-length non-overlapping intervals.
    kept = []
    for t in onsets:
        if not kept or t - kept[-1] >= 20 * SECOND:
            kept.append(t)
    return kept


def offset(k, first, substitute=False):
    if substitute and k == 294:
        # Sensitivity only. Assume Table S1's last start, 15:29:00, means 294.
        return (3 * 3600 + 43 * 60 + 15) * SECOND
    return round(SECOND * 60 * (CENTERS[k] - 552.18527225) / 6.21887010) - first


def bounds(events, limit, trim, regions=PLOTS):
    intervals = [
        (round((a + trim) * SECOND), round((b - trim) * SECOND))
        for a, b in regions
        if b - a >= 2 * trim
    ]
    limit *= SECOND
    points = {-limit, limit}
    for t in events:
        for a, b in intervals:
            for boundary in (a - t, b - t):
                if -limit <= boundary <= limit:
                    points.add(boundary)
    probes = [2 * x for x in points] + [x + y for x, y in pairwise(sorted(points))]
    # Doubled offsets hit all boundary points and each open segment exactly.
    scenarios = []
    for delta in probes:
        inside = [
            t
            for t in events
            if any(2 * a <= 2 * t + delta <= 2 * b for a, b in intervals)
        ]
        scenarios.append((len(inside), len(thin(inside))))
    return tuple((min(x), max(x)) for x in zip(*scenarios))


def report(files):
    by_file = {k: candidates(ts) for k, ts in files.items()}
    print(
        "Files",
        len(files),
        "starts",
        sum(map(len, files.values())),
        "candidates",
        sum(map(len, by_file.values())),
        "277-283",
        sum(len(v) for k, v in by_file.items() if k <= 283),
        "isolated",
        sum(len(isolated(v)) for v in by_file.values()),
    )
    print("Scenarios give ranges of possible counts over independent file shifts.")
    print(
        "Trim s | Shift ±s | All | Greedy relaxed | Isolated | Isolated if Table S1 for 294"
    )
    for trim in (0, 20):
        for limit in (0, 30, 60, 120):
            stats = []
            for k, events in by_file.items():
                first = files[k][0]

                def align(v, table=False):
                    return [t + offset(k, first, table) for t in v]

                basic, greedy = bounds(align(events), limit, trim)
                alone = bounds(align(isolated(events)), limit, trim)[0]
                alt = bounds(align(isolated(events), True), limit, trim)[0]
                stats.append([basic, greedy, alone, alt])
                if trim == 0 and limit == 120 and basic[1]:
                    print(
                        "  recording",
                        k,
                        "candidates",
                        len(events),
                        "isolated",
                        len(isolated(events)),
                        "max all, relaxed, isolated",
                        basic[1],
                        greedy[1],
                        alone[1],
                    )
            print(
                trim,
                limit,
                *[
                    (sum(i[0] for i in row), sum(i[1] for i in row))
                    for row in zip(*stats)
                ],
            )


def selftest():
    unit = SECOND
    assert candidates([0, 10 * unit, 20 * unit, 21 * unit]) == [10 * unit, 20 * unit]
    assert candidates([10 * unit]) == [10 * unit]
    assert isolated([0, 11 * unit, 31 * unit]) == [31 * unit]
    assert thin([0, 11 * unit, 31 * unit]) == [0, 31 * unit]
    assert bounds([0, 15 * unit, 900 * unit], 0, 0) == ((3, 3), (2, 2))
    assert bounds([-481 * unit, 899 * unit], 2, 0) == ((1, 2), (1, 2))
    assert bounds([], 120, 20) == ((0, 0), (0, 0))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", type=Path)
    selftest()
    report(load(p.parse_args().csv))
