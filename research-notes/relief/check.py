"""Test only a coarse environmental compatibility claim.

The global grid must be local. Read two public navigation files into
memory only. Never print a position or request a map at selected points.
"""

from argparse import ArgumentParser
import csv
from datetime import datetime
from hashlib import file_digest, sha256
import io
import json
from math import cos, radians
import os
from pathlib import Path
from subprocess import check_output

os.environ["PROJ_NETWORK"] = "OFF"
os.environ["CPL_DEBUG"] = "OFF"
import numpy as np
import rasterio
from rasterio.windows import Window

BASE = "https://storage.googleapis.com/noaa-passive-bioacoustic/swfsc/audio/"
GRID = "a2cc72f8a4292dee928f439069457cdefc1fba319876807c626edce40258ba7a"
DATA = {
    "development": (
        "cces",
        4,
        "1741841273556197",
        "04a3082e481c370dff8fd7fde89b26bbf729061cf8fda2ede4866529a3df705e",
        "2018-08-10 04:33:00",
    ),
    "transfer": (
        "pascal",
        22,
        "1744966236259704",
        "f25e19a4eff90a6345f1fd0d558af75207b91c57c2c3f85ee075baffff532a4c",
        "2016-09-23 20:35:41",
    ),
}
# Observed distances between pulse times, in samples on a 96 kHz clock.
# The second gap equals the first gap plus the change in interchannel lag.
GAPS = {
    "A": ("development", 2422, -238, -520),
    "B": ("transfer", 2874, -248, -504),
    "C": ("transfer", 2014, -592, -270),
}


def plane_bound(gaps, eps=0.1, u=10.0, c=1400.0, d=10.0):
    """Upper distance to the plane at either sensor, given two arrival intervals."""
    if not (min(gaps) > 0 and 0 <= u < c and eps >= 0 and d > 0):
        raise ValueError("Model limits")
    longer = (max(gaps) - 2 * eps) * (1 - u / c)
    shorter = (min(gaps) + 2 * eps) * (1 + u / c)
    if longer <= shorter:
        return None
    span = d * c / (c - u)
    return span * (longer + shorter) / (longer - shorter) + span


def fixes(info):
    study, station, version, key, text = info
    # Only the published object name and generation are sent to the archive.
    url = (
        BASE
        + f"{study}/swfsc-{study}_{station}/ancillary/nav_files/nav_depth.csv?generation={version}"
    )
    raw = check_output(
        [
            "curl",
            "-qfsSL",
            "--proto",
            "=https",
            "--max-time",
            "120",
            "--retry",
            "2",
            "--max-filesize",
            "9000000",
            url,
        ]
    )
    if sha256(raw).hexdigest() != key:
        raise ValueError("Unexpected navigation revision")
    at = datetime.fromisoformat(text)
    found = {}
    for row in csv.DictReader(io.TextIOWrapper(io.BytesIO(raw), encoding="utf-8-sig")):
        t = int((datetime.fromisoformat(row["Timestamp"]) - at).total_seconds())
        if abs(t) > 3600:
            continue
        try:
            y, x = float(row["Latitude"]), float(row["Longitude"])
        except (ValueError, TypeError):
            continue
        if not (-85 < y < 85 and -179 < x < 179 and x != 0 and y != 0):
            continue
        if t in found and found[t] != (x, y):
            raise ValueError("Ambiguous time")
        found[t] = (x, y)
    before = [t for t in found if t < 0]
    after = [t for t in found if t > 0]
    if not before or not after:
        raise ValueError("Missing time support")
    return {
        s: found[s]
        for s in sorted({max(before), min(after)} | ({0} if 0 in found else set()))
    }


def shallow(grid, points, km):
    # Conservative covering rectangle around all fixes. Use 110 km per
    # degree of latitude, an upper latitude for longitude padding, plus
    # one cell around the whole rectangle. No position leaves this function.
    xs, ys = zip(*points)
    dy = km / 110
    dx = dy / cos(radians(max(map(abs, ys)) + dy))
    upper, left = grid.index(min(xs) - dx, max(ys) + dy)
    lower, right = grid.index(max(xs) + dx, min(ys) - dy)
    if not (
        1 <= upper <= lower < grid.height - 1 and 1 <= left <= right < grid.width - 1
    ):
        raise ValueError("Grid discontinuity")
    z = grid.read(
        1,
        window=Window(left - 1, upper - 1, right - left + 3, lower - upper + 3),
        masked=True,
    )
    if np.any(z.mask) or not np.isfinite(z).all() or z.max() >= 0:
        return None
    return int((-float(z.max())) // 100) * 100


def measure(path):
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != GRID:
            raise ValueError("Unexpected relief revision")
    output = {}
    with rasterio.Env(GDAL_PAM_ENABLED="NO"):
        with rasterio.open(path) as grid:
            assert grid.crs.to_epsg() == 9518 and (grid.width, grid.height) == (
                21600,
                10800,
            )
            assert grid.count == 1 and np.allclose(
                tuple(grid.transform)[:6], (1 / 60, 0, -180, 0, -1 / 60, 90)
            )
            for name, info in DATA.items():
                keep = fixes(info)
                depths = {
                    radius: shallow(grid, list(keep.values()), radius)
                    for radius in (5, 20)
                }
                output[name] = dict(
                    fix_offsets_s=sorted(keep), shallow_depth_rounded_down_m=depths
                )
                del keep
    for case, (site, dt, l1, l2) in GAPS.items():
        gap = (dt / 96, (dt + l2 - l1) / 96)
        d = output[site]["shallow_depth_rounded_down_m"]
        values = {}
        for e in (0, 0.1, 0.25, 0.5):
            limit = plane_bound(gap, e)
            values[e] = dict(
                limit_m=limit,
                exceeds={
                    k: (depth > limit + 350 if depth and limit else None)
                    for k, depth in d.items()
                },
            )
        output[case] = dict(static_m=plane_bound(gap, 0, 0), movement=values)
    return output


def simulate():
    assert plane_bound([26, 26]) is None
    # Noiseless direct path and one mirror, with unknown vector orientation.
    rng = np.random.default_rng(379)
    mirror_count = 0
    for _ in range(10000):
        a = rng.uniform(-1000, 1000, 3)
        b = a.copy()
        a[2] = rng.uniform(1, 500)
        b[2] = -a[2]
        h = rng.uniform(11, 1200)
        v = rng.normal(size=3)
        x = np.array([0.0, 0.0, h])
        y = x + 10 * v / np.linalg.norm(v)
        gap = [(np.linalg.norm(b - p) - np.linalg.norm(a - p)) / 1.5 for p in (x, y)]
        limit = plane_bound(gap, 0, 0, 1500)
        if limit:
            assert max(x[2], y[2]) <= limit + 1e-8
        mirror_count += 1
    return mirror_count


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("tif", type=Path, nargs="?")
    a = p.parse_args()
    count = simulate()
    if not a.tif:
        print("Mirror configurations checked", count)
    else:
        print(json.dumps(measure(a.tif), indent=2))
