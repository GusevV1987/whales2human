"""Alternative timing assumptions for T-64. Read only the S05 CSV and video listing."""

from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
import csv
import re
import sys

audio, page = map(Path, sys.argv[1:])
assert (
    sha256(audio.read_bytes()).hexdigest()
    == "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"
)
assert (
    sha256(page.read_bytes()).hexdigest()
    == "93d7e725f14ce6ac99bc478b17fc5cca98645565468193300a01ae14f38b94b4"
)
clips = [
    (F(left) * 60, F(right) * 60)
    for left, right in re.findall(
        r">(-?[\d.]+) to (-?[\d.]+) minutes since the birth completed<",
        page.read_text(),
    )
]
starts = defaultdict(list)
with audio.open(encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        starts[int(row["Recording"][-3:])].append(F(row["TfS"]))
xs = [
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
]
assert len(clips) == len(starts) == 17 and 284 not in starts


ids = sorted(starts)
for t in starts.values():
    t.sort()
bar = {
    k: 60 * (x - F("552.18527225")) / F("6.21887010") - starts[k][0]
    for k, x in zip(ids, xs)
}
birth = 11 * 3600 + 45 * 60 + 45
first, last = (10 * 3600 + 53 * 60 - birth, 15 * 3600 + 29 * 60 - birth)


def report_time(x):
    s = float(x + birth)
    return f"{int(s // 3600):02d}:{int(s // 60 % 60):02d}:{s % 60:06.3f}"


scale = (last - first) / (bar[294] - bar[277])
gaps = {k: sum(b - a >= 10 for a, b in pairwise(t)) for k, t in starts.items()}
print(
    "R1 all and 277-283",
    sum(gaps.values()),
    sum(v for k, v in gaps.items() if k <= 283),
)
print(
    "Chart span from first start to last mark, min",
    float((bar[294] - bar[277] + starts[294][-1]) / 60),
)
print("Bar file starts", report_time(bar[277]), report_time(bar[294]))
print("Residuals in seconds", float(bar[277] - first), float(bar[294] - last))
print("Elapsed min", float((bar[294] - bar[277]) / 60), (last - first) / 60)
print("Forced scale", float(scale), "px/min after", 6.2188701 / float(scale))
clocks = {
    "chart": bar,
    "affine": {k: first + (v - bar[277]) * scale for k, v in bar.items()},
    "ends": {**bar, 277: F(first), 294: F(last)},
}
for gap in ids[:-1]:
    clocks[f"after-{gap}"] = {
        k: v + (first - bar[277] if k <= gap else last - bar[294])
        for k, v in bar.items()
    }


def ceiling(origin, guard, radius, widen=0, end_allowance=0):
    margin = 20 + 2 * guard
    edges = [
        (a + margin - widen, b - margin + widen)
        for a, b in clips
        if b - a + 2 * widen >= 2 * margin
    ]
    counts = {}
    for k, t in starts.items():
        on = [b for a, b in pairwise(t) if b - a >= 10]
        cand = [
            origin[k] + b for b in on if all(b == c or abs(b - c) >= margin for c in on)
        ]
        limit = (
            radius
            if k not in (277, 294) or origin is bar
            else min(end_allowance, radius)
        )
        shifts = {-limit} | {
            a - c for a, _ in edges for c in cand if abs(a - c) <= limit
        }
        counts[k] = max(
            sum(any(a <= c + d <= b for a, b in edges) for c in cand) for d in shifts
        )
    n = sum(counts.values())
    return n, n - counts[279], n - counts[283]


for name, c in clocks.items():
    if name != "chart":
        assert c[277] == first and c[294] == last
    print(
        name,
        report_time(c[277]),
        report_time(c[294]),
        "zero,120,wide,300,120+minute,300+minute",
        *(
            ceiling(c, F(5, 3), r, w, a)
            for r, w, a in [
                (0, 0, 0),
                (120, 0, 0),
                (120, 12, 0),
                (300, 0, 0),
                (120, 0, 60),
                (300, 0, 60),
            ]
        ),
    )
