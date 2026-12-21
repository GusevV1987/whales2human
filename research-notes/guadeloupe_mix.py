"""Can the fixed detector recover two known, time-separated natural excerpts after mixing?"""

from collections import Counter
from itertools import combinations, product
from pathlib import Path
from statistics import median
import argparse
import json
import sys
import numpy as np
from scipy.signal import sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guadeloupe as g

PRE = 4800 * g.MS
POST = 2200 * g.MS


def patterns(record):
    events = {a: g.Echo(a, b, lag, c) for a, b, lag, c in record["short"]["echoes"]}
    out = []
    for starts in record["short"]["runs"]:
        if PRE <= starts[-1] <= 60 * g.RATE - POST:
            beats = tuple(events[t] for t in starts)
            period = int(median([y - x for x, y in zip(starts, starts[1:])]))
            out.append(g.Run(beats, period))
    return out


def designs(rows):
    by = {item["index"]: patterns(item) for item in rows}
    for i, j in combinations(sorted(by), 2):
        for x, y in product(by[i], by[j]):
            if g.lag_separation(x, y) < 4 * g.MS or g.same_offset(x, y):
                continue
            if abs(x.period - y.period) > 250 * g.MS:
                continue
            a, b = ((i, x), (j, y)) if x.period >= y.period else ((j, y), (i, x))
            yield a, b
            break


def extract(src, index, series, target):
    wave = g.decode(src.raw(index)[0])
    part = wave[series.end - PRE : series.end + POST].copy()
    del wave
    filtered = sosfilt(g.FILTER, part)
    scale = []
    points = []
    for m in series.marks:
        center = PRE + m.start - series.end
        snippet = filtered[center - g.SIDE : center + g.SIDE]
        scale.append(float(np.sqrt(np.mean(snippet**2))))
        points.append((int(m.start - series.end + target), m.lag))
    rms = median(scale)
    if not rms > 0:
        raise ValueError("Excerpt has no usable signal")
    data = np.zeros(10 * g.RATE)
    data[target - PRE : target + POST] = part / rms
    return data, points


def recovered(run, truth):
    return all(
        abs(e.start - t) <= g.MS // 2 and 10 * abs(e.lag - lag) <= g.MS
        for e, (t, lag) in zip(run.marks, truth, strict=True)
    )


def find(data, truth):
    y, _, _, edges = g.detect(data)
    marks, _ = g.select(edges["short"])
    runs, _ = g.histories(marks)
    picked = [{r.end for r in runs if recovered(r, known)} for known in truth]
    result = dict(matches=[len(x) for x in picked], windows=len(runs))
    if len(truth) == 2:
        links, _ = g.recent(runs)
        expected = [
            (a, b) for a, b in links if a.end in picked[0] and b.end in picked[1]
        ]
        cases = g.two_clocks(expected, marks, y, 60 * g.MS)
        result.update(
            paired=bool(cases),
            near=any(r["near"] for r in cases),
            scored=any(r["status"] == "scored" for r in cases),
            flagged=any(r["possible_copy"] for r in cases),
        )
    return result


def assess(src, rows):
    results = []
    for (i, a), (j, b) in designs(rows):
        end = 6 * g.RATE + g.WIDTH // 2
        age = a.period - b.period + 65 * g.MS
        assert 0 < age < a.period and end - age >= PRE
        u, au = extract(src, i, a, end - age)
        v, bv = extract(src, j, b, end)
        single1 = find(u, [au])["matches"][0] > 0
        single2 = find(v, [bv])["matches"][0] > 0
        mixed = find(u + v, [au, bv])
        results.append(
            dict(
                a=i,
                b=j,
                cut_a=a.end,
                cut_b=b.end,
                self_a=single1,
                self_b=single2,
                both_alone=single1 and single2,
                both_mixed=all(mixed["matches"]),
                **mixed,
            )
        )
    return results


def report(items):
    keys = (
        "self_a",
        "self_b",
        "both_alone",
        "both_mixed",
        "paired",
        "near",
        "scored",
        "flagged",
    )
    counts = Counter({k: sum(int(r[k]) for r in items) for k in keys})
    print(
        "Mixtures",
        len(items),
        "totals",
        dict(counts),
        "files",
        len({i for r in items for i in (r["a"], r["b"])}),
    )
    print(
        "Both isolated and in mixture",
        sum(int(r["both_alone"] and r["both_mixed"]) for r in items),
    )
    print(
        "Both isolated with intended close pair",
        sum(int(r["both_alone"] and r["near"]) for r in items),
    )
    for r in items:
        print(json.dumps(r, sort_keys=True))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("known_jsonl", type=Path)
    ap.add_argument("--manifest", type=Path)
    args = ap.parse_args()
    records = [json.loads(line) for line in args.known_jsonl.read_text().splitlines()]
    if [r["index"] for r in records] != list(range(0, 241, 10)):
        raise ValueError("Need all 25 calibration minutes only")
    report(assess(g.Audio(args.source, args.manifest), records))
