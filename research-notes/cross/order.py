"""One pre-specified crossing of two measured delay histories.

No explicit guess of time or ordering enters the detector. The calibration
route never decodes the target window. Identity check uses the whole file.
"""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfilt
from scipy.signal.windows import tukey
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "reflection"))
from echo import NAME, PIN  # noqa:E402

RATE = 256000
MS = 256
OLD = 96000
BANDS = [(3000, 20000), (22000, 45000)]
REF = {12: -238, 14: -520}


def native(n):
    return round(n * RATE / OLD)


def context(folder):
    source = folder / "repeat/audio" / NAME
    if sha256(source.read_bytes()).hexdigest() != PIN:
        raise ValueError("Unexpected audio")
    events = json.loads((folder / "reflection/pilot.json").read_text())
    groups = {k: [v["time"] for v in events if v["role"] == k] for k in REF}
    assert len(groups[12]) == 8 and len(groups[14]) == 9
    assert groups[12][-2:] == [6743452, 6793569] and groups[14][-2:] == [
        6748183,
        6795991,
    ]
    predicted = {k: 2 * y[-1] - y[-2] for k, y in groups.items()}
    clock = max(v[-1] for v in groups.values())
    return source, groups, predicted, native(clock) + 20 * MS


def read(path, start, end):
    with sf.SoundFile(path) as f:
        assert f.samplerate == RATE and f.channels == 2 and f.subtype == "PCM_16"
        f.seek(start)
        x = f.read(end - start, dtype="float64").T
        assert x.shape == (2, end - start) and f.tell() == end
    return x


def filter_bands(x):
    return [
        sosfilt(butter(3, b, btype="bandpass", fs=RATE, output="sos"), x) for b in BANDS
    ]


def rms(x):
    return np.sqrt(np.maximum(0, uniform_filter1d(x * x, MS // 4, axis=1)))


def best(u, v, t):
    w = MS // 4
    width = int(np.ceil(7.2 * MS))
    a = u[t - w : t + w]
    b = v[t - w - width : t + w + width]
    assert len(a) == 2 * w and len(b) == 2 * w + 2 * width
    energy = np.cumsum(np.r_[0.0, b * b])
    cc = np.correlate(b, a, "valid") / np.maximum(
        1e-30, np.sqrt((a @ a) * np.maximum(0.0, energy[2 * w :] - energy[: -2 * w]))
    )
    i = int(np.argmax(abs(cc)))
    rival = abs(cc[abs(np.arange(len(cc)) - i) > MS // 8]).max()
    return (i - width, float(cc[i]), float(abs(cc[i]) - rival))


def identify(bands, levels, background, lo, hi):
    # The upper-channel peak finder is evaluated at *every* phase before
    # checking either lag family. Neither sign nor predicted time chooses a lag.
    power = levels[0]
    locations = np.flatnonzero(
        (power == maximum_filter1d(power, 2 * (MS // 4) + 1))
        & (power >= 4 * background[0])
    )
    candidates = []
    for t in locations[(locations >= lo) & (locations < hi)]:
        t = int(t)
        low = best(*bands[0], t)
        if low[1] > -0.65 or low[2] < 0.10:
            continue
        x = t + low[0]
        if levels[1, x - 26 : x + 27].max() < 3 * background[1]:
            continue
        for role, ref in REF.items():
            if abs(low[0] - ref * RATE / OLD) > 0.12 * MS:
                continue
            high = best(*bands[1], t)
            passed = (
                abs(high[1]) >= 0.5
                and high[2] >= 0.10
                and abs(high[0] - low[0]) <= 0.1 * MS
                and abs(high[0] - ref * RATE / OLD) <= 0.12 * MS
            )
            candidates.append(
                dict(
                    role=role,
                    t=t,
                    level=float(power[t]),
                    low=low,
                    high=high,
                    passed=bool(passed),
                )
            )
    return candidates


def choose(candidates, start=0):
    selected = {}
    for k in REF:
        same = [v for v in candidates if v["role"] == k]
        if not same:
            continue
        same.sort(key=lambda z: z["t"])
        good = [v for v in same if v["passed"]]
        if not good:
            continue
        first = good[0]["t"]
        group = [v for v in good if v["t"] <= first + 10 * MS]
        pick = max(group, key=lambda z: z["level"])
        selected[k] = dict(
            pick, t=pick["t"] + start, competing=same[0]["t"] < first - 10 * MS
        )
    if len(selected) != 2:
        return dict(selected=selected, order=False, both=False)
    a, b = selected[12], selected[14]
    gap0 = b["t"] - a["t"]
    gap1 = gap0 + b["low"][0] - a["low"][0]
    gap2 = gap0 + b["high"][0] - a["high"][0]
    order = gap0 >= 0.5 * MS and gap1 <= -0.5 * MS
    return dict(
        selected=selected,
        order=order,
        both=True,
        upper_ms=gap0 / MS,
        lower_ms=gap1 / MS,
        lower_high_ms=gap2 / MS,
        consistent=all(v["high"][1] < 0 and not v["competing"] for v in (a, b)),
    )


def prepare(root):
    path, groups, predicted, F = context(root)
    start = native(min(v[0] for v in groups.values())) - 2 * RATE
    x = read(path, start, F)
    bands = filter_bands(x)
    levels = rms(bands[0])
    back = np.median(levels[:, -RATE:-MS], axis=1)
    return path, groups, predicted, F, start, x, bands, levels, back


def trials(groups, start, x, noise, back):
    # Actual prior pulses and a single earlier background excerpt are reused
    # to test recognition, not to generate independent trials.
    def snippet(k, index):
        t = native(index) - start
        parts = []
        for j in (0, 1):
            y = t + j * native(REF[k])
            parts.append(x[j, y - 2 * MS : y + 2 * MS] * tukey(4 * MS, 0.25))
        return parts

    def inject(array, t, role, stamp):
        for j, v in enumerate(snippet(role, stamp)):
            index = t + j * native(REF[role])
            array[j, index - 2 * MS : index + 2 * MS] += v

    rows = []
    for symbol, offset, copy in (
        ("cross", native(113), False),
        ("8ms", 8 * MS, False),
        ("same12", native(113), True),
        ("same14", native(113), True),
    ):
        flags = Counter()
        for a, b in product(groups[12], groups[14]):
            base = noise.copy()
            t = 25 * MS
            if copy:
                role = int(symbol[-2:])
                pulse = a if role == 12 else b
                inject(base, t, role, pulse)
                inject(base, t + offset, role, pulse)
            else:
                inject(base, t, 12, a)
                inject(base, t + offset, 14, b)
            bands = filter_bands(base)
            raw = identify(bands, rms(bands[0]), back, t - 5 * MS, t + 14 * MS)
            obs = choose(raw)
            flags["trials"] += 1
            flags["two"] += int(obs["both"])
            flags["opposite"] += int(obs["order"])
            flags["strict"] += int(
                obs["order"] and obs["consistent"] and obs["lower_high_ms"] <= -0.5
            )
            if obs["order"]:
                flags["accurate"] += int(
                    max(
                        abs(obs["selected"][12]["t"] - t),
                        abs(obs["selected"][14]["t"] - t - offset),
                    )
                    <= 0.25 * MS
                )
        rows.append((symbol, dict(flags)))
    return dict(rows)


def calibrate(root):
    path, groups, predicted, F, start, x, bands, levels, back = prepare(root)
    before = native(min(v[0] for v in groups.values())) - start
    noise = x[:, before - 150 * MS : before - 100 * MS]
    assert noise.shape == (2, 50 * MS)
    detections = identify(bands, levels, back, before - 5 * MS, x.shape[1] - 10 * MS)
    seen = []
    for k, g in groups.items():
        for stage, t in enumerate(g):
            hit = any(
                v["role"] == k
                and v["passed"]
                and abs(v["t"] + start - native(t)) <= 0.25 * MS
                for v in detections
            )
            seen.append((k, t, hit))
    sims = trials(groups, start, x, noise, back)
    recovered = sum(v for k, t, v in seen)
    latest = all(v for k, t, v in seen if t == groups[k][-1])
    ok = (
        recovered >= 13
        and latest
        and sims["cross"]["opposite"] >= 58
        and all(sims[k]["opposite"] == 0 for k in ("8ms", "same12", "same14"))
    )
    return dict(
        before=seen,
        n=recovered,
        latest=latest,
        simulations=sims,
        pass_gate=bool(ok),
        background=back.tolist(),
        cutoff=F,
        predicted=predicted,
    )


def resolve(root):
    path, groups, predicted, F, start, x0, b0, p0, back = prepare(root)
    end = F + 780 * MS
    x = read(path, start, end + 20 * MS)
    assert np.array_equal(x[:, : x0.shape[1]], x0)
    bands = filter_bands(x)
    candidates = identify(bands, rms(bands[0]), back, F - start, end - start)
    decision = choose(candidates, start)
    if decision["both"]:
        errors = {
            k: (v["t"] - predicted[k] * RATE / OLD) / MS
            for k, v in decision["selected"].items()
        }
        decision["errors_ms"] = errors
        decision["time_ok"] = max(map(abs, errors.values())) <= 10
    return dict(
        header=predicted,
        first=decision,
        all_peaks=[dict(v, t=v["t"] + start) for v in candidates],
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("part", choices=("calibration", "resolution"))
    a = p.parse_args()
    print(
        json.dumps(
            (calibrate if a.part == "calibration" else resolve)(a.root), indent=2
        )
    )
