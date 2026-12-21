"""Replay the precommitted same-minute source contrast. See norway-plan.md."""

from __future__ import annotations
import argparse
from collections import Counter
import csv
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
import json
from math import isfinite, log
from pathlib import Path
from statistics import mean
import warnings

import numpy as np
import rdata
from scipy.special import expit

PIN = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
# Deciseconds avoid floating comparisons at the minute boundaries.
M = 600
START = int(datetime(2019, 9, 12, 9, tzinfo=timezone.utc).timestamp()) * 10
SPAN = 235
END = START + SPAN * M
TRAIN = ("248b", "250a", "253b", "253c")
BOTH = ("255b", "255c")
SOURCES = ("255d", "254a")
EFFECT = log(1.25)
FIELDS = ("depth_first", "fluken", "DW_2h", "UPAS_2h", "TS")


@dataclass(frozen=True)
class Row:
    eligible: bool
    buzz: float
    depth: float
    strokes: float
    flags: tuple


@dataclass(frozen=True)
class Opportunity:
    tag: str
    time: int
    source: int
    y: int
    logodds: float
    rate: float


def load(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Expected the pinned study file")
    # No arbitrary R code. POSIXct numeric seconds use the authors’ GMT convention.
    with warnings.catch_warnings():
        warnings.filterwarnings(
            "ignore", message='Missing constructor for R class "POSIX'
        )
        d = rdata.read_rda(path)
    frame = d["mtab"]
    mask = d["fitBool_baseline"]
    if frame.shape != (17710, 21) or len(mask) != len(frame) or np.ma.is_masked(mask):
        raise ValueError("Unexpected release or missing baseline mask")
    result = {}
    for tag in TRAIN + BOTH + SOURCES:
        selected = frame.ind.eq("sw19_" + tag).to_numpy()
        cols = ["datetime", "BUZZ_pres"] + ([] if tag in SOURCES else list(FIELDS))
        records = {}
        for included, values in zip(
            mask[selected],
            frame.loc[selected, cols].itertuples(index=False, name=None),
            strict=True,
        ):
            time, flag, *sensors = values
            t = round(10 * time)
            if (
                abs(t / 10 - time) > 1e-5
                or t in records
                or (included and flag not in (0, 1) and isfinite(flag))
            ):
                raise ValueError(("clock or flag", tag, t))
            if tag in SOURCES:
                sensors = [np.nan] * len(FIELDS)
            records[t] = Row(
                bool(included),
                float(flag),
                float(sensors[0]),
                float(sensors[1]),
                tuple(map(float, sensors[2:])),
            )
        if not records or set(np.diff(sorted(records))) != {M}:
            raise ValueError(("missing clock steps", tag))
        result[tag] = records
    return result


def predictors(rec, t):
    """Only B's first depth now, completed history and coverage define inputs."""
    now = rec[t]
    past = [rec.get(t - M * i) for i in range(1, 11)]
    if (
        not now.eligible
        or not isfinite(now.depth)
        or any(
            r is None
            or not r.eligible
            or r.buzz not in (0, 1)
            or not all(map(isfinite, (r.depth, r.strokes, *r.flags)))
            for r in past
        )
    ):
        return None
    d = now.depth
    slope = d - past[0].depth
    return np.array(
        [
            d,
            slope,
            d - past[2].depth,
            abs(slope),
            d >= 50,
            d >= 200,
            d >= 600,
            past[0].strokes,
            mean(r.strokes for r in past[:3]),
            past[0].buzz,
            mean(r.buzz for r in past[:3]),
            mean(r.buzz for r in past),
            *past[0].flags,
        ],
        float,
    )


@dataclass(frozen=True)
class Model:
    center: np.ndarray
    scale: np.ndarray
    beta: np.ndarray
    prev: float

    def forecast(self, x):
        return float(self.beta[0] + (x - self.center) / self.scale @ self.beta[1:])


def fit(data):
    xs = []
    ys = []
    counts = {}
    for tag in TRAIN:
        rows = data[tag]
        before = len(xs)
        for t, row in sorted(rows.items()):
            x = predictors(rows, t)
            if x is not None and row.buzz in (0, 1):
                xs.append(x)
                ys.append(row.buzz)
        counts[tag] = len(xs) - before
    x = np.array(xs)
    y = np.array(ys)
    center = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale == 0] = 1
    design = np.column_stack((np.ones(len(x)), (x - center) / scale))
    # Binary log loss + 5 ||slope||². Newton steps, intercept unpenalized.
    penalty = np.diag([0.0] + [10.0] * x.shape[1])
    beta = np.zeros(design.shape[1])
    for _ in range(60):
        p = expit(design @ beta)
        grad = design.T @ (p - y) + penalty @ beta
        if np.max(np.abs(grad)) < 1e-9:
            break
        hess = (design.T * (p * (1 - p))) @ design + penalty
        beta -= np.linalg.solve(hess, grad)
    else:
        raise ValueError("No convergence")
    model = Model(center, scale, beta, float(y.mean()))
    return model, dict(
        by_tag=counts,
        n=len(x),
        starts=int(sum(y)),
        gradient=float(abs(grad).max()),
        beta=beta.tolist(),
        mean=center.tolist(),
        sd=scale.tolist(),
    )


def sources(data):
    series = []
    for t in range(START, END, M):
        d, a = (data[tag].get(t) for tag in SOURCES)
        # These two inputs have full coverage by construction in this release.
        if not all(row and row.eligible and row.buzz in (0, 1) for row in (d, a)):
            raise ValueError("Missing donor coverage within the fixed window")
        series.append((int(d.buzz), int(a.buzz)))
    return series


def donor_bin(t, extra=0):
    # Take the latest aligned minute with at least 60 s after its end.
    return (t - START) // M - 2 - extra


def opportunities(data, model, extra=0):
    keep = []
    counts = {}
    for tag in BOTH:
        rec = data[tag]
        flow = Counter()
        for t, row in sorted(rec.items()):
            if not START <= t < END:
                continue
            flow["in_window"] += 1
            x = predictors(rec, t)
            if x is None:
                flow["history_or_coverage"] += 1
                continue
            if row.depth < 100:
                flow["depth"] += 1
                continue
            if rec[t - M].buzz or rec[t - 2 * M].buzz:
                flow["recent_start"] += 1
                continue
            k = donor_bin(t, extra)
            if not 0 <= k < SPAN:
                flow["source_window"] += 1
                continue
            lag = t - (START + (k + 1) * M)
            if not (1 + extra) * M <= lag < (2 + extra) * M:
                raise ValueError("Cue ending outside window")
            pred = model.forecast(x)
            rate = (10 * x[11] + model.prev) / 11
            if row.buzz not in (0, 1):
                flow["missing_target"] += 1
                continue
            keep.append(Opportunity(tag, t, k, int(row.buzz), pred, float(rate)))
            flow["pair_ready"] += 1
        for col in (
            "history_or_coverage",
            "depth",
            "recent_start",
            "source_window",
            "missing_target",
            "pair_ready",
        ):
            flow[col] += 0
        assert sum(flow.values()) == 2 * flow["in_window"]
        counts[tag] = dict(flow)
    return keep, counts


def assignments(ops, pairs, shift=0):
    cases = []
    counts = {k: Counter() for k in BOTH}
    for r in ops:
        d, a = pairs[(r.source + shift) % len(pairs)]
        counts[r.tag][f"{d}{a}"] += 1
        if d != a:
            cases.append((r, d - a))
    return cases, {
        tag: {k: c[k] for k in ("00", "01", "10", "11")} for tag, c in counts.items()
    }


def forecast(r, s):
    return (
        float(expit(r.logodds)),
        float(expit(r.logodds + s * EFFECT)),
        float(expit(r.logodds - s * EFFECT)),
        r.rate,
    )


def score_table(cases):
    def one(group):
        y = np.array([r.y for r, s in group])
        if not len(y):
            return None
        p = np.array([forecast(r, s) for r, s in group])
        losses = (p - y[:, None]) ** 2
        delta = losses[:, 0] - losses[:, 1]
        return dict(
            n=len(y),
            starts=int(sum(y)),
            loss=losses.mean(axis=0).tolist(),
            saving=float(delta.mean()),
            wins=int(sum(delta > 0)),
            ties=int(sum(delta == 0)),
            losses=int(sum(delta < 0)),
        )

    def average(a, b):
        if a is None or b is None:
            return None
        loss = [(x + y) / 2 for x, y in zip(a["loss"], b["loss"], strict=True)]
        return dict(loss=loss, saving=loss[0] - loss[1])

    groups = {}
    for tag in BOTH:
        subset = [(r, s) for r, s in cases if r.tag == tag]
        d = one([(r, s) for r, s in subset if s == 1])
        a = one([(r, s) for r, s in subset if s == -1])
        groups[tag] = dict(
            same_experiment=d,
            other_experiment=a,
            balanced=average(d, a),
            pooled=one(subset),
        )
    return dict(
        by_recipient=groups,
        balanced=average(*(groups[t]["balanced"] for t in BOTH)),
        pooled=one(cases),
    )


def supported(score):
    for r in score["by_recipient"].values():
        if (
            not r["balanced"]
            or min(r[k]["n"] for k in ("same_experiment", "other_experiment")) < 10
        ):
            return False
        z = r["pooled"]
        if min(z["starts"], z["n"] - z["starts"]) < 5:
            return False
    return True


def verdict(primary, shift, omit, extra):
    if not supported(primary):
        return "inconclusive: primary support"
    avg = primary["balanced"]
    if (
        avg["saving"] < 0.001
        or any(q["balanced"]["saving"] <= 0 for q in primary["by_recipient"].values())
        or avg["loss"][1] > min(avg["loss"][2:])
    ):
        return "retire on this date"
    if len(shift) < 100 or any(q is None for q in omit + [extra]):
        return "inconclusive: control support"
    if (1 + sum(x >= avg["saving"] for x in shift)) / (1 + len(shift)) > 0.05 or min(
        q["saving"] for q in omit + [extra]
    ) <= 0:
        return "failed control on this date"
    return "one-day candidate only"


def run(data):
    model, training = fit(data)
    paired = sources(data)
    ops, flow = opportunities(data, model)
    cases, counts = assignments(ops, paired)
    primary = score_table(cases)
    delayed, flow_delay = opportunities(data, model, 1)
    extra, more = assignments(delayed, paired)
    extra_score = score_table(extra)
    omit = [
        score_table([(r, s) for r, s in cases if (r.time - START) // (60 * M) != j])[
            "balanced"
        ]
        for j in range(4)
    ]
    offsets = []
    for k in range(1, len(paired)):
        permuted, _ = assignments(ops, paired, k)
        shifted = score_table(permuted)["balanced"]
        if shifted is not None:
            offsets.append(shifted["saving"])
    central = primary["balanced"]
    upper = (
        (1 + sum(x >= central["saving"] for x in offsets)) / (1 + len(offsets))
        if central
        else None
    )
    return (
        dict(
            training=training,
            flow=flow,
            source_classes=counts,
            order=["history", "source", "reversed", "rate"],
            primary=primary,
            omit_hours=omit,
            delay=dict(flow=flow_delay, source_classes=more, score=extra_score),
            shifts=dict(
                n=len(offsets),
                upper_fraction=upper,
                span=[min(offsets), max(offsets)] if offsets else None,
            ),
            verdict=verdict(primary, offsets, omit, extra_score["balanced"]),
        ),
        cases,
    )


def iso(t):
    return datetime.fromtimestamp(t / 10, tz=timezone.utc).isoformat(
        timespec="milliseconds"
    )


def write_cases(path, cases):
    with path.open("x", newline="") as dest:
        w = csv.writer(dest)
        w.writerow(
            "tag utc sign y p0 p1 opposite rate donor_start lag_seconds change".split()
        )
        for r, s in cases:
            p = forecast(r, s)
            source_time = START + r.source * M
            w.writerow(
                [
                    r.tag,
                    iso(r.time),
                    s,
                    r.y,
                    *p,
                    iso(source_time),
                    (r.time - source_time - M) / 10,
                    (r.y - p[0]) ** 2 - (r.y - p[1]) ** 2,
                ]
            )


def test():
    assert donor_bin(START + 2 * M) == donor_bin(START + 3 * M - 1) == 0
    assert donor_bin(START + 3 * M) == 1 and donor_bin(START + 3 * M, 1) == 0
    rec = {i * M: Row(True, 0, 150 + i, 2, (0, 1, 0)) for i in range(11)}
    x = predictors(rec, 10 * M)
    rec[10 * M] = replace(rec[10 * M], buzz=1, strokes=50, flags=(1, 0, 1))
    assert np.array_equal(x, predictors(rec, 10 * M))
    rec[M] = replace(rec[M], eligible=False)
    assert predictors(rec, 10 * M) is None
    a, b = BOTH
    rows = [
        Opportunity(tag, START, k, y, 0, 0.4)
        for tag in (a, b)
        for k, y in enumerate([1, 0, 0, 1])
    ]
    pairs = [(1, 0), (0, 1), (1, 1), (0, 0)]
    cases, z = assignments(rows, pairs)
    assert len(cases) == 4 and list(z[a].values()) == [1] * 4
    assert score_table(cases)["balanced"]["saving"] > 0
    assert score_table([(r, -s) for r, s in cases])["balanced"]["saving"] < 0
    assert not supported(score_table(cases))
    assert score_table([])["balanced"] is None
    print(
        "Passed timing, withheld outcome, gap, assignment, reversal, support and empty checks"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, nargs="?")
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    if args.file:
        report, details = run(load(args.file))
        print(json.dumps(report, indent=2, allow_nan=False))
        if args.cases:
            write_cases(args.cases, details)
    else:
        test()
