"""Sub-minute proximity at fixed occupied minutes, 2005 trio only."""

from argparse import ArgumentParser
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from io import TextIOWrapper
import json
from math import log
from pathlib import Path
from statistics import mean
import sys
from zipfile import ZipFile

import numpy as np
from scipy.special import logit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402
from check import trio  # noqa: E402

ZIP = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
MEMBER = "IsojunnoMiller_2018_btab.csv"


def index(path, series):
    if sha256(path.read_bytes()).hexdigest() != ZIP:
        raise ValueError("Expected S101B Data Sheet 1")
    events = defaultdict(list)
    with ZipFile(path) as f:
        assert f.getinfo(MEMBER).file_size == 6424488
        with f.open(MEMBER) as stream:
            for row in csv.DictReader(TextIOWrapper(stream, encoding="utf-8-sig")):
                tag = row["ind"]
                if tag in trio.DAY:
                    events[tag].append(
                        1000 * trio.DAY[tag] + round(float(row["sfromtot"]) * 1000)
                    )
    bins = {}
    diff = []
    report = {}
    for tag in trio.DAY:
        ordered = sorted(events[tag])
        count = nonempty = 0
        for t, r in series[tag].items():
            pool = ordered[
                bisect_left(ordered, t * 1000) : bisect_left(ordered, (t + 60) * 1000)
            ]
            if int(bool(pool)) != r.buzz:
                diff.append(r.line)
            bins[tag, t] = [instant - t * 1000 for instant in pool]
            count += len(pool)
            nonempty += bool(pool)
        report[tag] = dict(total=len(ordered), matched=count, marked_minutes=nonempty)
    if sorted(diff) != [1792, 1796]:
        raise ValueError(("Minute matching failed", diff))
    return bins, report


def attach(r, bins):
    names = sorted(set(trio.DAY) - {r.name})
    out = {}
    for who, start, indicators in zip(names, (r.u, r.v), (r.x, r.z), strict=True):
        assert start % 10 == 0
        marks = []
        for i, b in enumerate(indicators):
            t = start // 10 - i * 60
            found = bins[who, t]
            if bool(found) != bool(b):
                return None
            marks.extend((t * 1000, x) for x in found)
        out[who] = marks
    return out


def fractions(a, c, radius, dx=0, dy=0):
    """Uniformly rotate each donor in its own minutes, leaving the minute labels fixed."""
    sec = 1000 * np.arange(60)
    n = np.zeros((60, 60), np.int64)
    for minute, x in a:
        times = minute + (x + sec) % 60000 + dx
        for t, y in c:
            if abs(minute - t) > 60000 + radius + abs(dx - dy):
                continue
            times2 = t + (y + sec) % 60000 + dy
            n += np.abs(times[:, None] - times2[None, :]) <= radius
    return n / (len(a) * len(c))


def eligible(rows, bins):
    flags = Counter()
    selected = []
    for r in rows:
        by = attach(r, bins)
        if by is None:
            flags["mismatched_history"] += 1
        elif not all(by.values()):
            flags["one_or_none"] += 1
        else:
            selected.append((r, by))
            flags["selected"] += 1
    assert flags.total() == len(rows)
    return selected, flags


def evaluate(selected, radius=10, tag=None, offset=0):
    parts = defaultdict(list)
    shifts = {k: np.zeros((60, 60)) for k in trio.DAY}
    for r, by in selected:
        a, c = sorted(by)
        values = fractions(
            by[a],
            by[c],
            radius * 1000,
            offset * 1000 if a == tag else 0,
            offset * 1000 if c == tag else 0,
        )
        star = values - values.mean()
        num, den = check.numerator(r, False)
        base = logit(r.p)
        coarse = base + check.BETA * num / den
        sign = 1 - 2 * r.y
        loss0 = float(np.logaddexp(0, sign * coarse))
        scores = np.logaddexp(0, sign * (coarse + log(1.25) * star))
        reverse = float(np.logaddexp(0, sign * (coarse - log(1.25) * star[0, 0])))
        shifts[r.name] += loss0 - scores
        parts[r.name].append(
            dict(
                time=r.t,
                hour=r.t // 36000,
                y=r.y,
                any_pair=int(values[0, 0] > 0),
                informative=int(abs(star[0, 0]) > 1e-12),
                base=float(np.logaddexp(0, sign * base)),
                coarse=loss0,
                adjusted=float(scores[0, 0]),
                gain=float(loss0 - scores[0, 0]),
                reverse=reverse,
            )
        )
    if set(parts) != set(trio.DAY):
        raise ValueError("No histories for at least one tag")
    summaries = {}
    for k, v in sorted(parts.items()):
        agg = {
            col: mean(r[col] for r in v)
            for col in ("base", "coarse", "adjusted", "gain", "reverse")
        }
        agg.update(
            {col: sum(r[col] for r in v) for col in ("y", "any_pair", "informative")}
        )
        agg["n"] = len(v)
        agg["support"] = (
            agg["informative"] >= 10 and min(agg["y"], len(v) - agg["y"]) >= 5
        )
        summaries[k] = agg
    effects = [shifts[k] / len(parts[k]) for k in sorted(parts)]
    two = np.mean(effects, axis=0)
    three = (
        effects[0][None, :, :] + effects[1][:, None, :] + effects[2][:, :, None]
    ) / 3
    combined = {
        col: mean(v[col] for v in summaries.values())
        for col in ("base", "coarse", "adjusted", "gain", "reverse")
    }
    gain = combined["gain"]
    assert abs(three[0, 0, 0] - gain) < 1e-12 and abs(two[0, 0] - gain) < 1e-12
    hours = sorted({r["hour"] for v in parts.values() for r in v})
    dropped = {
        h: mean(mean(r["gain"] for r in v if r["hour"] != h) for v in parts.values())
        for h in hours
    }

    def rank(ref):
        n = int(np.count_nonzero(ref >= gain - 1e-12))
        return dict(n=n, total=ref.size, tail=n / ref.size)

    return dict(
        roles=summaries,
        equal=combined,
        by_role=rank(two),
        coherent=rank(three),
        drop_hour=dropped,
    )


def run(table, zipfile):
    data = trio.load(table)
    model, _ = trio.model(data)
    bins, report = index(zipfile, data)
    rows, _ = check.early(data, model)
    sample, count = eligible(rows, bins)
    primary = evaluate(sample)
    radii = {k: evaluate(sample, k)["equal"]["gain"] for k in (5, 20)}
    wobble = {
        k + str(i): evaluate(sample, 10, k, i)["equal"]["gain"]
        for k in trio.DAY
        for i in (-1, 1)
    }
    values = primary["equal"]
    sufficient = all(r["support"] for r in primary["roles"].values())
    success = (
        all(r["gain"] > 0 for r in primary["roles"].values()) and values["gain"] >= 1e-4
    )
    controls = (
        values["adjusted"] < min(values["base"], values["reverse"])
        and primary["coherent"]["tail"] <= 0.05
        and min([*wobble.values(), *radii.values(), *primary["drop_hour"].values()]) > 0
    )
    verdict = (
        "inconclusive"
        if not sufficient
        else "retire"
        if not success
        else "unstable"
        if not controls
        else "timing lead"
    )
    return dict(
        verdict=verdict,
        events=report,
        flow=count,
        primary=primary,
        radii=radii,
        shifts=wobble,
    )


def test():
    x = fractions([(0, 0)], [(0, 0)], 0)
    assert np.array_equal(x, np.eye(60))
    y = fractions([(0, 59000)], [(60000, 0)], 1000)
    assert y[0, 0] == 1 and y.sum() == 1
    z = fractions([(0, 0), (0, 1000)], [(0, 1000)], 0)
    assert z[0, 0] == 0.5 and np.allclose(z.mean(), 1 / 60)
    assert fractions([(0, 0)], [(90000, 0)], 10000).sum() == 0


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("s23", type=Path, nargs="?")
    p.add_argument("events", type=Path, nargs="?")
    a = p.parse_args()
    test()
    if a.s23:
        print(json.dumps(run(a.s23, a.events), indent=2, sort_keys=True))
    else:
        print("Clock wrap, multiplicity, accumulation and time boundaries checked")
