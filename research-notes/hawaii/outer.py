"""NOAA DCLDE: detect on channels 1,3,4,6 and withhold both centers."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from math import ceil
import json
import numpy as np
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfilt
import soundfile as sf

F = 100000
MS = 100
PILOTS = {
    "1705_20171028_204027_033.flac": (
        "d6dc58156a0ab158e407cc78b6be4da4715c70773b6d1e398bdbe25f0b270f4e",
        [0, 0.98, 1.98, 29.15, 30.11, 31.10],
    ),
    "1706_20170716_035021_568.flac": (
        "5375ed3c6b009c7b139b762a5eb2a73f15f2ebea92bf2577762cb1840dcf7cbc",
        [0, 0.98, 1.98, 38.30, 39.26, 40.26],
    ),
}


@dataclass
class Wave:
    samples: np.ndarray
    env: np.ndarray
    floor: np.ndarray


def check_file(path, key):
    with path.open("rb") as f:
        code = sha256()
        for block in iter(lambda: f.read(2**20), b""):
            code.update(block)
    if code.hexdigest() != key:
        raise ValueError("Unexpected audio version")


def audio(path, channels, stop=None):
    # Interleaved FLAC requires decoding full frames. Keep and analyze
    # only the nominated columns. No amplitude scaling between phones.
    with sf.SoundFile(path, "r") as wav:
        assert wav.samplerate == 5 * F and wav.channels == 6 and wav.subtype == "PCM_16"
        n = len(wav) // 5
        if stop is not None:
            assert 0 < stop <= n
            n = stop
        dest = np.empty((len(channels), n), np.float32)
        for i in range(0, n, F):
            j = min(n, i + F)
            raw = wav.read((j - i) * 5, dtype="int16")
            for k, ch in enumerate(channels):
                dest[k, i:j] = raw[:, ch].reshape(-1, 5).mean(axis=1)
        assert wav.tell() == 5 * n
    return dest


def wave(x, band=(3000, 20000)):
    y = sosfilt(butter(3, band, btype="bandpass", fs=F, output="sos").astype(np.float32), x)
    e = np.sqrt(np.maximum(0.0, uniform_filter1d(np.square(y), size=20)))
    # Previous complete second, trailing support omitted at the right edge.
    floor = np.array(
        [max(1e-3, float(np.median(e[i : i + F - 10 : 20]))) for i in range(0, len(e) - F + 1, F)]
    )
    return Wave(y, e, floor)


def candidates(w, threshold=4, radius=100):
    t = np.flatnonzero((w.env == maximum_filter1d(w.env, size=2 * radius + 1)) & (w.env > 0))
    t = t[(t >= F + 40 * MS) & (t < len(w.env) - 40 * MS)]
    return t[w.env[t] >= threshold * w.floor[t // F - 1]].tolist()


def match(x, y, t, width):
    # Full physical delay range; no candidate train or preferred time.
    a = x.samples[t - 25 : t + 55].astype(float)
    z = y.samples[t - 25 - width : t + 55 + width].astype(float)
    assert a.size == 80 and z.size == 80 + 2 * width
    energy = np.cumsum(np.r_[0.0, z * z])
    cc = np.correlate(z, a, "valid") / np.sqrt(
        np.maximum((energy[80:] - energy[:-80]) * (a @ a), 1e-20)
    )
    k = int(np.argmax(abs(cc)))
    other = float(abs(cc[abs(np.arange(len(cc)) - k) > 10]).max())
    u = t + k - width
    level = float(y.env[u - 15 : u + 16].max() / y.floor[u // F - 1])
    return k - width, float(cc[k]), float(abs(cc[k]) - other), level


def width(d):
    return ceil(abs(d) * F / 1400) + 12


def accept(hit):
    return abs(hit[1]) >= 0.60 and hit[2] >= 0.08 and hit[3] >= 3


def detect(x, dist):
    xs = [wave(a) for a in x]
    times = candidates(xs[0])
    counts = Counter(starts=len(times))
    pulses = []
    for t in times:
        pair = []
        for v, k in zip(xs[1:], (2, 3, 5)):
            hit = match(xs[0], v, t, width(dist[k]))
            if not accept(hit):
                counts["lost" + str(k + 1)] += 1
                break
            pair.append(hit)
        if len(pair) != 3:
            continue
        d3, d4, d6 = (v[0] for v in pair)
        if abs(d6 - d4) > width(dist[5] - dist[3]):
            counts["inconsistent"] += 1
            continue
        pulses.append(
            dict(
                t=t,
                lag=[d3, d4, d6],
                snr=float(xs[0].env[t] / xs[0].floor[t // F - 1]),
                r=[v[1] for v in pair],
                margin=[v[2] for v in pair],
                other=[v[3] for v in pair],
            )
        )
    counts["kept"] = len(pulses)
    assert sum(counts.values()) == 2 * len(times)
    return dict(flow=dict(counts), pulses=pulses)


def pilot(folder, out):
    for name, (key, d) in PILOTS.items():
        source = folder / name
        check_file(source, key)
        x = audio(source, [0, 2, 3, 5])
        v = detect(x, d)
        del x
        out.mkdir(exist_ok=True, parents=True)
        file = out / (name + ".json")
        body = json.dumps(dict(name=name, key=key, distance=d, **v), sort_keys=True) + "\n"
        if file.exists():
            assert file.read_text() == body
        else:
            file.write_text(body)
        print("Pilot", name, v["flow"], sha256(body.encode()).hexdigest(), flush=True)
    print("ALL_OUTER_MEASUREMENTS_READY")


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("out", type=Path)
    args = ap.parse_args()
    pilot(args.folder, args.out)
