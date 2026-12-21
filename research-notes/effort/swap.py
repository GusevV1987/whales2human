"""Did the lower tag rise, or did the initially busier tag just fall?"""

from argparse import ArgumentParser
from collections import Counter
import csv
from dataclasses import dataclass
from itertools import combinations
import json
from math import isfinite
from pathlib import Path
from statistics import mean
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "recency"), str(ROOT / "foraging")]
from records import MIN, PAIRS, load  # noqa:E402
import trio  # noqa:E402


@dataclass(frozen=True)
class Measure:
    ok: bool
    depth: float
    effort: float
    buzz: float

    def valid(self):
        return (
            self.ok
            and all(map(isfinite, (self.depth, self.effort)))
            and self.buzz in (0, 1)
        )


def series(table, supplement):
    new = load(supplement)
    current = {
        tag: {
            t: Measure(q.eligible, q.depth, q.strokes, q.buzz)
            for t, q in history.items()
        }
        for tag, history in new.items()
        if tag not in ("248b", "250a", "253b", "253c")
    }
    # Only pressure, effort and the current buzz flag. ODBA is used on
    # its original continuous scale. log1p in the earlier reader is monotone.
    previous = trio.load(table)
    old = {
        tag: {
            10 * t: Measure(
                not r.exposure and isfinite(r.signal) and r.signal <= 0,
                r.depth,
                r.work,
                r.buzz,
            )
            for t, r in previous[tag].items()
        }
        for tag in trio.DAY
    }
    assert sum(q.ok for rec in old.values() for q in rec.values()) == 0
    out = {k: {} for k in trio.DAY}
    with table.open() as f:
        for v in csv.DictReader(f):
            name = v["tagid"]
            if name not in out:
                continue
            t = (round(float(v["sfromtot"])) + trio.DAY[name]) * 10
            ok = (
                v["experiment"] == "post SON 05"
                and v["RL"] != "NA"
                and float(v["RL"]) <= 0
            )
            out[name][t] = Measure(
                ok, float(v["depth"]), float(v["ODBA"]), int(v["buzz"])
            )
    assert all(sorted(out[t]) == sorted(old[t]) for t in out)
    return current, out


def align(t, origin):
    d = (t - origin) % MIN
    if d == MIN // 2:
        return None
    return t - d if d < MIN // 2 else t + MIN - d


def credit(a, b, x, y):
    """a,b at the decision; x,y later. A is the initial leader."""
    assert a > b
    r, d, u = int(y > x), int(b > x), int(y > a)
    ca, cb = (d + r - u) / 2, (u + r - d) / 2
    assert ca + cb == r and cb - ca == u - d
    return [r, d, u, ca, cb, u - d]


def kind(lead, other):
    return (
        ("both" if other else "leader") if lead else ("lower" if other else "neither")
    )


def observe(A, B, tag_a, tag_b, wide=False):
    reasons = Counter()
    events = []
    for t in sorted(A):
        u = align(t, min(B))
        if u is None or u not in B:
            reasons["unmatched"] += 1
            continue
        assert abs(t - u) < 300
        a = [A.get(t + i * MIN) for i in range(-1, 4)]
        b = [B.get(u + i * MIN) for i in range(-1, 4)]
        if any(not row or not row.valid() for row in a[:2] + b[:2]):
            reasons["incomplete history"] += 1
            continue
        if min(a[1].depth, b[1].depth) < 100:
            reasons["shallow"] += 1
            continue
        if (a[1].depth - a[0].depth) * (b[1].depth - b[0].depth) <= 0:
            reasons["different direction or flat"] += 1
            continue
        if not wide and abs(a[1].depth - b[1].depth) >= 50:
            reasons["different depths"] += 1
            continue
        if a[1].effort == b[1].effort:
            reasons["initial tie"] += 1
            continue
        if any(not row or not row.valid() for row in a[2:] + b[2:]):
            reasons["unknown follow-up"] += 1
            continue
        k = int(a[1].effort < b[1].effort)
        leader, other = (b, a) if k else (a, b)
        earlier = [A.get(t - 10 * MIN), B.get(u - 10 * MIN)]
        shift = None
        if all(z and z.valid() for z in earlier):
            shift = kind(earlier[k].buzz, earlier[1 - k].buzz)
        record = dict(
            t=t,
            u=u,
            hour=(max(t, u) + MIN) // 36000,
            leader=k,
            a=tag_a,
            b=tag_b,
            flags=[a[1].buzz, b[1].buzz],
            kind=kind(leader[1].buzz, other[1].buzz),
            shift=shift,
        )
        for v, j in (("future", 4), ("short", 2)):
            record[v] = credit(
                leader[1].effort, other[1].effort, leader[j].effort, other[j].effort
            )
        events.append(record)
        reasons["kept"] += 1
    assert reasons.total() == len(A)
    return events, reasons


def summary(rows, when="future"):
    fields = (
        "swap",
        "drop_alone",
        "rise_alone",
        "leader_part",
        "other_part",
        "difference",
    )
    if not rows:
        return {"n": 0}
    scores = [r[when] for r in rows]
    return dict(
        zip(fields, map(mean, zip(*scores, strict=True)), strict=True), n=len(rows)
    )


def rotate(rows):
    if not rows:
        return {}
    bits = np.array([q["flags"] for q in rows])
    selected = np.array([q["leader"] for q in rows])
    values = np.array([q["future"][-1] for q in rows])
    results = []
    for j in range(len(rows)):
        flags = np.roll(bits, j, axis=0)
        valid = (
            flags[np.arange(len(rows)), selected]
            > flags[np.arange(len(rows)), 1 - selected]
        )
        if valid.sum() >= 10:
            results.append((j, float(values[valid].mean())))
    if not results or results[0][0] != 0:
        return dict(supported=False)
    obs = results[0][1]
    return dict(
        supported=True,
        n=len(results),
        obs=obs,
        tail=mean(int(v >= obs - 1e-12) for k, v in results),
        beat_all=len(results) > 1 and all(v < obs for _, v in results[1:]),
    )


def evaluate(data, pairs, wide):
    by_pair = {}
    included = {}
    for key, (a, b) in pairs.items():
        v, c = observe(data[a], data[b], a, b, wide)
        lead = [z for z in v if z["kind"] == "leader"]
        quiet = [z for z in v if z["kind"] == "neither"]
        by_pair[key] = dict(
            flow=c,
            leader=summary(lead),
            neither=summary(quiet),
            all=summary(v),
            short=summary(lead, "short"),
            shift=summary([z for z in v if z["shift"] == "leader"]),
            rotate=rotate(v),
        )
        if min(len(lead), len(quiet)) >= 10:
            included[key] = lead
    answer = dict(pairs=by_pair, supported=list(included))
    if not included:
        return answer

    def avg(key, stat):
        return mean(by_pair[g][key][stat] for g in included)

    change = avg("leader", "difference")
    gain = change - avg("neither", "difference")
    hours = set(r["hour"] for sub in included.values() for r in sub)
    hour_effects = []
    for h in hours:
        vals = [summary([r for r in v if r["hour"] != h]) for v in included.values()]
        hour_effects.append(
            mean(v["difference"] for v in vals)
            if all(x["n"] > 0 for x in vals)
            else None
        )
    primary = avg("leader", "swap") > 0.5 and change >= 0.1 and gain >= 0.1
    controls = all(
        by_pair[g]["leader"]["difference"] > 0
        and by_pair[g]["shift"]["n"] >= 10
        and by_pair[g]["leader"]["difference"] > by_pair[g]["shift"]["difference"]
        and by_pair[g]["rotate"].get("beat_all")
        for g in included
    ) and all(v is not None and v > 0 for v in hour_effects)
    answer.update(
        swap=avg("leader", "swap"),
        change=change,
        excess=gain,
        passes=primary,
        guards=bool(controls),
        hours=hour_effects,
    )
    return answer


def test():
    assert align(1000, 701) == 701 and align(1000, 700) is None
    assert align(1000, 699) == 1299
    assert credit(20, 15, 14, 15) == [1, 1, 0, 1.0, 0.0, -1]
    assert credit(20, 15, 20, 21) == [1, 0, 1, 0.0, 1.0, 1]
    assert credit(20, 15, 12, 24) == [1, 1, 1, 0.5, 0.5, 0]
    assert credit(12, 7, 11, 11)[0] == 0


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("s23", type=Path, nargs="?")
    p.add_argument("s160w", type=Path, nargs="?")
    args = p.parse_args()
    test()
    if args.s23:
        new, old = series(args.s23, args.s160w)
        retro = {a[-1] + b[-1]: (a, b) for a, b in combinations(sorted(old), 2)}
        out = {}
        for name, data, pairs in (("2019", new, PAIRS), ("2005_post", old, retro)):
            out[name] = evaluate(data, pairs, False)
            out[name + "_wide"] = evaluate(data, pairs, True)
        main = out["2019"]
        out["verdict"] = (
            "inconclusive"
            if len(main["supported"]) < 3
            else "retire"
            if not main["passes"]
            else "lead"
            if main["guards"]
            else "unstable"
        )
        print(json.dumps(out, indent=2))
    else:
        print("Ordering and decomposition checks passed")
