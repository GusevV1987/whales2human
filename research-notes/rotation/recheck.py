"""Independent decimal verification of all combined positive constructions."""

from argparse import ArgumentParser
from decimal import Decimal as D, localcontext
from itertools import pairwise
import json
from pathlib import Path


def dot(x, y):
    return sum(D(a) * D(b) for a, b in zip(x, y, strict=True))


def projected(x, y):
    return dot(x, y) / (dot(x, x) * dot(y, y)).sqrt()


def check_site(path, clip):
    # A slightly conservative series bound. For all separations
    # here the allowed angle is below 1 radian.
    pi_lower = D("3.14159265358979323846264338")
    tps = 50000 if clip else 96000
    endfire = D(1220) if clip else D(9100000) / 1500
    checked = 0
    worst = D(0)
    smallest = D(2)
    for row in map(json.loads, path.open()):
        rate, limit = (D("1.26"), 25) if row["trial"] == "main" else (D("2.52"), 100)
        assert row["consistent"] and len(row["anchors"]) >= 2
        # The first two vectors are the sources. There is only one
        # axis for each distinct sample even if it was used repeatedly.
        s1, s2, *axes = row["proofs"]["all"]["vectors"]
        assert len(axes) == len(row["events"])
        for u, (t, j, lag) in zip(axes, row["events"], strict=True):
            error = abs(endfire * projected(u, (s1, s2)[j]) - D(lag) * 1000000 / tps)
            assert error < D(limit) - D("1e-24")
            worst = max(worst, error / limit)
        for (u, v), ((t, _, _), (z, _, _)) in zip(
            pairwise(axes), pairwise(row["events"]), strict=True
        ):
            x = (z - t) * rate * pi_lower / (180 * tps)
            assert 0 < x < 1
            # An upper bound on cos(x), at a slight underestimate of x.
            cap = 1 - x * x / 2 + x**4 / 24 - x**6 / 720 + x**8 / 40320
            margin = projected(u, v) - cap
            assert margin > D("1e-24")
            smallest = min(smallest, margin)
        checked += 1
    print(
        path.name,
        checked,
        "constructions. Largest error / limit",
        float(worst),
        "minimum dot margin",
        float(smallest),
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    p = ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    folder = p.parse_args().folder
    with localcontext() as ctx:
        ctx.prec = 65
        for site in ("California", "Mediterranean"):
            check_site(folder / (site + ".linked.jsonl"), site == "Mediterranean")
