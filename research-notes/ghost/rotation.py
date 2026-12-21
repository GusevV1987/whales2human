"""Enumerate all cyclic reassignments of P in the small movable-entry sets."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
from math import prod
from pathlib import Path


def exact(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r["rec"], r["A"], r["B"]].append(r)
    movable = [
        sorted(g, key=lambda x: int(x["t"])) for g in groups.values() if len(g) >= 2
    ]
    if not movable:
        return None
    dates = Counter(r["day"] for block in movable for r in block)
    combinations = prod(map(len, movable))
    if combinations > 10**6:
        raise ValueError("Exceeds the small exact example")
    observed = Q(0)
    costs = Counter({Q(0): 1})
    for block in movable:
        day = block[0]["day"]
        assert all(x["day"] == day for x in block)
        errors = [
            Q(
                sum(
                    abs(int(v["dt"]) - int(block[(i - shift) % len(block)]["P"]))
                    for i, v in enumerate(block)
                ),
                dates[day] * len(dates),
            )
            for shift in range(len(block))
        ]
        observed += errors[0]
        expanded = Counter()
        for s, n in costs.items():
            for value in errors:
                expanded[s + value] += n
        costs = expanded
    assert sum(costs.values()) == combinations
    n = sum(n for score, n in costs.items() if score <= observed)
    return dict(
        n=sum(dates.values()),
        groups=len(movable),
        observed=float(observed / 1000),
        as_close=n,
        ties=costs[observed],
        total=combinations,
        tail=n / combinations,
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("csv", type=Path)
    a = p.parse_args()
    with a.csv.open() as f:
        rows = list(csv.DictReader(f))
    for name in ("dialogue", "transfer", "alternate"):
        selected = [
            v
            for v in rows
            if v["sample"] == name
            and v["kind"] == "B entry"
            and v["grade"] == "different"
        ]
        print(name, exact(selected))
