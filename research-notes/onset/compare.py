"""Separate prior click and onset information from annotated endings in the #465 risk sets."""

from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, combinations
from math import exp, log1p, sqrt
from pathlib import Path
from statistics import mean
import csv
import json

import numpy as np

D = 10**22
RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DAYS = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
EDGES = [D // 4, D // 2, D, 3 * D // 2, 2 * D, 3 * D, 4 * D, 6 * D, 10 * D]


def table(file, pin):
    if sha256(file.read_bytes()).hexdigest() != pin:
        raise ValueError("Use the original public table")
    with file.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def stamp(x):
    q = Fraction(x) * D
    assert q.denominator == 1
    return q.numerator


@dataclass
class Event:
    index: int
    tag: str
    role: str
    start: int
    count: int
    gaps: tuple
    taken: bool = False
    cluster: int = 0

    @property
    def clicks(self):
        return tuple(accumulate(self.gaps, initial=self.start))

    @property
    def complete(self):
        return self.count <= 40 and len(self.gaps) == self.count - 1

    @property
    def last(self):
        return self.start + sum(self.gaps)


def load(folder):
    dates = {
        r["codaNUM2018"]: datetime.strptime(r["Date"].replace("-", "/"), "%d/%m/%Y")
        .date()
        .isoformat()
        for r in table(folder / "S01/DominicaCodas.csv", DAYS)
        if r["Date"]
    }
    grouped = defaultdict(list)
    assigned = defaultdict(Counter)
    path = folder / "S88A/dswp-2014-2016-retagged-maor-2025.csv"
    for i, r in enumerate(table(path, RETAG), 2):
        name = r["Tag"]
        n = int(r["nClicks"])
        gaps = []
        for j in range(1, min(41, n)):
            a = r[f"ICI{j}"]
            if not a or stamp(a) <= 0:
                break
            gaps.append(stamp(a))
        grouped[name].append(Event(i, name, r["Focal"], stamp(r["TsTo"]), n, tuple(gaps)))
        if r["codaNUM2018"] in dates:
            assigned[name][dates[r["codaNUM2018"]]] += 1
    day = {k: v.most_common(1)[0][0] for k, v in assigned.items()}
    assert set(grouped) == set(day) and all(
        day[k].startswith("2016") for k in ("sw115b", "sw133b", "sw134a")
    )
    by_day = defaultdict(list)
    for name, calls in grouped.items():
        calls.sort(key=lambda r: (r.start, r.index))
        for r in calls:
            by_day[day[name], r.count].append(r)
    for batch in by_day.values():
        for p, q in combinations(batch, 2):
            if p.tag == q.tag or "1.0" not in (p.role, q.role):
                continue
            if len(p.gaps) == len(q.gaps) and all(
                abs(a - b) <= D // 500 for a, b in zip(p.gaps, q.gaps)
            ):
                p.taken = q.taken = True
    return day, grouped


def intervals(track):
    end = {}
    for r in track:
        k = len(end)
        if k and r.start > end[k] + 30 * D:
            k += 1
        r.cluster = max(1, k)
        end[r.cluster] = max(r.last, end.get(r.cluster, r.last))
    own = [r for r in track if r.role == "1.0"]
    blocked = [r.last for r in track if r.role == "0.0" and not r.complete]
    veto = [r for r in track if r.taken]
    keep = []
    flow = Counter()
    for i, c in enumerate(own):
        t = c.last
        nxt = own[i + 1] if i + 1 < len(own) else None
        event = nxt is not None and nxt.cluster == c.cluster and nxt.start <= t + 60 * D
        stop = nxt.start if event else min(t + 60 * D, end[c.cluster])
        for z in blocked:
            if t < z <= stop:
                stop, event = z, False
        if not c.complete:
            flow["unknown"] += 1
        elif (
            c.taken
            or (nxt and nxt.taken)
            or any(r.start <= stop and r.last >= t - 60 * D for r in veto)
        ):
            flow["duplicate"] += 1
        elif nxt and nxt.start <= t:
            flow["overlap"] += 1
        elif any(z <= t <= z + 7 * D for z in blocked):
            flow["blocked"] += 1
        elif stop <= t:
            flow["no_follow"] += 1
        else:
            keep.append((t, stop - t, event))
            flow["kept"] += 1
    return keep, flow


def inputs(track):
    others = [z for z in track if z.role == "0.0" and not z.taken]
    ends = sorted(z.last for z in others if z.complete)
    own = sorted(z.last for z in track if z.role == "1.0" and z.complete and not z.taken)
    clicks = sorted((x, i) for i, r in enumerate(others) for x in r.clicks)
    marks = [t for t, j in clicks]
    starts = [r.start for r in others]

    def columns(t):
        cut = t - D // 4
        a, b, c = map(lambda x: bisect_right(ends, x), (t - 60 * D, t - 2 * D, cut))
        w = bisect_right(own, t) - bisect_right(own, t - 60 * D)
        shown = [bisect_right(starts, t - p) for p in EDGES]
        ages = [left > right for left, right in zip(shown, shown[1:])]
        last = dict(
            (j, z) for z, j in clicks[bisect_right(marks, t - 2 * D) : bisect_right(marks, cut)]
        )
        pause = any(v <= t - D // 2 for v in last.values())
        after = any(others[i].last > t for i in last)
        return (
            log1p(b - a),
            log1p(w),
            bisect_right(ends, t) > b,
            c > b,
            *ages,
            bool(last),
            bisect_right(ends, t - D // 2) > b,
            pause,
            after,
        )

    return columns


BASE = (0, 1)
AGE = (*BASE, *range(4, 12))
MAIN = (*AGE, 12)
MODELS = {
    "original": (BASE, 2),
    "quarter": (BASE, 3),
    "age": (AGE, 3),
    "main": (MAIN, 3),
    "narrow": (MAIN, 13),
    "observed_pause": (MAIN, 14),
}


def panels(day, groups):
    flow = Counter()
    records = defaultdict(list)
    for k, track in sorted(groups.items()):
        risk, status = intervals(track)
        flow.update(status)
        use = inputs(track)
        for i, (start, dt, hit) in enumerate(risk):
            if hit:
                # First row is the observed event. Each other row is evaluated
                # at this same elapsed time relative to its own origin.
                cases = [i] + [j for j, item in enumerate(risk) if i != j and item[1] >= dt]
                records[day[k]].append([use(risk[j][0] + dt) for j in cases])
    data = {}
    for name, tables in sorted(records.items()):
        x = np.vstack([np.asarray(z, float) for z in tables])
        assert np.all(x[:, 3] <= x[:, 12]) and np.all(x[:, 13] <= x[:, 14])
        first = np.cumsum([0] + list(map(len, tables[:-1])))
        data[name] = (x, first)
    y = np.vstack([x[i] for x, i in data.values()])
    basic = (flow["kept"], len(y), int(sum(y[:, 2])), int(sum(y[:, 3])))
    print("Startup", basic, dict(flow), flush=True)
    assert basic == (996, 959, 135, 105)
    return data


def test():
    row = Event(1, "tag", "0.0", D, 3, (D, 2 * D))
    assert not row.taken
    p = inputs([row])(3 * D)
    assert p[12] and not p[3] and p[14] and not p[13] and p[15]
    assert not inputs([row])(D)[12]
    q = inputs([row])(4 * D + D // 4)
    assert q[3] and q[12] and not q[14]
    assert not inputs([row])(6 * D)[3]


def subset(data, columns):
    # Keep the extra retrospective diagnostic column out of every fit.
    assert max(columns) < 15
    return {k: (np.ascontiguousarray(x[:, columns]), i) for k, (x, i) in data.items()}


def loss(v, x, starts, deriv=False):
    linear = x @ v
    counts = np.diff(np.r_[starts, len(x)])
    stable = np.exp(linear - np.repeat(np.maximum.reduceat(linear, starts), counts))
    weights = stable / np.repeat(np.add.reduceat(stable, starts), counts)
    if not deriv:
        return np.log(weights[starts])
    weighted = weights[:, None] * x
    u = np.add.reduceat(weighted, starts, axis=0)
    return (x[starts] - u).sum(axis=0), x.T @ weighted - u.T @ u


def fit(selection):
    p = next(iter(selection.values()))[0].shape[1]
    b = np.zeros(p)
    for _ in range(100):
        grad = -b.copy()
        hess = np.eye(p)
        for x, starts in selection.values():
            g, h = loss(b, x, starts, True)
            grad += g
            hess += h
        step = np.linalg.solve(hess, grad)
        b += step
        if max(abs(step)) < 1e-10:
            return b
    raise ArithmeticError("Unconverged fit")


def predict(d):
    full = float(fit(d)[-1])
    slopes = []
    scores = {}
    for key in d:
        beta = fit({k: v for k, v in d.items() if k != key})
        slopes.append(float(beta[-1]))
        scores[key] = loss(beta, *d[key])
    return full, slopes, scores


def review(data):
    def metrics(gains):
        values = list(gains.values())
        selected = [x for x in values if len(x) >= 10]
        return dict(
            per_event=float(np.concatenate(values).mean()),
            equal_date=float(np.mean([v.mean() for v in values])),
            wins=sum(int(g.mean() > 0) for g in selected),
            dates=len(selected),
            per_date={k: (len(v), float(v.mean())) for k, v in gains.items()},
        )

    cache = {}
    results = {}
    for name, (base, extra) in MODELS.items():
        if base not in cache:
            cache[base] = predict(subset(data, base))[2]
        coefficient, drops, scores = predict(subset(data, base + (extra,)))
        gains = {k: v - cache[base][k] for k, v in scores.items()}
        se = stdev_mean(drops)
        results[name] = dict(
            beta=coefficient,
            ratio=exp(coefficient),
            ci=[exp(coefficient + z * se) for z in (-1.96, 1.96)],
            **metrics(gains),
        )
        print(name, len(data), results[name]["ratio"], results[name]["per_event"], flush=True)
    return results


def stdev_mean(values):
    n = len(values)
    center = mean(values)
    return sqrt((n - 1) / n * sum((v - center) ** 2 for v in values))


def analyze(data):
    largest = max(data, key=lambda k: len(data[k][1]))
    rs = {k: x[indices] for k, (x, indices) in data.items()}
    diff = {k: v[(v[:, 12] == 1) & (v[:, 3] == 0)] for k, v in rs.items()}
    clicks = {k: len(x) for k, x in diff.items()}
    ends = {k: int(v[:, 3].sum()) for k, v in rs.items()}
    support = all(
        sum(v.values()) >= 20 and sum(i > 0 for i in v.values()) >= 3 for v in (clicks, ends)
    )
    n_late = sum(int(v[:, 15].sum()) for v in diff.values())
    head = review(data)
    assert (
        0.780 < head["original"]["ratio"] < 0.782
        and abs(head["original"]["per_event"] - 0.001436) < 1e-6
    )
    smaller = review({k: v for k, v in data.items() if k != largest})
    main = head["main"]
    left = smaller["main"]
    passes = (
        main["ci"][1] < 1
        and main["beta"] < 0
        and main["per_event"] > 0
        and main["equal_date"] > 0
        and 2 * main["wins"] > main["dates"]
        and left["beta"] < 0
        and left["per_event"] > 0
    )
    decision = (
        "inconclusive"
        if not support or main["dates"] < 4
        else ("passes annotation screen" if passes else "fails annotation screen")
    )
    return dict(
        click_only=clicks,
        ends=ends,
        late_in_click_only=n_late,
        dominant=largest,
        full=head,
        omit=smaller,
        decision=decision,
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    test()
    trials = panels(*load(args.folder))
    result = analyze(trials)
    with args.output.open("x") as handle:
        json.dump(result, handle, indent=2, allow_nan=False)
    print("Result", result["decision"])
