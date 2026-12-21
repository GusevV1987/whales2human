"""A single moving point source in an idealized virtual water column.

No real locations, no sound output. Two different path families can have
disjoint received times while carrying copies of the same original emissions.
"""

from __future__ import annotations
import argparse
from dataclasses import dataclass, replace
import json
import math
from pathlib import Path
import sys
import numpy as np
from scipy.signal import sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guadeloupe as g


@dataclass(frozen=True)
class Model:
    height: float = 310.0
    radius: float = 500.0
    depth: float = 180.0
    speed: float = 3.0
    receiver: float = 40.0
    c: float = 1500.0
    surface: float = -0.9
    bottom: float = 0.55
    order: int = 1
    noise_seed: int = 18804


def paths(params, z):
    """(number of bottom bounces, initial upward, final downward) : vertical distance, gain."""
    h, d = params.height, params.receiver
    if not (0 < z < h and 0 < d < h):
        raise ValueError("Outside the channel")
    yield (0, False, False), z - d, 1.0
    yield (0, True, True), z + d, params.surface
    for k in range(1, params.order + 1):
        for rising in (False, True):
            for falling in (False, True):
                dist = 2 * k * h + (z if rising else -z) + (d if falling else -d)
                coeff = params.bottom**k * params.surface ** (k - 1 + rising + falling)
                yield (k, rising, falling), dist, coeff


def arrivals(params):
    for i in range(10):
        t = 2.0 + 0.7 * i
        z = params.depth + (t - 5.15) * params.speed
        record = {}
        for key, dy, factor in paths(params, z):
            dist = math.hypot(params.radius, dy)
            n = round(g.RATE * (t + dist / params.c))
            record[key] = (n, 500 * factor / dist)
        yield record


def expected(model):
    lookup = {
        "direct": ((0, False, False), (0, True, True)),
        "bottom": ((1, False, False), (1, False, True)),
        "surface_bottom": ((1, True, False), (1, True, True)),
    }
    truth = {}
    for i, emission in enumerate(arrivals(model)):
        for name, (first, reflection) in lookup.items():
            if first in emission:
                t = emission[first][0]
                truth[name, i] = (t, emission[reflection][0] - t)
    return truth


def realization(params, field=None):
    wave = np.random.default_rng(18804).normal(size=(10, 192)) * np.hanning(192)
    x = (
        np.random.default_rng(params.noise_seed).normal(0, 0.001, size=12 * g.RATE)
        if field is None
        else field[: 12 * g.RATE].copy()
    )
    level = 20 * np.sqrt(np.mean(sosfilt(g.FILTER, x[: g.RATE]) ** 2))
    for pulse, record in zip(wave, arrivals(params), strict=True):
        pulse = pulse * level / np.sqrt(np.mean(sosfilt(g.FILTER, pulse) ** 2))
        for t, gain in record.values():
            start = t - len(pulse) // 2
            if not 0 <= start <= len(x) - len(pulse):
                raise ValueError("Simulation window")
            x[start : start + len(pulse)] += pulse * gain
    return x


def decode_truth(r, truth):
    possible = [
        key
        for key, (t, lag) in truth.items()
        if 2 * abs(r.start - t) <= g.MS and 10 * abs(r.lag - lag) <= g.MS
    ]
    return possible[0] if len(possible) == 1 else None


def trial(model, field=None):
    truth = expected(model)
    signal = realization(model, field)
    y, p, _, hits = g.detect(signal)
    events, loss = g.select(hits["short"])
    runs, _ = g.histories(events)
    links, _ = g.recent(runs)
    cases = g.two_clocks(links, events, y, 60 * g.MS)
    by_time = {e.start: decode_truth(e, truth) for e in events}
    proof = []
    for (a, b), row in zip(links, cases, strict=True):
        if row["status"] != "scored":
            continue
        left = [by_time[e.start] for e in a.marks]
        right = [by_time[e.start] for e in b.marks]
        if not all(left + right):
            continue
        ids = [i for key, i in left]
        if ids != list(range(ids[0], ids[0] + 4)):
            continue
        if any(key != "direct" for key, _ in left):
            continue
        if right != [("bottom", i) for i in ids]:
            continue
        if by_time[b.end + row["observed"]] != ("bottom", ids[-1] + 1):
            continue
        assert not a.footprint & b.footprint
        proof.append(
            dict(
                emissions=ids,
                next=ids[-1] + 1,
                difference_ms=row["delta"] / g.MS,
                age_ms=row["age"] / g.MS,
                not_started=row["not_started"],
                cross_matches=row["similar_directs"],
                errors_ms=row["errors_ms"],
            )
        )
    return dict(
        peaks=len(p),
        links=len(hits["short"]),
        exclusions=dict(loss),
        marks=len(events),
        identified=sum(v is not None for v in by_time.values()),
        four_histories=len(runs),
        paired=len(cases),
        near=sum(r["near"] for r in cases),
        scored=sum(r["status"] == "scored" for r in cases),
        verified_same_emissions=len(proof),
        flagged=sum(r["cross_matches"] >= 3 for r in proof),
        proofs=proof,
    )


def tests():
    m = Model()
    assert len(list(paths(m, m.depth))) == 6
    assert len(list(paths(replace(m, order=4), m.depth))) == 18
    assert len(expected(replace(m, order=0))) == 10
    for model in (m, replace(m, speed=-3.0), replace(m, speed=0.0)):
        for i, item in enumerate(arrivals(model)):
            z = model.depth + model.speed * (0.7 * i - 3.15)
            # Opposite ray construction using images of the receiver.
            for key, receiver in [
                ((0, False, False), model.receiver),
                ((0, True, True), -model.receiver),
                ((1, False, False), 2 * model.height - model.receiver),
                ((1, False, True), 2 * model.height + model.receiver),
            ]:
                distance = math.sqrt(model.radius**2 + (z - receiver) ** 2)
                t = round(g.RATE * (2.0 + 0.7 * i + distance / model.c))
                assert t == item[key][0]
    print("Geometry and indexing checks passed")


def cases(root, manifest):
    m = Model()
    yield "primary", m, None
    for key, values in [
        ("order", (0, 2, 4)),
        ("surface", (-1.0, -0.6)),
        ("bottom", (0.2, 0.8)),
        ("speed", (0.0, -3.0)),
        ("height", (285.0, 335.0)),
        ("radius", (400.0, 600.0)),
    ]:
        for v in values:
            yield key + "=" + str(v), replace(m, **{key: v}), None
    for i in range(1, 11):
        yield "noise=" + str(i), replace(m, noise_seed=18804 + i), None
    if root is not None:
        src = g.Audio(root, manifest)
        yield "12:30", m, g.decode(src.raw(0)[0])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, nargs="?")
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--times", action="store_true")
    args = parser.parse_args()
    if args.test:
        tests()
    elif args.times:
        for (key, i), (sample, lag) in sorted(expected(Model()).items()):
            print(key, i, sample, lag)
    else:
        for label, model, noise in cases(args.source, args.manifest):
            print(
                json.dumps({"scenario": label, **trial(model, noise)}, allow_nan=False),
                flush=True,
            )
