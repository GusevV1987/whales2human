"""Can a gap rule stand in for the published onset indicator on the same clock?"""

from argparse import ArgumentParser
from bisect import bisect_right
import json
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from start import c, design, development, may, MODELS  # noqa:E402

NAMES = ["half", "quarter", "three_quarters", "observed"]


def extend(other, own, unit):
    base = design(other, own, unit)
    marks = sorted(set(x for seq, _ in other for x in seq))

    def onset_list(q, cap):
        return [
            t
            for i, t in enumerate(marks)
            if (i == 0 and not cap)
            or (
                i > 0
                and q * unit < 4 * (t - marks[i - 1])
                and (not cap or t - marks[i - 1] <= 5 * unit)
            )
        ]

    variants = [
        onset_list(q, cap) for q, cap in [(2, False), (1, False), (3, False), (2, True)]
    ]

    def at(t):
        flags = tuple(
            bisect_right(rows, t) > bisect_right(rows, t - unit) for rows in variants
        )
        return base(t) + flags

    return at


def test():
    at = extend([([1, 51, 102, 201, 850], True)], [], 100)
    assert at(1)[14:] == (True, True, True, False)
    assert at(101)[14:] == (False, True, False, False)
    assert at(102)[14:] == (True, True, False, True)
    assert at(201)[14:] == (True, True, True, True)
    assert at(850)[14:] == (True, True, True, False)
    assert at(950)[14:] == (False, False, False, False)
    print("Cut edges and long gaps verified", flush=True)


def run(d, t=None):
    base, k = MODELS["original"]
    assert k == 4

    def fit(training):
        return c.fit(c.subset(training, base)), c.fit(c.subset(training, base + (k,)))

    if t is not None:
        fixed = fit(d)
    result = {}
    for day, (x, i) in (d if t is None else t).items():
        b0, b1 = fit({a: v for a, v in d.items() if a != day}) if t is None else fixed
        ref = c.loss(b0, x[:, base], i)
        obs = c.loss(b1, x[:, base + (k,)], i)
        gain = float((obs - ref).mean())
        for j, label in enumerate(NAMES, 14):
            alt = c.loss(b1, x[:, base + (j,)], i)
            z = x[:, k] - x[:, j]
            result.setdefault(label, {})[day] = dict(
                events=len(i),
                choices=len(x),
                onset_only=int(sum(z[i] == 1)),
                gap_only=int(sum(z[i] == -1)),
                both=int(sum((x[i, k] == 1) & (x[i, j] == 1))),
                choice_diffs=int(sum(z != 0)),
                original=gain,
                proxy=float((alt - ref).mean()),
            )
    for name, days in list(result.items()):
        n = sum(r["events"] for r in days.values())
        totals = {
            k: sum(r[k] for r in days.values())
            for k in (
                "events",
                "choices",
                "onset_only",
                "gap_only",
                "both",
                "choice_diffs",
            )
        }
        for k2 in ("original", "proxy"):
            totals[k2] = sum(r[k2] * r["events"] for r in days.values()) / n
        agree = all(
            np.sign(r["original"]) == np.sign(r["proxy"])
            for r in days.values()
            if r["events"] >= 10
        )
        totals["same_sign"] = bool(agree)
        totals["passes"] = bool(
            agree
            and totals["original"] > 0
            and totals["proxy"] >= 0.9 * totals["original"]
        )
        result[name] = dict(totals=totals, days=days)
    return result


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable checks")
    p = ArgumentParser(description=__doc__)
    p.add_argument("paths", type=Path, nargs="*")
    args = p.parse_args()
    test()
    if args.paths:
        root, views, first, out = args.paths
        d = development(root, extend, 18)
        checks = json.loads(first.read_text())
        report = {"development": run(d)}
        for name, omit in [("may", True), ("inclusive", False)]:
            report[name] = run(d, may(root, views, omit, extend, 18))
        for label, tests in report.items():
            expected = (
                checks["reference"]
                if label == "development"
                else checks[label]["test"]["original"]
            )["daily"]
            for row in tests.values():
                assert set(expected) == set(row["days"])
                assert all(
                    abs(row["days"][k]["original"] - v) < 1e-12
                    for k, v in expected.items()
                )
        with out.open("x") as f:
            json.dump(report, f, indent=2, allow_nan=False)
