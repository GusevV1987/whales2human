"""Conditional direct-path kinematics. All time arguments are milliseconds."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from math import ceil, sqrt
from pathlib import Path
import sys
from itertools import pairwise

import numpy as np
from scipy.signal import butter, sosfilt
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from echo import NAME, PIN  # noqa: E402

BANDS = ((3000, 20000), (22000, 45000))
SHIFTS = (0, -200, -50, 50, 200)


def speed(gaps, epsilon=0.1, c=1400):
    """Lower bound on the largest speed of the three moving endpoints."""
    assert min(gaps) > 0 and epsilon >= 0
    q = max(1, (max(gaps) - 2 * epsilon) / (min(gaps) + 2 * epsilon))
    return c * (sqrt(q) - 1) / (sqrt(q) + 1)


def threshold(gaps, v, c=1400):
    """Largest per-mark error below which the specified speed is excluded."""
    assert 0 <= v < c
    ratio = ((c + v) / (c - v)) ** 2
    return max(0.0, (max(gaps) - ratio * min(gaps)) / (2 * (1 + ratio)))


def reply(gaps, v=10, c=1400, epsilon=0.1, listener=10):
    """Conditional upper bound. See motion.md. Use listener=0 for the old geometry."""
    assert c > max(v, listener) and min(v, listener, epsilon) >= 0
    return (min(gaps) + 2 * epsilon) * (c + v) / (c - listener)


def estimate(x, y, t, rate, offset):
    before = round(0.0005 * rate)
    after = round(0.001 * rate)
    width = ceil(0.0072 * rate)
    radius = 0.000125 * rate
    point = t + round(offset * 0.001 * rate)
    a = x[t - before : t + after]
    b = y[point - before - width : point + after + width]
    assert len(a) == before + after and len(b) == len(a) + 2 * width
    sums = np.cumsum(np.r_[0, b * b])
    level = np.maximum(0, sums[len(a) :] - sums[: -len(a)])
    cc = np.correlate(b, a, mode="valid") / np.maximum(1e-30, np.sqrt((a @ a) * level))
    peak = int(np.argmax(abs(cc)))
    lag = (peak - width) * 1000 / rate
    value = cc[peak]
    rival = max(abs(cc[abs(np.arange(len(cc)) - peak) > radius]))
    return dict(lag=float(lag), r=float(value), lead=float(abs(value) - rival))


def measure(path, marks, shifts=SHIFTS):
    """marks is {96 kHz sample: signed intersensor lag on that same grid}."""
    t0 = min(marks)
    t1 = max(marks)
    with sf.SoundFile(path) as f:
        rate = f.samplerate
        start = max(round(t0 * rate / 96000) - rate, 0)
        stop = min(round(t1 * rate / 96000) + rate, len(f))
        f.seek(start)
        data = f.read(stop - start, dtype="float64", always_2d=True).T
    out = {i: [] for i in marks}
    for low, high in BANDS:
        x, y = sosfilt(
            butter(3, [low, high], btype="bandpass", fs=rate, output="sos"), data
        )
        for at, lag in marks.items():
            stamp = round(at * rate / 96000) - start
            for shift in shifts:
                m = estimate(x, y, stamp, rate, shift)
                ok = (
                    abs(m["lag"] - lag / 96) <= 0.1
                    and abs(m["r"]) >= 0.5
                    and m["lead"] >= 0.1
                )
                out[at].append(dict(m, low=low, shift=shift, passed=bool(ok)))
    return out


def verified(obs, shift=0):
    return (
        all(v["passed"] for v in obs if v["shift"] == shift)
        and sum(v["shift"] == shift for v in obs) == 2
    )


def intervals(marks):
    for t, u in pairwise(sorted(marks)):
        dt = (u - t) / 96
        lower = dt + (marks[u] - marks[t]) / 96
        assert lower > 0
        yield dict(
            first=t,
            second=u,
            gaps=(dt, lower),
            speed=speed((dt, lower)),
            reply=reply((dt, lower)),
            fixed_site=reply((dt, lower), listener=0),
        )


def pilot(root):
    records = json.loads((root / "reflection/pilot.json").read_text())
    marks = {r["time"]: r["lag"] for r in records}
    assert len(marks) == 17
    path = root / "repeat/audio" / NAME
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Development file")
    waveform = measure(path, marks)
    pairs = list(intervals(marks))
    for p in pairs:
        p["verified"] = verified(waveform[p["first"]]) and verified(
            waveform[p["second"]]
        )
    focus = pairs[-1]["gaps"]
    return dict(
        waveform=waveform,
        pairs=pairs,
        errors={
            f"{c}_{e}": speed(focus, e, c)
            for c in (1400, 1500)
            for e in (0, 0.1, 0.25, 0.5, 1)
        },
        thresholds={str(v): threshold(focus, v) for v in (10, 20, 30)},
        passed={str(s): sum(verified(v, s) for v in waveform.values()) for s in SHIFTS},
    )


def test():
    # A moving respondent can shorten the interval seen on a stationary sensor.
    measured = 10000 * (1 - 10 / 1500)
    assert reply([measured], 0, 1500, 0, 0) < 10000
    assert abs(reply([measured], 0, 1500, 0, 10) - 10000) < 1e-8
    assert speed((1.0, 1.0)) == speed((1.0, 1.3)) == 0
    for v in (1.0, 10.0, 20.0, 30.0, 100.0):
        gaps = (29, 21)
        e = threshold(gaps, v)
        if e > 0:
            assert abs(speed(gaps, e) - v) < 1e-9
            assert speed(gaps, e - 0.00001) > v
    # Relative movement cannot violate this bound even with receivers moving oppositely.
    rng = np.random.default_rng(220)
    for _ in range(5000):
        c = rng.uniform(1400, 1600)
        vmax = rng.uniform(0.1, 100)
        vs, r0, r1 = rng.uniform(-vmax, vmax, 3)
        eps = rng.uniform(0, 0.3)
        d = rng.uniform(5, 100)
        y = [d * (c - vs) / (c - r0), d * (c + vs) / (c + r1)]
        for i in range(2):
            y[i] += rng.uniform(-2 * eps, 2 * eps)
        assert speed(y, eps, c) <= vmax + 1e-7
    rate = 256000
    x = rng.normal(size=rate)
    est = estimate(x, -np.roll(x, -1200), rate // 2, rate, 0)
    assert abs(est["lag"] + 1200 / 256) < 1e-8 and est["r"] < -0.999


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path, nargs="?")
    a = p.parse_args()
    test()
    if a.root:
        print(json.dumps(pilot(a.root), indent=2))
    else:
        print("Interval checks passed")
