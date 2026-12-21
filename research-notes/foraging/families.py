"""Can every named group improve at once? See families-plan.md for the scope."""

from argparse import ArgumentParser
from fractions import Fraction as Q
import json
from pathlib import Path
import sys
import numpy as np
from scipy.special import logit
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "recency")]
import trio  # noqa: E402
import records  # noqa: E402
from score import prefixes, DENOM, PPM, log_loss  # noqa: E402
import cone  # noqa: E402


def exact_opt(G):
    """Suggest binding constraints numerically, verify exact bounds independently."""
    m, n = len(G), len(G[0])
    mat = np.asarray(G, float)
    result = linprog(
        [0] * n + [-1],
        A_ub=np.column_stack([-mat, np.ones(m)]),
        b_ub=np.zeros(m),
        A_eq=[[1] * n + [0]],
        b_eq=[1],
        bounds=[(0, None)] * n + [(None, None)],
        method="highs",
    )
    if not result.success:
        raise ValueError(result.message)
    columns = np.flatnonzero(result.x[:n] > 1e-10)
    rows = np.flatnonzero(-result.ineqlin.marginals > 1e-10)
    if len(rows) != len(columns):
        return cone.certificate(G)
    square = [[G[i][j] for j in columns] for i in rows]
    col, v = cone.equalize(square)
    row, w = cone.equalize(list(zip(*square)))
    assert v == w
    mix = cone.expand(m, rows, row)
    coef = cone.expand(n, columns, col)
    ok = cone.check(G, mix, coef, v)
    return dict(
        feasible=ok,
        margin=v,
        weights=coef,
        mixture=mix,
        upper=[cone.dot(c, mix) for c in zip(*G, strict=True)],
    )


def aggregate(clips):
    # A group may contain several equally weighted recipients, each weighted
    # equally over target minutes. The two-source mean precedes the loss.
    gradients = []
    for y, ppm, z in clips:
        assert len(y) == len(ppm) == len(z) and z.shape[1] == 9
        assert len(y) * PPM * (2 * DENOM) < 2**63
        sums = (PPM * y - ppm) @ z
        gradients.append([Q(int(v), len(y) * PPM * (2 * DENOM)) for v in sums])
    return [sum(c) / len(clips) for c in zip(*gradients, strict=True)]


def verify_step(clips, w):
    def gain(y, p, z):
        eta = logit(p / PPM)
        return (log_loss(eta, y) - log_loss(eta + z @ w / (2 * DENOM), y)).mean()

    return float(np.mean([gain(*part) for part in clips]))


def analyze(own, trio_groups):
    all_groups = {**own, **trio_groups}
    gradients = [aggregate(parts) for parts in all_groups.values()]
    out = dict(groups=list(all_groups), gradients=gradients)
    for sign in (1, -1):
        r = exact_opt([[sign * z for z in row] for row in gradients])
        if r["feasible"]:
            direction = sign * np.array(r["weights"], float)
            for n in range(50):
                gains = [
                    verify_step(parts, direction / (2**n))
                    for parts in all_groups.values()
                ]
                if min(gains) > 1e-15:
                    r.update(scale=2.0 ** (-n), gain=gains)
                    break
            else:
                raise ValueError("No finite step")
        out[str(sign)] = r
    return out


def groups_2019(path):
    data = records.load(path)
    rows, _ = records.gather(data, records.nw.fit(data)[0])
    raw, _ = records.calibrate(rows, False)
    probs = np.clip(np.rint(raw * PPM), 1, PPM - 1).astype(np.int64)
    z = prefixes([r.flags for r in rows]) * 2
    y = np.array([r.y for r in rows], np.int64)
    groups = {}
    for group in records.PAIRS:
        idx = np.array([r.group == group for r in rows])
        groups["2019/" + str(group)] = [(y[idx], probs[idx], z[idx])]
    return groups


def earlier(raw, model, exclude):
    tags = {
        name: {
            t: trio.replace(r, buzz=0) if r.line in exclude else r
            for t, r in raw[name].items()
        }
        for name in trio.DAY
    }
    rows, _ = trio.issue(tags, trio.compute(tags, model))
    assert len(rows) == 1964
    if not exclude:
        trio.screen(rows)
    average = {}
    per_role = {}
    for who, group in sorted(trio.separate(rows, "recipient").items()):
        y = np.array([r["y"] for r in group], np.int64)
        probs = np.array([r["ppm"] for r in group], np.int64)
        donor = []
        for key, name in zip(("s1", "s2"), sorted(tags.keys() - {who})):
            x = [[tags[name][r[key] - j * 60].buzz for j in range(10)] for r in group]
            z = prefixes(x)
            donor.append(z)
            per_role[name + ">" + who] = [(y, probs, z * 2)]
        stacked = donor[0] + donor[1]
        assert (
            np.max(
                np.abs(stacked[:, 3] / (DENOM * 2) - np.array([r["z4"] for r in group]))
            )
            < 1e-12
        )
        average[who] = [(y, probs, stacked)]
    return {
        "encounter": {"2005": [parts[0] for parts in average.values()]},
        "recipients": average,
        "donors": per_role,
    }


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("table", type=Path)
    p.add_argument("supplement", type=Path)
    a = p.parse_args()
    data = trio.load(a.table)
    c, fit = trio.model(data)
    pairs = groups_2019(a.supplement)
    report = {}
    for removed in ((), (1792,), (1796,), trio.DISPUTED):
        setting = earlier(data, c, removed)
        report[str(removed)] = {k: analyze(pairs, v) for k, v in setting.items()}
    print(json.dumps(report, default=str, indent=2))
