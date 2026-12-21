"""Post-pilot common voltage test. Does the quiet association predict a held-out channel?"""

from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
from statistics import median
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
from numpy.lib.stride_tricks import sliding_window_view

sys.path.insert(0, str(Path(__file__).resolve().parent))
import outer as o  # noqa:E402

RATE = 500000
PAD = 12500
BAND = {"low": (3000, 20000), "high": (22000, 45000)}
PAIRS = ((1, 2), (2, 1), (4, 5), (5, 4))
REG = 0.001


def raw_check(x, y, state):
    equal = x == y
    state["n"] += len(x)
    state["equal"] += int(equal.sum())
    state["sx"] += float(x.astype(float) @ x.astype(float))
    state["sy"] += float(y.astype(float) @ y.astype(float))
    if equal.all():
        state["tail"] += len(x)
        state["longest"] = max(state["longest"], state["tail"])
        return
    ends = np.flatnonzero(~equal)
    state["longest"] = max(
        state["longest"],
        state["tail"] + int(ends[0]),
        int(len(x) - 1 - ends[-1]),
        int(np.diff(ends).max()) - 1 if len(ends) > 1 else 0,
    )
    state["tail"] = int(len(x) - 1 - ends[-1])


def batches(path):
    with sf.SoundFile(path) as wav:
        assert wav.samplerate == RATE and wav.channels == 6 and wav.subtype == "PCM_16"
        assert len(wav) == 60 * RATE
        for second in range(60):
            pos = second * RATE
            left = max(0, pos - PAD)
            wav.seek(left)
            raw = wav.read(min(len(wav), pos + RATE + PAD) - left, dtype="int16")
            yield second, raw[:, [1, 2, 4, 5]].T, pos - left


def prepare(x, start):
    return x[start + 25000 : start + 476000].reshape(-1, 1000)


def quiet(x, y, start):
    levels = np.array([np.linalg.norm(prepare(a, start), axis=1) for a in (x, y)])
    return np.all(levels <= 2 * np.median(levels, axis=1, keepdims=True), axis=0)


def design(x, y, start, keep, off):
    i = start + 25000 + off
    a = sliding_window_view(x[i - 10 : i + 451000 + 10], 21).reshape(-1, 1000, 21)
    return a[keep].reshape(-1, 21), prepare(y, start)[keep].ravel()


def train(acc):
    G = acc["G"]
    return np.linalg.solve(G + REG * np.trace(G) / 21 * np.eye(21), acc["rhs"])


def evaluate(arr, truth, d):
    a = arr[1100 - 125 : 1100 + 275]
    z = truth[1100 - 125 - 900 : 1100 + 275 + 900]
    assert len(z) == 2200
    e = np.cumsum(np.r_[0.0, z * z])
    c = np.correlate(z, a, "valid") / np.sqrt(np.maximum(1e-20, (e[400:] - e[:-400]) * (a @ a)))
    i = int(np.argmax(abs(c)))
    shift = np.arange(-900, 901)

    def local(condition):
        k = int(np.argmax(np.where(condition, abs(c), -1)))
        return [k - 900, float(c[k])]

    return {
        "lag": i - 900,
        "r": float(c[i]),
        "ties": int((abs(c) == abs(c[i])).sum()),
        "zero": local(abs(shift) <= 20),
        "expected": local(abs(shift - d) <= 40),
    }


def tracks(rows, models):
    pulse = []
    for t, d, x, y in rows:
        for method, off in [("raw", None), ("mix", 0), ("displaced", 100)]:
            target = y
            if off is not None:
                target = y - np.correlate(
                    x[100 + off - 10 : 100 + off + len(y) + 10], models[off], "valid"
                )
            r = evaluate(x[100:], target, d)
            pulse.append(dict(t=t, d=d, variant=method, **r))
    return pulse


def pulse_report(rows):
    out = {}
    for name in ("raw", "mix", "displaced"):
        seq = [r for r in rows if r["variant"] == name]
        v = Counter()
        for r in seq:
            v["n"] += 1
            v["ties"] += int(r["ties"] != 1)
            near, physical = [abs(r[k][1]) >= 0.55 for k in ("zero", "expected")]
            v[
                "both"
                if near and physical
                else "near_only"
                if near
                else "physical_only"
                if physical
                else "neither"
            ] += 1
            v["winner_zero"] += int(abs(r["lag"]) <= 20)
            v["winner_spacing"] += int(abs(r["lag"] - r["d"]) <= 40)
        if seq:
            for k in ("zero", "expected"):
                v[k + "_median_abs_r"] = median(abs(r[k][1]) for r in seq)
                v[k + "_median_lag"] = median(r[k][0] for r in seq)
        out[name] = dict(v)
    return out


def estimate(path, rows):
    numbers = {(j, k): Counter() for j, k in PAIRS[::2]}
    a = {}
    for band in BAND:
        for j, k in PAIRS:
            a[band, j, k] = dict(
                fit={v: dict(G=np.zeros((21, 21)), rhs=np.zeros(21)) for v in (0, 100)},
                held=[],
                control=[],
                templates=[],
                seconds=[],
            )
    for sec, data, start in batches(path):
        for j, k in PAIRS[::2]:
            i = 0 if j == 1 else 2
            raw_check(
                data[i, start : start + RATE], data[i + 1, start : start + RATE], numbers[j, k]
            )
        for band, freq in BAND.items():
            y = sosfilt(butter(3, freq, btype="bandpass", fs=RATE, output="sos"), data)
            sample = {j: z for j, z in zip((1, 2, 4, 5), y)}
            for j, k in PAIRS:
                item = a[band, j, k]
                inp, target = sample[j], sample[k]
                included = quiet(inp, target, start)
                item["seconds"].append(int(included.sum()))
                for off in (0, 100):
                    fit = item["fit"][off]
                    if sec < 30:
                        x0, y0 = design(inp, target, start, included, off)
                        fit["G"] += x0.T @ x0
                        fit["rhs"] += x0.T @ y0
                        del x0, y0
                        if sec == 29:
                            fit["filter"] = train(fit)
                    else:
                        z = np.correlate(inp, fit["filter"], "valid")
                        prediction = prepare(z, start + off - 10)[included].ravel()
                        ref = prepare(target, start)[included].ravel()
                        err = ref - prediction
                        item["held" if not off else "control"].append(
                            [float(err @ err), float(ref @ ref)]
                        )
                if j not in (1, 4):
                    continue
                for r in rows:
                    u = r["t"] + (r["m2"] if j == 1 else r["w"] + r["m5"])
                    if u // o.F != sec:
                        continue
                    d = 5 * (r["m2"] / 0.98 if j == 1 else r["m5"] / 0.96)
                    center = start + u * 5 - sec * RATE
                    win = inp[center - 1200 : center + 1310].copy()
                    ref = target[center - 1100 : center + 1200].copy()
                    assert win.size == 2510 and ref.size == 2300
                    item["templates"].append((r["t"], d, win, ref))
        if sec % 10 == 9:
            print(path.name, sec + 1, flush=True)
    summary = {"raw": {}, "channels": {}}
    pulse = {}
    for (j, k), v in numbers.items():
        summary["raw"][str(j + 1) + str(k + 1)] = dict(
            equal=v["equal"],
            longest=v["longest"],
            n=v["n"],
            rms=[(v[s] / v["n"]) ** 0.5 for s in ("sx", "sy")],
        )

    def reduction(held):
        num, den = np.sum(held, axis=0)
        return float(1 - num / den)

    for (band, j, k), t in a.items():
        key = band + str(j + 1) + str(k + 1)
        out = {"blocks": sum(t["seconds"][30:]), "train": sum(t["seconds"][:30])}
        for field in ("held", "control"):
            v = t[field]
            out[field] = [reduction(v)] + [reduction(v[i : i + 10]) for i in range(0, 30, 10)]
        out["filters"] = {offset: fit["filter"].tolist() for offset, fit in t["fit"].items()}
        summary["channels"][key] = out
        if j in (1, 4):
            ps = tracks(t["templates"], out["filters"])
            pulse[key] = ps
            for half in (0, 1):
                out[str(half)] = pulse_report([r for r in ps if r["t"] // (30 * o.F) == half])
    return summary, pulse


def check(summary):
    july, october = summary["1706"]["channels"], summary["1705"]["channels"]
    tests = {}
    for b in BAND:
        m = july[b + "23"]
        e = m["held"][0]
        c = m["control"][0]
        tests[b] = [
            e >= 0.1,
            e >= c + 0.05,
            all(a > x for a, x in zip(m["held"][1:], m["control"][1:])),
            e >= july[b + "56"]["held"][0] + 0.05,
            e >= october[b + "23"]["held"][0] + 0.05,
        ]
    return {**tests, "passed": all(all(u) for u in tests.values())}


def fixtures():
    rng = np.random.default_rng(173)
    x = rng.normal(size=RATE)
    y = 0.25 * np.roll(x, 2)
    X, Y = design(x, y, 0, quiet(x, y, 0), 0)
    w = train(dict(G=X.T @ X, rhs=X.T @ Y))
    assert np.argmax(abs(w)) == 8 and abs(w[8] - 0.25) < 0.001
    evals = np.correlate(x, w, "valid")
    assert np.mean((evals - y[10:-10]) ** 2) < 1e-6
    v = Counter()
    raw_check(np.array([1, 0, 0]), np.array([2, 0, 0]), v)
    raw_check(np.array([1, 1, 1]), np.array([1, 2, 1]), v)
    assert v["longest"] == 3 and v["equal"] == 4
    assert evaluate(x, np.roll(x, 317), 317)["lag"] == 317
    # The displaced variant needs its last ten samples beyond
    # the +100-sample shift as well as the shifted center.
    seg = x[:2510]
    controls = tracks(
        [(1, 317, seg, np.roll(seg[100:2400], 317))], {0: np.zeros(21), 100: np.zeros(21)}
    )
    assert [r["lag"] for r in controls] == [317, 317, 317]
    print("Synthetic channel check passed", flush=True)


def run(root):
    out = root / "mix"
    out.mkdir(exist_ok=True)
    summary = {}
    for name, (key, _) in o.PILOTS.items():
        p = out / (name + ".json")
        if not p.exists():
            src = root / "audio" / name
            o.check_file(src, key)
            data = json.loads((root / "middle" / (name + ".rows.json")).read_text())
            selected = [r for r in data if r["eligible"] and r["passed"]]
            assert len(selected) == (790 if name.startswith("1705") else 119)
            s, t = estimate(src, selected)
            (out / (name + ".pulses")).write_text(json.dumps(t))
            p.write_text(json.dumps(s, indent=2))
        summary[name[:4]] = json.loads(p.read_text())
    print("QUIET_PREDICTION_COMPLETE", check(summary), flush=True)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", nargs="?", type=Path)
    a = p.parse_args()
    fixtures()
    if a.root:
        run(a.root)
