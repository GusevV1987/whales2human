"""Time-safe forecast rows on the four paired 2019 deployments.

Only the fixed B-only model and its predictors are imported from the earlier
analysis. No code from the data archive is executed.
"""

from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from math import isfinite
from pathlib import Path
import sys
import warnings

import numpy as np
import rdata
from scipy.special import expit

ROOT = Path(__file__).resolve().parents[1]
MODEL = "3fa81cc27b91a73504a8f5cb7a55080b84d9f7e961b3cc9d0fa2f8f3ba6e7459"
if sha256((ROOT / "norway.py").read_bytes()).hexdigest() != MODEL:
    raise ValueError("Use the earlier B-only code at the pinned version")
sys.path.insert(0, str(ROOT))
import norway as nw  # noqa: E402

PAIRS = {
    1: ("241a", "241b"),
    3: ("244a", "245a"),
    8: ("255b", "255c"),
    9: ("259a", "259b"),
}
MIN = 600  # deciseconds


@dataclass(frozen=True)
class Case:
    group: int
    wearer: str
    start: int
    a_start: int
    y: int
    flags: tuple[int, ...]
    initial: float
    context: tuple[float, ...]


def load(path):
    if sha256(path.read_bytes()).hexdigest() != nw.PIN:
        raise ValueError("Input digest mismatch")
    tags = set(nw.TRAIN).union(*PAIRS.values())
    assert len(tags) == 12
    with warnings.catch_warnings():
        warnings.filterwarnings(
            "ignore", message='Missing constructor for R class "POSIX'
        )
        d = rdata.read_rda(path)
    frame = d["mtab"]
    inclusion = d["fitBool_baseline"]
    if (
        frame.shape != (17710, 21)
        or len(inclusion) != len(frame)
        or np.ma.is_masked(inclusion)
    ):
        raise ValueError("Unexpected source format")
    data = {k: {} for k in tags}
    variables = ["ind", "datetime", "BUZZ_pres", *nw.FIELDS]
    for ok, row in zip(
        inclusion, frame[variables].itertuples(index=False, name=None), strict=True
    ):
        ind, time, buzz, depth, strokes, *flags = row
        name = str(ind).removeprefix("sw19_")
        if name not in tags:
            continue
        t = round(time * 10)
        assert abs(t / 10 - time) < 1e-5 and t not in data[name]
        data[name][t] = nw.Row(
            bool(ok),
            float(buzz),
            float(depth),
            float(strokes),
            tuple(map(float, flags)),
        )
    for rec in data.values():
        assert set(np.diff(sorted(rec))) == {MIN}
    return data


def latest(t, origin, delay):
    """Start of a full source minute with end <= target start - delay."""
    threshold = t - delay - MIN
    return threshold - (threshold - origin) % MIN


def complete(r):
    return (
        r is not None
        and r.eligible
        and r.buzz in (0, 1)
        and isfinite(r.depth)
        and isfinite(r.strokes)
    )


def gather(data, model, delay=MIN, deep=False):
    rows = []
    flow = Counter()
    for group, (one, two) in PAIRS.items():
        for b, a in ((one, two), (two, one)):
            B, A = data[b], data[a]
            origin = min(A)
            for t, record in sorted(B.items()):
                flow["read"] += 1
                if not record.eligible or not isfinite(record.depth):
                    flow["target excluded"] += 1
                    continue
                bx = nw.predictors(B, t)
                if bx is None:
                    flow["target history"] += 1
                    continue
                if deep and (
                    record.depth < 100 or B[t - MIN].buzz or B[t - 2 * MIN].buzz
                ):
                    flow["depth/quiet"] += 1
                    continue
                u = latest(t, origin, delay)
                assert delay <= t - u - MIN < delay + MIN
                history = [A.get(u - k * MIN) for k in range(10)]
                if None in history:
                    flow["source time coverage"] += 1
                    continue
                if not all(map(complete, history)):
                    flow["source invalid"] += 1
                    continue
                flags = tuple(int(r.buzz) for r in history)
                depth = history[0].depth
                control = (
                    sum(flags) / 10,
                    depth,
                    depth - history[-1].depth,
                    sum(r.strokes for r in history) / 10,
                    abs(depth - record.depth),
                )
                # Only now use the response to determine whether evaluation is possible.
                if record.buzz not in (0, 1):
                    flow["missing outcome"] += 1
                    continue
                rows.append(
                    Case(
                        group,
                        b,
                        t,
                        u,
                        int(record.buzz),
                        flags,
                        model.forecast(bx),
                        control,
                    )
                )
                flow["used"] += 1
    assert len(rows) == flow["used"] and flow.total() == 2 * flow["read"]
    return rows, flow


def calibrate(rows, paired, groups=PAIRS):
    """Four independent training fits, leaving both wearers of the test group out."""
    offset = np.array([r.initial for r in rows])
    if not paired:
        return expit(offset), {}
    design = np.array([r.context for r in rows])
    y = np.array([r.y for r in rows])
    group = np.array([r.group for r in rows])
    result = np.full(len(rows), np.nan)
    fits = {}
    for omitted in groups:
        train = group != omitted
        assert train.any() and (~train).any()
        center = design[train].mean(axis=0)
        scale = design[train].std(axis=0)
        scale[scale == 0] = 1
        full = np.column_stack([np.ones(len(rows)), (design - center) / scale])
        X = full[train]
        beta = np.zeros(X.shape[1])
        regularizer = 10 * np.eye(len(beta))
        regularizer[0, 0] = 0
        for _ in range(50):
            p = expit(offset[train] + X @ beta)
            slope = X.T @ (p - y[train]) + regularizer @ beta
            if np.linalg.norm(slope, np.inf) < 1e-8:
                break
            hessian = X.T @ ((p * (1 - p))[:, None] * X) + regularizer
            beta -= np.linalg.solve(hessian, slope)
        else:
            raise ValueError("Paired fit failed")
        fits[omitted] = dict(
            n=len(X),
            beta=beta.tolist(),
            center=center.tolist(),
            sd=scale.tolist(),
            residual=float(np.linalg.norm(slope, np.inf)),
        )
        result[~train] = expit(offset[~train] + full[~train] @ beta)
    assert np.isfinite(result).all()
    return result, fits


def test():
    for boundary in (-1, 0, 1, 37, 432, 599):
        expected = boundary if boundary <= 0 else boundary - MIN
        assert latest(2 * MIN, boundary, MIN) == expected
        assert latest(3 * MIN, boundary, 2 * MIN) == expected
    assert latest(4 * MIN, 0, MIN) + MIN == 3 * MIN
    assert not complete(None)
    assert not complete(nw.Row(True, float("nan"), 20, 3, (1, 0, 0)))
