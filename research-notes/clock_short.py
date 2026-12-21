"""Conditional ceiling under T-64 R1/R2. Use public CSV and webpage only."""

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


def ceiling(guard, radius, widen=0):
    margin = 20 + 2 * guard
    edges = [
        (a + margin - widen, b - margin + widen)
        for a, b in clips
        if b - a + 2 * widen >= 2 * margin
    ]
    counts = {}
    for k, x in zip(sorted(starts), xs):
        t = sorted(starts[k])
        base = 60 * (x - F("552.18527225")) / F("6.21887010") - t[0]
        on = [b for a, b in pairwise(t) if b - a >= 10]
        cand = [base + b for b in on if all(b == c or abs(b - c) >= margin for c in on)]
        # With closed windows, the maximum occurs at the left shift limit
        # or as a candidate first enters a window. Count each candidate once.
        shifts = {-radius} | {
            a - c for a, _ in edges for c in cand if abs(a - c) <= radius
        }
        counts[k] = max(
            sum(any(a <= c + d <= b for a, b in edges) for c in cand) for d in shifts
        )
    n = sum(counts.values())
    return n, n - counts[279], n - counts[283], {k: v for k, v in counts.items() if v}


for u in (0, F(2, 3), F(5, 3), 2):
    print(u, ceiling(u, 120))
print("Wider clips", ceiling(F(5, 3), 120, 12))
print("Longer shifts", ceiling(F(5, 3), 300))
