"""Midpoint timing prediction on forward labels at a fixed decision time.

All mark indices share a 96 kHz clock. The caller supplies a verified
cc_pace module from the original lock. See choices.md.
"""

from collections import Counter, defaultdict
from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from hashlib import sha256
from itertools import pairwise
from statistics import median
from pathlib import Path
import sys

FS = 96000
MS = 96
PINS = {
    "cc_pace.py": "d8481ab5150b264f9651f12540c5bfb7e630708c513da0265f85c42ad30ea362",
    "cc_files.py": "e4c600c1082e6ca7f4f2b2a6215325e93044d70a214e787828911e7ef7a99c88",
    "cc_controls.py": "1016cd66430a0b1bd7323e98e4f68d45c499f918290016b48b7e5d5cb3b28973",
}


def locked(code):
    for f, k in PINS.items():
        if sha256((code / f).read_bytes()).hexdigest() != k:
            raise ValueError(f)
    sys.path.insert(0, str(Path(code).resolve()))
    import cc_pace
    import cc_controls

    return cc_pace, cc_controls


def regular(gaps):
    g = sorted(gaps)
    return (
        len(g) == 3
        and g[0] >= 350 * MS
        and g[2] <= 1200 * MS
        and max(g[2] - g[1], g[1] - g[0]) * 100 <= 12 * g[1]
    )


def continuity(labels, hits):
    trails = defaultdict(list)
    endings = {}
    for h in hits:
        key = labels.get(h.t)
        if key is None:
            continue
        trails[key].append(h)
        if len(trails[key]) < 4:
            continue
        latest = trails[key][-4:]
        if regular([b.t - a.t for a, b in pairwise(latest)]):
            endings[h.t] = (key, latest)
    return endings


@dataclass
class Timeline:
    labels: dict
    times: list
    lags: dict
    endings: dict
    anchors: list
    tol: float
    nominal: float

    def first(self, mark, last):
        start = bisect_right(self.times, mark.t)
        end = bisect_right(self.times, last)
        for t in self.times[start:end]:
            if abs(self.lags[t] - mark.lag) <= self.tol:
                return t
        return None

    def clean(self, history):
        return all(self.first(x, y.t) == y.t for x, y in pairwise(history))


def trace(det, hits, partial, n, spacing):
    # Disable the old questions, retaining only forward track assignments.
    _, labels, _ = det.build(hits, spacing, n, minimum=n, maximum=0)
    lags = dict(partial)
    lags.update((z.t, z.lag) for z in hits)
    assert len(lags) == len(hits) + len(partial)
    eligible = continuity(labels, hits)
    nominal = spacing * FS / 1500
    return Timeline(
        labels, sorted(lags), lags, eligible, sorted(eligible), 0.04 * nominal, nominal
    )


def proposal(det, line, t, n, counters):
    """Return the issued forecast inputs before evaluating any B outcome."""

    def stop(reason):
        counters[reason] += 1
        return None

    b_id, b = line.endings[t]
    P = median(det.gaps(b))
    U = t + 3 * P / 4
    F = U + 50 * MS
    H = t + min(3 * P / 2, 1.5 * FS)
    if H + 20 * MS > n:
        return stop("boundary")
    if t + det.gaps(b)[-1] <= F:
        return stop("late decision")
    if line.first(b[-1], U) is not None:
        return stop("already or disputed")
    starts = line.anchors[
        bisect_left(line.anchors, t + P / 4) : bisect_right(line.anchors, U)
    ]
    candidates = []
    for x in starts:
        a_id, a = line.endings[x]
        if b_id == a_id:
            continue
        counters["A histories"] += 1
        if line.first(a[-2], x) != x:
            counters["A intervening"] += 1
            continue
        reason = det.distinguish(a, b, line.nominal, "guard")
        counters["A " + reason] += 1
        if reason == "separate":
            candidates.append((a_id, a))
    if len(candidates) != 1:
        return stop("no A" if not candidates else "multiple A")
    a_id, a = candidates[0]
    counters["issued"] += 1
    assert a[-1].t <= U and len(set(m.t for m in a + b)) == 8
    return dict(
        B=b_id,
        A=a_id,
        t=t,
        P=P,
        issue=F,
        horizon=H,
        a=[z.t for z in a],
        b=[z.t for z in b],
        lags=[z.lag for z in a + b],
        strict=det.distinguish(a, b, line.nominal, "strict") == "separate",
        clean=line.clean(a) and line.clean(b),
    )


def outcome(q, line):
    """The first compatible mark settles or censors this forecast."""
    t = q["t"]
    z = line.endings[t][1][-1]
    when = line.first(z, q["horizon"])
    if when is None:
        return dict(status="missing")
    if when <= q["issue"] or when + line.lags[when] <= q["issue"]:
        return dict(status="early")
    if when not in line.labels:
        return dict(status="ambiguous")
    if line.labels[when] != q["B"]:
        return dict(status="competing")
    return dict(status="scored", target=when, target_lag=line.lags[when])


def estimate(q, ch=0):
    a = [x + ch * lag for x, lag in zip(q["a"], q["lags"][:4], strict=True)]
    b = [x + ch * lag for x, lag in zip(q["b"], q["lags"][4:], strict=True)]
    gaps = [v - u for u, v in pairwise(b)]
    p = median(gaps)
    last = gaps[-1]
    phase = a[-1] - b[-1] - p / 2
    projected = a[-2] + (a[-2] - a[-4]) / 2 - b[-1] - p / 2
    shift = 0.1 * phase
    half = (p + last) / 2
    issue = q["issue"] - b[-1]
    preds = {
        "median": p,
        "update": p + shift,
        "reverse": p - shift,
        "last": last,
        "previous": gaps[-2],
        "last_update": last + shift,
        "middle": half,
        "middle_update": half + shift,
        "projected": p + 0.1 * projected,
        "innovation": p + 0.1 * (phase - projected),
    }
    return phase, {k: max(issue, v) for k, v in preds.items()}


def forecast(det, hits, partial, n, spacing, lower=60 * FS, upper=118 * FS):
    line = trace(det, hits, partial, n, spacing)
    counters = Counter()
    issued = []
    for t in line.anchors:
        if not lower <= t < upper:
            continue
        counters["B"] += 1
        q = proposal(det, line, t, n, counters)
        if q is None:
            continue
        result = outcome(q, line)
        counters[result["status"]] += 1
        issued.append(dict(q, **result))
    assert counters["B"] == sum(
        counters[k]
        for k in (
            "boundary",
            "late decision",
            "already or disputed",
            "no A",
            "multiple A",
            "issued",
        )
    )
    return counters, issued


def controls(det, sim):
    for d in det.GEOMETRIES:
        tests = {}
        for mode, step in (
            ("solo", 0),
            ("echo", 0),
            ("ripple", 16),
            ("variable", 16),
            ("pair", 0),
            ("pair-wide", 0),
        ):
            series = Counter()
            for seed in range(3010, 3030):
                hit, part, n = sim.plant(d, step, mode, seed)
                cnt, rows = forecast(det, hit, part, n, d, FS, 10 * FS)
                series.update(
                    dict(
                        issues=len(rows),
                        returns=cnt["scored"],
                        files=int(cnt["scored"] > 0),
                    )
                )
            tests[mode] = dict(series)
        ok = (
            tests["pair-wide"]["files"] >= 12
            and tests["pair"]["files"] >= 1
            and all(
                tests[k]["issues"] == 0 for k in ("solo", "echo", "ripple", "variable")
            )
        )
        yield d, tests, ok


def tests():
    assert regular([440 * MS, 500 * MS, 560 * MS]) and not regular(
        [440 * MS - 1, 500 * MS, 560 * MS]
    )
    assert regular([350 * MS] * 3) and regular([1200 * MS] * 3)
    q = dict(
        a=[MS * t for t in (400, 1000, 1600, 2200)],
        b=[MS * t for t in (0, 600, 1200, 1800)],
        lags=[-250] * 4 + [-450] * 4,
        issue=2300 * MS,
    )
    w, x = estimate(q)
    assert w == 100 * MS and x["update"] == 610 * MS and x["projected"] == 610 * MS
    assert estimate(q, 1)[0] == 100 * MS + 200


if __name__ == "__main__":
    from argparse import ArgumentParser
    import json

    ap = ArgumentParser(description=__doc__)
    ap.add_argument("code", type=Path, nargs="?")
    args = ap.parse_args()
    tests()
    if args.code:
        for d, tests_at_d, ok in controls(*locked(args.code)):
            print(
                json.dumps(
                    dict(spacing=d, counts=tests_at_d, passed=ok), sort_keys=True
                ),
                flush=True,
            )
    else:
        print("Phase arithmetic controls passed")
