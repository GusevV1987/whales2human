"""Can alignment of two donors' occupied minutes forecast a third tag?

Use only the archival studies in plan.md. No inference of exact coincidence.
All timestamps here are in integer deciseconds.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
import json
from math import log
from pathlib import Path
from statistics import mean
import sys

import numpy as np
from scipy.special import expit, logit

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "foraging")]
import norway  # noqa:E402
import trio  # noqa:E402

MIN = 600
BETA = 4 * log(1.25)


@dataclass(frozen=True)
class Forecast:
    name: str
    year: int
    t: int
    u: int
    v: int
    x: tuple
    z: tuple
    p: float
    y: int
    quiet: bool
    decoy: tuple | None


def early(data, fit, changes=()):
    selected = {
        k: {
            t: replace(v, buzz=0) if v.line in changes else v
            for t, v in data[k].items()
        }
        for k in trio.DAY
    }
    cases, flow = trio.issue(selected, trio.compute(selected, fit))
    if not changes:
        trio.screen(cases)
    result = []
    for case in cases:
        b = case["recipient"]
        a, c = sorted(set(trio.DAY) - {b})
        u, v = case["s1"], case["s2"]

        def flags(k, end):
            return tuple(selected[k][end - 60 * j].buzz for j in range(10))

        result.append(
            Forecast(
                b,
                2005,
                10 * case["time"],
                10 * u,
                10 * v,
                flags(a, u),
                flags(c, v),
                case["baseline"],
                case["y"],
                case["quiet"],
                None,
            )
        )
    return result, flow


def history(rec, t):
    """Return the donor's newest available start and ten newest-first labels."""
    last = t - 2 * MIN
    last -= (last - min(rec)) % MIN
    start = last - 9 * MIN
    if start < norway.START or last + MIN > norway.END:
        return None
    blocks = [rec.get(last - i * MIN) for i in range(10)]
    if not all(b and b.eligible and b.buzz in (0, 1) for b in blocks):
        return None
    return last, tuple(int(b.buzz) for b in blocks)


def later(path):
    data = norway.load(path)
    model, info = norway.fit(data)
    assert info["n"] == 3499
    out = []
    c = Counter()
    for B, A in (("255b", "255c"), ("255c", "255b")):
        seq = data[B]
        for t, r in sorted(seq.items()):
            if t < norway.START or t + MIN > norway.END:
                continue
            features = norway.predictors(seq, t)
            if features is None or r.buzz not in (0, 1):
                c["recipient"] += 1
                continue
            x = history(data[A], t)
            z = history(data["255d"], t)
            if x is None or z is None:
                c["donor history"] += 1
                continue
            u, a = x
            v, b = z
            placebo = history(data["254a"], t)
            if not placebo:
                c["missing decoy"] += 1
            else:
                assert placebo[0] == v
            p = max(
                0.000001,
                min(
                    0.999999, round(float(expit(model.forecast(features))) * 1e6) / 1e6
                ),
            )
            prev = all(not seq[t - i * MIN].buzz for i in range(1, 4))
            out.append(
                Forecast(
                    B,
                    2019,
                    t,
                    u,
                    v,
                    a,
                    b,
                    p,
                    int(r.buzz),
                    prev,
                    placebo[1] if placebo else None,
                )
            )
            c["kept"] += 1
    return out, c


def occupied_overlap(u, v):
    # Entry i represents [u-600i, u-600i+600), similarly for the other donor.
    dt = (u - v) - MIN * np.subtract.outer(np.arange(10), np.arange(10))
    w = np.maximum(0, MIN - np.abs(dt))
    assert w.sum() == 10 * MIN - abs(u - v) and abs(u - v) < MIN
    return w


def numerator(item, rotate=True):
    w = occupied_overlap(item.u, item.v)

    def centered(a):
        scaled = 10 * np.array(a, dtype=np.int64) - sum(a)
        return np.stack([np.roll(scaled, j) for j in range(10)]) if rotate else scaled

    value = centered(item.x) @ w @ centered(item.z).T
    if rotate:
        assert np.all(value.sum(0) == 0) and np.all(value.sum(1) == 0)
    return value, 100 * int(w.sum())


def max_matches(r):
    # With exactly one start in each occupied minute, earliest compatible
    # intervals can be matched greedily without sacrificing cardinality.
    a = sorted(r.u - i * MIN for i, m in enumerate(r.x) if m)
    b = sorted(r.v - i * MIN for i, m in enumerate(r.z) if m)
    i = j = k = 0
    while i < len(a) and j < len(b):
        if a[i] + MIN <= b[j]:
            i += 1
        elif b[j] + MIN <= a[i]:
            j += 1
        else:
            i += 1
            j += 1
            k += 1
    return k


def assess(records, controls=False, writer=None):
    a = np.array([r.p for r in records])
    eta = logit(a)
    y = np.array([r.y for r in records])
    table = [numerator(r, controls) for r in records]
    values = np.stack([n / d for n, d in table])
    j = values[:, 0, 0] if controls else values
    change = (
        np.array([mean((trio.contrast(r.x), trio.contrast(r.z))) for r in records])
        * 0.125
    )
    pred = np.stack(
        [eta, eta + BETA * j, eta - BETA * j, eta + change, eta + change + BETA * j],
        axis=1,
    )
    loss = np.logaddexp(0, (1 - 2 * y[:, None]) * pred)
    brier = (expit(pred) - y[:, None]) ** 2
    if writer:
        for i, r in enumerate(records):
            writer.writerow(
                [
                    r.year,
                    r.name,
                    r.t,
                    r.u,
                    r.v,
                    r.y,
                    round(r.p * 1e6),
                    int(table[i][0][0, 0]),
                    table[i][1],
                    float(expit(pred[i, 1])),
                    int(r.quiet),
                ]
            )
    group = defaultdict(list)
    for i, r in enumerate(records):
        group[r.name].append(i)

    def macro(v, valid=None):
        if valid is None:
            valid = np.ones(len(records), bool)
        keep = [
            v[ix][valid[ix]].mean(axis=0) for ix in group.values() if valid[ix].any()
        ]
        assert keep
        return np.mean(keep, axis=0)

    roles = {}
    enough = True
    for key, ix in sorted(group.items()):
        yes, no = int((j[ix] > 0).sum()), int((j[ix] < 0).sum())
        starts = int(y[ix].sum())
        good = min(yes, no) >= 10 and min(starts, len(ix) - starts) >= 5
        enough &= good
        roles[key] = dict(
            n=len(ix),
            starts=starts,
            positive=yes,
            negative=no,
            zero=len(ix) - yes - no,
            loss=loss[ix].mean(axis=0).tolist(),
            support=good,
        )
    loss_mean = macro(loss)
    out = dict(
        n=len(records),
        support=enough,
        roles=roles,
        loss=loss_mean.tolist(),
        brier=macro(brier).tolist(),
        gain=float(loss_mean[0] - loss_mean[1]),
        adjusted_gain=float(loss_mean[3] - loss_mean[4]),
    )
    if not controls:
        return out
    # Keeping A unchanged and rotating C, or jointly rotating both ten-bin histories.
    shift = np.logaddexp(
        0, (1 - 2 * y[:, None, None]) * (eta[:, None, None] + BETA * values)
    )
    shifted = macro(shift)
    assert abs(shifted[0, 0] - loss_mean[1]) < 1e-11
    out.update(
        rotate_loss=shifted.tolist(),
        rotate_rank=int((shifted <= shifted[0, 0] + 1e-12).sum()),
        one_beaten=int((shifted[0, 1:] > shifted[0, 0] + 1e-12).sum()),
        any_max_match=sum(max_matches(q) > 0 for q in records),
    )
    ok = np.array([r.quiet for r in records])
    out["quiet"] = dict(n=int(ok.sum()), gain=float(macro(loss[:, 0] - loss[:, 1], ok)))
    for name, bins in (
        ("hour", [q.t // 36000 for q in records]),
        ("recipient", [q.name for q in records]),
    ):
        out["remove_" + name] = {
            str(k): float(macro(loss[:, 0] - loss[:, 1], np.array(bins) != k))
            for k in set(bins)
        }
    return out


def run(csvpath, rpath, writer):
    data = trio.load(csvpath)
    fit, _ = trio.model(data)
    first, f1 = early(data, fit)
    last, f2 = later(rpath)
    assert all(
        MIN <= r.t - r.u - MIN < 2 * MIN and MIN <= r.t - r.v - MIN < 2 * MIN
        for r in first + last
    )
    s, t = [assess(v, True, writer) for v in (first, last)]
    changes = {
        str(rem): assess(early(data, fit, rem)[0])["gain"]
        for rem in ((1792,), (1796,), trio.DISPUTED)
    }
    common = [r for r in last if r.decoy is not None]
    actual = assess(common)["loss"][1]
    decoy = assess([replace(r, z=r.decoy) for r in common])["loss"][1]
    support = s["support"] and t["support"]
    effect = mean([s["gain"], t["gain"]])
    lead = effect >= 0.0001 and all(
        v["loss"][1] < min(v["loss"][0], v["loss"][2]) for v in (s, t)
    )
    robust = (
        decoy > actual
        and min(changes.values()) > 0
        and all(
            min(
                v["adjusted_gain"],
                v["quiet"]["gain"],
                *v["remove_hour"].values(),
                *v["remove_recipient"].values(),
            )
            > 0
            and v["one_beaten"] == 9
            for v in (s, t)
        )
    )
    verdict = (
        "inconclusive"
        if not support
        else "retire"
        if not lead
        else "timing lead"
        if robust
        else "unstable"
    )
    return dict(
        verdict=verdict,
        gain=effect,
        flow2005=f1,
        flow2019=f2,
        year2005=s,
        year2019=t,
        changes=changes,
        comparison2019=dict(n=len(common), actual=actual, decoy=decoy),
    )


def test():
    marks = (1, 0) * 5
    r = Forecast("test", 0, 7200, 6000, 6000, marks, marks, 0.5, 0, False, None)
    n, d = numerator(r)
    assert n[0, 0] / d == 0.25 and n[0, 1] / d == -0.25
    assert not numerator(replace(r, z=(1,) * 10))[0].any()
    assert max_matches(r) == 5 and max_matches(replace(r, z=marks[::-1])) == 0
    assert max_matches(replace(r, z=marks[::-1], v=5999)) == 4
    assert max_matches(replace(r, z=marks[::-1], v=6001)) == 5
    assert occupied_overlap(6000, 5401).sum() == 5401
    assert abs(expit(BETA * 0.25) - 1.25 / 2.25) < 1e-14


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("s23", nargs="?", type=Path)
    ap.add_argument("s160", nargs="?", type=Path)
    ap.add_argument("--cases", type=Path)
    arg = ap.parse_args()
    test()
    if not arg.s23:
        print("Timing, sign and rotation controls passed")
    elif arg.cases:
        with arg.cases.open("x", newline="") as stream:
            w = csv.writer(stream)
            w.writerow(
                "year target t u v y ppm numerator denominator forecast quiet".split()
            )
            answer = run(arg.s23, arg.s160, w)
        print(json.dumps(answer, indent=2, sort_keys=True))
    else:
        print(json.dumps(run(arg.s23, arg.s160, None), indent=2, sort_keys=True))
