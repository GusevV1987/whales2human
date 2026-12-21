"""Two wide-angle stereo detectors. Import only the pinned local study modules."""

from hashlib import sha256
from pathlib import Path
import sys
from math import ceil
import numpy as np
from scipy.ndimage import maximum_filter1d

locked = Path(__file__).resolve().parents[1] / "locked"
for name, key in {
    "cc_pace.py": "d8481ab5150b264f9651f12540c5bfb7e630708c513da0265f85c42ad30ea362",
    "cc_files.py": "e4c600c1082e6ca7f4f2b2a6215325e93044d70a214e787828911e7ef7a99c88",
}.items():
    if sha256((locked / name).read_bytes()).hexdigest() != key:
        raise ValueError("Use the locked California modules")
sys.path.insert(0, str(locked))
import cc_pace as cc  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import line  # noqa: E402

FS = cc.FS
MS = FS // 1000


def detect(data):
    """cc_pace.detect with no directional filter. Keep level for suppression."""
    width = ceil(10 / 1400 * FS)
    x, y = cc.band(data, 3000, 20000)
    e0, m0 = cc.power(x)
    e1, m1 = cc.power(y)
    local = maximum_filter1d(e0, size=10 * MS + 1)
    peaks = np.flatnonzero((local == e0) & (e0 > 0))
    peaks = peaks[(peaks > FS + 10 * MS) & (peaks < len(x) - 10 * MS)]
    peaks = peaks[e0[peaks] >= 4 * m0[peaks // FS - 1]]
    active = []
    for t in map(int, peaks):
        lag, sim, rival = cc.match(x, y, t, width)
        if abs(sim) < 0.65 or abs(sim) - rival < 0.10:
            continue
        if np.max(e1[t + lag - 15 : t + lag + 16]) < 3 * m1[t // FS - 1]:
            continue
        active.append((t, lag, 1 if sim >= 0 else -1, float(e0[t] / m0[t // FS - 1])))
    counts = [len(peaks), len(active)]
    del x, y, e0, e1, m0, m1, local
    for lo, hi in [(3000, 9000), (9000, 20000)]:
        u, v = cc.band(data, lo, hi)
        passing = []
        for r in active:
            t, lag, sign, _ = r
            dt, s, _ = cc.match(u, v, t, width)
            if abs(dt - lag) <= 8 and s * sign >= 0.4:
                passing.append(r)
        active = passing
        counts.append(len(active))
        del u, v
    return active, counts


def split(rows, middle, h):
    result = []
    for lo, hi in [(-h, 0), (0, h)]:
        half = []
        for t, lag, sign, level in sorted(rows, key=lambda r: (-r[-1], r[0])):
            z = t - middle
            if lo * FS + 50 * MS <= z <= hi * FS - 50 * MS and all(
                abs(z - r[0]) > 20 * MS for r in half
            ):
                half.append((z, lag, sign, level))
        result.append(sorted(half))
    return result


def measure(data, mid, h):
    rows, counts = detect(data)
    first, second = split(rows, mid, h)
    prior, _ = detect(data[:, :mid])
    assert split(prior, mid, h)[0] == first
    return [t for t, *_ in first + second], counts + [len(first), len(second)]


def pressure():
    # In-memory pressures on the detector clock. #421 seed numbering is unrelated.
    rng = np.random.default_rng(635)
    h = 45
    mid = (h + 2) * FS
    template = np.hanning(84) * rng.standard_normal(84)
    tests = []
    for timestamps, shift in zip(line.plant(4, True), [-151, 235]):
        data = rng.standard_normal((2, 2 * mid), dtype=np.float32) * 0.003
        for z in timestamps:
            t = int(z) + mid
            data[0, t : t + len(template)] += template * 0.2
            data[1, t + shift : t + shift + len(template)] -= template * 0.15
        marks, totals = measure(data, mid, h)
        assert len(marks) >= 0.95 * len(timestamps)
        tests.append(marks)
        print("Synthetic", len(timestamps), totals, flush=True)
        del data
    result = line.check(*tests, h)
    print(result, flush=True)
    assert result["status"] == "lead"
    assert FS == line.HZ


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    pressure()
