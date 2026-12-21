"""Forecast errors conditional on recorded returns. Separate sparse dates."""

from argparse import ArgumentParser
from collections import defaultdict, Counter
from pathlib import Path
from statistics import median, mean
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "cc"))
from alignment import clock  # noqa:E402


def group(rows, key):
    d = defaultdict(list)
    for r in rows:
        d[r[key]].append(r)
    return d


def e(v):
    levels = v[:-1]
    y = v[-1]
    last = levels[-1]
    change = y - last
    return dict(
        change=change,
        persist=abs(change),
        cue=abs(change - 1),
        reverse=abs(change + 1),
        median=abs(y - median(levels)),
        trend=abs(y - last - (last - levels[-2]) * 0.5),
        gain=abs(change) - abs(change - 1),
    )


def expand(files):
    output = []
    for f in files:
        assert f["counts"].get("near", 0) + f["counts"].get("far", 0) == len(f["rows"])
        time = clock(f["name"])
        for q in f["rows"]:
            r = dict(
                day=f["day"],
                unit=f["unit"],
                station=f["drift"],
                name=f["name"],
                t=q["t"],
                category=q["group"],
                status=q["status"],
                strict=q["strict"],
                moment=(time.hour * 3600 + time.minute * 60 + time.second) * 96000
                + q["t"],
            )
            if q["status"] == "scored":
                scales = {
                    k: e(v)
                    for k, v in q.items()
                    if isinstance(v, list) and k != "marks" and None not in v
                }
                if not {"high0", "high1"} <= scales.keys():
                    r["status"] = "zero"
                else:
                    loud = all(
                        q["noise" + j][k] is not None
                        and q["high" + j][k] - q["noise" + j][k] >= 6
                        for j in ("0", "1")
                        for k in (-2, -1)
                    )
                    r.update(
                        scales=scales,
                        marks=set(q["marks"]),
                        clip=q["clip"],
                        isolated=q["isolated"],
                        strong=loud,
                        phase=q["delta"],
                    )
            output.append(r)
    return output


def avg(rs, key="gain", scale="high0"):
    if not rs:
        return None
    if any(scale not in v["scales"] for v in rs):
        return None
    return mean(
        mean(v["scales"][scale][key] for v in g) for g in group(rs, "day").values()
    )


def subset(rs):
    return dict(
        n=len(rs),
        days=len(group(rs, "day")),
        gain=avg(rs),
        other=avg(rs, scale="high1"),
    )


def disjoint(rows, later):
    used = defaultdict(set)
    keep = []
    for r in sorted(rows, key=lambda r: (r["name"], r["t"]), reverse=later):
        if used[r["name"]].isdisjoint(r["marks"]):
            used[r["name"]].update(r["marks"])
            keep.append(r)
    return subset(keep)


def matched(near, far):
    left = set(range(len(far)))
    keep = []
    ctrl = []
    for a in sorted(near, key=lambda r: (r["day"], r["moment"], r["name"])):
        candidates = [
            (
                abs(a["phase"] - far[i]["phase"]),
                abs(a["moment"] - far[i]["moment"]),
                far[i]["name"],
                far[i]["t"],
                i,
            )
            for i in left
            if (a["day"], a["unit"]) == (far[i]["day"], far[i]["unit"])
            and abs(a["phase"] - far[i]["phase"]) <= 960
        ]
        if not candidates:
            continue
        i = min(candidates)[-1]
        left.remove(i)
        keep.append(a)
        ctrl.append(far[i])
    return dict(near=subset(keep), far=subset(ctrl))


def table(files):
    raw = expand(files)
    rows = [r for r in raw if r["status"] == "scored"]
    by_day = {}
    full = set()
    for d, items in sorted(group(rows, "day").items()):
        a = [r for r in items if r["category"] == "near"]
        b = [r for r in items if r["category"] == "far"]
        if min(len(a), len(b)) >= 5:
            full.add(d)
        deltas = [r["scales"]["high0"]["change"] for r in a]
        by_day[d] = dict(
            near=subset(a),
            far=subset(b),
            median=median(deltas) if deltas else None,
            slope=sum(1 if v > 0 else -1 for v in deltas),
            qualifies=d in full,
        )
    near = [r for r in rows if r["category"] == "near" and r["day"] in full]
    far = [r for r in rows if r["category"] == "far" and r["day"] in full]
    missing = [
        r
        for r in raw
        if r["category"] == "near" and r["day"] in full and r["status"] != "early"
    ]

    def floor(q):
        return q["scales"]["high0"]["gain"] if q["status"] == "scored" else -1.0

    lower = (
        mean(mean(map(floor, k)) for k in group(missing, "day").values())
        if missing
        else None
    )
    instruments = len(group(near, "unit"))
    support = len(full) >= 3
    estimates = {
        i: avg(near, i)
        for i in ("cue", "median", "trend", "persist", "reverse", "gain")
    }
    drop = {
        k: {v: avg([r for r in near if r[k] != v]) for v in group(near, k)}
        for k in ("name", "day", "unit", "station")
    }
    other = avg(near, scale="high1")
    placebo = avg(far)
    lead = (
        support
        and estimates["gain"] >= 0.1
        and other >= 0.1
        and estimates["gain"] > placebo
        and estimates["cue"]
        < min(estimates[k] for k in ("median", "trend", "persist", "reverse"))
        and min(drop["day"].values()) > 0
    )
    comparisons = {
        scale: avg(near, scale=scale)
        for scale in (
            "low0",
            "low1",
            "earlier0",
            "later0",
            "noise0",
            "noise1",
            "left0",
            "right0",
        )
    }
    checks = {
        k: subset([r for r in near if bool(r[k]) == (k != "clip")])
        for k in ("strict", "clip", "strong", "isolated")
    }
    checks.update(first=disjoint(near, False), last=disjoint(near, True))
    control = matched(near, far)
    half_misses = sum(
        any(
            part not in r["scales"]
            or abs(r["scales"][part]["change"] - r["scales"]["high0"]["change"]) > 0.1
            for part in ("left0", "right0")
        )
        for r in near
    )
    dither = sum(
        any(
            part not in r["scales"]
            or abs(r["scales"][part]["change"] - r["scales"]["high0"]["change"]) > 0.1
            for part in ("earlier0", "later0")
        )
        for r in near
    )
    guard = (
        lead
        and lower > 0
        and all(v["gain"] is not None and v["gain"] > 0 for v in checks.values())
        and comparisons["noise0"] is not None
        and comparisons["noise0"] < estimates["gain"]
        and comparisons["low0"] is not None
        and comparisons["low0"] > 0
        and control["near"]["n"]
        and control["near"]["gain"] > control["far"]["gain"]
    )
    decision = (
        "inconclusive"
        if not support
        else "retire"
        if not lead
        else "unconfirmed"
        if not guard
        else "level association"
    )
    return dict(
        files=len(files),
        clock=sum(f["alignment"]["ok"] for f in files),
        all_counts=Counter(r["category"] + "_" + r["status"] for r in raw),
        selection=dict(sum((Counter(r["counts"]) for r in files), Counter())),
        by_day=by_day,
        days=len(full),
        units=instruments,
        primary=estimates,
        other=other,
        n_near=len(near),
        n_far=len(far),
        decision=decision,
        placebo=placebo,
        dropped=drop,
        lower=lower,
        comparisons=comparisons,
        checks=checks,
        matched=control,
        half_misses=half_misses,
        dither=dither,
        overlapping=len(near) * 10
        - len({(r["name"], t) for r in near for t in r["marks"]}),
    )


def test():
    assert e([0, 0, 0, 0, 1])["gain"] == 1 and e([0] * 5)["gain"] == -1
    assert table([])["decision"] == "inconclusive"
    assert e([0, 1, 2, 3, 4])["trend"] == 0.5
    assert disjoint([], False)["n"] == 0


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path, nargs="?")
    cfg = p.parse_args()
    test()
    if cfg.data:
        print(
            json.dumps(
                table(list(map(json.loads, cfg.data.read_text().splitlines()))),
                indent=2,
            )
        )
    else:
        print("Level arithmetic tests passed")
