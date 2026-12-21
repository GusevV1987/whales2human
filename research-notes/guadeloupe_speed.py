"""Post-score timing bounds for two restricted echo explanations. See the plan."""

from itertools import combinations
from pathlib import Path
from fractions import Fraction as F
import argparse
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guadeloupe_report as summary
from guadeloupe_paths import Model, expected

C = 1500
TOL = (0, F(1, 8), F(1, 2), 1, 2, 5)
SPEEDS = (3, 10, 30)


def restricted(time_pairs):
    """Necessary lower bound from every two events. All times in samples."""
    differences = [(u - x, v - y) for (x, y), (u, v) in combinations(time_pairs, 2)]
    # Here all observed gaps exceed twice the largest uncertainty considered.
    if any(min(a, b) <= 2 * 256 * max(TOL) for a, b in differences):
        raise ValueError("Order uncertain, abstain pending an explicit order test")
    rates = {}
    for eps in TOL:
        rates[str(float(eps))] = float(
            max(
                F(C) * max(0, abs(a - b) - 4 * 256 * eps) / (a + b)
                for a, b in differences
            )
        )
    mins = {
        speed: float(
            max(
                F(0),
                max(
                    (abs(a - b) - F(speed, C) * (a + b)) / 1024 for a, b in differences
                ),
            )
        )
        for speed in SPEEDS
    }
    return dict(minimum_rate=rates, minimum_eps_ms=mins)


def construct(rows):
    out = []
    for row in rows:
        z = row["short"]
        lag = {e[0]: e[2] for e in z["echoes"]}
        runs = {h[-1]: h for h in z["runs"]}
        for pair in z["pairs"]:
            a, b = (runs[pair[key]] for key in ("other", "t"))
            assert len(set(a + b)) == 8
            profiles = {
                "identical_emissions": list(zip(a, b)),
                "skip_first_a": list(zip(a[1:], b[:-1])),
                "skip_first_b": list(zip(a[:-1], b[1:])),
                "one_path_pair": [(t, t + lag[t]) for t in sorted(a + b)],
            }
            stats = {k: restricted(v) for k, v in profiles.items()}
            out.append(
                dict(
                    minute=row["index"],
                    anchor=pair["t"],
                    similar_directs=pair["similar_directs"],
                    projected_separation_ms=abs(pair["delta"]) / 256,
                    models=stats,
                )
            )
    return out


def tests():
    same = restricted([(0, 1000), (100000, 101000), (180000, 181000)])
    assert max(same["minimum_rate"].values()) == 0
    diff = restricted([(0, 0), (100000, 102000)])
    assert abs(diff["minimum_rate"]["0.0"] - 1500 / 101) < 1e-9
    assert diff["minimum_rate"]["2.0"] == 0
    m = expected(Model())
    synthetic = [(m["direct", i][0], m["bottom", i][0]) for i in range(10)]
    assert restricted(synthetic)["minimum_rate"]["0.0"] <= 3.01
    return restricted(synthetic)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("reserved", type=Path, nargs="?")
    cfg = ap.parse_args()
    ref = tests()
    if cfg.reserved:
        entries = summary.table(cfg.reserved, summary.NEW)
        cases = construct(entries)
        print(json.dumps(dict(synthetic=ref, cases=cases), indent=2))
    else:
        print("Constant and moving path checks passed")
