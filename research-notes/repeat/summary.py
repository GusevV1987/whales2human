"""Date-weighted last-gap stress test on disjoint *files* from previously used days."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
import json
from pathlib import Path
from statistics import mean
from hashlib import sha256
import numpy as np

# Deployment aliases from the public instrument schedule. Strings are models and
# instrument identifiers, not assigned animals. Only 4 and 17 share a recorder here.
UNITS = {
    4: "SM3-3",
    17: "SM3-3",
    12: "ST-1544081436",
    7: "ST-1208791071",
    18: "ST-1208786975",
}
FOCUS = {"2018-08-01", "2018-11-13"}
CHECKS = "355818eb6b80509d4f6306a4845eccc88bea8e6a57819d336c6d5260efb86652"


def parse(trials):
    all_rows = []
    for f in trials:
        if f["drift"] in UNITS:
            unit = UNITS[f["drift"]]
            prefix = unit[3:] + "." if unit.startswith("ST-") else unit + "_"
            assert f["name"].startswith(prefix)
        obs = f["original"]
        rows = obs["rows"]
        assert obs["counts"].get("B", 0) == len(rows)
        present = [v for v in rows if v["A"]]
        assert obs["counts"].get("paired", 0) == len(present)
        assert obs["counts"].get("prefix", 0) == max(int(bool(rows)), len(present))
        for v in present:
            b = v["B_marks"]
            a = v["A_marks"]
            left, right = v["predictions"]
            assert len(a) == 5 and len(b) == 4 and b[-1] == v["time"]
            assert left["last"] == b[-1] - b[-2]
            intervals = np.diff(a)
            source_scale = (
                float(np.clip(intervals[3] / np.median(intervals[:3]) - 1, -0.2, 0.2))
                * 0.1
            )
            assert abs(source_scale - (left["added"] / left["history"] - 1)) < 1e-12
            self_scale = (
                float(np.clip(left["last"] / ((b[2] - b[0]) * 0.5) - 1, -0.2, 0.2))
                * 0.1
            )
            row = dict(
                file=f["name"],
                date=f["date"],
                drift=f["drift"],
                unit=UNITS[f["drift"]],
                status=v["status"],
                aligned=f["alignment"]["ok"],
                pair=(v["A"], v["B"]),
                t=v["time"],
                scale=source_scale,
                max_effect=abs(left["last"] * source_scale) / 96,
                strict=v["strict"],
            )
            if v["status"] == "scored":
                marks = set(a + b + [v["target"]])
                assert len(marks) == 10
                y = v["actual"][0]
                assert y == v["target"] - v["time"]
                future = right["last"] * (right["added"] / right["history"])
                gain_other = (
                    abs(v["actual"][1] - right["last"]) - abs(v["actual"][1] - future)
                ) / 96

                def loss(h):
                    return abs(h - y) / 96

                last_gap = left["last"]
                row.update(
                    last=loss(last_gap),
                    update=loss(last_gap * (1 + source_scale)),
                    opposite=loss(last_gap * (1 - source_scale)),
                    trend=loss(last_gap * (1 + self_scale)),
                    regress=loss(last_gap * (1 - self_scale)),
                    gain=loss(last_gap) - loss(last_gap * (1 + source_scale)),
                    median=loss(left["history"]),
                    original=loss(left["added"]),
                    other_gain=gain_other,
                    actual=y,
                    interval=last_gap,
                    marks=marks,
                )
            all_rows.append(row)
    return all_rows


def split(rows, key):
    g = defaultdict(list)
    for r in rows:
        g[r[key]].append(r)
    return g


def score(rows, k="gain", by="date"):
    if not rows:
        return None
    return mean(mean(r[k] for r in q) for q in split(rows, by).values())


def omit(rows, key):
    groups = split(rows, key)
    vals = {k: score([r for r in rows if r[key] != k]) for k in groups}
    return vals


def pathcheck(rows):
    paths = {(r["file"], k) for r in rows for k in r["pair"]}
    vals = {}
    for f, k in sorted(paths):
        other = [r for r in rows if r["file"] != f or k not in r["pair"]]
        if other:
            vals[f + "#" + str(k)] = score(other)
    if not vals:
        return {}
    return dict(
        count=len(paths),
        low=min(vals.values()),
        high=max(vals.values()),
        worst=min(vals, key=vals.get),
    )


def disjoint(rows, reverse):
    used = defaultdict(set)
    selected = []
    for r in sorted(rows, key=lambda r: (r["file"], r["t"]), reverse=reverse):
        if used[r["file"]].isdisjoint(r["marks"]):
            used[r["file"]].update(r["marks"])
            selected.append(r)
    return dict(
        n=len(selected), days=len(split(selected, "date")), gain=score(selected)
    )


def rotate(rows):
    rng = np.random.default_rng(279)
    effects = defaultdict(lambda: np.zeros(10000))
    n = Counter()
    groups = defaultdict(list)
    for r in rows:
        groups[(r["file"], *r["pair"])].append(r)
    for name, q in sorted(groups.items()):
        if len(q) < 2:
            continue
        q.sort(key=lambda x: x["t"])
        day = q[0]["date"]
        assert all(r["date"] == day for r in q)
        b = np.array([r["interval"] for r in q])
        y = np.array([r["actual"] for r in q])
        a = np.array([r["scale"] for r in q])
        possible = [
            np.sum(abs(b - y) - abs(b * (1 + np.roll(a, k)) - y)) / 96
            for k in range(len(q))
        ]
        chosen = np.r_[0, rng.integers(len(q), size=9999)]
        effects[day] += np.asarray(possible)[chosen]
        n[day] += len(q)
    if not n:
        return {}
    z = np.mean([v / n[k] for k, v in effects.items()], axis=0)
    return dict(
        n=sum(n.values()),
        days=len(n),
        actual=float(z[0]),
        null=float(z[1:].mean()),
        tail=float(np.mean(z >= z[0] - 1e-10)),
    )


def bounds(rows):
    groups = split([r for r in rows if r["status"] != "early"], "date")
    if not groups:
        return []
    return [
        mean(
            mean(r.get("gain", s * r["max_effect"]) for r in q) for q in groups.values()
        )
        for s in (-1, 1)
    ]


def report(data, fresh):
    all_rows = parse(data)
    rows = [r for r in all_rows if r["status"] == "scored"]
    c = Counter(r["status"] for r in all_rows)
    groups = {k: split(rows, k) for k in ("date", "drift", "unit", "file")}
    effect = rotate(rows)
    forward = disjoint(rows, False)
    backward = disjoint(rows, True)
    drop = {k: omit(rows, k) for k in groups}
    means = {
        k: score(rows, k)
        for k in (
            "last",
            "update",
            "opposite",
            "trend",
            "regress",
            "median",
            "original",
            "gain",
            "other_gain",
        )
    }
    no_false = not any(f["displaced"]["counts"].get("paired", 0) for f in data)
    unstamped = sorted({r["file"] for r in rows if not r["aligned"]})
    shared = not unstamped and fresh and no_false
    strong = sum(len(v) >= 20 for v in groups["date"].values())
    enough = bool(
        strong >= 4
        and len(groups["drift"]) >= 2
        and len(groups["unit"]) >= 2
        and shared
    )
    bydate = {
        day: dict(
            n=len(v),
            files=len(split(v, "file")),
            last=score(v, "last"),
            update=score(v, "update"),
            gain=score(v),
        )
        for day, v in sorted(groups["date"].items())
    }
    positive = bool(
        enough
        and means["gain"] >= 0.1
        and means["other_gain"] >= 0.1
        and means["update"] < min(means[k] for k in ("opposite", "trend", "regress"))
        and all(d["gain"] > 0 for d in bydate.values())
        and all(v > 0 for k in ("date", "unit") for v in drop[k].values())
        and forward["gain"] > 0
        and backward["gain"] > 0
        and effect.get("n", 0) >= 20
        and effect["days"] >= 2
        and effect["tail"] <= 0.05
    )
    primary = (
        "repeatable in this survey"
        if positive
        else ("retire for survey" if enough and means["gain"] <= 0 else "inconclusive")
    )
    same = [q for q in rows if q["date"] in FOCUS]
    use = all(bydate.get(day, {}).get("n", 0) >= 20 for day in FOCUS) and all(
        q["aligned"] for q in same
    )
    use = use and not any(
        f["displaced"]["counts"].get("paired", 0) for f in data if f["date"] in FOCUS
    )
    carries = bool(
        use and score(same) > 0 and all(bydate[k]["gain"] > 0 for k in FOCUS)
    )
    return dict(
        files=len(data),
        alignment_ok=sum(f["alignment"]["ok"] for f in data),
        counts=c,
        n=len(rows),
        wins=sum(r["gain"] > 0 for r in rows),
        ties=sum(r["gain"] == 0 for r in rows),
        date_equal=means,
        file_equal=score(rows, by="file"),
        pooled=mean(r["gain"] for r in rows) if rows else None,
        bydate=bydate,
        by_hardware={k: len(v) for k, v in groups["unit"].items()},
        failed_clocks=unstamped,
        shifted_pairs=sum(f["displaced"]["counts"].get("paired", 0) for f in data),
        strict=score([r for r in rows if r["strict"]]),
        dropped=drop,
        drop_path=pathcheck(rows),
        bounds=bounds(all_rows),
        conservative=forward,
        backward=backward,
        rotation=effect,
        enough=enough,
        verdict=primary,
        prior_days=dict(
            n=len(same), gain=score(same), enough=use, both_improved=carries
        ),
    )


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("cases", type=Path)
    parser.add_argument("controls", type=Path)
    arg = parser.parse_args()
    trials = list(map(json.loads, arg.cases.read_text().splitlines()))
    assert len({r["name"] for r in trials}) == len(trials)
    ok = sha256(arg.controls.read_bytes()).hexdigest() == CHECKS
    print(json.dumps(report(trials, ok), indent=2))
