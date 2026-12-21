"""Onset versus a recent burst, using the same risk sets and a strictly earlier stream."""

from argparse import ArgumentParser
from bisect import bisect_right
from collections import defaultdict
from hashlib import sha256
from math import log1p
from pathlib import Path
import json
import sys
import numpy as np

base = Path(__file__).resolve().parents[1]
for name, digest in [
    (
        "onset/compare.py",
        "2cadd42aa7918e6e330716fa3439a3e9dec3e79f7baba0449526b1798f797004",
    ),
    (
        "may/transfer.py",
        "225174c3f68120373d2175434c760deaa59c7ca9abc24d1b6cc8b02b00bb3c80",
    ),
]:
    if sha256((base / name).read_bytes()).hexdigest() != digest:
        raise ValueError(name)
sys.path[:0] = [str(base / "onset"), str(base / "may")]
import compare as c  # noqa:E402
import transfer as m  # noqa:E402

D = c.D
# Columns 0 through 4 reconstruct the original comparison. The other
# models cannot access them except for column 2, the older onset count.
COUNTS = (5, 2, 6)
BANDS = (*COUNTS, 7, 8, 9, 10, 11)
MODELS = {
    "original": ((0, 1, 2, 3), 4),
    "activity": (COUNTS, 13),
    "bands": (BANDS, 13),
    "primary": ((*BANDS, 12), 13),
}


def design(other, own, unit):
    starts = sorted(x[0] for x, complete in other)
    ends = sorted(x[-1] for x, complete in other if complete)
    own = sorted(own)
    marks = sorted(t for x, _ in other for t in x)
    ticks = sorted(set(marks))
    fresh = [v for i, v in enumerate(ticks) if i == 0 or 2 * (v - ticks[i - 1]) > unit]

    def at(t):
        def n(seq, a, b):
            return bisect_right(seq, b) - bisect_right(seq, a)

        left = t - 60 * unit
        a, b = t - unit, t - 2 * unit
        cut = t - unit // 5
        positions = [bisect_right(marks, t - i * unit // 5) for i in range(1, 6)]
        x = [u > v for u, v in zip(positions, positions[1:])]
        return (
            n(ends, b, t) > 0,
            log1p(n(ends, left, b)),
            log1p(n(starts, left, a)),
            log1p(n(own, left, t)),
            n(starts, a, t) > 0,
            log1p(n(own, left, cut)),
            log1p(n(marks, left, a)),
            *x,
            log1p(positions[0] - positions[-1]),
            n(fresh, a, cut) > 0,
            n(starts, a, cut) > 0,
        )

    return at


def panels(groups, size=14):
    out = defaultdict(list)
    for name, rows in groups.items():
        for i, (date, t, dt, event, rule) in enumerate(rows):
            if not event:
                continue
            options = [rule(t + dt)] + [
                fn(u + dt)
                for j, (_, u, d, _, fn) in enumerate(rows)
                if i != j and d >= dt
            ]
            out[date].append(options)
    result = {}
    for day, sets in sorted(out.items()):
        idx = np.cumsum([0] + [len(a) for a in sets[:-1]])
        x = np.vstack([np.asarray(z, float) for z in sets])
        assert x.shape[1] == size and np.all(x[:, 13] <= (x[:, 11] > 0))
        result[day] = x, idx
    return result


def development(root, columns=design, size=14):
    dates, alltags = c.load(root)
    groups = defaultdict(list)
    for tag, rows in alltags.items():
        # Set 30-second activity clusters. Flagged future rows now censor
        # the follow-up instead of excluding its origin.
        c.intervals(rows)
        last = defaultdict(lambda: -(10**60))
        for r in rows:
            last[r.cluster] = max(last[r.cluster], r.last)
        bad = [r for r in rows if r.taken]
        unknown = [r.last for r in rows if r.role == "0.0" and not r.complete]
        wearer = [r for r in rows if r.role == "1.0"]
        rule = columns(
            [(r.clicks, r.complete) for r in rows if r.role == "0.0" and not r.taken],
            [r.last for r in wearer if r.complete and not r.taken],
            D,
        )
        for i, p in enumerate(wearer):
            nxt = wearer[i + 1] if i + 1 < len(wearer) else None
            t = p.last
            if (
                not p.complete
                or p.taken
                or any(r.start <= t and r.last >= t - 60 * D for r in bad)
            ):
                continue
            if nxt and nxt.start <= t:
                continue
            if any(z <= t < z + 7 * D for z in unknown):
                continue
            end = min(t + 60 * D, last[p.cluster])
            event = nxt is not None and nxt.cluster == p.cluster and nxt.start <= end
            if event:
                end = nxt.start
            for cutoff in unknown + [r.start for r in bad]:
                if t < cutoff <= end:
                    event = False
                    end = cutoff
            if end > t:
                groups[tag].append((dates[tag], t, end - t, event, rule))
    d = panels(groups, size)
    count = sum(map(len, groups.values()))
    hits = sum(len(i) for x, i in d.values())
    obs = sum(int(x[i, 4].sum()) for x, i in d.values())
    expect = sum(
        np.sum(np.add.reduceat(x[:, 4], i) / np.diff(np.r_[i, len(x)]))
        for x, i in d.values()
    )
    print("Startup", count, hits, obs, expect, flush=True)
    assert (count, hits, obs, round(float(expect), 2)) == (1002, 959, 262, 135.90)
    return d


def may(root, views, omit, columns=design, size=14):
    sample = m.build_sample(m.load_may(root / "S04", views), omit)
    unit = 5 * 2**100

    def stamp(t):
        a = t * unit
        assert int(a) == a
        return int(a)

    rules = {}
    cases = defaultdict(list)
    for r in sample["cases"]:
        sheet = r["sheet"]
        if sheet not in rules:
            rows = sample["sheet_rows"][sheet]
            other = [
                ([stamp(v) for v in z.times], z.known_end)
                for z in rows
                if z.role == 0 and not z.screened and z.times
            ]
            own = [stamp(z.last) for z in rows if z.role == 1 and z.known_end]
            rules[sheet] = columns(other, own, unit)
        cases[r["tag"]].append(
            (
                r["date"],
                stamp(r["origin"]),
                stamp(r["length"]),
                r["event"],
                rules[sheet],
            )
        )
    assert (sample["retained"], sample["starts"]) == (
        (198, 191) if omit else (244, 234)
    )
    return panels(cases, size)


def support(d):
    return {
        k: [len(i), int(x[i, 13].sum()), int(((x[i, 11] > 0) & (x[i, 13] == 0)).sum())]
        for k, (x, i) in d.items()
    }


def compare(d, models, test=None):
    summary = {}
    for label, (keys, extra) in models.items():
        if test is None:
            own = c.predict(c.subset(d, keys))[2]
            beta, drops, full = c.predict(c.subset(d, keys + (extra,)))
            se = c.stdev_mean(drops)
        else:

            def score(cols):
                b = c.fit(c.subset(d, cols))
                return float(b[-1]), {
                    k: c.loss(b, x, i) for k, (x, i) in c.subset(test, cols).items()
                }

            _, own = score(keys)
            beta, full = score(keys + (extra,))
            se = None
        vals = {k: full[k] - own[k] for k in full}
        days = [v for v in vals.values() if len(v) >= 10]
        summary[label] = dict(
            beta=beta,
            se=se,
            gain=float(np.concatenate(list(vals.values())).mean()),
            equal=float(np.mean([v.mean() for v in vals.values()])),
            above=sum(int(v.mean() > 0) for v in days),
            large=len(days),
            daily={k: float(v.mean()) for k, v in vals.items()},
        )
    return summary


def toy():
    ctest = design([([100, 120], True), ([179, 180], True)], [], 100)
    assert ctest(200)[13] and ctest(200)[7] and not ctest(200)[8]
    assert not design([([100, 180], True)], [], 100)(200)[13]
    assert design([([180], True)], [], 100)(200)[13]
    assert not design([([181], True)], [], 100)(200)[13]
    late = design([([100, 120, 190], True), ([179, 180, 345], True)], [], 100)
    assert ctest(200)[5:] == late(200)[5:] and ctest(200)[2] == late(200)[2]
    s = np.array([0, 2, 4, 6])
    for y, sign in [([1, 1, 0, 0], 0), ([1, 1, 1, 0], 1), ([1, 0, 0, 0], -1)]:
        x = np.array([[k, 1 - k] for k in y], float).reshape(-1, 1)
        b = c.fit({"day": (x, s)})
        assert np.sign(b[0]) == sign
        assert (c.loss(b, x, s).sum() > c.loss(b * 0, x, s).sum()) == (sign != 0)
    print("Calibration and cutoffs pass", flush=True)


def run(root, extra):
    d = development(root)
    original = compare(d, {"original": MODELS["original"]})["original"]
    print("Reference", original["beta"], original["gain"], flush=True)
    assert (
        abs(original["gain"] - 0.0654) <= 0.0001
        and abs(original["beta"] - 0.9314) < 0.0001
    )
    new = {m: v for m, v in MODELS.items() if m != "original"}
    earlier = compare(d, new)
    largest = max(d, key=lambda k: len(d[k][1]))
    drop = compare({k: v for k, v in d.items() if k != largest}, new)
    counts = support(d)
    enough = all(
        sum(v[j] for v in counts.values()) >= 20
        and sum(v[j] > 0 for v in counts.values()) >= 4
        for j in (1, 2)
    )
    g = earlier["primary"]
    ok = (
        g["beta"] > 0
        and min(g["gain"], g["equal"], drop["primary"]["gain"]) > 0
        and g["above"] * 2 > g["large"]
    )
    result = dict(
        reference=original,
        support=counts,
        development=earlier,
        largest=largest,
        without=drop,
        decision="inconclusive" if not enough else "lead" if ok else "retire",
    )
    for label, omit in [("may", True), ("inclusive", False)]:
        later = may(root, extra, omit)
        result[label] = dict(support=support(later), test=compare(d, MODELS, later))
    return result


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    p = ArgumentParser(description=__doc__)
    p.add_argument("paths", nargs="*", type=Path)
    args = p.parse_args()
    toy()
    if args.paths:
        if len(args.paths) != 3:
            p.error("Use DATA EXTRA OUTPUT")
        root, extra, target = args.paths
        assert not target.exists()
        result = run(root, extra)
        with target.open("x") as f:
            json.dump(result, f, indent=2, allow_nan=False)
        print(result["decision"])
