"""Two-band native readout for the forecasts in second-plan.md."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import product
from math import ceil
from pathlib import Path
import json
import sys

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfilt
from scipy.signal.windows import tukey

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prefixes import datasets, reason, MS  # noqa: E402

BANDS = ((3000, 20000), (22000, 45000))
ROLES = ("a", "b")
SEPARATIONS = (-5, -1, 0, 1, 5, 25)


def match(waves, t, ms):
    # No delay or time forecast enters this maximization.
    width = ceil(7.2 * ms)
    half = ms // 4
    a = waves[0, t - half : t + half]
    b = waves[1, t - half - width : t + half + width]
    assert len(b) == len(a) + 2 * width and len(a) == 2 * half
    e = np.cumsum(np.r_[0.0, b * b])
    energy = np.maximum(0, e[2 * half :] - e[: -2 * half])
    r = np.correlate(b, a, mode="valid") / np.maximum(1e-30, np.sqrt(energy * (a @ a)))
    k = int(abs(r).argmax())
    alt = abs(r[abs(np.arange(r.size) - k) > ms / 8]).max()
    return k - width, float(r[k]), float(abs(r[k]) - alt)


class Receiver:
    def __init__(self, hz):
        assert hz in (96000, 192000, 256000, 288000, 576000)
        self.ms = hz // 1000
        self.filters = [
            butter(3, f, fs=hz, output="sos", btype="bandpass") for f in BANDS
        ]

    def power(self, x):
        return np.sqrt(np.maximum(0, uniform_filter1d(x * x, self.ms // 4, axis=1)))

    def gate(self, background):
        assert background.shape == (2, 1000 * self.ms)
        env = self.power(sosfilt(self.filters[0], background))
        return np.median(env[:, : -self.ms], axis=1)

    def measure(self, raw, query, noise, lo, hi, origin=0, issue=None):
        if issue is None:
            issue = lo + origin
        ms = self.ms
        low, high = (sosfilt(s, raw) for s in self.filters)
        e = self.power(low)
        centers = np.flatnonzero(
            (e[0] >= 4 * noise[0]) & (e[0] == maximum_filter1d(e[0], size=ms // 2 + 1))
        )
        candidates = {k: [] for k in ROLES}
        for t in map(int, centers[(centers >= lo) & (centers < hi)]):
            lag, c, m = match(low, t, ms)
            if abs(c) < 0.65 or m < 0.1:
                continue
            w = t + lag
            pad = round(0.1 * ms)
            if e[1, w - pad : w + pad + 1].max() < 3 * noise[1]:
                continue
            for k in ROLES:
                _, ref, sign = query[k][-1]
                if abs(lag - ref * ms / MS) > 0.12 * ms or c * sign < 0:
                    continue
                u, v, r = match(high, t, ms)
                ok = (
                    abs(v) >= 0.5
                    and r >= 0.1
                    and abs(u - lag) <= 0.1 * ms
                    and abs(u - ref * ms / MS) <= 0.12 * ms
                )
                clip = any(
                    abs(raw[j, z - ms // 2 : z + ms // 2 + 1]).max() >= 32767 / 32768
                    for j, z in enumerate((t, w))
                )
                candidates[k].append(
                    dict(
                        t=t + origin,
                        lag=lag,
                        high=u,
                        passed=ok,
                        concordant=v * sign > 0,
                        clip=bool(clip),
                        snr=float(e[0, t] / noise[0]),
                        low_r=c,
                        high_r=v,
                        low_margin=m,
                        high_margin=r,
                    )
                )
        answer = {}
        for k, peaks in candidates.items():
            if not peaks:
                continue
            good = [z for z in peaks if z["passed"]]
            role = {"first": peaks[0]}
            answer[k] = role
            if not good:
                continue
            begin = good[0]["t"]
            top = max(
                (z for z in good if z["t"] <= begin + 10 * ms), key=lambda z: z["snr"]
            )
            role.update(
                best=top,
                contested=peaks[0]["t"] < begin - 10 * ms,
                earlier=sum(begin - 10 * ms <= z["t"] < top["t"] for z in peaks),
            )
        if len(answer) < 2:
            flag = "missing"
        elif any("best" not in v for v in answer.values()):
            flag = "one_band"
        elif any(v["contested"] for v in answer.values()):
            flag = "contested"
        elif any(not v["best"]["concordant"] for v in answer.values()):
            flag = "sign"
        elif any(
            v["best"]["t"] + min(0, v["best"]["lag"], v["best"]["high"]) <= issue
            for v in answer.values()
        ):
            flag = "early"
        else:
            flag = "accepted"
        return dict(status=flag, paths=answer)


def read(f, i, j):
    assert 0 <= i < j <= len(f)
    f.seek(i)
    raw = f.read(j - i, dtype="float64").T
    assert raw.shape == (2, j - i)
    return raw


def simulate(f, rec, q, noise):
    ms = rec.ms
    first = round(min(q[k][0][0] for k in ROLES) * ms / MS)
    base = read(f, first - 150 * ms, first - 100 * ms)
    shape = tukey(4 * ms, 0.25)
    clips = {}
    for k in ROLES:
        for t, offset, sign in q[k][-3:]:
            seg = []
            for j in (0, 1):
                center = round((t + j * offset) * ms / MS)
                seg.append(read(f, center - 2 * ms, center + 2 * ms)[j] * shape)
                assert (center + 2 * ms) * MS <= q["issue"] * ms
            clips[t] = (round(offset * ms / MS), seg)

    def plant(raw, t0, t):
        lag, seg = clips[t]
        for j, ch in enumerate(seg):
            x = t0 + j * lag
            raw[j, x - 2 * ms : x + 2 * ms] += ch
        return lag

    counts = {}
    for gap in (*SEPARATIONS, "copy_a", "copy_b"):
        count = Counter()
        for a, b in product(q["a"][-3:], q["b"][-3:]):
            count["issued"] += 1
            g = gap if isinstance(gap, int) else 1
            x, y = a[0], b[0]
            if gap == "copy_a":
                y = x
            if gap == "copy_b":
                x = y
            raw = base.copy()
            t1, t2 = 15 * ms, (15 + g) * ms
            lag1 = plant(raw, t1, x)
            lag2 = plant(raw, t2, y)
            # Scan centers only where a full 7.2 ms lag search fits. The
            # synthetic history ends before both channels (sample zero).
            guess = rec.measure(raw, q, noise, 9 * ms, 41 * ms, issue=0)
            if guess["status"] != "accepted":
                continue
            count["accepted"] += 1
            s, t = (guess["paths"][k]["best"] for k in ROLES)
            errors = [
                s["t"] - t1,
                t["t"] - t2,
                s["t"] + s["lag"] - t1 - lag1,
                t["t"] + t["lag"] - t2 - lag2,
            ]
            count["hit"] += int(max(map(abs, errors)) <= ms / 2)
            wrong = any(
                (t2 - t1 + j * (lag2 - lag1))
                * (t["t"] - s["t"] + j * (t["lag"] - s["lag"]))
                < 0
                for j in (0, 1)
            )
            count["wrong"] += int(wrong)
        counts[str(gap)] = dict(count)
    return counts


def measure_file(file, q, part):
    rec = Receiver(file.samplerate)
    m = rec.ms
    issue = ceil(q["issue"] * m / MS)
    bg = read(file, issue - 1000 * m, issue)
    noise = rec.gate(bg)
    assert (
        np.all(noise > 0)
        and reason(*[[e[0] for e in q[k]] for k in ROLES]) == "eligible"
    )
    if part == "calibration":
        return simulate(file, rec, q, noise)
    lo = issue - 1000 * m
    end = ceil(q["b"][-1][0] * m / MS) + 1500 * m
    x = read(file, lo, end + 10 * m)
    primary = rec.measure(x, q, noise, issue - lo, end - lo, lo)
    # Shift channel 1 by 50 ms *later*, avoiding any additional follow-up.
    x[1, 50 * m :] = x[1, : -50 * m].copy()
    x[1, : 50 * m] = 0.0
    sham = rec.measure(x, q, noise, issue - lo, end - lo, lo)
    return dict(primary=primary, shifted=sham)


def run(root, code, history, out, part):
    groups = datasets(root, code)
    with out.open("x") as f:
        for name, entries in groups.items():
            path = (history / name).with_suffix(".jsonl")
            saved = list(map(json.loads, path.read_text().splitlines()))
            assert [r["name"] for r in saved] == [item[2].name for item in entries]
            counts = Counter()
            for rec, entry in zip(saved, entries):
                if not rec["issued"]:
                    continue
                wav = entry[2]
                if sha256(wav.read_bytes()).hexdigest() != rec["sha256"]:
                    raise ValueError(wav.name)
                with sf.SoundFile(wav) as audio:
                    assert audio.samplerate == rec["hz"] and len(audio) == rec["frames"]
                    for q in rec["issued"]:
                        res = measure_file(audio, q, part)
                        row = dict(
                            study=name,
                            name=wav.name,
                            date=rec["date"],
                            hz=rec["hz"],
                            q=q,
                            signal=res,
                        )
                        print(json.dumps(row, sort_keys=True), file=f, flush=True)
                        counts[
                            "issues"
                            if part == "calibration"
                            else res["primary"]["status"]
                        ] += 1
            print(name, counts, flush=True)
    print("COMPLETE", part, sha256(out.read_bytes()).hexdigest(), flush=True)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for arg in ("root", "code", "history", "out"):
        p.add_argument(arg, type=Path)
    p.add_argument("part", choices=("calibration", "field"))
    run(**vars(p.parse_args()))
