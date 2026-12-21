"""Development test for a second, reflected, arrival on a vertical pair."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from math import ceil, hypot, sqrt
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, sosfilt

F = 96_000
PRE, POST = 48, 96
LEN = PRE + POST
SPAN = (960, 18720)
PIN = "7ad315bc809ad00a52f41d2791dde518a2aedeca8b87e1d1e408b9336e2760a6"
NAME = "SM3-3_0_1_20180810_043200.flac"


def ray(d, h, z, r, c):
    direct = np.array([hypot(r, z - h), hypot(r, z - h - d)])
    image = np.array([hypot(r, z + h), hypot(r, z + h + d)])
    return (
        (direct[0] - direct[1]) / c,
        (image[1] - image[0]) / c,
        (image[0] - direct[0]) / c,
        direct[0],
    )


def bound(d, p, q, e, c):
    lo = d * e / (2 * q)
    hi = d * e / (p + q)
    P = p * c / d
    Q = q * c / d
    lower_range = c * e / (sqrt((1 - P**2) / (1 - Q**2)) - 1) if 0 < P < Q < 1 else None
    return lo, hi, lower_range


def geometry_controls():
    rng = np.random.default_rng(317)
    n = 0
    worst = 1.0
    for i in range(25000):
        d, h, r, c = rng.uniform([4, 30, 10, 1400], [12, 160, 4000, 1600])
        z = h + d + rng.uniform(1, 2000)
        p, q, e, R = ray(d, h, z, r, c)
        lo, hi, lb = bound(d, p, q, e, c)
        assert lo < h < hi and 0 < p < q < d / c and 0 < lb < R
        n += 1
        worst = min(worst, lb / R)
    print("Direct/surface geometry verified", n, "minimum bound/range", round(worst, 5))


def normalized(x, t, lo, hi):
    """Cosine with a template centered at t, using all candidate centers in [lo,hi)."""
    a = np.asarray(x[t - PRE : t + POST], float)
    y = np.asarray(x[lo - PRE : hi + POST - 1], float)
    es = np.cumsum(np.r_[0.0, y * y])
    en = np.maximum(0.0, es[LEN:] - es[:-LEN])
    corr = np.correlate(y, a, mode="valid") / np.maximum(1e-30, np.sqrt(en * (a @ a)))
    return corr, np.sqrt(en / LEN)


def inspect(y, t, lag, polarity, sign=-1, earlier=False, delta=0, d=9.1, legacy=False):
    """Return best joint candidate and single-channel peaks. Times in samples.

    lag < 0 for the earlier, lower receiver. delta displaces that whole
    receiver only for the later test, leaving the direct template fixed.
    """
    lo, hi = SPAN
    if earlier:
        lo, hi = -hi, -lo
    maxlag = ceil(max(d, 10) * F / 1400)
    margin = 2 * maxlag
    a, b = t + lo, t + hi
    c0, r0 = normalized(y[0], t, a, b)
    c1, r1 = normalized(y[1], t + lag, a + delta - margin, b + delta + margin)
    c0 *= sign
    c1 *= sign
    r0 /= np.median(r0)
    r1 /= np.median(r1)
    # Review only a broad short list of template matches. Match the second
    # receiver to each candidate *without* specifying a direction or echo sign.
    compare = c0 if legacy else np.abs(c0)
    ixs = np.flatnonzero((c0 == maximum_filter1d(compare, 49)) & (c0 >= 0.25))
    candidates = []
    for k in ixs:
        x = a + k
        # Cross-channel delays come from later signal versus later signal.
        src = y[0, x - PRE : x + POST].astype(float)
        y1 = y[1, x + delta - maxlag - PRE : x + delta + maxlag + POST].astype(float)
        en = np.cumsum(np.r_[0.0, y1 * y1])
        cor = np.correlate(y1, src, mode="valid") / np.maximum(
            1e-30, np.sqrt((src @ src) * np.maximum(0.0, en[LEN:] - en[:-LEN]))
        )
        ix = int(np.argmax(abs(cor)))
        q = ix - maxlag
        if q <= 0:
            continue
        j = k + margin + q
        if not legacy:
            peak = j - 24 + int(np.argmax(abs(c1[j - 24 : j + 25])))
            if abs(peak - j) > 2 or c1[peak] <= 0:
                continue
        score = min(c0[k], c1[j], polarity * cor[ix])
        if score <= 0:
            continue
        e = abs(x - t)
        low, high, lb = bound(d, -lag / F, q / F, e / F, 1500)
        candidates.append(
            dict(
                score=float(score),
                e=int(e),
                p=int(-lag),
                q=q,
                a=float(c0[k]),
                b=float(c1[j]),
                cross=float(polarity * cor[ix]),
                power0=float(r0[k]),
                power1=float(r1[j]),
                hmin=low,
                hmax=high,
                range_min=lb,
            )
        )

    def best(rows):
        return max(rows, key=lambda r: r["score"], default=None)

    valid = [
        v
        for v in candidates
        if v["q"] >= -lag - 2 and v["hmin"] <= 130 and v["hmax"] >= 70
    ]
    return dict(
        single=float(c0.max()),
        best=best(candidates),
        bounded=best(valid),
        count=len(candidates),
    )


def plant(seed, sign=-1, d=9.1, shift=0.0, scale=0.25):
    """Synthesized broadband Gaussian pulse over noise, idealized flat surface."""
    rng = np.random.default_rng(seed)
    h, z, r, c = rng.uniform([82, 270, 280, 1450], [104, 780, 850, 1540])
    p, q, e, _ = ray(d, h, z, r, c)
    pp, qq, ee, _ = ray(d, h + shift, z, r, c)
    lag = -round(p * F)
    t = F // 3
    later = t + round(ee * F)
    y = rng.normal(0, 0.075, size=(2, 2 * t))
    v = rng.normal(size=90) * np.hanning(90)
    for k, x in enumerate((t, t + lag)):
        y[k, x - 35 : x + 55] += v
        on = later + k * round(qq * F)
        y[k, on - 35 : on + 55] += scale * sign * v
    y = sosfilt(butter(3, [3000, 20000], btype="band", fs=F, output="sos"), y)
    return y, t, lag, later - t, round(qq * F)


def synthetic(first=801, nseeds=160, legacy=False):
    records = {}
    for name, sign, shift in (
        ("mirror", -1, 0.0),
        ("wrong", 1, 0.0),
        ("none", 0, 0.0),
        ("moved image", -1, 3.0),
    ):
        n = Counter()
        for seed in range(first, first + nseeds):
            y, t, p, e, q = plant(seed, sign, shift=shift)
            tag = inspect(y, t, p, 1, legacy=legacy)
            for k in ("best", "bounded"):
                hit = tag[k]
                if hit and hit["score"] >= 0.5:
                    n[k] += 1
                    if abs(hit["e"] - e) <= 2 and abs(hit["q"] - q) <= 2:
                        n[k + "_near"] += 1
        print(name, dict(n), flush=True)
        records[name] = n
    if not legacy:
        passed = records["mirror"]["bounded_near"] >= 0.8 * nseeds and all(
            records[k]["bounded"] <= 0.05 * nseeds for k in ("wrong", "none")
        )
        print("Synthetic threshold passed", passed)
        if not passed:
            raise ValueError("Failed controls")


def pilot(root, code):
    sys.path.insert(0, str(code.resolve()))
    for f, w in [
        (
            "cc_pace.py",
            "d8481ab5150b264f9651f12540c5bfb7e630708c513da0265f85c42ad30ea362",
        ),
        (
            "cc_files.py",
            "e4c600c1082e6ca7f4f2b2a6215325e93044d70a214e787828911e7ef7a99c88",
        ),
    ]:
        assert sha256((code / f).read_bytes()).hexdigest() == w
    import cc_pace

    regions = json.loads((root / "repeat/ten.json").read_text())["2"]["cases_by_file"]
    cores = {t for name, t, _ in regions if name == NAME}
    assert len(cores) == 6
    calls = [
        json.loads(t)
        for t in (root / "repeat/cases.jsonl").read_text().splitlines()
        if json.loads(t)["name"] == NAME
    ]
    assert len(calls) == 1
    roles = {}
    for r in calls[0]["original"]["rows"]:
        if r["time"] not in cores:
            continue
        for tag, marks in [
            (r["A"], r["A_marks"]),
            (r["B"], r["B_marks"] + [r["target"]]),
        ]:
            for x in marks:
                assert roles.setdefault(x, tag) == tag
    assert len(roles) == 17
    path = root / "repeat/audio" / NAME
    assert sha256(path.read_bytes()).hexdigest() == PIN
    x = cc_pace.load(path)
    hits = cc_pace.detect(x, 9.1)[0]
    selected = {m.t: m for m in hits if m.t in roles}
    assert len(selected) == 17
    y = cc_pace.band(x, 3000, 20000)
    cases = []
    for t, m in selected.items():
        row = dict(time=t, role=roles[t], lag=int(m.lag), sign=int(m.sign))
        for k, kw in (
            ("mirror", {}),
            ("wrong", dict(sign=1)),
            ("before", dict(earlier=True)),
            ("offset", dict(delta=4800)),
        ):
            row[k] = inspect(y, t, m.lag, m.sign, **kw)
        cases.append(row)
    return cases


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("part", choices=("synthetic", "legacy", "pilot"))
    p.add_argument("--root", type=Path)
    p.add_argument("--code", type=Path)
    a = p.parse_args()
    if a.part == "legacy":
        synthetic(123, 40, True)
    elif a.part == "synthetic":
        geometry_controls()
        synthetic()
    else:
        print(json.dumps(pilot(a.root, a.code), indent=2))
