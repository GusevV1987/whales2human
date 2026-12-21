"""Separate cross-check against NOAA mark times. Never changes a forecast.

Read one output of PR 279 and its UTC-only table. Times are integer 1/12 microseconds.
"""

import argparse
from bisect import bisect_left
from collections import defaultdict, Counter
import csv
from datetime import datetime
from pathlib import Path
import json
from statistics import mean
import hashlib
import re

SEC = 12_000_000
SAMPLE = 125
MS = 12_000
SHIFTS = [0] + [x * MS for x in range(-500, 501, 25) if x]
MARK_HASH = "a31cbe6ca49e4c006ab5fb6c075011ed2837079dafc7eb487502c7db69dea305"


def clock(name):
    if re.fullmatch(r"DASBR[0-9]+_[0-9]{8}_[0-9]{6}\.flac", name):
        return datetime.strptime(name.split("_", 1)[1], "%Y%m%d_%H%M%S.flac")
    if re.fullmatch(r"[0-9]+\.[0-9]{12}\.flac", name):
        return datetime.strptime(name.split(".")[1], "%y%m%d%H%M%S")
    return datetime.strptime(name, "SM3-3_0_1_%Y%m%d_%H%M%S.flac")


def different(points, marks, tol, delta):
    """Earliest available mark inside each ordered interval is optimal."""
    n = 0
    for x in sorted(points):
        n = bisect_left(marks, x - tol - delta, n)
        if n == len(marks) or marks[n] > x + tol - delta:
            return False
        n += 1
    return True


def intervals(p):
    if hashlib.sha256(p.read_bytes()).hexdigest() not in (
        MARK_HASH,
        "1d22d45044d95b3cf334e5584bfb607640ccf39e5ac19ab01bbbd565f11111b3",
    ):
        raise ValueError("Timing table")
    observed = defaultdict(set)
    with p.open() as f:
        for r in csv.DictReader(f):
            observed[int(r["drift"])].add(datetime.fromisoformat(r["utc"]))
    return observed


def evaluate(path, observed, tol):
    denominator = Counter()
    counts = defaultdict(Counter)
    by_group = defaultdict(lambda: defaultdict(list))
    for line in path.read_text().splitlines():
        clip = json.loads(line)
        name = clip["name"]
        start = clock(name)
        cutoff = clip["frames"] * SEC // clip["hz"]
        checks = clip["alignment"]
        later = []
        if checks["ok"]:
            for at in observed[clip["drift"]]:
                elapsed = at - start
                origin = 12 * (
                    (elapsed.days * 86400 + elapsed.seconds) * 1000000
                    + elapsed.microseconds
                )
                if 60 * SEC <= origin and origin * clip["hz"] < clip["frames"] * SEC:
                    later.append(origin + MS * checks["offset"])
            later.sort()
        subsets = defaultdict(list)
        ends = set()
        for row in clip["original"]["rows"]:
            if row["status"] != "scored":
                continue
            b = row["time"]
            y = row["target"]
            ends.update([b, y])
            subsets["anchor"].append((b,))
            subsets["target"].append((y,))
            subsets["both"].append((b, y))
            if row["A"]:
                subsets["three"].append((row["A_marks"][-1], b, y))
                subsets["ten"].append(tuple(row["A_marks"] + row["B_marks"] + [y]))
        subsets["distinct"] = sorted((t,) for t in ends)
        for group, locations in subsets.items():
            for loc in locations:
                denominator[group] += 1
                counts[group]["total"] += 1
                if not checks["ok"]:
                    counts[group]["clock"] += 1
                    continue
                at = [t * SAMPLE for t in loc]
                if min(at) < 60 * SEC + 600 * MS or max(at) > cutoff - 600 * MS:
                    counts[group]["edge"] += 1
                    continue
                result = [int(different(at, later, tol * MS, s)) for s in SHIFTS]
                by_group[group][clip["date"]].append(result)
    for group in denominator:
        dates = by_group[group]
        totals = counts[group]
        totals["n"] = n = sum(map(len, dates.values()))
        if not n:
            continue
        assert n + totals["clock"] + totals["edge"] == totals["total"]
        totals["days"] = len(dates)
        allvalues = [x for values in dates.values() for x in values]
        direct = [sum(v) for v in zip(*allvalues)]
        mac = [
            mean(mean(y[j] for y in v) for v in dates.values())
            for j in range(len(SHIFTS))
        ]
        totals.update(
            hit=direct[0],
            shift_mean=mean(direct[1:]),
            shift_max=max(direct[1:]),
            equal_day=mac[0],
            equal_day_shift=mean(mac[1:]),
            equal_day_max=max(mac[1:]),
        )
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", type=Path)
    parser.add_argument("times", type=Path)
    cfg = parser.parse_args()
    assert different([2, 3], [1, 2], 1, 0)
    assert not different([2, 3], [2], 1, 0)
    assert different([2, 3], [6, 7], 0, -4)
    assert SAMPLE * 96 == MS and len(SHIFTS) == 41
    obs = intervals(cfg.times)
    print(
        json.dumps({tol: evaluate(cfg.cases, obs, tol) for tol in (2, 5, 10)}, indent=2)
    )
