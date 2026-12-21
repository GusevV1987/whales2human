"""Two inputs, one input and echo copies. Only numeric measurements leave memory."""

from collections import Counter
import sys
from pathlib import Path
import argparse
import json
import numpy as np
from scipy.signal import sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guadeloupe as g


def sources(kind):
    rng = np.random.default_rng(18802)
    two = kind == "two"
    start = (2500 if two else 3000) * g.MS
    marks = []
    # Auxiliary path timing follows the same source clock with a drifting delay.
    for i in range(80):
        a = start + i * (680 if two else 700) * g.MS
        b = (
            start + 170 * g.MS + i * 720 * g.MS
            if two
            else a + (80 + 2 * min(i % 10, 10 - i % 10)) * g.MS
        )
        first, second = rng.normal(size=(2, 192)) * np.hanning(192)
        if kind == "copy":
            second = first.copy()
        for p, signal, lag, gain in [(a, first, 18, 1.0), (b, second, 32, 0.8)]:
            unit = np.sqrt(np.mean(sosfilt(g.FILTER, signal) ** 2))
            marks.append((p, lag * g.MS, gain * signal / unit))
    return marks


def plant(background, kind):
    v = background.copy()
    level = 20 * np.sqrt(np.mean(sosfilt(g.FILTER, v[: g.RATE]) ** 2))
    marks = sources(kind)
    for p, delay, signal in marks:
        for t, scale in [(p, 1), (p + delay, -0.5)]:
            start = t - len(signal) // 2
            v[start : start + len(signal)] += scale * level * signal
    return v, marks


def test(base, kind):
    raw, planted = plant(base, kind)
    result = g.analyze(raw, True)
    short = result["short"]
    labels = {}
    for actual, _, lag, _ in short["echoes"]:
        ids = [
            i
            for i, (t, true_lag, _) in enumerate(planted)
            if abs(actual - t) <= g.MS // 2 and 20 * abs(lag - true_lag) <= g.MS
        ]
        if len(ids) == 1:
            labels[actual] = ids[0]
    valid = {}
    for window in short["runs"]:
        ids = [labels.get(t, -42) for t in window]
        if ids[0] >= 0 and ids == [ids[0] + 2 * i for i in range(4)]:
            valid[window[-1]] = ids[-1] % 2
    related = [
        r
        for r in short["pairs"]
        if r["other"] in valid
        and r["t"] in valid
        and valid[r["other"]] != valid[r["t"]]
    ]
    scored = [r for r in related if r["status"] == "scored"]

    def correct(r):
        later = labels.get(r["t"] + r["observed"], -42)
        return int(later == labels[r["t"]] + 2)

    return dict(
        planted=len(planted),
        recovered=len(set(labels.values())),
        real_histories=len(valid),
        real_different_histories=len(related),
        near=sum(r["near"] for r in related),
        verified_next=sum(map(correct, scored)),
        scores=len(scored),
        flagged_copy=sum(r["possible_copy"] for r in scored),
        all_counts={
            k: {
                s: int(result[k]["n"].get(s, 0))
                for s in [
                    "matches",
                    "kept",
                    "regular4",
                    "recent",
                    "shared",
                    "paired",
                    "near",
                    "scored",
                ]
            }
            for k in g.MODES
        },
        outcomes=dict(Counter(r["status"] for r in related)),
        direction_saving_ms=float(
            np.mean([r["errors_ms"][0] - r["errors_ms"][1] for r in scored])
        )
        if scored
        else None,
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("--manifest", type=Path)
    args = ap.parse_args()
    data = g.Audio(args.source, args.manifest)
    for name in ("white", "field"):
        base = (
            np.random.default_rng(18801).normal(0, 0.001, 60 * g.RATE)
            if name == "white"
            else g.decode(data.raw(0)[0])
        )
        for kind in ("copy", "distinct", "two"):
            print(
                json.dumps(
                    dict(background=name, simulation=kind, **test(base, kind)),
                    allow_nan=False,
                ),
                flush=True,
            )
