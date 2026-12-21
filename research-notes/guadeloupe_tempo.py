"""A post-score comparison to the last gap and a calibration-only period."""

from collections import defaultdict
from pathlib import Path
from statistics import median, mean
import argparse
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guadeloupe_report as report
from guadeloupe import MS, RATE


def trials(data, twice_typical):
    scores = []
    cut = 0
    for row in data:
        events = row["short"]["echoes"]
        for item in row["short"]["same"]:
            time = item["t"]
            p = item["period"]
            lag = item["lag"]
            centers = [2 * p, 2 * (time - item["marks"][-2]), twice_typical]
            low = min(centers) * 5 - p
            high = max(centers) * 5 + p
            if time * 10 + high + 10 * 60 * MS > 600 * RATE or low <= 10 * 60 * MS:
                cut += 1
                continue
            # Centers in half samples, window half width P/10 for all three.
            later = [
                s - time
                for s, _, d, _ in events
                if s > time + 60 * MS and abs(d - lag) <= MS
            ]
            tests = []
            for marks in (later, later[:1]):
                tests.append(
                    [int(any(abs(10 * m - 5 * t) <= p for m in marks)) for t in centers]
                )
            assert tests[0][0] == item["hits"][1]
            scores.append((row["index"], item["disjoint"], *tests))
    return scores, cut


def stats(entries, first=False):
    groups = defaultdict(list)
    for i, _, raw, early in entries:
        groups[i].append(early if first else raw)
    if not groups:
        return {"histories": 0, "minutes": 0}
    dates = [r for rows in groups.values() for r in rows]
    rate = [
        mean(mean(r[j] for r in rows) for rows in groups.values()) for j in range(3)
    ]
    return dict(
        histories=len(entries),
        minutes=len(groups),
        hits=list(map(sum, zip(*dates))),
        rate=rate,
        mean_difference=[rate[0] - rate[j] for j in (1, 2)],
        disagreements=[
            [sum(r[0] > r[j] for r in dates), sum(r[0] < r[j] for r in dates)]
            for j in (1, 2)
        ],
        center_misses=len(entries) - sum(x[0] for x in dates),
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("known", type=Path)
    ap.add_argument("reserved", type=Path)
    cfg = ap.parse_args()
    pilot = report.table(cfg.known, report.CAL)
    report.calibrate(pilot)
    base = median(2 * x["period"] for r in pilot for x in r["short"]["same"])
    scores, excl = trials(report.table(cfg.reserved, report.NEW), int(base))
    print(
        json.dumps(
            dict(
                order=["recent median", "last gap", "calibration median"],
                period_ms=base / (2 * MS),
                excluded=excl,
                all=stats(scores),
                disjoint=stats([x for x in scores if x[1]]),
                first=stats(scores, True),
                omission=[
                    stats([x for x in scores if report.hour(x[0]) != j])
                    for j in range(4)
                ],
            ),
            indent=2,
        )
    )
