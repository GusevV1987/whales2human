"""Measure the best possible spatial fit after dropping all timing constraints."""

from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import re
import sys
import argparse

import av
import numpy as np
from pypdf import PdfReader

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bahamas import NAMES, checked, color, distance, fresh, project, roi, tracks

PAPER = "577a5434a95607b575a3d55d0cb0f02ae4d62e4f89cded0922116656d6a5daad"


def line_distance(p, points):
    """Nearest point on a piecewise linear curve, allowing all times in hindsight."""
    delta = np.diff(points, axis=0)
    norm = (delta * delta).sum(axis=1)
    numer = ((p - points[:-1]) * delta).sum(axis=1)
    u = np.divide(numer, norm, out=np.zeros_like(norm), where=norm > 0).clip(0, 1)
    return float(np.linalg.norm(points[:-1] + u[:, None] * delta - p, axis=1).min())


def calibration(ref, pdf):
    if sha256(pdf.read_bytes()).hexdigest() != PAPER:
        raise ValueError("Unexpected journal file")
    text = "".join(
        "".join(page.extract_text() for page in PdfReader(pdf).pages).split()
    )

    def fit(row, approx, units):
        centers = []
        for k in approx:
            x = np.arange(k - 3, k + 4)
            centers.append(np.average(x, weights=255 - row[x]))
        return np.polyfit(units, centers, 1)

    xp = fit(
        ref[333:339].mean((0, 2)),
        [108, 197, 286, 376, 466, 555],
        np.arange(13000, 18001, 1000),
    )
    yp = fit(
        ref[:, 59:64].mean((1, 2)),
        [337, 294, 252, 209, 167, 124, 81, 39],
        np.arange(6000, 9501, 500),
    )

    def revised(x, y):
        return np.column_stack([np.polyval(xp, x), np.polyval(yp, y)])

    yy, xx = np.indices(ref.shape[:2])
    print(
        "Receiver center errors in px. Fixed ticks, fitted ticks, then darkness-centroid errors at radii 4.5 and 5.5."
    )
    for marker, a, b in [("H1", 600, 40), ("H4", 393, 312), ("H5", 68, 212)]:
        x, y = map(int, re.search(marker + r"=\((\d+),(\d+),", text).groups())
        p = project(x, y)[0]
        diffs = [np.linalg.norm(p - [a, b]), np.linalg.norm(revised(x, y)[0] - [a, b])]
        for size in (4.5, 5.5):
            weights = (255 - ref.mean(axis=2)) * (np.hypot(xx - a, yy - b) <= size)
            measured = [np.average(v, weights=weights) for v in (xx, yy)]
            diffs.append(np.linalg.norm(p - measured))
        print(marker, *[round(float(x), 3) for x in diffs])
    return revised


def samples(root, pdf):
    obs = defaultdict(list)
    ref = tracks(root)
    with av.open(
        str(root / "data" / "B2.mp4"),
        "r",
        format="mov",
        metadata_errors="ignore",
        options={"protocol_whitelist": "file"},
    ) as m:
        m.streams.video[0].thread_count = 1
        first = next(m.decode(video=0)).to_ndarray(format="rgb24")
        adjust = calibration(first, pdf)
        updated = {}
        for k in ref:
            _, x, y, _ = np.loadtxt(root / "data" / f"position_baleine_{k}.txt").T
            updated[k] = ref[k][0], adjust(x, y)
        region = roi(first)
        seen = np.zeros_like(region)
        previous = np.zeros_like(region)
        for frame in m.decode(video=0):
            if frame.pts % 250 not in (50, 75):
                continue
            data = color(frame.to_ndarray(format="rgb24"))
            if frame.pts % 250 == 50:
                pre = data
                last = frame.pts
                continue
            if frame.pts - last != 25:
                raise ValueError("Broken sample pair")
            t = last // 250 * 10
            primary = fresh(pre, data, region, seen, 180)
            recent = fresh(pre, data, region, previous.copy(), 180)
            previous = ((pre[0] < 180) | (data[0] < 180)) & region
            if t < 300:
                continue
            for group, mask, grid in [
                ("primary", primary, ref),
                ("reticked", primary, updated),
                ("previous_only", recent, ref),
            ]:
                for k in NAMES:
                    y, x = np.nonzero(mask == k)
                    if not len(x) or np.hypot(np.ptp(x), np.ptp(y)) > 10:
                        continue
                    p = np.array([x.mean(), y.mean()])
                    nominal = distance(p, grid[k], t)
                    same = line_distance(p, grid[k][1])
                    anypath = min(line_distance(p, z[1]) for z in grid.values())
                    assert anypath <= same + 1e-9 and (
                        nominal is None or same <= nominal + 1e-9
                    )
                    obs[group].append(
                        (
                            t,
                            k,
                            nominal,
                            same,
                            anypath,
                            len(x) > 1
                            and float(np.hypot(x - p[0], y - p[1]).min()) <= 1,
                        )
                    )
    return obs


def summarize(rows):
    print("cases", len(rows), end=" ")
    for j in range(2, 5):
        v = [r[j] for r in rows if r[j] is not None]
        if v:
            print(
                "median",
                round(float(np.median(v)), 3),
                "within 3/5/15",
                *[sum(x <= lim for x in v) for lim in (3, 5, 15)],
                end=" ",
            )
    print()


def report(obs):
    for group, rows in obs.items():
        print("Projection", group, "| nominal | anytime same | anytime any path")
        supported = [r for r in rows if r[2] is not None]
        missing = [r for r in rows if r[2] is None]
        if group == "primary":
            assert (len(rows), len(supported), sum(r[2] <= 3 for r in supported)) == (
                145,
                110,
                9,
            )
        print("Supported", end=" ")
        summarize(supported)
        print("Missing", end=" ")
        summarize(missing)
        if group != "primary":
            continue
        print("Multi pixel", end=" ")
        summarize([r for r in supported if r[-1]])
        for k in NAMES:
            print(NAMES[k], end=" ")
            summarize([r for r in supported if r[1] == k])
        for t, k in [(330, 3), (420, 4), (820, 1), (940, 5)]:
            (example,) = [r for r in supported if r[0:2] == (t, k)]
            print(
                "Example s, color, supported distances",
                t,
                NAMES[k],
                np.round(example[2:5], 2),
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    args = p.parse_args()
    assert line_distance(np.array([5, 2]), np.array([[0.0, 0], [0, 0], [10, 0]])) == 2
    checked(args.root)
    report(samples(args.root, args.root / "paper.pdf"))
