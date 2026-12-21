"""Historical test of two timing contrasts on S23, using the S95T clocks."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
from hashlib import sha256
import json
from math import isfinite, log1p
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.special import expit, logit

PIN = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
DAY = {
    "sw05_199a": 13 * 3600 + 5 * 60 + 47,
    "sw05_199b": 14 * 3600 + 43 * 60 + 15,
    "sw05_199c": 16 * 3600 + 57 * 60 + 12,
}
DISPUTED = (1792, 1796)


@dataclass(frozen=True)
class Bin:
    line: int
    depth: float
    work: float
    exposure: bool
    signal: float
    buzz: int


def load(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Unexpected S23 file")
    tags = defaultdict(dict)
    found = []
    with path.open() as f:
        for i, r in enumerate(csv.DictReader(f), start=2):
            tag = r["tagid"]
            start = round(float(r["sfromtot"])) + DAY.get(tag, 0)
            assert start not in tags[tag] and r["buzz"] in ("0", "1")
            if i in DISPUTED:
                assert tag == "sw05_199a" and int(r["buzz"]) == 1
                found.append(i)
            value = float("nan") if r["RL"] == "NA" else float(r["RL"])
            tags[tag][start] = Bin(
                i,
                float(r["depth"]),
                log1p(float(r["ODBA"])),
                r["experiment"] != "Baseline",
                value,
                int(r["buzz"]),
            )
    assert (
        len(tags) == 12
        and tuple(found) == DISPUTED
        and sum(map(len, tags.values())) == 9928
    )
    for tag in DAY:
        assert set(np.diff(sorted(tags[tag]))) == {60}
    return tags


def prior(record, t):
    history = [record.get(t - i * 60) for i in range(1, 11)]
    if not all(history):
        return None
    if any(not isfinite(r.signal) for r in history):
        return None
    now = record[t].depth
    delta = now - history[0].depth
    x = [
        now,
        delta,
        now - history[2].depth,
        abs(delta),
        *(now >= s for s in (50, 200, 600)),
        history[0].work,
        mean(r.work for r in history[:3]),
        mean(r.exposure for r in history),
        any(r.signal > 0 for r in history),
        history[0].buzz,
        mean(r.buzz for r in history[:3]),
        mean(r.buzz for r in history),
    ]
    assert all(map(isfinite, x))
    return x


def model(tags):
    x, y = [], []
    for name in sorted(tags.keys() - DAY.keys()):
        for t, r in sorted(tags[name].items()):
            feat = prior(tags[name], t)
            if feat is not None:
                x.append(feat)
                y.append(r.buzz)
    mat = np.array(x, dtype=float)
    center = mat.mean(axis=0)
    spread = mat.std(axis=0)
    spread[spread == 0] = 1

    def design(x):
        return np.column_stack([np.ones(len(x)), (np.asarray(x) - center) / spread])

    X = design(x)
    penalty = np.diag([0.0] + [10.0] * mat.shape[1])
    beta = np.zeros(X.shape[1])
    for _ in range(80):
        p = expit(X @ beta)
        grad = X.T @ (p - y) + penalty @ beta
        if np.max(np.abs(grad)) < 1e-8:
            return lambda x: design(x) @ beta, dict(
                train=len(y), starts=sum(y), residual=float(np.max(abs(grad)))
            )
        beta -= np.linalg.solve((X.T * (p * (1 - p))) @ X + penalty, grad)
    raise ValueError("Solver failed")


def compute(records, forecast):
    estimates = {}
    for name, series in records.items():
        xs = {t: prior(series, t) for t in series}
        order = [t for t, x in xs.items() if x is not None]
        eta = forecast([xs[t] for t in order])
        estimates[name] = dict(zip(order, map(float, eta), strict=True))
    return estimates


def latest(t, tag, delay):
    # Latest A minute whose end is no later than t-delay.
    u = t - 60 - delay
    return u - (u - DAY[tag]) % 60


def contrast(bits, k=4):
    return mean(bits[:k]) - mean(bits)


def issue(data, signals, delay=60):
    counted = Counter()
    rows = []
    for tag, B in sorted(data.items()):
        donors = sorted(data.keys() - {tag})
        for t, r in sorted(B.items()):
            if t not in signals[tag]:
                counted["own history"] += 1
                continue
            u = [latest(t, a, delay) for a in donors]
            if any(
                s not in signals[a] or s - 60 not in signals[a]
                for a, s in zip(donors, u)
            ):
                counted["donor coverage"] += 1
                continue
            assert all(delay <= t - s - 60 < delay + 60 for s in u)
            inputs = [[s - 60 * j for j in range(10)] for s in u]
            vals = [
                [data[a][v].buzz for v in times] for a, times in zip(donors, inputs)
            ]
            expected = [
                [
                    float(expit(signals[a][v])) if v in signals[a] else None
                    for v in times
                ]
                for a, times in zip(donors, inputs)
            ]
            residual = mean(
                vals[j][k] - expected[j][k] for j in range(2) for k in range(2)
            )
            per = [contrast(v) for v in vals]
            x = mean(per)
            z7 = mean(contrast(v, 7) for v in vals)
            active = [
                data[a][v].signal for a, times in zip(donors, inputs) for v in times
            ]
            active.extend(B[t - k * 60].signal for k in range(1, 11))
            eta = signals[tag][t]
            ppm = int(np.clip(np.rint(expit(eta) * 1e6), 1, 999999))
            p = ppm / 1e6
            rec = dict(
                recipient=tag,
                time=t,
                hour=t // 3600,
                line=r.line,
                s1=u[0],
                s2=u[1],
                y=r.buzz,
                z4=x,
                z7=z7,
                ppm=ppm,
                baseline=p,
                forward=float(expit(logit(p) + 0.125 * x)),
                reverse=float(expit(logit(p) - 0.125 * x)),
                seven=float(expit(logit(p) + 0.01 * z7)),
                unrounded=float(expit(eta)),
                old=float(expit(eta + 0.5 * residual)),
                quiet=not any(B[t - 60 * k].buzz for k in range(1, 4)),
                no_level=all(isfinite(v) and v <= 0 for v in active),
            )
            for who, dx in zip(donors, per):
                rec[who] = float(expit(logit(p) + 0.125 * dx))
            if all(None not in v for v in expected):
                move = mean(contrast(v) for v in expected)
                rec.update(
                    context=float(expit(logit(p) + 0.125 * move)),
                    innovation=float(expit(logit(p) + 0.125 * (x - move))),
                )
            rows.append(rec)
            counted["kept"] += 1
    return rows, counted


def separate(rows, key):
    g = defaultdict(list)
    for r in rows:
        g[r[key]].append(r)
    return g


def errors(rows, pred):
    v = np.array([r[pred] for r in rows])
    y = np.array([r["y"] for r in rows])
    return -np.log(np.where(y, v, 1 - v)), (v - y) ** 2


def metrics(rows, keys):
    base, _ = errors(rows, "baseline")
    result = {}
    for k in keys:
        err, sq = errors(rows, k)
        delta = base - err
        result[k] = dict(
            loss=float(err.mean()),
            brier=float(sq.mean()),
            gain=float(delta.mean()),
            win=int((delta > 1e-12).sum()),
            tie=int((abs(delta) <= 1e-12).sum()),
            loss_count=int((delta < -1e-12).sum()),
        )
    return result


def profile(rows, keys=("baseline", "forward", "reverse", "seven")):
    groups = separate(rows, "recipient")
    parts = {}
    for who, v in sorted(groups.items()):
        parts[who] = dict(
            minutes=len(v), starts=sum(q["y"] for q in v), values=metrics(v, keys)
        )
    if set(parts) != set(DAY):
        return dict(support=False, n=len(rows), parts=parts)
    macro = {
        k: {
            m: mean(s["values"][k][m] for s in parts.values())
            for m in ("loss", "brier", "gain")
        }
        for k in keys
    }
    return dict(
        parts=parts,
        n=len(rows),
        support=all(v["minutes"] >= 100 and v["starts"] >= 10 for v in parts.values()),
        starts=sum(r["y"] for r in rows),
        macro=macro,
    )


def rotation(rows):
    rng = np.random.default_rng(374)
    arrays = []
    for tag, data in sorted(separate(rows, "recipient").items()):
        block = sorted(data, key=lambda r: r["time"])
        x = np.array([r["z4"] for r in block]) * 0.125
        eta = logit(np.array([r["baseline"] for r in block]))
        y = np.array([r["y"] for r in block])
        old = errors(block, "baseline")[0].mean()
        effects = [
            old - np.logaddexp(0, (1 - 2 * y) * (eta + np.roll(x, k))).mean()
            for k in range(len(x))
        ]
        offsets = np.r_[0, rng.integers(0, len(block), size=9999)]
        arrays.append(np.array(effects)[offsets])
    z = np.mean(arrays, axis=0)
    return dict(
        observed=float(z[0]),
        tail=float((1 + sum(z[1:] >= z[0] - 1e-12)) / 10000),
        alternative_mean=float(z[1:].mean()),
    )


def screen(rows):
    primary = profile(
        rows, ("baseline", "forward", "reverse", "seven", "old", "unrounded")
    )
    assert primary["n"] == 1964 and primary["starts"] == 340
    for name, target in (("unrounded", 0.066767), ("old", 0.066958)):
        if abs(primary["macro"][name]["brier"] - target) > 0.00000051:
            raise ValueError(("benchmark", name, primary["macro"][name]))
    return primary


def run(tags):
    forecast, fit = model(tags)
    assert fit["train"] == 7182 and fit["starts"] == 830
    data = {t: tags[t] for t in DAY}
    signals = compute(data, forecast)
    rows, flow = issue(data, signals)
    primary = screen(rows)
    rot = rotation(rows)
    assert abs(primary["macro"]["forward"]["gain"] - rot["observed"]) < 1e-12
    delete = {
        i: profile([r for r in rows if r["hour"] != i])["macro"]["forward"]["gain"]
        for i in sorted(set(r["hour"] for r in rows))
    }
    alternative = profile(
        [r for r in rows if "context" in r],
        ("baseline", "forward", "context", "innovation"),
    )
    lag, _ = issue(data, signals, 120)
    ids = {r["line"] for r in lag} & {r["line"] for r in rows}
    older = [profile([r for r in table if r["line"] in ids]) for table in (rows, lag)]
    directed = {
        who: metrics(group, [a for a in sorted(DAY) if a != who])
        for who, group in separate(rows, "recipient").items()
    }
    changes = {}
    for omit in ((1792,), (1796,), DISPUTED):
        updated = {
            name: {
                t: replace(r, buzz=0) if r.line in omit else r for t, r in seq.items()
            }
            for name, seq in data.items()
        }
        changed, _ = issue(updated, compute(updated, forecast))
        assert [v["line"] for v in rows] == [v["line"] for v in changed]
        changes[str(omit)] = profile(changed)
    pairs_pass = all(
        r["values"]["forward"]["loss"]
        < min(r["values"][v]["loss"] for v in ("baseline", "reverse"))
        for r in primary["parts"].values()
    )
    stable = (
        rot["tail"] <= 0.05 and min(delete.values()) > 0 and rot["observed"] >= 0.0001
    )
    verdict = (
        "inconclusive"
        if not primary["support"]
        else (
            "lead"
            if pairs_pass and stable
            else "retire on trio"
            if not pairs_pass
            else "unstable"
        )
    )
    return rows, dict(
        verdict=verdict,
        training=fit,
        flow=flow,
        primary=primary,
        rotation=rot,
        omit_hours=delete,
        individual=directed,
        toggles=changes,
        context=alternative,
        lag=older,
        quiet=profile([r for r in rows if r["quiet"]]),
        no_level=profile([r for r in rows if r["no_level"]]),
    )


def tests():
    for name, t in DAY.items():
        assert latest(t + 120, name, 60) == latest(t + 179, name, 60) == t
        assert latest(t + 119, name, 60) == t - 60
    assert contrast([1] * 10) == 0 and contrast([1, 1, 1, 1] + [0] * 6) == 0.6


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("source", nargs="?", type=Path)
    p.add_argument("--cases", type=Path)
    a = p.parse_args()
    tests()
    if not a.source:
        print("Clock and activity tests passed")
    else:
        rows, report = run(load(a.source))
        if a.cases:
            with a.cases.open("x", newline="") as f:
                keys = "recipient time s1 s2 line y z4 z7 ppm forward".split()
                write = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
                write.writeheader()
                write.writerows(rows)
        print(json.dumps(report, indent=2))
