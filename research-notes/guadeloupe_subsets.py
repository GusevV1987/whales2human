"""Allow both clocks to miss different pulses. Post-score, limited alternatives."""

from itertools import combinations, product
import json
import argparse
from pathlib import Path
import sys
from fractions import Fraction as F
import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guadeloupe_speed import restricted, C
from guadeloupe_report import table, NEW


def possible(align, speed, tol):
    n = len(align)
    beta = speed / C
    # Emission times, then both sequences of possible arrivals, in ms.
    # The additive time origin is free. The differences are what matter.
    base = min(align[0])
    bounds = [(0, 0)] + [(0, None)] * (n - 1)
    for stream in zip(*align):
        for x in stream:
            t = 10000 + (x - base) / 256
            bounds.append((t - tol, t + tol))
    D = np.eye(3 * n)

    def diff(i):
        return D[i + 1] - D[i]

    rows = []
    for i in range(n - 1):
        step = diff(i)
        rows.append(-step)
        for k in (n, 2 * n):
            gap = diff(i + k)
            rows.append(gap - (1 + beta) * step)
            rows.append((1 - beta) * step - gap)
    result = linprog(
        np.zeros(3 * n),
        A_ub=np.array(rows),
        b_ub=np.zeros(len(rows)),
        bounds=bounds,
        method="highs",
        options={"primal_feasibility_tolerance": 1.0e-9},
    )
    if result.status not in (0, 2):
        raise ValueError(result.message)
    return result.success


def examine(a, b, k, tol):
    best = None
    fits = {10: 0, 30: 0}
    for i, j in product(combinations(range(4), k), repeat=2):
        pairs = [(a[x], b[y]) for x, y in zip(i, j)]
        bound = restricted(pairs)["minimum_rate"][str(float(tol))]
        if best is None or best[0] > bound:
            best = (bound, i, j)
        for speed in fits:
            ok = possible(pairs, speed, float(tol))
            fits[speed] += int(ok)
            if ok and bound > speed + 1.0e-6:
                raise ValueError("Necessary bound contradicted")
    return dict(better=best, feasible=fits)


def run(path):
    out = []
    for row in table(path, NEW):
        short = row["short"]
        runs = {x[-1]: x for x in short["runs"]}
        for p in short["pairs"]:
            a, b = runs[p["other"]], runs[p["t"]]
            out.append(
                dict(
                    idx=row["index"],
                    sample=p["t"],
                    comparison={
                        str(float(tol)): {k: examine(a, b, k, tol) for k in (2, 3, 4)}
                        for tol in (F(1, 2), F(2))
                    },
                )
            )
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("reserved", type=Path)
    args = p.parse_args()
    assert possible([(0, 1000), (100000, 101000)], 0, 0)
    assert not possible([(0, 1000), (100000, 111000)], 10, 0)
    print(json.dumps(run(args.reserved), indent=2))
