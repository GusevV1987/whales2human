"""Check neighbor membership and the signs of common-slope tests exactly."""

from collections import Counter
from fractions import Fraction as F
from itertools import pairwise
from pathlib import Path
from statistics import mean
import json
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score  # noqa:E402


def discrepancy(u, v):
    return F(abs(u - v), max(u, v))


def exact(item, r, ch):
    def times(key):
        return [t + ch * lag for t, lag, _ in r[key]]

    def gaps(x):
        return [t - s for s, t in pairwise(x)]

    a, b = times("a"), times("b")
    x, y = gaps(a), gaps(b)
    fs = item["fs"]
    lead = b[-1] - a[-1]
    features = [F(t, fs) for t in y] + [
        F(sum(x[:3]), 3 * fs),
        discrepancy(x[2], x[1]),
        F(lead, fs),
        F(x[-1], fs),
        F(lead + y[-1] - x[-1], fs),
    ]
    z = 10 * (discrepancy(*x[-2:]) - discrepancy(*x[-3:-1]))
    v = gaps([b[-1], *times("bf")])
    return features, min(F(1), max(F(-1), z)), discrepancy(*v) if len(v) == 2 else None


def audit(data, ch):
    ref = {
        (item["name"], r["b"][-1][0]): exact(item, r, ch)
        for item in data
        for r in item["rows"]
    }
    table = score.matrix(data, ch)
    assert len(ref) == len(table)
    for row in table:
        x, z, v = ref[row["name"], row["t"]]
        row.update(values=x, weight=z)
        assert abs(float(z) - row["z"]) < 1e-13
        assert abs(float(x[4]) - row["context"][1]) < 1e-13
        if v is not None:
            assert float(v) == row["variance"]
            row["exact_v"] = v
    for k in ("break", "variance", "first"):
        rows = score.train(table, k)
        out = Counter()
        signs = {}
        for day in sorted(
            set(r["day"] for r in rows if r["group"] == "cces" and k in r)
        ):
            test = [r for r in rows if r["day"] == day and k in r]
            source = [
                r for r in rows if r["group"] == "cces" and r["day"] != day and k in r
            ]
            key = "exact_v" if k == "variance" else k

            def vector(row):
                return row["own"] + row["context"] + row["leadership"]

            matrix = np.asarray([vector(z) for z in source])
            diff = []
            for row in test:

                def distance(record):
                    return [
                        abs(u - v)
                        for u, v in zip(record["values"], row["values"], strict=True)
                    ]

                distances = [distance(q) for q in source]
                for n, col in ((3, "history"), (8 if k == "first" else 6, "base")):
                    ranks = sorted(
                        range(len(source)),
                        key=lambda j: round(sum(distances[j][:n]) * 10**12),
                    )[:31]
                    x = np.array(vector(row))
                    dist = np.abs(matrix[:, :n] - x[:n]).sum(axis=1)
                    indices = np.argsort(np.round(dist, 12), kind="stable")[:31]
                    assert set(ranks) == set(indices), (day, k, n, row["t"])
                    y = sum(source[i][key] for i in ranks)
                    p = y / 31 if k == "variance" else F(y + 1, 33)
                    assert abs(p - row[col]) < 1e-13
                    out[col] += 1
                diff.append(
                    row["weight"] * (row[key] - p) * (2 if k == "variance" else 1)
                )
            slope = mean(diff)
            approx = score.aggregate(test, k)["derivative"]
            assert abs(slope - approx) < 1e-12 and (slope > 0) == (approx > 0)
            signs[day] = float(slope)
        print(ch, k, dict(out), signs, flush=True)
    measurements = [r for r in table if r["group"] == "cces" and "timing" in r]
    bydate = {}
    for d in sorted({r["day"] for r in measurements}):
        t = [r["timing"] for r in measurements if r["day"] == d]
        bydate[d] = mean(v["floor"] - v["last"] for v in t)
    print(
        ch,
        "floor minus repeat (ms)",
        bydate,
        "drop-one range",
        min(mean(v for d, v in bydate.items() if d != i) for i in bydate),
        max(mean(v for d, v in bydate.items() if d != i) for i in bydate),
    )


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Tests require assertions")
    records = [json.loads(line) for line in Path(sys.argv[1]).read_text().splitlines()]
    assert len(records) == 334
    for ch in (0, 1):
        audit(records, ch)
