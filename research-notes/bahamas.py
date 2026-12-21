"""Check the B2 rendering against B3 estimates. No soundtrack or position outputs."""

import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import csv
import json
from pathlib import Path
import math

import av
import numpy as np
from scipy.ndimage import minimum_filter

NAMES = {1: "blue", 3: "black", 4: "green", 5: "magenta"}
DARK = (180, 150)


def checked(root):
    pins = Path(__file__).with_suffix(".sha256").read_text().splitlines()
    names = {name: sha for sha, name in (x.split() for x in pins)}
    expected = {f"data/position_baleine_{i}.txt" for i in range(1, 6)}
    if set(names) != expected | {"data/B2.mp4", "data/coordonnees_hydros.txt"}:
        raise ValueError("Unexpected input list")
    for name, digest in names.items():
        if sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Input mismatch {name}")


def project(x, y):
    # Fixed map ticks on the 676 x 380 display. y increases upward on the map.
    return np.column_stack([108 + (x - 13000) * 0.0894, 337.5 - (y - 6000) * 0.0853])


def tracks(root):
    result = {}
    for k in range(1, 6):
        path = root / "data" / f"position_baleine_{k}.txt"
        times, x, y, _ = np.loadtxt(path).T
        if not np.isfinite([times, x, y]).all() or not np.all(np.diff(times) == 1):
            raise ValueError("Track spacing")
        result[k] = times, project(x, y)
    return result


def roi(ref):
    y, x = np.indices(ref.shape[:2])
    return (
        (minimum_filter(np.min(ref, axis=2), size=7) > 240)
        & (x > 75)
        & (x < 635)
        & (y > 64)
        & (y < 333)
    )


def color(img):
    """Class independent of cutoff. Return lowest channel and class lookup."""
    r, g, b = np.moveaxis(img.astype(np.int16), 2, 0)
    low = np.minimum(np.minimum(r, g), b)
    tags = np.full(low.shape, -1, dtype=np.int8)
    tags[np.maximum(np.maximum(r, g), b) - low < 20] = 3
    tags[g > np.maximum(r, b) + 20] = 4
    tags[b > np.maximum(r, g) + 20] = 1
    tags[np.minimum(r, b) > g + 20] = 5
    return low, tags


def fresh(first, second, region, seen, cut):
    low1, a = first
    low2, b = second
    dark1 = (low1 < cut) & region
    dark2 = (low2 < cut) & region
    use = (~seen) & dark1 & dark2 & (a == b)
    seen |= dark1 | dark2
    return np.where(use, a, 0)


def detect(root):
    seen = {cut: np.zeros((380, 676), dtype=bool) for cut in DARK}
    pending = None
    timeline = []
    with av.open(
        str(root / "data" / "B2.mp4"),
        "r",
        format="mov",
        metadata_errors="ignore",
        options={"protocol_whitelist": "file"},
    ) as movie:
        video = movie.streams.video[0]
        video.thread_count = 1
        if video.time_base * 25 != 1 or video.width != 676 or video.height != 380:
            raise ValueError("Unexpected time base or resolution")
        for frame in movie.decode(video=0):
            if frame.pts == 0:
                region = roi(frame.to_ndarray(format="rgb24"))
            if frame.pts % 250 not in (50, 75):
                continue
            info = color(frame.to_ndarray(format="rgb24"))
            if frame.pts % 250 == 50:
                pending = frame.pts, info
                continue
            if pending is None or pending[0] + 25 != frame.pts:
                raise ValueError("Missing sampled frame")
            time = frame.pts // 250 * 10
            timeline.append(time)
            for cut in DARK:
                mask = fresh(pending[1], info, region, seen[cut], cut)
                if time == 0:
                    continue
                for track in (-1, *NAMES):
                    y, x = np.nonzero(mask == track)
                    if x.size:
                        span = math.hypot(np.ptp(x), np.ptp(y))
                        pos = np.array([x.mean(), y.mean()])
                        near = np.hypot(x - pos[0], y - pos[1]).min()
                        yield time, track, cut, len(x), span, pos, near
            pending = None
    if timeline != list(range(0, 1200, 10)):
        raise ValueError("Missing timeline block")


def distance(pos, table, t):
    clock, xy = table
    mask = abs(clock - t) <= 10
    if not mask.any():
        return None
    return float(np.linalg.norm(xy[mask] - pos, axis=1).min())


@dataclass(frozen=True)
class Match:
    t: int
    tag: int
    n: int
    near: float
    direct: float | None
    rival: float | None
    early: float | None
    late: float | None


def match(ref, t, k, n, pos, near):
    choices = [distance(pos, z, t) for j, z in ref.items() if j != k]
    rival = min((v for v in choices if v is not None), default=None)
    return Match(
        t,
        k,
        n,
        float(near),
        distance(pos, ref[k], t),
        rival,
        distance(pos, ref[k], t - 120),
        distance(pos, ref[k], t + 120),
    )


def summary(rows):
    d = [r.direct for r in rows if r.direct is not None]
    return dict(
        total=len(rows),
        scored=len(d),
        unsupported=len(rows) - len(d),
        median=float(np.median(d)) if d else None,
        p90=float(np.percentile(d, 90)) if d else None,
        within3=sum(x <= 3 for x in d),
        within15=sum(x <= 15 for x in d),
    )


def compare(rows, field):
    pairs = [
        (v.direct, getattr(v, field))
        for v in rows
        if v.direct is not None and getattr(v, field) is not None
    ]
    if not pairs:
        return {"n": 0}
    return dict(
        n=len(pairs),
        nominal=float(np.median([x for x, y in pairs])),
        control=float(np.median([y for x, y in pairs])),
        wins=sum(x < y for x, y in pairs),
        ties=sum(x == y for x, y in pairs),
    )


def score(rows):
    scored = summary(rows)
    groups = {
        name: summary([r for r in rows if r.tag == k]) for k, name in NAMES.items()
    }
    blocks = {
        a: summary([r for r in rows if a <= r.t < a + 300]) for a in (300, 600, 900)
    }
    omissions = {
        a: summary([r for r in rows if not a <= r.t < a + 300]) for a in blocks
    }
    rivals = {k: compare(rows, k) for k in ("rival", "early", "late")}
    if (
        scored["scored"] < 40
        or sum(k["scored"] > 0 for k in groups.values()) < 2
        or min(k["scored"] for k in blocks.values()) < 10
    ):
        verdict = "inconclusive coverage"
    elif any(5 * k["within3"] < 4 * k["scored"] for k in (scored, *omissions.values())):
        verdict = "reject point-for-point interchangeability"
    elif any(k["n"] < 20 or k["nominal"] >= k["control"] for k in rivals.values()):
        verdict = "ambiguous controls"
    else:
        verdict = "candidate only"
    return dict(
        overall=scored,
        colors=groups,
        blocks=blocks,
        omissions=omissions,
        controls=rivals,
        verdict=verdict,
    )


def run(root):
    checked(root)
    ref = tracks(root)
    raw = {cut: [] for cut in DARK}
    flow = {cut: Counter() for cut in DARK}
    for t, k, cut, n, span, pos, near in detect(root):
        if t < 300:
            continue
        if k == -1:
            flow[cut]["unclassified_pixels"] += n
            continue
        flow[cut]["class_bins"] += 1
        if span > 10:
            flow[cut]["ambiguous_class_bins"] += 1
            continue
        raw[cut].append(match(ref, t, k, n, pos, near))
    primary = raw[180]
    multi = [r for r in primary if r.n >= 2 and r.near <= 1]
    result = {
        "coverage": flow,
        "primary": score(primary),
        "multi": score(multi),
        "darker": score(raw[150]),
    }
    return result, primary


def tests():
    a = np.array(
        [[(10, 15, 12), (20, 20, 120), (10, 200, 12), (210, 30, 240), (255, 255, 255)]]
    )
    mask = roi(np.full((380, 676, 3), 255, dtype=np.uint8))
    assert mask[90, 300] and not mask[65, 75]
    old = np.zeros((1, 5), bool)
    q = color(a)
    assert list(fresh(q, q, ~old, old, 180)[0]) == [3, 1, 4, 5, 0]
    assert list(fresh(q, q, ~old, old, 180)[0]) == [0] * 5
    pos = np.array([2, 3])
    table = np.array([1, 2]), np.array([[2, 3], [9, 3]])
    assert (
        distance(pos, table, 11) == 0
        and distance(pos, table, 12) == 7
        and distance(pos, table, 13) is None
    )
    ex = [
        Match(t, 1 if t % 20 else 3, 2, 0.5, 0.5, 25, 13, 13)
        for t in range(300, 1200, 10)
    ]
    assert score(ex)["verdict"] == "candidate only"
    assert score(ex[:39])["verdict"] == "inconclusive coverage"
    print("Synthetic color, duplicate-pixel, timing, support and score checks passed")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path, nargs="?")
    p.add_argument("--cases", type=Path)
    args = p.parse_args()
    if not args.root:
        tests()
    else:
        report, observations = run(args.root)
        print(json.dumps(report, indent=2, allow_nan=False))
        if args.cases:
            with args.cases.open("x", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(Match.__annotations__)
                writer.writerows(vars(x).values() for x in observations)
