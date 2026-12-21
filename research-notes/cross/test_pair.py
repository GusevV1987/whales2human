"""Recovery, competing histories, sign, clipping and issue checks on artificial pulses."""

from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pair import Receiver, match, reason, MS  # noqa:E402


def test_hardware(hz):
    rec = Receiver(hz)
    m = rec.ms
    rng = np.random.default_rng(282 * hz)
    q = dict(a=[[0, -2 * MS, -1]], b=[[0, -5 * MS, 1]])
    t = 20 * m

    def mix(gap=1, second=True, sign=1, scale=0.04):
        x = rng.normal(0, 0.00001, (2, 50 * m))
        for j, k in enumerate(("a", "b")):
            if j and not second:
                continue
            p = t + j * gap * m
            z = q[k][0]
            # Two deterministic, dissimilar broadband controls. A generic
            # random pair may correctly abstain because of a competing lag.
            from scipy.signal import chirp

            clock = np.arange(m // 2) / hz
            slope = (2000, 46000) if j == 0 else (46000, 2000)
            pulse = (
                scale
                * chirp(clock, slope[0], 0.0005, slope[1])
                * np.hanning(m // 2) ** 0.25
            )
            for i in (0, 1):
                c = p + i * z[1] * m // MS
                x[i, c - m // 4 : c + m // 4] += (
                    pulse * (z[2] * (sign if j else 1)) ** i
                )
        return np.clip(x, -1, 0.99999)

    for gap in (1, -6, 8):
        raw = mix(gap)
        out = rec.measure(raw, q, [0.001, 0.001], 10 * m, 40 * m, issue=0)
        assert out["status"] == "accepted", (hz, gap, out)
        for j, k in enumerate(("a", "b")):
            x = out["paths"][k]["best"]
            assert x["lag"] == x["high"] == q[k][0][1] * m // MS
            assert abs(x["t"] - t - j * gap * m) < m / 2
            assert not x["clip"]
        # A 1 ms gap becomes a -2 ms gap on the other sensor.
        if gap == 1:
            a, b = [out["paths"][k]["best"] for k in ("a", "b")]
            assert a["t"] < b["t"] and a["t"] + a["lag"] > b["t"] + b["lag"]
    for signal in (mix(second=False), mix(sign=-1)):
        assert (
            rec.measure(signal, q, [0.001, 0.001], 10 * m, 40 * m)["status"]
            != "accepted"
        )
    assert rec.measure(mix(), q, [0.001, 0.001], 18 * m, 40 * m)["status"] == "early"
    assert rec.measure(mix(scale=5), q, [0.001, 0.001], 10 * m, 40 * m)["paths"]["a"][
        "best"
    ]["clip"]
    blank = np.zeros((2, 25 * m))
    assert match(blank, 12 * m, m)[1] == 0


def test_cutoffs():
    def tag(p, q, x):
        return reason([-p, 0], [x - q, x])

    assert tag(600 * MS, 560 * MS, 20 * MS) == "eligible"
    assert tag(600 * MS, 560 * MS, 20 * MS - 1) == "lead"
    assert tag(600 * MS, 505 * MS, 120 * MS) == "eligible"
    assert tag(600 * MS, 505 * MS + 1, 120 * MS) == "apart"
    assert tag(600 * MS, 591 * MS, 20 * MS) == "similar"
    assert tag(600 * MS, 590 * MS, 20 * MS) == "eligible"
    assert tag(140 * MS, 50 * MS, 120 * MS) == "elapsed"


if __name__ == "__main__":
    test_cutoffs()
    for hz in (96000, 192000, 256000, 288000, 576000):
        test_hardware(hz)
    print("Synthetic pulse and prefix tests passed on five sample rates")
