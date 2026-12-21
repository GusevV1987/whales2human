"""Exact phase reference on observed marks. Any wrap creates artificial seam events."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import pairwise, product
from pathlib import Path
from statistics import median
from random import Random
import json
import sys

KEY = "f6c84dbb5407c5fbbf375d1cf35320916d7b139715d93cba1d2d22f558723784"
F = 50000
T = 20 * F
RADIUS = 750


def cyclegaps(xs, n):
    return [v - u for u, v in pairwise([*xs, xs[0] + n])]


def order(a, b, n, size, shift):
    moved = [(v + shift) % n for v in b]
    line = sorted([(v, 0) for v in a] + [(v, 1) for v in moved])
    linear = sum(u[1] != v[1] for u, v in pairwise(line))
    circular = linear + int(line[0][1] != line[-1][1])
    legal = all(min((u - v) % n, (v - u) % n) > size for u in a for v in moved)
    return linear, circular, legal


def sweep(a, b, n=T, size=RADIUS, naive=False):
    assert a and b and sorted(set(a)) == a and sorted(set(b)) == b
    knots = {0, n}
    for v in b:
        knots.add(-v % n)
        for u in a:
            d = u - v
            knots.update([d % n, (d + 1) % n, (d - size) % n, (d + size + 1) % n])
    counts = {k: Counter() for k in ("raw", "eligible", "linear", "eligible_linear")}
    for start, stop in pairwise(range(n + 1) if naive else sorted(knots)):
        linear, circular, ok = order(a, b, n, size, start)
        counts["raw"][circular] += stop - start
        counts["linear"][linear] += stop - start
        if ok:
            counts["eligible"][circular] += stop - start
            counts["eligible_linear"][linear] += stop - start
    assert sum(counts["raw"].values()) == n
    # For each half-open A gap, sum the occupied shifts over circular B gaps.
    exact = 2 * sum(min(u, v) for u in cyclegaps(a, n) for v in cyclegaps(b, n))
    assert sum(k * v for k, v in counts["raw"].items()) == exact
    return counts


def stats(counts, k, admissible):
    n = sum(counts.values())
    above = sum(v for x, v in counts.items() if x >= k)
    return dict(
        observed=k,
        total=n,
        mean=sum(v * x for x, v in counts.items()) / n if n else None,
        shifts=above if admissible else None,
        tail=above / n if n and admissible else None,
        distribution=dict(counts),
    )


def phase(a, b):
    linear, circ, ok = order(a, b, T, RADIUS, 0)
    dist = sweep(a, b)
    output = dict(eligible=ok)
    for k, t in dist.items():
        output[k + "_counts"] = stats(t, linear if "linear" in k else circ, ok or "eligible" not in k)
    return output


def joint(x, y):
    out = {}
    for k in ("raw_counts", "eligible_counts", "linear_counts", "eligible_linear_counts"):
        a, b = x[k], y[k]
        dist = Counter()
        for (v, n), (w, m) in product(a["distribution"].items(), b["distribution"].items()):
            dist[v + w] += m * n
        assert sum(dist.values()) == a["total"] * b["total"]
        out[k] = stats(
            dist, a["observed"] + b["observed"], a["tail"] is not None and b["tail"] is not None
        )
    return out


def verify():
    rng = Random(163)
    for _ in range(200):
        n = rng.randint(20, 200)
        a, b = [sorted(rng.sample(range(n), rng.randint(2, 9))) for _ in (0, 1)]
        r = rng.randint(0, 6)
        direct = sweep(a, b, n, r, True)
        assert direct == sweep(a, b, n, r)
        assert direct["raw"] == sweep(b, a, n, r)["raw"]
    # Uncoupled equal-period trains must alternate on every phase.
    x = sweep([0, 10, 20, 30], [1, 11, 21, 31], 40, 2)
    assert x["raw"] == {8: 40} and x["eligible"] == {8: 20}


def forecast(groups, lo):
    mode = ("last", "three", "calibration", "late_last", "late_three", "late_calibration")
    tmax = lo + T
    seq = sorted((p, j) for j, g in enumerate(groups) for p in g if lo <= p.t < tmax)
    periods = []
    for g in groups:
        times = [p.t for p in g if p.t < T]
        periods.append(median(v - u for u, v in pairwise(times)))
    perf = Counter()
    comparisons = {k: Counter() for k in mode}
    for (v, j), (u, k) in pairwise(seq):
        perf["pairs"] += 1
        perf["switch"] += int(j != k)
        cut = v.t + 1000
        if min(u.t, u.t + u.lag) <= cut:
            perf["buffer"] += 1
            continue
        before = [[p.t for p in g if p.t <= v.t] for g in groups]
        if min(map(len, before)) < 4:
            perf["history"] += 1
            continue
        later = [p.t for p in groups[j] if p.t > v.t]
        clean = (
            later
            and min(v.t - before[j][-2], later[0] - v.t) >= F // 4
            and max(v.t - before[j][-2], later[0] - v.t) <= 1.4 * F
        )
        if clean:
            perf["clean"] += 1
            perf["clean_hits"] += int(j != k)
        perf["total"] += 1
        perf["alternate"] += int(j != k)
        perf["source_" + str(j)] += 1
        perf["alternate_" + str(j)] += int(j != k)
        for method in mode:
            guesses = []
            for idx, past in enumerate(before):
                ds = [v - u for u, v in pairwise(past)]
                period = {"last": ds[-1], "three": median(ds[-3:]), "calibration": periods[idx]}[
                    method.split("_")[-1]
                ]
                pred = past[-1] + period
                if pred <= cut:
                    if method.startswith("late_"):
                        pred = cut
                    else:
                        pred += period * (1 + (cut - pred) // period)
                guesses.append(pred)
            met = comparisons[method]
            if guesses[0] == guesses[1]:
                met["hit"] += 0.5
                met["tie"] += 1
                continue
            call = int(guesses[1] < guesses[0])
            met["hit"] += int(call == k)
            if call == j:
                met["disagree"] += 1
                met["alt_wins"] += int(call != k)
    return {"counts": perf, "benchmarks": comparisons}


def evaluate(groups):
    blocks = []
    for lo in (T, 2 * T):
        a, b = ([v.t - lo for v in g if lo <= v.t < lo + T] for g in groups)
        blocks.append(dict(counts=[len(a), len(b)], forecast=forecast(groups, lo), phase=phase(a, b)))
    return dict(blocks=blocks, combined=joint(*[v["phase"] for v in blocks]))


def run(code, wav):
    if sha256((code / "bombyx.py").read_bytes()).hexdigest() != KEY:
        raise ValueError("Use public scorer at 74a816a")
    sys.path.insert(0, str(code))
    import bombyx as b

    x = b.read(wav, b.DIGEST[1], 61)

    def extract(sound, centers):
        return b.split(b.peaks(sound, b.level(sound)), centers)

    main = extract(x, b.PAIR)
    other = extract(x[::-1], tuple(-k for k in b.PAIR))
    extra = [main[0], sorted([*main[1], b.Peak(1322675, 0, False)])]
    assert [len(z) for z in main] == [60, 78]
    results = {k: evaluate(g) for k, g in (("primary", main), ("reversed", other), ("extra", extra))}
    for k, study in results.items():
        pass_each = True
        for item in study["blocks"]:
            t = item["forecast"]["counts"]
            comparisons = item["forecast"]["benchmarks"]
            clock = all(
                t["alternate"] - v.get("hit", 0) >= t["total"] * 0.05 for v in comparisons.values()
            )
            rare = all(
                item["phase"][v]["tail"] is not None and item["phase"][v]["tail"] <= 0.05
                for v in ("raw_counts", "eligible_counts")
            )
            pass_each = pass_each and clock and rare and t["total"] >= 20
        study["screen"] = pass_each
    return results


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("code", type=Path, nargs="?")
    p.add_argument("wav", type=Path, nargs="?")
    a = p.parse_args()
    verify()
    if a.code:
        print(json.dumps(run(a.code, a.wav), sort_keys=True, indent=2))
    else:
        print("200 full-grid comparisons and equal-clock control passed")
