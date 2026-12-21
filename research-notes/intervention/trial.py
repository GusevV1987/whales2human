"""Can a two-gap score recover known effects? No field input or output audio."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from math import sin, tau
from pathlib import Path
from statistics import median
import json
import sys

import numpy as np

module = Path(__file__).resolve().parents[1] / "locked"
if (
    sha256((module / "bombyx.py").read_bytes()).hexdigest()
    != "f6c84dbb5407c5fbbf375d1cf35320916d7b139715d93cba1d2d22f558723784"
):
    raise ValueError("Use the frozen detector")
sys.path.insert(0, str(module))
import bombyx as b  # noqa:E402

LAGS = (-25, 1)
RULES = ("independent", "two", "first")
FS = b.FS
MS = b.MS
END = 60 * FS
LIMIT = 57 * FS


def periods(seed):
    k = seed - 421000
    values = (810 * MS, 860 * MS) if k % 2 else (1010 * MS, 730 * MS)
    return values[::-1] if k % 4 >= 2 else values


def emit(seed, rule):
    base = periods(seed)
    rand = np.random.default_rng(seed)
    times = [100 * MS + int(rand.integers(u)) for u in base]
    pending = [0, 0]
    groups = [[], []]
    acted = set()
    while min(times) < END:
        j = int(times[1] < times[0])
        t = times[j]
        v = b.Peak(t, LAGS[j], False)
        history = groups[j]
        history.append(v)
        if pending[j]:
            # Complete the earlier response, even if another cue has appeared.
            gap, pending[j] = pending[j], 0
        else:
            gap = median(b.gaps(history[-4:])) if len(history) >= 4 else base[j]
            if b.CAL <= t < LIMIT and times[1 - j] > t + 20 * MS and rule != "independent":
                usable = b.issue(groups, v, j)
                if not isinstance(usable, str):
                    other = median(b.gaps(usable[0]))
                    move = round(10 * MS * sin(tau * (t + gap - usable[0][-1].t) / other))
                    acted.add((j, t))
                    if rule == "two":
                        pending[j] = gap - move
                    gap += move
        assert gap > 20 * MS
        times[j] = t + gap
    return groups, acted


def known(groups):
    rows = []
    for j, g in enumerate(groups):
        for i, v in enumerate(g):
            if not b.CAL <= v.t < LIMIT:
                continue
            past = b.issue(groups, v, j)
            if isinstance(past, str):
                continue
            if any(v.t < q.t <= v.t + 20 * MS for line in groups for q in line):
                continue
            tail = g[i + 1 : i + 3]
            status = "end" if len(tail) != 2 else "scored"
            if any(not 150 * MS <= d <= 1500 * MS for d in b.gaps([v] + tail)):
                status = "gap"
            rows.append(dict(j=j, t=v.t, a=past[0], b=past[1], after=tail, status=status))
    return sorted(rows, key=lambda r: r["t"])


def skip(rows):
    # Does not read the two returns, only whether this path was used at
    # the immediately preceding mark in that path's current history.
    last = {}
    for r in rows:
        j = r["j"]
        if last.get(j) == r["b"][-2].t:
            continue
        last[j] = r["t"]
        yield r


def timing(rows):
    # A detector cannot return two separate events at one sample.
    # Truth lists can, so record the collision and refuse a full pass.
    collisions = sum(
        len({m.t for m in r["a"] + r["b"] + r["after"]}) < 10 for r in rows if r["status"] == "scored"
    )
    if collisions:
        return dict(
            decision="coincident",
            n=len(rows),
            coincident=collisions,
            counts=Counter(r["status"] for r in rows),
            score=b.score(rows)["equal"],
            forward=None,
            without_forward=False,
        )
    main = b.analyze(rows)
    s = main["score"]
    e = s["equal"]
    if not all(sum(m) >= 8 and sum(v > 0 for v in m) >= 3 for m in main["blocks"]):
        state = "coverage"
    elif any(e[key] - e["test"] < 0.5 for key in ("median", "last", "sustained", "reset", "reverse")):
        state = "gap"
    elif (
        main["rotation"][0] * 20 > main["rotation"][1] or min(e["first"], e["second"], e["bound"]) <= 0
    ):
        state = "shift_or_bound"
    elif not all(
        z and z["median"] > z["test"]
        for z in [*s["directions"], main["secondary"]["equal"], *main["omit"]]
    ):
        state = "robustness"
    else:
        state = "pass"
    other = state == "pass"
    e_forward = main["forward"]["equal"]
    if other and not (e_forward and e_forward["median"] > e_forward["test"]):
        state = "robustness"
    return dict(
        forward=[side["n"] for side in main["forward"]["directions"]],
        without_forward=other,
        decision=state,
        n=len(rows),
        counts=Counter(r["status"] for r in rows),
        score=e,
        blocks=main["blocks"],
        rotation=main["rotation"],
    )


def stereo(seed, groups):
    stream = np.random.default_rng([seed, 1]).normal(0.0, 0.001, (2, END))
    for j, g in enumerate(groups):
        rng = np.random.default_rng([seed, 2, j])
        for mark in g:
            shape = rng.normal(size=48) * np.hanning(48)
            pulse = (0.25 if j == 0 else 0.20) * shape / np.max(abs(shape))
            for k, gain in enumerate([1.0, 0.95]):
                t = mark.at(k) - 24
                n = min(48, END - t)
                assert t >= 0
                stream[k, t : t + n] += pulse[:n] * gain
    assert np.max(np.abs(stream)) < 0.99
    return np.rint(stream * 32768) / 32768


def measure(groups, seed):
    x = stereo(seed, groups)
    floor = b.level(x)
    all_events = b.peaks(x, floor)
    found = b.split(all_events, b.PAIR)
    exact = [[(r.t, j) for r in g if b.CAL <= r.t < LIMIT] for j, g in enumerate(groups)]
    measured = [[(r.t, j) for r in g if b.CAL <= r.t < LIMIT] for j, g in enumerate(found)]

    def missed(left, right):
        return sum(not any(abs(u - t) <= MS for u, _ in right[j]) for g in left for t, j in g)

    stats = dict(
        ideal=sum(map(len, exact)),
        found=sum(map(len, measured)),
        missing=missed(exact, measured),
        extra=missed(measured, exact),
    )
    try:
        flow, rows = b.questions(x, floor, all_events)
    except AssertionError:
        return dict(**stats, failed_prefix=True)
    assert not any(e.clipped for e in all_events)
    return dict(
        **stats, failed_prefix=False, flow=flow, every=timing(rows), skip=timing(list(skip(rows)))
    )


def trial(seed, rule, pressure):
    groups, acted = emit(seed, rule)
    rows = known(groups)
    sparse = list(skip(rows))
    if rule == "two":
        assert {(r["j"], r["t"]) for r in sparse} == acted
        for r in sparse:
            if r["status"] == "scored":
                p, _, x = b.terms(r, 0)
                y, z = b.gaps([r["b"][-1]] + r["after"])
                assert y + z == 2 * round(MS * p) and abs(y / MS - p - x) <= 0.0100001
    if rule == "first":
        assert {(r["j"], r["t"]) for r in rows} == acted
    data = dict(seed=seed, rule=rule, periods=periods(seed), every=timing(rows), skip=timing(sparse))
    if pressure:
        data["pressure"] = measure(groups, seed)
    return data


def tests():
    # These test seeds are outside the study and contribute no trials.
    for rule in RULES:
        for k in range(4):
            v = trial(14100 + k, rule, False)
            assert v["skip"]["n"] <= v["every"]["n"]
            if rule == "independent":
                assert v["every"]["score"]["last"] == 0.0
    print("Synthetic scheduling checks passed", file=sys.stderr)


def main(out, start, stop, no_pressure):
    tests()
    assert 421000 <= start < stop <= 421200
    out.mkdir(exist_ok=True)
    method = sha256(Path(__file__).read_bytes()).hexdigest()
    for seed in range(start, stop):
        for rule in RULES:
            dest = out / f"{seed}-{rule}.json"
            if dest.exists():
                r = json.loads(dest.read_text())
                assert r["method"] == method and (r["seed"], r["rule"]) == (seed, rule)
                assert ("pressure" in r) != no_pressure
                continue
            row = trial(seed, rule, not no_pressure)
            row["method"] = method
            fresh = dest.with_suffix(".part")
            with fresh.open("w") as stream:
                json.dump(row, stream, sort_keys=True, allow_nan=False)
            fresh.replace(dest)
        print(seed, flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    p = ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--start", type=int, default=421000)
    p.add_argument("--stop", type=int, default=421200)
    p.add_argument("--no-pressure", action="store_true")
    main(**vars(p.parse_args()))
