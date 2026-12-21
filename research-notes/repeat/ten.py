"""Count distinct archived timestamps, repeated peaks and nominal geometry."""

from argparse import ArgumentParser
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import timedelta
from hashlib import sha256
from itertools import combinations
from math import sin, radians
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "cc"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from alignment import clock, intervals, SEC, MS, SAMPLE  # noqa: E402
from extra import PINS, need  # noqa: E402


def ways(samples, marks, limit):
    """Exact count of ordered injective assignments. Both inputs have unique times."""
    options = {-1: 1}
    for t in sorted(samples):
        ix = range(bisect_left(marks, t - limit), bisect_right(marks, t + limit))
        options = {j: sum(w for i, w in options.items() if i < j) for j in ix}
        if not options:
            return 0
    return sum(options.values())


def selected(trials, times, limit):
    output = []
    for f in trials:
        if not f["alignment"]["ok"]:
            continue
        start = clock(f["name"])
        cutoff = f["frames"] * SEC // f["hz"]
        marks = []
        for mark in times[f["drift"]]:
            if mark < start + timedelta(seconds=60):
                continue
            diff = (mark - start) // timedelta(microseconds=1) * 12
            if diff * f["hz"] < f["frames"] * SEC:
                marks.append(diff + f["alignment"]["offset"] * MS)
        marks.sort()
        for row in f["original"]["rows"]:
            if not row["A"] or row["status"] != "scored":
                continue
            loc = row["A_marks"] + row["B_marks"] + [row["target"]]
            ticks = [t * SAMPLE for t in loc]
            if min(ticks) < 60 * SEC + 600 * MS or max(ticks) > cutoff - 600 * MS:
                continue
            n = ways(ticks, marks, limit * MS)
            if n:
                need(len(set(loc)) == 10, "Shared within case")
                output.append(
                    dict(
                        file=f["name"],
                        date=f["date"],
                        pair=tuple(sorted([row["A"], row["B"]])),
                        at=row["time"],
                        locations=loc,
                        solutions=n,
                    )
                )
    return output


def greedy(groups, reverse):
    count = 0
    for g in groups.values():
        used = set()
        for r in sorted(g, key=lambda r: r["at"], reverse=reverse):
            if used.isdisjoint(r["locations"]):
                count += 1
                used.update(r["locations"])
    return count


def report(rows):
    grouped = defaultdict(list)
    for r in rows:
        grouped[r["file"]].append(r)
    components = []
    npoints = 0
    for g in grouped.values():
        pieces = []
        for r in g:
            p = set(r["locations"])
            hit = [i for i, v in enumerate(pieces) if v[0] & p]
            size = 1
            for i in reversed(hit):
                prev, n = pieces.pop(i)
                size += n
                p.update(prev)
            pieces.append((p, size))
        npoints += sum(len(p) for p, n in pieces)
        components.extend(n for p, n in pieces)
    return dict(
        cases=len(rows),
        files=len(grouped),
        dates=Counter(v["date"] for v in rows),
        unordered_paths=len({(v["file"], v["pair"]) for v in rows}),
        peaks=npoints,
        assignments=Counter(v["solutions"] for v in rows),
        components=sorted(components),
        first=greedy(grouped, False),
        last=greedy(grouped, True),
    )


def primary(rows, root):
    import cc_pace

    need(len(rows) == 6, "Unexpected count")
    sets = [{(r["file"], x) for x in r["locations"]} for r in rows]
    max_n = max(
        n
        for n in range(len(sets) + 1)
        for bunch in combinations(sets, n)
        if len(set().union(*bunch)) == 10 * n
    )
    versions = {
        r["filename"]: r
        for r in json.loads((root / "repeat/versions.json").read_text())
    }
    delays = {}
    for name in sorted({r["file"] for r in rows}):
        path = root / "repeat/audio" / name
        v = versions[name]
        need(
            v["drift"] in (4, 17)
            and sha256(path.read_bytes()).hexdigest() == v["checksum"],
            "Input",
        )
        hits, _, _ = cc_pace.detect(cc_pace.load(path), 9.1)
        index = {h.t: h for h in hits}
        for r in rows:
            if r["file"] != name:
                continue
            for x in r["locations"]:
                h = index[x]
                delays[name, x] = (
                    int(-h.lag),
                    int(max(abs(h.lag - y) for y in h.band_lags)),
                )
    proj = [t / 96000 for t, _ in delays.values()]
    minimum = sin(radians(20))
    return dict(
        maximum_separate=max_n,
        distinct=len(proj),
        lead_ms=[min(proj) * 1000, max(proj) * 1000],
        all_earlier=all(x > 0 for x in proj),
        nominal=sum(minimum < x * 1500 / 9.1 <= 1 for x in proj),
        robust=sum(minimum < x * 1400 / 10 and x * 1600 / 9.1 <= 1 for x in proj),
        band_delta=Counter(d for _, d in delays.values()),
    )


if __name__ == "__main__":
    assert ways([1, 3], [1, 2, 3], 1) == 3 and ways([1, 3], [2], 1) == 0
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("code", type=Path)
    a = p.parse_args()
    for name, key in PINS.items():
        need(sha256((a.code / name).read_bytes()).hexdigest() == key, "Code")
    sys.path.insert(0, str(a.code.resolve()))
    trials = list(
        map(json.loads, (a.root / "repeat/cases.jsonl").read_text().splitlines())
    )
    times = intervals(a.root / "cces/data/pm-time.csv")
    result = {}
    for tol in (2, 5, 10):
        rows = selected(trials, times, tol)
        result[tol] = report(rows)
        if tol == 2:
            result[tol]["geometry"] = primary(rows, a.root)
            result[tol]["cases_by_file"] = [
                (v["file"], v["at"], v["pair"]) for v in rows
            ]
    print(json.dumps(result, indent=2))
