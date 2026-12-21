"""Summarize precommitted phase forecasts. Do not pool cohorts or count clicks as days."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
import json
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from phase import estimate, MS, tests  # noqa:E402
from envelope import solve, compact  # noqa:E402


def groups(rows, key):
    out = defaultdict(list)
    for record in rows:
        out[record[key]].append(record)
    return out


def macro(rows, field="saving", by="day"):
    if not rows:
        return None
    return mean(mean(x[field] for x in sub) for sub in groups(rows, by).values())


def support(rows):
    g = groups(rows, "day")
    signs = {np.sign(v["x"]) for v in rows}
    strong = sum(len(v) >= 10 for v in g.values())
    return dict(
        n=len(rows),
        dates=len(g),
        strong=strong,
        files=len(groups(rows, "file")),
        stations=len(groups(rows, "station")),
        devices=len(groups(rows, "device")),
        signs=len(signs - {0}),
        enough=bool(
            strong >= 5 and len(groups(rows, "device")) >= 2 and {-1, 1} <= signs
        ),
    )


def omission(rows, by):
    out = {}
    for value in sorted(groups(rows, by)):
        sub = [r for r in rows if r[by] != value]
        out[str(value)] = dict(saving=macro(sub), **support(sub))
    return out


def bootstrap(rows):
    groups_mu = [
        mean(r["saving"] for r in q) for _, q in sorted(groups(rows, "day").items())
    ]
    n = len(groups_mu)
    if n < 2:
        return None
    draws = np.random.default_rng(301).choice(groups_mu, size=(9999, n), replace=True)
    return np.quantile(draws.mean(axis=1), [0.025, 0.975]).tolist()


def rotate(rows):
    rng = np.random.default_rng(301)
    agg = defaultdict(lambda: np.zeros(10000))
    lengths = Counter()
    for key, sub in sorted(groups(rows, "path").items()):
        if len(sub) < 2:
            continue
        g = sorted(sub, key=lambda v: v["t"])
        y = np.array([v["y"] for v in g])
        base = np.array([v["P"] for v in g])
        shift = np.array([0.1 * v["x"] for v in g])
        limit = np.array([v["issue"] for v in g])
        total = np.abs(y - base).sum()
        savings = [
            (total - np.abs(y - np.maximum(limit, base + np.roll(shift, i))).sum()) / MS
            for i in range(len(g))
        ]
        idx = np.r_[0, rng.integers(0, len(g), size=9999)]
        agg[g[0]["day"]] += np.asarray(savings)[idx]
        lengths[g[0]["day"]] += len(g)
    ans = {}
    for part in ("mobile", "all"):
        if part == "all":
            for v in groups(rows, "path").values():
                if len(v) != 1:
                    continue
                agg[v[0]["day"]] += v[0]["saving"]
                lengths[v[0]["day"]] += 1
        if not lengths:
            ans[part] = None
            continue
        values = np.mean([s / lengths[g] for g, s in agg.items()], axis=0)
        tail = (1 + np.count_nonzero(values[1:] >= values[0] - 1e-10)) / 10000
        ans[part] = dict(
            n=sum(lengths.values()),
            dates=len(lengths),
            actual=float(values[0]),
            shifted=float(values[1:].mean()),
            tail=float(tail),
        )
    if rows:
        assert abs(ans["all"]["actual"] - macro(rows)) < 1e-8
    return ans


def separate(rows, backward):
    used = defaultdict(set)
    out = []
    for r in sorted(rows, key=lambda r: (r["file"], r["t"]), reverse=backward):
        seen = used[r["file"]]
        if seen.isdisjoint(r["marks"]):
            out.append(r)
            seen.update(r["marks"])
    return dict(saving=macro(out), **support(out))


def row(f, q):
    X, forecasts = estimate(q)
    issue = q["issue"] - q["t"]
    assert forecasts["median"] == q["P"] and forecasts["last"] > issue
    assert abs(forecasts["update"] - q["P"] - 0.1 * X) < 1e-7
    item = dict(
        day=f["day"],
        device=f["device"],
        station=f["station"],
        file=f["name"],
        path=(f["name"], q["A"], q["B"]),
        t=q["t"],
        status=q["status"],
        x=X,
        max_gain=abs(0.1 * X) / MS,
        issue=issue,
        P=q["P"],
        L=forecasts["last"],
        strict=q["strict"],
        clean=q["clean"],
    )
    if q["status"] != "scored":
        return item
    y = q["target"] - q["t"]
    marks = tuple(q["a"] + q["b"] + [q["target"]])
    assert len(set(marks)) == 9 and y > issue and q["target"] <= q["horizon"]
    err = {k: abs(y - t) / MS for k, t in forecasts.items()}
    yy = y + q["target_lag"] - q["lags"][-1]
    _, check = estimate(q, 1)
    item.update(
        y=y,
        marks=marks,
        **err,
        saving=err["median"] - err["update"],
        last_gain=err["last"] - err["last_update"],
        ch1=(abs(yy - check["median"]) - abs(yy - check["update"])) / MS,
    )
    return item


def records(items):
    return [row(f, q) for f in items for q in f.get("rows", [])]


def oracle(rows, base):
    def integer(v):
        v *= 4
        assert v == int(v)
        return int(v)

    return [
        (
            r["day"],
            integer(r[base]),
            integer(r["y"] - r[base]),
            integer(r["x"]),
            integer(r["issue"]),
        )
        for r in rows
    ]


def check_omits(d):
    return bool(d) and all(
        v["saving"] is not None and v["saving"] > 0 for v in d.values()
    )


def describe(items):
    n = len(items)
    assert n == len({f["name"] for f in items})
    cohort = records(items)
    scores = [q for q in cohort if q["status"] == "scored"]

    def counts(what):
        c = Counter()
        for f in items:
            item = f.get(what, {}) if what else f
            c.update(item.get("counts", {}))
        return dict(c)

    shifted = counts("displaced")
    nanchors = sum(x.get("prefix", 0) for x in items)
    assert nanchors == len(cohort)
    flow = counts(None)
    rows = groups(scores, "day")
    fields = (
        "median",
        "update",
        "last",
        "reverse",
        "previous",
        "middle",
        "last_update",
        "middle_update",
        "projected",
        "innovation",
        "saving",
        "last_gain",
        "ch1",
    )
    errors = {f: macro(scores, f) for f in fields}
    dates = {}
    for day in sorted(groups(items, "day")):
        sub = rows.get(day, [])
        dates[day] = dict(
            n=len(sub),
            issued=sum(r["day"] == day for r in cohort),
            saving=macro(sub),
            last=macro(sub, "last"),
            median=macro(sub, "median"),
            update=macro(sub, "update"),
            projected=macro(sub, "projected"),
        )
    wins = Counter(
        "tie" if abs(r["saving"]) < 1e-10 else "win" if r["saving"] > 0 else "loss"
        for r in scores
    )
    rotations = rotate(scores)
    boot = bootstrap(scores)
    info = support(scores)
    drop = {by: omission(scores, by) for by in ("day", "station", "device")}
    bound = []
    for k in (-1, 1):
        subset = [
            dict(r, outcome=r.get("saving", k * r["max_gain"]))
            for r in cohort
            if r["status"] != "early"
        ]
        bound.append(macro(subset, "outcome"))
    lead = (
        info["enough"]
        and min(errors["saving"], errors["ch1"]) >= 0.5
        and errors["update"]
        < min(errors[k] for k in ("last", "previous", "middle", "projected", "reverse"))
        and check_omits(drop["day"])
        and check_omits(drop["device"])
        and boot[0] > 0
        and rotations["all"]["tail"] <= 0.05
        and rotations["mobile"] is not None
        and rotations["mobile"]["n"] >= 20
        and rotations["mobile"]["tail"] <= 0.05
        and shifted.get("issued", 0) == 0
    )
    decision = (
        "inconclusive"
        if not info["enough"]
        else "conditional timing lead"
        if lead
        else "retire"
    )
    summary = dict(
        files=n,
        clock_ok=sum(f["alignment"]["ok"] for f in items),
        opportunities=flow,
        displaced=shifted,
        prefixes=nanchors,
        coverage=info,
        decision=decision,
        errors=errors,
        per_date=dates,
        wins=wins,
        bootstrap=boot,
        rotation=rotations,
        omitted=drop,
        unresolved_bounds=bound,
        first=separate(scores, False),
        last=separate(scores, True),
        pulse_count=len({(r["file"], m) for r in scores for m in r["marks"]}),
        return_count=len({(r["file"], r["marks"][-1]) for r in scores}),
        strict=macro([r for r in scores if r["strict"]]),
        clean=macro([r for r in scores if r["clean"]]),
    )
    summary["oracle"] = {key: compact(oracle(scores, key)) for key in ("L", "P")}
    summary["larger_offsets"] = {
        key: compact(oracle([r for r in scores if abs(r["x"]) >= MS], key))
        for key in ("L", "P")
    }
    return summary


def fixture():
    tests()
    one = ("a", 100, 20, 5, 50)
    assert solve([one])["fits"]["line"]["coefficient"] == 4
    groups4 = [
        dict(
            file=str(i),
            path=(str(i), 1, 2),
            day=str(i),
            device=str(i % 2),
            station=i,
            x=(-1) ** i,
            saving=1.0,
        )
        for i in range(4)
        for _ in range(10)
    ]
    assert not support(groups4)["enough"] and support(groups4)["strong"] == 4
    no_move = rotate(groups4[::10])
    assert no_move["mobile"] is None and no_move["all"]["tail"] == 1
    assert describe([])["decision"] == "inconclusive"

    # A timing perturbation can remove a forecast entirely. In a 600 ms
    # history a 400 ms cue predicts 610. Moving the origin shifts both
    # a and the elapsed outcome, even holding the period fixed.
    def played(anchor, y):
        cue = 400 - anchor
        observed = y - anchor
        if observed <= 500:
            return None
        return abs(observed - 600) - abs(observed - (600 + 0.1 * (cue - 300)))

    assert played(0, 610) == 10 and played(20, 610) == -8
    assert played(0, 518) is not None and played(20, 518) is None


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("rows", type=Path, nargs="?")
    args = p.parse_args()
    fixture()
    if not args.rows:
        print("Midpoint scoring fixtures passed")
    else:
        print(
            json.dumps(
                describe(list(map(json.loads, args.rows.read_text().splitlines()))),
                indent=2,
            )
        )
