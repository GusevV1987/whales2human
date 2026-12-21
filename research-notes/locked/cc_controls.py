"""Local array controls for the T02 test. No playback. All signals are numerical arrays."""

from pathlib import Path
import json
from hashlib import sha256
from functools import lru_cache
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cc_pace import FS, MS, detect, build, verify, predict, Mark, GEOMETRIES, passes_controls


@lru_cache(maxsize=1)
def plant(d, gap, mode, seed):
    rng = np.random.default_rng(seed)
    n = 14
    data = rng.normal(0, 0.002, (2, 12 * FS)).astype("f4")
    tt = np.arange(-72, 72)
    envelope = np.exp(-0.5 * (tt / 12) ** 2)
    a, b = rng.normal(size=(2, len(tt)))
    for i in range(n):
        p = int(round((1.6 + 0.57 * i) * FS)) + rng.integers(-180, 180)
        secondary = p + round(0.16 * FS) + i * gap * MS
        delay = int(round(d * FS / 1500 * (0.4 + i * 0.005)))
        delay2 = int(round(0.73 * d * FS / 1500))
        x = 0.11 * envelope * (a + 0.08 * rng.normal(size=len(tt)))
        for j in range(2):
            data[j, p + tt - j * delay] += x
        if mode == "solo":
            continue
        if mode.startswith("pair"):
            step = 0.55 if mode == "pair" else 0.45
            secondary = int(round((1.84 + step * i) * FS)) + rng.integers(-360, 360)
            y = 0.11 * envelope * (b + 0.08 * rng.normal(size=len(tt)))
        else:
            y = -0.45 * x
            if mode in ("ripple", "variable"):
                y = sum(np.roll(y, k) for k in (0, 8, 16, 24)) / 2
        if mode == "variable":
            secondary += int(rng.integers(-MS // 2, MS // 2 + 1))
        for j in range(2):
            data[j, secondary + tt - j * delay2] += y
    hits, partial, _ = detect(data, d)
    return hits, partial, len(data[0])


def scenario(d, gap, mode, seed, moving):
    hits, partial, length = plant(d, gap, mode, seed)
    q, labels, passes = build(hits, d, length, minimum=FS, maximum=10 * FS, moving=moving)
    rows = [verify(z, labels, hits, partial, d) for z in q]
    done = sum(r["A"] != 0 and r["status"] == "scored" for r in rows)
    return len(hits), passes["paired"], done, passes["copy"], passes["shape"], passes["moving_copy"]


def check():
    # Keep the failed rule available only in the simulation.
    for d in GEOMETRIES:
        for mode, gap in (
            [("solo", 0)]
            + [("echo", i) for i in (0, 3, 5, 6, 8, 10, 12)]
            + [("ripple", 8), ("ripple", 16), ("pair", 0), ("pair-wide", 0)]
        ):
            old = scenario(d, gap, mode, 1701, False)
            strict = scenario(d, gap, mode, 1701, "strict")
            wave = scenario(d, gap, mode, 1701, "wave")
            combined = scenario(d, gap, mode, 1701, "combined")
            new = scenario(d, gap, mode, 1701, "guard")
            print(
                d,
                mode,
                gap,
                "pairs before, strict, wave, combined, final",
                old[1],
                strict[1],
                wave[1],
                combined[1],
                new[1],
                "returns",
                new[2],
            )
            if mode in ("solo", "echo", "ripple"):
                assert new[1] == 0
            if mode == "pair-wide":
                assert new[2] >= 5

    def mark(t):
        return Mark(round(t * FS), -128, 1, 5.0, np.zeros(144), np.zeros(17), (-128, -128))

    b = [mark(t) for t in (0.5, 1.0, 1.5, 2.0)]
    a = [mark(t) for t in (-1.4, -0.8, -0.2, 0.4, 0.85)]
    check = predict(a, b, 0)
    assert check["history"] == FS // 2 and abs(check["added"] - 0.49 * FS) < 1e-8

    def state(t, partial=(), who=1):
        z = mark(t)
        return verify((1, b, 2, a), {z.t: who}, [z], partial, 4.89)["status"]

    assert state(2.01) == "early" and state(3.51) == "missing" and state(3.5) == "scored"
    assert state(2.3, who=0) == "ambiguous" and state(2.3, [(2.2 * FS, -128)]) == "competing"
    print("Synthetic inputs and timing checks passed")


def sweep(d, seeds, modes):
    counts = {}
    for m, gap in modes:
        v = [scenario(d, gap, m, s, "guard") for s in seeds]
        counts[m + str(gap)] = dict(
            pairs=sum(x[1] for x in v), returns=sum(x[2] for x in v), files=sum(x[2] > 0 for x in v)
        )
    return counts


if __name__ == "__main__":
    check()
    for d in GEOMETRIES:
        modes = [("ripple", 8), ("ripple", 12), ("ripple", 16), ("pair", 0), ("pair-wide", 0)]
        print("Development sensitivity", d, sweep(d, range(30, 40), modes))
    if len(sys.argv) == 2:
        modes = [("variable", 16), ("pair", 0), ("pair-wide", 0)]
        fresh = {str(d): sweep(d, range(240, 250), modes) for d in GEOMETRIES}
        raw = (json.dumps(fresh, sort_keys=True, indent=2) + "\n").encode()
        print(
            "Fresh controls", fresh, "pass", passes_controls(fresh), "SHA-256", sha256(raw).hexdigest()
        )
        with Path(sys.argv[1]).open("xb") as out:
            out.write(raw)
