"""Four-pair comparison, both fixed signs and exact recency feasibility."""

from argparse import ArgumentParser
from collections import Counter
import csv
from fractions import Fraction as Q
import json
from math import lcm, log
from pathlib import Path
import sys

import numpy as np
from scipy.special import expit, logit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cone import certificate, tests  # noqa: E402
from records import PAIRS, MIN, load, nw, test, calibrate, gather  # noqa: E402

DENOM = lcm(*range(1, 11))
PPM = 10**6


def prefixes(flags):
    """Return integer numerators of nine recency contrasts over denominator 2520."""
    x = np.array(flags, dtype=np.int64)
    assert x.shape[1] == 10
    totals = np.cumsum(x, axis=1)
    return totals[:, :-1] * (DENOM // np.arange(1, 10)) - totals[:, [-1]] * (
        DENOM // 10
    )


def log_loss(t, y):
    return np.logaddexp(0, (1 - 2 * y) * t)


def metric(t, y):
    return dict(
        log=float(log_loss(t, y).mean()), brier=float(np.mean((expit(t) - y) ** 2))
    )


def fixed(idx, eta, y, z):
    out = {}
    step = log(1.25) * z[:, 0]
    for group, g in idx.items():
        out[group] = {
            key: metric((eta + sign * step)[g], y[g])
            for key, sign in (("baseline", 0), ("recent", 1), ("reverse", -1))
        }
    macro = {
        name: {
            loss: float(np.mean([x[name][loss] for x in out.values()]))
            for loss in ("log", "brier")
        }
        for name in ("baseline", "recent", "reverse")
    }
    savings = {g: r["baseline"]["log"] - r["recent"]["log"] for g, r in out.items()}
    omitted = {
        g: float(np.mean([v for h, v in savings.items() if h != g])) for g in savings
    }
    beats = all(
        x["recent"]["log"] < min(x["baseline"]["log"], x["reverse"]["log"])
        for x in out.values()
    )
    return dict(groups=out, equal=macro, gain=savings, omit=omitted, passes=beats)


def show_certificate(G, raw, s, idx, eta, y, z):
    signed = [[s * x for x in r] for r in G]
    c = certificate(signed)
    cols = np.array(c["weights"], float)
    rows = np.array(c["mixture"], float)
    if c["feasible"]:
        # This is a *hindsight* existence witness, never a reported forecast.
        c["raw_witness_margin"] = float((s * raw @ cols).min())
        v = s * z @ cols
        base = log_loss(eta, y)
        for k in range(50):
            factor = 2.0 ** (-k)
            gains = base - log_loss(eta + factor * v, y)
            delta = [float(gains[g].mean()) for g in idx.values()]
            if min(delta) > 1e-15:
                c.update(factor=factor, gains=delta)
                break
        else:
            raise ArithmeticError("No verifiable finite witness within 50 halvings")
    else:
        c["raw_witness_maximum"] = float((rows @ (s * raw)).max())
    return c


def evaluate(rows, prob):
    """The displayed constraints are exact for the fixed rounded probabilities."""
    indices = {g: np.array([r.group == g for r in rows]) for g in PAIRS}
    y = np.array([r.y for r in rows], dtype=np.int64)
    units = np.clip(np.rint(PPM * prob).astype(np.int64), 1, PPM - 1)
    eta = logit(units / PPM)
    a = prefixes([r.flags for r in rows])
    z = a / DENOM
    valid = {}
    supports = True
    G = []
    raw = []
    for g, where in indices.items():
        n = int(where.sum())
        starts = int(y[where].sum())
        variable = int((a[where] != 0).any(axis=1).sum())
        roles = Counter(r.wearer for r in rows if g == r.group)
        valid[g] = dict(n=n, starts=starts, varying=variable, roles=roles)
        supports &= (
            n >= 30
            and min(starts, n - starts) >= 5
            and variable >= 10
            and len(roles) == 2
        )
        assert 0 < n < 2**63 // (PPM * DENOM)
        numerator = (y[where] * PPM - units[where]) @ a[where]
        G.append([Q(int(v), PPM * DENOM * n) for v in numerator])
        raw.append((y[where] - prob[where]) @ z[where] / n)
    raw = np.array(raw)
    # Repeat the feasibility check numerically without rounding.
    exact = {
        sign: show_certificate(G, raw, sign, indices, eta, y, z) for sign in (1, -1)
    }
    from scipy.optimize import linprog

    check = {}
    for s in (1, -1):
        result = linprog(
            [0] * 9 + [-1],
            A_ub=np.column_stack([-s * raw, np.ones(len(raw))]),
            b_ub=np.zeros(len(raw)),
            A_eq=[[1] * 9 + [0]],
            b_eq=[1],
            bounds=[(0, None)] * 9 + [(None, None)],
            method="highs",
        )
        if not result.success:
            raise ArithmeticError(result.message)
        check[s] = -float(result.fun)
    return dict(
        coverage=valid,
        support=supports,
        gradients=G,
        groups=list(indices),
        fixed=fixed(indices, eta, y, z),
        witness=exact,
        raw_margin=check,
    ), units


def run(path, write):
    data = load(path)
    base, fitted = nw.fit(data)
    assert fitted["n"] == 3499
    result = {"train": fitted}
    for name, lag, deep in (
        ("primary", MIN, False),
        ("own", MIN, False),
        ("later", 2 * MIN, False),
        ("deep", MIN, True),
    ):
        rows, flow = gather(data, base, lag, deep)
        prob, fits = calibrate(rows, name != "own")
        outcome, units = evaluate(rows, prob)
        outcome.update(flow=flow, fits=fits)
        if write:
            for r, q in zip(rows, units, strict=True):
                write.writerow(
                    [
                        name,
                        r.group,
                        r.wearer,
                        r.start,
                        r.a_start,
                        r.y,
                        "".join(map(str, r.flags)),
                        q,
                    ]
                )
        result[name] = outcome
    return result


def validate():
    tests()
    test()
    assert DENOM == 2520
    words = [[0] * 10, [1] * 10, [1] + [0] * 9, [0] * 9 + [1]]
    nums = prefixes(words)
    assert not nums[:2].any() and min(nums[2]) > 0 and max(nums[3]) < 0
    assert abs(log_loss(np.array([0]), np.array([1]))[0] - log(2)) < 1e-13


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("file", nargs="?", type=Path)
    p.add_argument(
        "--rows", type=Path, help="Optional private CSV outside checkout, new file only"
    )
    a = p.parse_args()
    validate()
    if not a.file:
        print("Clock, loss, cone and coverage checks passed")
    else:
        if a.rows:
            with a.rows.open("x", newline="") as handle:
                w = csv.writer(handle)
                w.writerow("test group recipient t u y marks ppm".split())
                report = run(a.file, w)
        else:
            report = run(a.file, None)
        print(json.dumps(report, default=str, indent=2))
