"""Choose California file names from the first minute. Never use the next minute."""

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
import hashlib
from pathlib import Path
import re

CB = "0e77ea3245efe3627d3b6a0be9e60049d4fc587e2353f74ec10dfa4256ab8327"
TB = "a31cbe6ca49e4c006ab5fb6c075011ed2837079dafc7eb487502c7db69dea305"
DEVELOPMENT = {10, 14, 19}
FILE_DATES = {"2018-10-11", "2018-10-19", "2018-11-12"}


def clock(name):
    m = re.fullmatch(r"[0-9]+\.([0-9]{12})\.flac", name)
    if m:
        return datetime.strptime(m[1], "%y%m%d%H%M%S")
    m = re.fullmatch(r"SM3-[0-9]+_0_1_([0-9]{8}_[0-9]{6})\.flac", name)
    if m:
        return datetime.strptime(m[1], "%Y%m%d_%H%M%S")
    return None


def symbols(p, digest):
    if hashlib.sha256(p.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{p.name} is not the pinned table")


def select(p):
    directory = p / "coverage/gcs.tsv"
    labels = p / "data/pm-time.csv"
    symbols(directory, CB)
    symbols(labels, TB)
    ts = defaultdict(list)
    with labels.open() as f:
        for r in csv.DictReader(f):
            if int(r["drift"]) not in DEVELOPMENT:
                ts[int(r["drift"])].append(datetime.fromisoformat(r["utc"]))
    for times in ts.values():
        times.sort()
    flow = Counter()
    dates = {}
    seen = set()
    with directory.open() as f:
        columns = csv.DictReader(f, delimiter="\t")
        for item in columns:
            d = int(item["drift"])
            start = clock(item["filename"])
            if not start:
                flow["unnamed"] += 1
                continue
            if d in DEVELOPMENT:
                flow["pilot_drift"] += 1
                continue
            if (d, start) in seen:
                raise ValueError("Repeated start on same drift")
            seen.add((d, start))
            day = start.date().isoformat()
            if (
                day in FILE_DATES
                or (start + timedelta(seconds=120)).date().isoformat() in FILE_DATES
            ):
                flow["pilot_day"] += 1
                continue
            n = bisect_left(ts[d], start + timedelta(seconds=60)) - bisect_left(
                ts[d], start
            )
            if n < 50:
                flow["below_50"] += 1
                continue
            flow["qualified"] += 1
            if (d, day) not in dates or start < dates[d, day][0]:
                dates[d, day] = (start, d, item, n)
    ranks = Counter()
    chosen = []
    for t, d, item, n in sorted(dates.values()):
        chosen.append((ranks[d], t, d, item, n))
        ranks[d] += 1
    selected = sorted(chosen)[:120]
    print("First-minute screen:", dict(flow), "total files", sum(flow.values()))
    print(
        "Qualifying drift-days:",
        len(chosen),
        "retained",
        len(selected),
        "UTC dates",
        len({r[1].date() for r in selected}),
    )
    print(
        "By drift:",
        sorted(ranks.items()),
        "bytes:",
        sum(int(r[3]["size"]) for r in selected),
    )
    if not selected:
        return []
    result = [
        dict(**item, start=str(t), first_minute=n) for _, t, d, item, n in selected
    ]
    with (p / "picks.tsv").open("w", newline="") as f:
        w = csv.DictWriter(
            f, fieldnames=list(result[0]), delimiter="\t", lineterminator="\n"
        )
        w.writeheader()
        w.writerows(result)
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data_root", type=Path)
    select(ap.parse_args().data_root)
