"""Predeclared reference-to-recorder comparison. No source or position data emitted."""

from collections import Counter
import argparse
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.signal import butter, correlate, sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from archive import RATE, check, digest

FILTER = butter(4, (2000, 16000), btype="bandpass", fs=RATE, output="sos")
NOISE = (1.5, 6.5, 9.0)
PULSES = (0.48, 20.48)
STATIONS = "ABCD"


def clean(x):
    return sosfilt(FILTER, np.asarray(x, dtype="f8"))


def parts(filtered, starts, size):
    return np.stack(
        [filtered[int(round(t * RATE)) : int(round(t * RATE)) + size] for t in starts]
    )


def codes(x):
    s = clean(x)
    return parts(s, NOISE, 10000), parts(s, PULSES, 3800)


def lag_bounds(radius):
    return (
        math.floor(max(0, (radius - 12) / 1530 - 0.002) * RATE),
        math.ceil(((radius + 12) / 1430 + 0.002) * RATE),
    )


def peak(y, templates):
    """One sample of precision. Only complete starts can win; ties use first lag."""
    n = templates.shape[-1]
    check(y.size >= n, "Truncated search")
    energy = np.cumsum(np.r_[0.0, y * y])
    rnorm = np.sqrt(np.maximum(energy[n:] - energy[:-n], 0))
    scores = []
    for x in templates:
        num = np.abs(correlate(y, x, mode="valid", method="fft"))
        den = rnorm * np.linalg.norm(x)
        v = np.divide(num, den, out=np.zeros_like(num), where=den > 0)
        i = int(np.argmax(v))
        scores.append([float(v[i]), i])
    return np.asarray(scores)


def evaluate(ys, nav, bank, starts=NOISE, shift=0, reverse=False):
    if reverse:
        bank = bank[:, :, ::-1]
    out = np.zeros((len(bank), 4, len(starts), 2))
    for j, t in enumerate(starts):
        i = min(20, math.floor(t + 0.5))
        for r, y in enumerate(ys):
            a, b = lag_bounds(np.linalg.norm(nav[r, i]))
            anchor = round(RATE * (3 + t + shift))
            check(
                0 <= a + anchor and b + anchor + bank.shape[2] <= len(y),
                "No window support",
            )
            m = peak(y[anchor + a : anchor + b + bank.shape[2]], bank[:, j, :])
            m[:, 1] += a
            out[:, r, j] = m
    return out


def decide(values):
    # First two broadband windows on B, C and D; then last window and A alone.
    v = values[:, :, :, 0]
    s = np.column_stack(
        [
            np.median(v[:, 1:, :2], axis=(1, 2)),
            np.median(v[:, 1:, 2], axis=1),
            np.median(v[:, 0, :], axis=1),
        ]
    )
    k = int(np.argmax(s[:, 0]))
    others = np.max(np.delete(s, k, axis=0), axis=0)
    qualified = (s[k] >= 0.20) & (s[k] - others >= 0.08)
    return dict(
        winner=k,
        confirmed=k if qualified.all() else None,
        scores=s[k].tolist(),
        rivals=others.tolist(),
        ties=(np.sum(s == s.max(axis=0), axis=0) > 1).tolist(),
        checks=qualified.tolist(),
        ranking=s.tolist(),
    )


class Cases:
    def __init__(self, root, index):
        self.root = root / "windows"
        self.index = index
        info = json.loads((self.root / f"{index}-clock.json").read_text())
        self.items = info["trials"]
        check(len(self.items) == (17 if index else 4), "Trial count")
        self.digests = []
        self.files = []
        for j, item in enumerate(self.items):
            case = f"{index}-{j + 1:02d}"
            check(item["case"] == case, "Wrong index")
            sig = json.loads((self.root / (case + ".json")).read_text())
            self.files.append(self.root / (case + ".npz"))
            self.digests.append(sig | item["position_digests"])

    def get(self, i, keys):
        result = []
        with np.load(self.files[i], allow_pickle=False) as d:
            for key in keys:
                v = d[key]
                check(digest(v) == self.digests[i][key], "Signal digest")
                result.append(v)
        return result

    def templates(self):
        vs = [codes(self.get(i, ["speaker"])[0]) for i in range(len(self.items))]
        return [np.stack(kind) for kind in zip(*vs)]

    def receivers(self, i):
        nav, alt, support, *signals = self.get(
            i, ["utc", "attribute", "utc_support", *STATIONS]
        )
        return [clean(y) for y in signals], nav, alt, support


def self_test():
    rng = np.random.default_rng(34361)
    bank = rng.standard_normal((4, 3, 10000))
    noise = [rng.normal(size=26 * RATE) for _ in range(4)]
    nav = np.zeros((4, 21, 3))
    nav[:, :, 0] = 147
    for i in range(4):
        for j, t in enumerate(NOISE):
            k = round((3 + t) * RATE) + 10000 + i * 8
            noise[i][k : k + 10000] += bank[2, j]
    positive = evaluate(noise, nav, bank)
    check(
        decide(positive)["confirmed"] == 2
        and np.array_equal(positive[2, :, 0, 1], 10000 + np.arange(4) * 8),
        "Positive",
    )
    for kw in ({"reverse": True}, {"shift": -0.15}):
        check(decide(evaluate(noise, nav, bank, **kw))["confirmed"] is None, "Decoy")
    bank[3] = bank[2]
    check(
        decide(evaluate(noise, nav, bank))["confirmed"] is None, "Duplicate reference"
    )
    check(peak(np.zeros(5), np.ones((1, 3)))[0, 0] == 0, "Zero window")
    print(
        "PASS planted source, lags, reversed and early controls, duplicate and zero-energy cases"
    )


def assess(root, index, external=None):
    c = Cases(root, index)
    bank, pulses = c.templates() if external is None else external
    rows = []
    for i, item in enumerate(c.items):
        ys, nav, alt, support = c.receivers(i)
        raw = evaluate(ys, nav, bank)
        row = decide(raw)
        k = row["winner"]
        row["case"] = item["case"]
        row["source_time"] = item["key"]
        row["nominal"] = i
        row["nominal_values"] = raw[i].tolist()
        row["winning_values"] = raw[k].tolist()
        row["coverage"] = support.tolist()
        for kind, kwargs in [
            ("reversed", dict(reverse=True)),
            ("early", dict(shift=-0.15)),
        ]:
            rem = decide(evaluate(ys, nav, bank, **kwargs))
            row[kind] = {n: rem[n] for n in ["confirmed", "winner", "scores", "rivals"]}
        row["shift_seconds"] = {}
        for sec in (-3, -2, -1, 1, 2, 3):
            test = evaluate(ys, nav, bank[i : i + 1], shift=sec)
            row["shift_seconds"][sec] = float(np.median(test[0, :, :, 0]))
        row["alternate_clock"] = decide(evaluate(ys, alt, bank))["confirmed"]
        q = evaluate(ys, nav, pulses, starts=PULSES)
        # Each station has two pulse scores; take their median before the array median.
        pulse_per_receiver = np.median(q[:, :, :, 0], axis=2)
        p = np.median(pulse_per_receiver, axis=1)
        row["pulses"] = dict(
            by_receiver=pulse_per_receiver.tolist(),
            median=p.tolist(),
            winner=int(np.argmax(p)),
            margin=float(np.max(p) - np.sort(p)[-2]),
        )
        rows.append(row)
        print(
            item["case"],
            "source",
            k + 1,
            "accepted",
            row["confirmed"] is not None,
            "own/selected",
            np.round(row["ranking"][i], 3),
            np.round(row["scores"], 3),
            flush=True,
        )
    return rows


def counts(rows):
    def group(q):
        if q["confirmed"] is None:
            return "unclassified"
        if q["confirmed"] == q["nominal"]:
            return "own"
        if q["confirmed"] == q["nominal"] + 2:
            return "plus_two"
        return "other"

    counts = Counter(group(q) for q in rows)
    negatives = sum(
        q[c]["confirmed"] is not None for q in rows for c in ("reversed", "early")
    )
    return dict(
        n=len(rows),
        classes=dict(counts),
        coverage=len(rows) - counts["unclassified"],
        delta=(counts["plus_two"] - counts["own"]) / len(rows),
        control_hits=negatives,
        assignment_changes=sum(q["confirmed"] != q["alternate_clock"] for q in rows),
        unique_pulses=sum(
            q["pulses"]["margin"] >= 0.08 and max(q["pulses"]["median"]) >= 0.20
            for q in rows
        ),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?")
    parser.add_argument("--file", type=int, choices=range(4), default=0)
    args = parser.parse_args()
    if args.root is None:
        self_test()
        return
    rows = assess(args.root, args.file)
    path = args.root / f"{args.file}-references.json"
    path.write_text(json.dumps(rows, indent=2) + "\n")
    print(counts(rows))
    if args.file:
        print("first 15", counts(rows[:15]), "other two", counts(rows[15:]))


if __name__ == "__main__":
    main()
