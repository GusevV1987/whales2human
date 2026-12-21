"""Check inputs, future cutoffs and the sensitivity of the scoring implementation."""

import argparse
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guadeloupe as g
import guadeloupe_report as summary


def masked(src, row):
    """Freeze a history and remove every sample from the prediction time onward."""
    anchor = row["short"]["runs"][0]
    stop = anchor[-1] + 60 * g.MS
    raw = g.decode(src.raw(row["index"])[0])
    raw[stop:] = 0
    recalc = g.analyze(raw, True)["short"]

    def prefix(entry):
        return (
            [tuple(m[:3]) for m in entry["echoes"] if m[0] <= anchor[-1]],
            [a for a in entry["runs"] if a[-1] <= anchor[-1]],
            [
                (q["t"], q["other"], q["direction"], q["median"], q["delta"])
                for q in entry["pairs"]
                if q["t"] <= anchor[-1]
            ],
        )

    if prefix(recalc) != prefix(row["short"]):
        raise ValueError("A frozen history changed on removal of later samples")
    print("Prefix unchanged", row["index"], "through", anchor[-1], "samples")


def content(src, rows):
    # The exact released file bodies fit a 324-byte header followed by PCM.
    # Use decoded PCM rather than a presumed header length when comparing files.
    bodies = {}
    blocks = {}
    same = []
    flat = 0
    for row in rows:
        buf, digest = src.raw(row["index"])
        if digest != row["sha256"]:
            raise ValueError("Input changed")
        x = g.decode(buf)
        body = sha256(x.astype("<f8", copy=False)).hexdigest()
        if body in bodies:
            raise ValueError("PCM repeats between two files")
        bodies[body] = row["index"]
        for i, segment in enumerate(x.reshape(-1, g.RATE)):
            if np.ptp(segment) == 0:
                flat += 1
                continue
            key = sha256(segment.astype("<f8", copy=False)).hexdigest()
            now = (row["index"], i)
            if key in blocks:
                same.append((blocks[key], now))
            else:
                blocks[key] = now
    print(
        "Distinct decoded minutes",
        len(bodies),
        "distinct nonconstant seconds",
        len(blocks),
        "flat seconds",
        flat,
        "repeated seconds",
        len(same),
        "first collisions",
        same[:5],
    )


def tests():
    # Two manually specified lag classes with synchronized or slowly moving offsets.
    def history(start0, period, lag):
        return g.Run(
            tuple(
                g.Echo(start0 + i * period, start0 + i * period + lag, lag, -0.91)
                for i in range(4)
            ),
            period,
        )

    a = history(2 * g.RATE, 700 * g.MS, 18 * g.MS)
    b = history(2 * g.RATE + 80 * g.MS, 700 * g.MS, 32 * g.MS)
    c = history(2 * g.RATE + 80 * g.MS, 702 * g.MS, 32 * g.MS)
    assert not g.recent([a, b])[0]
    links, n = g.recent([a, c])
    assert links == [(a, c)] and n["recent"] == 1
    assert g.lag_separation(a, c) == 14 * g.MS
    assert g.same_offset(a, b) and not g.same_offset(a, c)
    v = np.random.default_rng(188).normal(size=7 * g.RATE)
    rows = sorted((*a.marks, *c.marks), key=lambda m: m.start)

    def mk(lags):
        extra = [
            g.Echo(c.end + q * g.MS, c.end + (q + 32) * g.MS, 32 * g.MS, -1.0)
            for q in lags
        ]
        return g.two_clocks(links, rows + extra, v, 60 * g.MS)[0]

    assert mk([])["status"] == "missing"
    assert mk([60, 700])["status"] == "early"
    assert mk([700, 760])["status"] == "ambiguous"
    z = mk([712])
    assert z["status"] == "scored" and z["errors_ms"] == [10.0, 0.0, 10.0, 20.0]
    assert g.phase_hits([10, 90, 149], 100) == [0, 1, 1]
    assert g.phase_hits([40, 110, 160], 100) == [1, 1, 1]
    assert g.phase_hits([89, 111], 100) == [0, 0, 0]
    x = summary.losses([(1, z), (2, z)])
    assert x["median"]["saving"] == 10 and x["toward"]["saving"] == 20
    assert summary.shuffles([(1, z), (2, z)]) == 1
    assert summary.phase([])["excess"] is None
    print("Synthetic timing, overlap, abstention, score and shuffle checks passed")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", type=Path)
    p.add_argument("--manifest", type=Path)
    p.add_argument("--known", type=Path)
    p.add_argument("--reserved", type=Path)
    p.add_argument("--content", action="store_true")
    args = p.parse_args()
    tests()
    if args.input:
        if not args.known:
            p.error("Require the 25-file calibration")
        src = g.Audio(args.input, args.manifest)
        known = summary.table(args.known, summary.CAL)
        summary.calibrate(known)
        masked(src, max(known, key=lambda x: len(x["short"]["runs"])))
        records = list(known)
        if args.reserved:
            unseen = summary.table(args.reserved, summary.NEW)
            records.extend(unseen)
            for h in range(4):
                r = next(
                    (
                        v
                        for v in unseen
                        if summary.hour(v["index"]) == h and v["short"]["runs"]
                    ),
                    None,
                )
                if r:
                    masked(src, r)
                else:
                    print("No history to check in hour", h + 1)
        if args.content:
            content(src, records)
