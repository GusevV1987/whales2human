"""Read complete minute results. Reject missing, duplicate, or mixed partitions."""

from collections import Counter
from pathlib import Path
from statistics import mean
import json
import argparse
import sys
import random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guadeloupe as g

CAL = set(range(0, 241, 10))
NEW = set(range(241)) - CAL
KNOWN = {
    70: 4,
    80: 8,
    90: 8,
    120: 2,
    130: 7,
    140: 14,
    160: 7,
    170: 10,
    180: 1,
    190: 2,
    200: 11,
}


def table(path, expected):
    rows = sorted(
        [json.loads(line) for line in path.read_text().splitlines()],
        key=lambda r: r["index"],
    )
    if [r["index"] for r in rows] != sorted(expected):
        raise ValueError("Need the complete fixed file list")
    for r in rows:
        if r["filename"] != g.filename(r["index"]) or len(r["sha256"]) != 64:
            raise ValueError("Invalid identifier")
        for mode in g.MODES:
            z = r[mode]
            n = Counter(z["n"])
            if (
                n["matches"]
                != n["duplicate_start"]
                + n["shared_end"]
                + n["earlier_reflection"]
                + n["kept"]
            ):
                raise ValueError("Assignment accounting")
            if (
                len(z["pairs"]) != n["paired"]
                or n["regular4"] != n["paired"] + n["no_other"]
            ):
                raise ValueError("Pair accounting")
            if len(z["same"]) != n["singles"] or n["singles"] > n["regular4"]:
                raise ValueError("Single accounting")
            if (
                n["recent"]
                != n["shared"] + n["similar_lag"] + n["parallel"] + n["eligible_links"]
            ):
                raise ValueError("Recency accounting")
    if len({r["sha256"] for r in rows}) != len(rows):
        raise ValueError("Repeated WAV within partition")
    return rows


def aggregate(rows):
    stats = dict(
        files=len(rows),
        peaks=sum(r["peaks"] for r in rows),
        short_trials=sum(r["tested"]["short"] for r in rows),
        long_trials=sum(r["tested"]["long"] for r in rows),
    )
    for mode in g.MODES:
        tally = Counter()
        for row in rows:
            tally.update(row[mode]["n"])
        tally["active_minutes"] = sum(r[mode]["n"].get("regular4", 0) > 0 for r in rows)
        tally["minutes_with_eligible_links"] = sum(
            r[mode]["n"]["paired"] > 0 for r in rows
        )
        tally["max_per_minute"] = max(r[mode]["n"].get("regular4", 0) for r in rows)
        tally["regular_if_busiest_omitted"] = (
            tally["regular4"] - tally["max_per_minute"]
        )
        stats[mode] = dict(tally)
    return stats


def calibrate(rows):
    stats = aggregate(rows)
    truth = dict(files=25, peaks=20807, short_trials=17466, long_trials=13854)
    if any(stats[k] != v for k, v in truth.items()):
        raise ValueError(("peak calibration", stats))
    for m, exp in zip(
        g.MODES,
        [
            (1343, 1159, 778, 525, 180, 74),
            (541, 456, 41, 28, 3, 0),
            (395, 323, 7, 9, 0, 0),
        ],
    ):
        n = Counter(stats[m])
        for k, v in zip(
            ("matches", "kept", "tight4", "regular2", "regular3", "regular4"), exp
        ):
            if n[k] != v:
                raise ValueError(("published calibration", m, k, n[k], v))
    if {
        r["index"]: r["short"]["n"]["regular4"]
        for r in rows
        if r["short"]["n"].get("regular4")
    } != KNOWN:
        raise ValueError("Check all per-minute calibration counts")
    if [
        stats["short"][k]
        for k in ("recent", "shared", "shared_1", "shared_3", "paired")
    ] != [27, 27, 4, 23, 0]:
        raise ValueError("Recency calibration")
    if "runs" in rows[8]["short"]:
        if sum(13881120 in h for h in rows[8]["short"]["runs"]) != 5:
            raise ValueError("Wrong pulse membership")
    return stats


def hour(i):
    return min(3, i // 60)


def phase(rows, mode="short", key="hits", disjoint=False):
    measures = {}
    uses = set()
    for item in rows:
        i = item["index"]
        group = [s for s in item[mode]["same"] if not disjoint or s["disjoint"]]
        if not group:
            continue
        for s in group:
            uses.update((i, t) for t in s["marks"])
        totals = [sum(x[key][j] for x in group) for j in range(3)]
        measures[i] = (len(group), *totals)
    if not measures:
        return dict(minutes=0, n=0, distinct=0, hits=[0, 0, 0], excess=None)
    rate = [mean(row[k] / row[0] for row in measures.values()) for k in (1, 2, 3)]
    excess = {i: (y - (e + late) / 2) / n for i, (n, e, y, late) in measures.items()}
    omit = []
    for j in range(4):
        other = [v for i, v in excess.items() if hour(i) != j]
        omit.append(mean(other) if other else None)
    counts = [sum(row[k] for row in measures.values()) for k in range(4)]
    return dict(
        minutes=len(measures),
        n=counts[0],
        distinct=len(uses),
        hits=counts[1:],
        rates=rate,
        excess=mean(excess.values()),
        omit_hour=omit,
        pooled_excess=(counts[2] - (counts[1] + counts[3]) / 2) / counts[0],
        minute_counts=measures,
    )


def diagnostic(rows):
    modes = {m: phase(rows, m) for m in g.MODES}
    test = modes["short"]
    if test["n"] < 50 or test["minutes"] < 10:
        verdict = "inconclusive support"
    else:
        own = test["hits"]
        clear = all(x is not None and x > 0 for x in test["omit_hour"])
        if (
            test["excess"] >= 0.1
            and own[1] > max(own[0], own[2])
            and clear
            and own[1] > max(modes[k]["hits"][1] for k in ("positive", "long"))
        ):
            verdict = "receiver timing lead only"
        else:
            verdict = "did not pass"
    modes.update(
        first=phase(rows, key="first"),
        wrong_delay=phase(rows, key="wrong"),
        disjoint=phase(rows, disjoint=True),
        verdict=verdict,
    )
    for j in range(4):
        modes[f"hour_{j + 1}"] = phase([r for r in rows if hour(r["index"]) == j])
    for proximity in (True, False):
        selected = [
            r
            for r in rows
            if (min(abs(k - r["index"]) for k in KNOWN) <= 10) == proximity
        ]
        modes["adjacent" if proximity else "other_minutes"] = phase(selected)
    return modes


def losses(scored):
    if not scored:
        return {"n": 0, "minutes": 0, "mean": None}
    errors = [r["errors_ms"] for i, r in scored]
    results = {
        "n": len(scored),
        "minutes": len(set(i for i, _ in scored)),
        "mean": [mean(col) for col in zip(*errors)],
    }
    for j, k in ((0, "median"), (2, "last"), (3, "toward")):
        x = [e[j] - e[1] for e in errors]
        results[k] = dict(
            saving=mean(x),
            wins=sum(a > 0 for a in x),
            ties=x.count(0),
            losses=sum(a < 0 for a in x),
        )
    return results


def shuffles(cases):
    if not cases:
        return None
    p = [r["direction"] for _, r in cases]

    def stat(signs):
        return sum(
            abs(r["median"] - r["observed"])
            - abs(r["median"] + s * 10 * g.MS - r["observed"])
            for (_, r), s in zip(cases, signs)
        )

    observed = stat(p)
    rng = random.Random(18803)
    high = 1
    for _ in range(1999):
        rng.shuffle(p)
        high += stat(p) >= observed
    return high / 2000


def contrast(rows):
    pairs = {}
    for mode in g.MODES:
        trials = [(t["index"], r) for t in rows for r in t[mode]["pairs"]]
        cases = [x for x in trials if x[1]["status"] == "scored"]
        pairs[mode] = dict(
            assigned=len(trials),
            cases=losses(cases),
            near=dict(Counter(r["status"] for _, r in trials if r["near"])),
            far=dict(Counter(r["status"] for _, r in trials if not r["near"])),
        )
        if mode != "short":
            continue
        primary = cases
    overall = pairs["short"]["cases"]
    mins = sorted({i for i, r in primary})
    byminute = {k: losses([(i, r) for i, r in primary if i == k]) for k in mins}
    omission = {k: losses([(i, r) for i, r in primary if i != k]) for k in mins}
    tests = {
        "not_started": lambda r: r["not_started"],
        "older_a": lambda r: r["age"] > 100 * g.MS,
        "no_copy_or_harmonic": lambda r: not r["possible_copy"]
        and not r["harmonic_ratio"],
    }
    guarded = {
        k: losses([(i, r) for i, r in primary if test(r)]) for k, test in tests.items()
    }
    tail = shuffles(primary)
    if (
        overall["n"] < 10
        or len(mins) < 3
        or overall["n"] <= max(pairs[k]["cases"]["n"] for k in ("positive", "long"))
    ):
        verdict = "inconclusive support"
    elif (
        min(overall[k]["saving"] for k in ("median", "last")) < 1
        or overall["toward"]["saving"] <= 0
        or min(z["median"]["saving"] for z in omission.values()) <= 0
    ):
        verdict = "retire update"
    elif tail > 0.05 or any(
        not z["n"] or z["median"]["saving"] <= 0 for z in guarded.values()
    ):
        verdict = "guard failure"
    else:
        verdict = "receiver candidate only"
    return dict(
        modes=pairs,
        minute=byminute,
        omit=omission,
        sensitivity=guarded,
        shuffle_tail=tail,
        verdict=verdict,
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("known", type=Path)
    ap.add_argument("remaining", nargs="?", type=Path)
    args = ap.parse_args()
    known = table(args.known, CAL)
    out = dict(calibration=calibrate(known))
    if args.remaining:
        unseen = table(args.remaining, NEW)
        if len({r["sha256"] for r in known + unseen}) != 241:
            raise ValueError("Repeated input across sets")
        out.update(
            reserved=aggregate(unseen),
            paired=contrast(unseen),
            single=diagnostic(unseen),
        )
    print(json.dumps(out, indent=2, allow_nan=False))
