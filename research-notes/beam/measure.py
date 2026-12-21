"""Test one-pulse-ahead pressure level. Do not inspect later audio in the projection."""

from argparse import ArgumentParser
from bisect import bisect_left, bisect_right
from collections import Counter
from hashlib import md5, sha256
from base64 import b64encode
import json
from pathlib import Path
from statistics import median
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(BASE / "series"))
from phase import FS, MS, locked  # noqa:E402
from measure_adapter import datasets, load_entry  # noqa:E402

BANDS = {"high": (22000, 45000), "low": (3000, 20000)}


def signed(t, first, period):
    """Distance to the nearest member of the future rhythm, including ties."""
    k = max(0, (t - first) // period)
    a = t - first - k * period
    b = a - period
    return a if abs(a) <= abs(b) else b


def closest(t, first, period):
    return abs(signed(t, first, period))


def project(a, b, frames, hz):
    last = b[-1] - b[-2]
    period = median(v - u for u, v in zip(a[-4:], a[-3:]))
    first = a[-1] + period - b[-1]
    if first <= 20 * MS:
        return "stale", None, None
    if (b[-1] + 2 * last + 200 * MS) * hz > frames * FS:
        return "coverage", None, None
    d1, d2 = (closest(k * last, first, period) for k in (1, 2))
    if d1 < 100 * MS:
        return "first", d1, d2
    return ("near" if d2 <= 50 * MS else "far" if d2 >= 150 * MS else "middle"), d1, d2


def db(wave):
    energy = float(np.mean(wave * wave))
    return 10 * np.log10(energy) if energy > 0 else None


def read_level(f, t, lag):
    # Initiate both filters on a preceding second. Native sample windows have
    # fixed width for each file. A later measurement cannot affect the output.
    hz = f.samplerate
    centers = [round((t + s) * hz / FS) for s in (0, lag)]
    a, b = round(0.0005 * hz), round(0.001 * hz)
    shift = round(0.01 * hz)
    first = min(centers) - hz - shift - a
    stop = max(centers) + b + 1
    assert first >= 0 and stop <= len(f)
    f.seek(first)
    raw = f.read(stop - first, dtype="float64", always_2d=True).T
    assert raw.shape == (2, stop - first)
    result = {}
    for j, center in enumerate(centers):
        pos = center - first
        result["clip" + str(j)] = bool(abs(raw[j, pos - a : pos + b]).max() >= 0.999)
        for key, band in BANDS.items():
            y = sosfilt(butter(3, band, btype="bandpass", fs=hz, output="sos"), raw[j])
            result[key + str(j)] = db(y[pos - a : pos + b])
            if key == "high":
                result["left" + str(j)] = db(y[pos - a : pos])
                result["right" + str(j)] = db(y[pos : pos + b])
                result["earlier" + str(j)] = db(y[pos - a - 1 : pos + b - 1])
                result["later" + str(j)] = db(y[pos - a + 1 : pos + b + 1])
                result["noise" + str(j)] = db(y[pos - a - shift : pos + b - shift])
    return result


def study(det, item):
    year, drift, path, key, historical = item
    content = path.read_bytes()
    digest = sha256(content).hexdigest()
    if key not in (digest, b64encode(md5(content).digest()).decode()):
        raise ValueError(path.name)
    del content
    spacing = det.SPACING[10 if drift == 18 else drift] if year == "cces" else 10.0
    info = sf.info(path)
    alignment = historical["alignment"]
    record = dict(
        name=path.name,
        drift=drift,
        day=historical["date"],
        unit=path.name.split(".")[0].split("_")[0],
        alignment=alignment,
        sha256=digest,
        rows=[],
        rate=info.samplerate,
        counts=Counter(),
    )
    if not alignment["ok"]:
        return record
    rows = historical.get("original", {}).get("rows")
    # No paired history at all, so no need for another native read.
    if rows is not None and not any(q["A"] for q in rows):
        return record
    data = load_entry(det, path)
    if rows is None:
        observed = det.analyze(data, spacing, True)
        rows = observed["rows"]
        record["new_prefixes"] = observed["counts"].get("prefix", 0)
    possible = []
    for q in rows:
        if not q["A"]:
            continue
        record["counts"]["paired"] += 1
        tag, d1, d2 = project(q["A_marks"], q["B_marks"], info.frames, info.samplerate)
        record["counts"][tag] += 1
        if tag in ("near", "far"):
            possible.append((tag, q, d1, d2))
    if not possible:
        return record
    hits, partial, _ = det.detect(data, spacing)
    del data
    index = {z.t: z.lag for z in hits}
    times = sorted([*index, *[t for t, lag in partial]])

    def isolated(t):
        return bisect_right(times, t + 20 * MS) - bisect_left(times, t - 20 * MS) == 1

    pulse = {}
    with sf.SoundFile(path) as f:
        for tag, q, d1, d2 in possible:
            a, b = q["A_marks"], q["B_marks"]
            row = dict(
                group=tag,
                t=q["time"],
                a=q["A"],
                b=q["B"],
                d1=d1,
                d2=d2,
                status=q["status"],
                strict=q["strict"],
            )
            record["rows"].append(row)
            if q["status"] != "scored":
                continue
            target = q["target"]
            marks = b + [target]
            first = a[-1] + median(v - u for u, v in zip(a[-4:], a[-3:])) - b[-1]
            period = first + b[-1] - a[-1]
            row["delta"] = signed(b[-1] - b[-2], first, period)
            assert abs(row["delta"]) == d1
            assert len(set(a + marks)) == 10 and all(t in index for t in a + marks)
            assert target - b[-1] + index[target] - index[b[-1]] == q["actual"][1]
            for t in marks:
                if t not in pulse:
                    pulse[t] = read_level(f, t, index[t])
            readings = [pulse[t] for t in marks]
            clean = isolated(b[-1]) and isolated(target)
            clip = any(x["clip0"] or x["clip1"] for x in readings)
            row.update(isolated=clean, clip=clip, marks=a + marks)
            for key in readings[0]:
                if key.startswith("clip"):
                    continue
                row[key] = [r[key] for r in readings]
    return record


def controls():
    # Projection knows only two existing histories. A would coincide
    # with the second B response but is 150 ms from the first one.
    a = [round(t * FS) for t in (1.7, 2.45, 3.2, 3.95, 4.7)]
    b = [round(t * FS) for t in (3.2, 3.8, 4.4, 5.0)]
    assert project(a, b, 10 * FS, FS) == ("near", 150 * MS, 0)
    assert project(a, b, 6 * FS, FS)[0] == "coverage"
    assert closest(100, 50, 100) == signed(100, 50, 100) == 50
    assert signed(100, 110, 300) == -10
    for hz in (192000, 256000, 288000, 576000):
        rng = np.random.default_rng(hz)
        v = rng.normal(size=hz // 2000) * np.hanning(hz // 2000)
        w = np.zeros(hz * 3)
        times = [hz, round(1.60 * hz), round(2.20 * hz)]
        for x, amp in zip(times, (1.0, 10**0.05, 1.0)):
            w[x : x + len(v)] += amp * v
        # Signal pressure in the two isolated windows, same units and filter.
        sos = butter(3, BANDS["high"], btype="bandpass", fs=hz, output="sos")

        def levels(x):
            y = sosfilt(sos, x)
            return np.array([db(y[t - hz // 2000 : t + hz // 1000]) for t in times])

        before = levels(w)
        assert abs(before[1] - before[0] - 1.0) < 1e-8
        w[times[2] : times[2] + len(v)] += v
        after = levels(w)
        assert (
            np.array_equal(before[:2], after[:2])
            and abs(after[2] - before[2] - 20 * np.log10(2)) < 1e-8
        )
    print(
        "Projection and gain checks passed, including overlap +6.021 dB on the second pulse only"
    )


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path, nargs="?")
    ap.add_argument("code", type=Path, nargs="?")
    ap.add_argument("--group", choices=["cces", "pascal", "other-date", "seen-date"])
    cfg = ap.parse_args()
    controls()
    if cfg.group:
        det, _ = locked(cfg.code)
        groups = datasets(cfg.root, cfg.code)
        trials = groups[cfg.group]
        folder = cfg.root / "beam" / cfg.group
        folder.mkdir(exist_ok=True, parents=True)
        lines = []
        for i, item in enumerate(trials, 1):
            local = folder / (item[2].name + ".json")
            if not local.exists():
                observed = study(det, item)
                tmp = local.with_suffix(".partial")
                tmp.write_text(json.dumps(observed, sort_keys=True) + "\n")
                tmp.replace(local)
            raw = local.read_bytes()
            assert json.loads(raw)["name"] == item[2].name
            lines.append(raw)
            print(i, "of", len(trials), "done", flush=True)
        f = folder.with_suffix(".jsonl")
        if f.exists():
            assert f.read_bytes() == b"".join(lines)
        else:
            f.write_bytes(b"".join(lines))
        print("LEVELS_COMPLETE", cfg.group, sha256(f.read_bytes()).hexdigest())
