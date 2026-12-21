"""Evaluate predeclared instability, variability, and two order questions."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
import hashlib
from itertools import pairwise
import json
from math import sin, tau
from pathlib import Path
from statistics import median, mean

import numpy as np
from scipy.special import expit

KEYS = ("break", "variance", "first", "second")
SCALE = 2400000
SETS = ("cces", "pascal", "other-date", "seen-date", "bombyx")
OTHERS = ("own", "shared", "against", "recipient")


def D(a, b):
    assert a > 0 and b > 0
    return abs(a - b) / max(a, b)


def contrast(g):
    x, y, z = g[-3:]
    return max(-1, min(1, 10 * (D(z, y) - D(y, x))))


def changes(a, b):
    return abs(a - b) * 10 >= max(a, b)


def contest(a, b, fa, fb, step):
    if min(len(fa), len(fb)) < step:
        return "unobserved", None
    if step == 1:
        triggers = changes(a[-1], fa[0]), changes(b[-1], fb[0])
    else:
        triggers = tuple(not min(g[-3:]) <= f[1] <= max(g[-3:]) for g, f in ((a, fa), (b, fb)))
    if not any(triggers):
        return "neither", None
    if not all(triggers):
        return ("B" if triggers[1] else "A"), int(triggers[1])
    return "both", None


def features(item, r, ch):
    fs = item["fs"]
    unit = SCALE // fs
    assert unit * fs == SCALE

    def times(ms, j=ch):
        return [(t + j * lag) * unit for t, lag, sign in ms]

    def intervals(k, known):
        return [q - p for p, q in pairwise(times(r[k] if known else r[k][-1:] + r[k + "f"]))]

    a, b, fa, fb = (intervals(k, earlier) for earlier in (True, False) for k in ("a", "b"))
    assert len(a) == 4 and len(b) == 3
    lead = times(r["b"])[-1] - times(r["a"])[-1]
    delta = lead + b[-1] - a[-1]
    delta2 = lead + 2 * (b[-1] - a[-1])
    occupied = [m[0] for m in r["a"] + r["b"]]
    assert len(occupied) == len(set(occupied)) == 9
    joint = [sum(a[:3]) / (3 * SCALE), D(a[2], a[1]), lead / SCALE]
    x = dict(
        day=item["day"],
        name=item["name"],
        group=item["group"],
        t=r["b"][-1][0],
        drift=item["drift"],
        pair=(r["A"], r["B"]),
        strict=r["strict"],
        own=[z / SCALE for z in b],
        context=joint,
        leadership=[a[-1] / SCALE, delta / SCALE],
        z=contrast(a),
        zB=contrast(b),
        earlier=int(delta < 0) - int(delta > 0),
        order=D(b[-1], b[-2]) - D(a[-1], a[-2]),
        earlier2=int(delta2 < 0) - int(delta2 > 0),
        aStop=r["astop"],
        bStop=r["bstop"],
        marks={},
    )
    if fb:
        x["break"] = int(changes(fb[0], b[-1]))
        x["marks"]["break"] = occupied + [r["bf"][0][0]]
    if len(fb) >= 2:
        x["variance"] = D(fb[0], fb[1])
        x["marks"]["variance"] = occupied + [m[0] for m in r["bf"][:2]]
        p, q = median(b), median(a[-3:])
        offset = SCALE / 100 * sin(tau * (lead + p) / q)
        scale = SCALE / 500
        y, z = fb
        x["timing"] = dict(
            median=(abs(y - p) + abs(z - p)) / scale,
            last=(abs(y - b[-1]) + abs(z - b[-1])) / scale,
            payback=(abs(y - p - offset) + abs(z - p + offset)) / scale,
            floor=abs(y + z - 2 * p) / scale,
        )
    for step, k in enumerate(("first", "second"), 1):
        what, target = contest(a, b, fa, fb, step)
        if what == "both":
            diffs = [times(r["bf"], j)[step - 1] - times(r["af"], j)[step - 1] for j in (0, 1)]
            if (
                abs(diffs[0]) < SCALE // 50
                or (step == 2 and abs(diffs[0]) == SCALE // 50)
                or diffs[0] * diffs[1] <= 0
            ):
                what = "both_ambiguous"
            else:
                target = int(diffs[0] < 0)
        x[k + "state"] = what
        if target is not None:
            x[k] = target
            x["marks"][k] = occupied + [m[0] for side in ("af", "bf") for m in r[side][:step]]
    return x


def matrix(data, ch):
    table = []
    for item in data:
        for r in item["rows"]:
            x = features(item, r, ch)
            if ch:
                y = features(item, r, 0)
                for k in ("first", "second"):
                    if k not in y:
                        x.pop(k, None)
                        x["marks"].pop(k, None)
                    else:
                        x[k] = y[k]
                        x["marks"][k] = y["marks"][k]
                    x[k + "state"] = y[k + "state"]
            table.append(x)
    table.sort(key=lambda r: (r["day"], r["name"], r["t"]))
    assert len(set((r["name"], r["t"]) for r in table)) == len(table)
    return table


def train(table, k):
    def features(r):
        return r["own"] + r["context"] + (r["leadership"] if k == "first" else [])

    def estimate(train, query, n, targets):
        dist = np.abs(train[:, :n] - np.array(query[:n])).sum(axis=1)
        # Training rows already sorted by day, filename, time.
        ix = np.argsort(np.round(dist, 12), kind="stable")[:31]
        total = float(targets[ix].sum())
        return total / 31 if k == "variance" else (1 + total) / 33

    out = []
    days = {r["day"] for r in table}
    for day in sorted(days):
        training = [r for r in table if r["group"] == "cces" and r["day"] != day and k in r]
        candidates = [r for r in table if r["day"] == day]
        if len(training) < 31:
            continue
        X = np.asarray([features(r) for r in training])
        y = np.array([r[k] for r in training])
        for r in candidates:
            v = features(r)
            own = estimate(X, v, 3, y)
            base = estimate(X, v, len(v), y)
            out.append(dict(r, train=len(training), history=own, base=base))
    return out


def macro(values, days):
    keys = sorted(set(days))
    assert len(values) == len(days) and keys
    m = np.array(days)
    return np.stack([np.mean(values[m == d], axis=0) for d in keys]).mean(axis=0)


def sign(v):
    return (v > 0).astype(float) - (v < 0).astype(float)


def chart(rows, k, target=None):
    ys = np.asarray([r[k] for r in rows], float) if target is None else np.full(len(rows), target)

    def col(c):
        return np.asarray([r[c] for r in rows], float)

    if k == "second":

        def hit(v):
            return 0.5 + 0.5 * sign(v) * (2 * ys - 1)

        return dict(
            test=hit(col("order")),
            half=np.full(len(rows), 0.5),
            always=ys,
            earlier=hit(col("earlier2")),
            reversal=hit(-col("order")),
        )
    z = col("z")
    p = col("base")

    def move(w):
        if k == "variance":
            return p + 0.015 * w
        return expit(np.log(p / (1 - p)) + 0.25 * w)

    def cost(q):
        return (ys - q) ** 2 if k == "variance" else -ys * np.log(q) - (1 - ys) * np.log1p(-q)

    d = dict(
        test=cost(move(z)),
        shared=cost(p),
        own=cost(col("history")),
        recipient=cost(move(col("zB"))),
        against=cost(move(-z)),
        derivative=z * (ys - p) * (2 if k == "variance" else 1),
    )
    if k == "first":
        d["earlier"] = cost(0.5 + 0.10 * col("earlier"))
    if k == "variance":
        d["clipped"] = cost(np.clip(move(z), 0, 1))
    return d


def aggregate(rows, k):
    if not rows:
        return {}
    mat = chart(rows, k)
    days = [r["day"] for r in rows]
    return dict(
        n=len(rows),
        dates=len(set(days)),
        **{u: float(macro(v, days)) for u, v in mat.items()},
    )


def scans(rows, k):
    used = set()
    for r in rows:
        ids = {(r["name"], v) for v in r["marks"][k]}
        assert len(ids) == len(r["marks"][k])
        if ids.isdisjoint(used):
            used.update(ids)
            yield r


def shift(rows, k):
    counting = Counter((r["name"], r["pair"]) for r in rows)
    group = [r for r in rows if counting[r["name"], r["pair"]] >= 2]
    if not group:
        return dict(n=0, dates=0, tail=None)
    daycount = Counter(r["day"] for r in group)
    blocks = defaultdict(list)
    for i, r in enumerate(group):
        blocks[r["name"], r["pair"]].append(i)
    rng = np.random.default_rng(42101 + KEYS.index(k))
    col = "order" if k == "second" else "z"
    n = 4999
    null = np.zeros(n)
    observed = 0.0
    for indices in blocks.values():
        subset = [group[j] for j in indices]
        L = len(subset)
        x = np.array([r[col] for r in subset])
        contrib = []
        for pos in range(L):
            alternate = [dict(r, **{col: float(x[i - pos])}) for i, r in enumerate(subset)]
            m = chart(alternate, k)
            benefit = m["test"] - 0.5 if k == "second" else m["shared"] - m["test"]
            contrib.append(float(benefit.sum()) / daycount[subset[0]["day"]] / len(daycount))
        observed += contrib[0]
        null += np.array(contrib)[rng.integers(L, size=n)]
    tail = (1 + int(np.sum(null >= observed - 1e-12))) / (n + 1)
    return dict(
        n=len(group),
        dates=len(daycount),
        groups=len(blocks),
        observed=observed,
        tail=tail,
    )


def missing(allrows, k):
    group = [
        r
        for r in allrows
        if k in r
        or k not in ("first", "second")
        or r[k + "state"] in ("unobserved", "both_ambiguous")
    ]
    if not group or k == "second":
        return {}
    by = []
    for target in (0, 1):
        costs = chart(group, k, target)
        by.append(costs["shared"] - costs["test"])
    worst = np.minimum(*by)
    for i, r in enumerate(group):
        if k in r:
            q = chart([r], k)
            worst[i] = q["shared"][0] - q["test"][0]
    return dict(n=len(group), gain=float(macro(worst, [r["day"] for r in group])))


def report(group, k):
    rows = [r for r in group if k in r]
    arr = {}
    byday = {}
    for day in sorted({r["day"] for r in rows}):
        sub = [r for r in rows if r["day"] == day]
        byday[day] = dict(aggregate(sub, k), target=mean(r[k] for r in sub))
    arr["total"] = aggregate(rows, k)
    arr["dates"] = byday
    arr["rows"] = len(group)
    arr["sources"] = len(set(r["name"] for r in group))
    arr["supported"] = [
        d
        for d, w in byday.items()
        if w["n"] >= 15 and (k in ("variance", "second") or 0 < w["target"] < 1)
    ]
    arr["timing_states"] = (
        Counter(r[k + "state"] for r in group) if k in ("first", "second") else {}
    )
    arr["forward"] = aggregate(list(scans(rows, k)), k)
    arr["backward"] = aggregate(list(scans(reversed(rows), k)), k)
    arr["strict"] = aggregate([r for r in rows if r["strict"]], k)
    arr["shift"] = shift(rows, k)
    arr["missing"] = missing(group, k)
    arr["omit"] = {day: aggregate([r for r in rows if r["day"] != day], k) for day in byday}
    return arr


def verdict(result, k):
    supported = result["supported"]
    need = 3 if k == "second" else 4
    if len(supported) < need:
        return "inconclusive"
    total = result["total"]
    move = result["shift"]
    if k == "second":
        if total["test"] <= max(total[n] for n in ("earlier", "always", "half")) or any(
            result["dates"][day]["test"] <= 0.5 for day in supported
        ):
            return "retire"
        if move["n"] < 50 or move["dates"] < 3 or move["tail"] > 0.05:
            return "fails shifts"
        return "passes secondary screen"
    rivals = OTHERS + (("earlier",) if k == "first" else ())
    if total["test"] >= min(total[u] for u in rivals) or total["test"] > 0.99 * total["shared"]:
        return "retire"

    def gain(t):
        return bool(t and t["test"] < t["shared"])

    if not all(gain(result["dates"][d]) for d in supported):
        return "retire"
    if not all(gain(trial) for trial in result["omit"].values()):
        return "fails date omission"
    if not all(gain(result[name]) for name in ("secondary", "forward", "backward", "strict")):
        return "fails sensor, overlap or echo control"
    if move["n"] < 50 or move["dates"] < 4 or move["tail"] > 0.05 / 3:
        return "fails shifts"
    return "passes numerical screen"


def solve(data):
    results = {}
    tables = [matrix(data, i) for i in (0, 1)]
    assert len(tables[0]) == len(tables[1])
    for key in KEYS:
        x, y = (train(t, key) if key != "second" else t for t in tables)
        for group in SETS:
            sub = [r for r in x if r["group"] == group]
            result = report(sub, key)
            result["secondary"] = aggregate([r for r in y if r["group"] == group and key in r], key)
            result["abstain_training"] = sum(r["group"] == group for r in tables[0]) - len(sub)
            result["decision"] = verdict(result, key)
            results.setdefault(group, {})[key] = result
    for group in SETS:
        base = [r for r in tables[0] if r["group"] == group and "timing" in r]
        if base:
            results[group]["two_gap"] = {
                k: float(
                    macro(
                        np.array([r["timing"][k] for r in base]),
                        [r["day"] for r in base],
                    )
                )
                for k in base[0]["timing"]
            }
    return results


def test():
    assert D(10, 9) == 0.1 and changes(10, 9) and not changes(100, 91)
    assert contrast([100, 100, 89]) == 1 and contrast([100, 90, 90]) == -1
    assert contest([100] * 4, [80] * 3, [125], [85], 1) == ("A", 0)
    assert contest([100] * 4, [80] * 3, [125, 100], [90, 83], 2) == ("B", 1)
    assert contest([100] * 4, [80] * 3, [], [90, 83], 2) == ("unobserved", None)
    assert macro(np.array([1.0, 1.0, 1.0, -1.0]), ["p", "p", "p", "q"]) == 0
    r = dict(z=1, zB=-1, base=0.2, history=0.4, order=-1, earlier=0, earlier2=1)
    for k in KEYS[:-1]:
        s = chart([dict(r, **{k: 1})], k)
        assert s["test"] < s["shared"] < s["against"] and s["derivative"] > 0
    a = chart([dict(r, second=1)], "second")
    assert a["reversal"] == 1 and a["test"] == 0


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("source", nargs="?", type=Path)
    p.add_argument("destination", nargs="?", type=Path)
    opts = p.parse_args()
    test()
    if opts.source:
        raw = opts.source.read_bytes()
        data = list(map(json.loads, raw.splitlines()))
        assert len(data) == 334 and len({row["name"] for row in data}) == 334
        result = solve(data)
        result["sha256"] = hashlib.sha256(raw).hexdigest()
        with opts.destination.open("x") as f:
            json.dump(result, f, indent=2, sort_keys=True)
        for u in SETS:
            print(
                u,
                [(k, result[u][k]["total"].get("n"), result[u][k]["decision"]) for k in KEYS],
            )
        print("ANGLES_SCORED", result["sha256"])
