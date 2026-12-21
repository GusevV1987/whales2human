"""Try to disprove the post-score gain under path-specific and overlap controls."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
import itertools
import json
import math
from statistics import mean
import numpy as np


def read(path):
    groups = defaultdict(list)
    for f in map(json.loads, path.read_text().splitlines()):
        for q in f["original"]["rows"]:
            if not q["A"] or q["status"] != "scored":
                continue
            p = q["predictions"][0]
            gaps = np.diff(q["B_marks"])
            assert gaps[-1] == p["last"]
            delta = p["added"] / p["history"] - 1
            own = 0.1 * float(np.clip(gaps[2] / np.mean(gaps[:2]) - 1, -0.20, 0.20))
            last = gaps[-1]
            actual = q["actual"][0]

            def gain(u):
                return (abs(actual - last) - abs(actual - last * (1 + u))) / 96

            keys = tuple(q["A_marks"] + q["B_marks"] + [q["target"]])
            assert len(keys) == len(set(keys)) == 10
            row = dict(
                pair=(q["A"], q["B"]),
                marks=set(keys),
                time=q["time"],
                block=(q["time"] // 960000 - 6),
                delta=delta,
                history=p["history"],
                base=last,
                target=actual,
                save=float(gain(delta)),
                reverse=float(gain(-delta)),
                trend=float(gain(own)),
                regress=float(gain(-own)),
            )
            groups[f["name"]].append(row)
    return {f: r for f, r in sorted(groups.items()) if len(r) >= 20}


def rotations(rows, step, base="base"):
    b = np.asarray([x[base] for x in rows])
    y = np.asarray([x["target"] for x in rows])
    shifts = np.asarray([x["delta"] for x in rows])
    rotated = shifts[(np.arange(len(b))[None, :] - step[:, None]) % len(b)]
    return np.mean(np.abs(y - b) - np.abs(y - b * (1 + rotated)), axis=1) / 96


def role_preserving(groups, base):
    rng = np.random.default_rng(279)
    output = []
    n = []
    for f, rows in groups.items():
        labels = sorted(set(r["pair"] for r in rows))
        act = []
        for label in labels:
            q = [r for r in rows if r["pair"] == label]
            if len(q) > 1:
                step = np.r_[0, rng.integers(len(q), size=9999)]
                act.append((len(q), rotations(q, step, base)))
        if act:
            n.append(sum(k for k, _ in act))
            output.append(sum(k * t for k, t in act) / n[-1])
    if not output:
        return dict(n=n)
    gains = np.mean(output, axis=0)
    return dict(
        n=n,
        mean=gains[0],
        displaced=gains[1:].mean(),
        tail=float(np.mean(gains >= gains[0] - 1e-10)),
    )


def average(rows):
    return mean(r["save"] for r in rows)


def disjoint(seq):
    used = set()
    chosen = []
    for row in seq:
        if not used.intersection(row["marks"]):
            chosen.append(row)
            used.update(row["marks"])
    return len(chosen), average(chosen)


def omit(groups, kind):
    def key(row):
        p = row["pair"]
        if kind == "path":
            return set(p)
        return {row[kind]}

    outcomes = []
    empty = 0
    for f, rows in groups.items():
        for k in set().union(*(key(r) for r in rows)):
            remains = [r for r in rows if k not in key(r)]
            if remains:
                v = [average(t) for d, t in groups.items() if d != f] + [
                    average(remains)
                ]
                outcomes.append((mean(v), f, str(k)))
            else:
                empty += 1
    return dict(
        n=len(outcomes),
        empty=empty,
        low=min(outcomes, default=None),
        high=max(outcomes, default=None),
    )


def assess(groups):
    summary = {}
    if not groups:
        return {}
    summary["date_count"] = len(groups)
    summary["n"] = sum(map(len, groups.values()))
    for name in ("save", "reverse", "trend", "regress"):
        summary[name] = mean(mean(r[name] for r in t) for t in groups.values())
    summary["roles"] = role_preserving(groups, "base")
    summary["roles_median"] = role_preserving(groups, "history")
    for kind in ("path", "pair", "block"):
        summary[kind] = omit(groups, kind)
    exact = []
    first = []
    last = []
    low = []
    high = []
    oth = []
    notes = {}
    for f, r in groups.items():
        x = rotations(r, np.arange(len(r)))
        exact.append(x)
        counts = Counter(tuple(sorted(q["pair"])) for q in r)
        most = min(counts, key=lambda k: (-counts[k], k))
        less = [q for q in r if tuple(sorted(q["pair"])) != most]
        if less:
            oth.append(average(less))
        forward = disjoint(r)
        backward = disjoint(r[::-1])
        sweep = [disjoint(r[i:] + r[:i])[1] for i in range(len(r))]
        first.append(forward[1])
        last.append(backward[1])
        low.append(min(sweep))
        high.append(max(sweep))
        notes[f] = dict(
            n=len(r),
            tail=float(np.mean(x >= x[0] - 1e-10)),
            save=average(r),
            most=list(most),
            most_n=counts[most],
            omit=average(less) if less else None,
            forward=forward,
            backward=backward,
            cyclic_range=[min(sweep), max(sweep)],
        )
    summary["details"] = notes
    if math.prod(map(len, exact)) <= 2000000:
        observed = mean(float(x[0]) for x in exact)
        ge = sum(
            mean(float(v) for v in z) >= observed - 1e-10
            for z in itertools.product(*exact)
        )
        n = math.prod(map(len, exact))
        summary["exact"] = [ge, n, ge / n]
    summary["forward"] = mean(first)
    summary["backward"] = mean(last)
    summary["cyclic_range"] = [mean(low), mean(high)]
    summary["drop_common"] = mean(oth) if len(oth) == len(groups) else None
    return summary


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("file", type=Path)
    print(json.dumps(assess(read(p.parse_args().file)), indent=2))
