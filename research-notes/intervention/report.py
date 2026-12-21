"""Verify all trial inputs and compare the timing screens. Prints aggregate summaries."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from math import sqrt
from pathlib import Path
from statistics import mean, stdev
import json

RULES = ("independent", "first", "two")
SEEDS = range(421000, 421200)


def interval(k, n=100):
    z = 1.96
    p = k / n
    center = p + z * z / (2 * n)
    width = z * sqrt((p * (1 - p) + z * z / (4 * n)) / n)
    return [round((center + side * width) * 100 / (1 + z * z / n), 2) for side in (-1, 1)]


def pair_effect(scores, baseline):
    diff = [int(a) - int(b) for a, b in zip(scores, baseline, strict=True)]
    return dict(
        points=round(100 * mean(diff), 4),
        se_points=round(100 * stdev(diff) / sqrt(len(diff)), 4),
        only_new=diff.count(1),
        only_baseline=diff.count(-1),
    )


def read(truth, reference, cached):
    values = {}
    for line in truth.read_text().splitlines():
        r = json.loads(line)
        key = (r["seed"], r["rule"])
        assert key not in values
        values[key] = r
    assert len(values) == 600 and set(values) == {(s, r) for s in SEEDS for r in RULES}
    if not reference and not cached:
        return {"truth": values}
    if not reference or not cached:
        raise ValueError("Supply both pressure folders")
    measured = {}
    digest = sha256(Path(__file__).with_name("trial.py").read_bytes()).hexdigest()
    for (seed, rule), row in values.items():
        f = f"{seed}-{rule}.json"
        raw = json.loads((reference / f).read_text())
        assert (raw["seed"], raw["rule"], raw["method"]) == (seed, rule, digest)
        for k in ("every", "skip"):
            assert raw[k] == row[k]["original"]
        obs = raw["pressure"]
        alt = json.loads((cached / f).read_text())
        assert alt["failed_prefix"] == obs["failed_prefix"]
        if not obs["failed_prefix"]:
            assert alt["flow"] == obs["flow"]
            for k in ("every", "skip"):
                assert alt[k]["original"] == obs[k]
        measured[seed, rule] = {
            **alt,
            "quality": {k: obs[k] for k in ("ideal", "found", "missing", "extra")},
        }
    return {"truth": values, "pressure": measured}


def summarize(v, rule, band, schedule):
    group = [v[i, rule] for i in SEEDS if i % 2 == band]
    rows = [r.get(schedule) for r in group]
    valid = [r for r in rows if r]
    flags = {
        "every": [bool(r and r["original"]["decision"] == "pass") for r in rows],
        "drop_forward": [bool(r and r["original"]["without_forward"]) for r in rows],
    }
    other = [bool(r.get("every") and r["every"]["original"]["decision"] == "pass") for r in group]
    for k in ("one", "two"):
        flags[k] = [bool(r and r[k]["passed"]) for r in rows]
    counts = {k: sum(vs) for k, vs in flags.items()}
    base = [r["original"] for r in valid]
    outcome = Counter(r["decision"] for r in base)
    fwd = [r["forward"] for r in base if r["forward"] is not None]
    values = dict(
        recovery=counts,
        wilson95_percent={k: interval(n) for k, n in counts.items()},
        effect_vs_every=pair_effect(flags["every"], other),
        effect_vs_schedule=pair_effect(flags["one"], flags["every"]),
        endpoints=dict(outcome),
        one_sided_forward=sum(min(x) == 0 for x in fwd),
        packed_support={k: sum(r[k]["state"] == "available" for r in valid) for k in ("one", "two")},
        failed_prefix=len(rows) - len(valid),
        issues=sum(r["n"] for r in base),
        measured=sum(r["counts"].get("scored", 0) for r in base),
    )
    for metric in ("test", "median", "last"):
        losses = [r["score"][metric] for r in base if r.get("score")]
        values[metric + "_ms"] = round(mean(losses), 6) if losses else None
    if "quality" in group[0]:
        values["quality"] = dict(sum((Counter(g["quality"]) for g in group), Counter()))
    return values


def decisions(samples):
    result = {}
    for label, v in samples.items():
        part = {}
        for i, band in enumerate(("730/1010", "810/860")):
            for mode in ("every", "skip"):
                tests = {k: summarize(v, k, i, mode) for k in RULES}
                actions = {}
                for key in ("every", "one", "two", "drop_forward"):
                    own = tests["two"]["recovery"][key]
                    controls = max(tests[k]["recovery"][key] for k in ("independent", "first"))
                    actions[key] = own >= 90 and controls <= 5
                    if key == "every" and mode == "skip":
                        actions[key] &= tests["two"]["effect_vs_every"]["points"] >= 10
                    if key in ("one", "two"):
                        actions[key] &= own >= tests["two"]["recovery"]["every"] + 10
                part[band + " " + mode] = dict(trials=tests, screen=actions)
        result[label] = part
    return result


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    p = ArgumentParser(description=__doc__)
    p.add_argument("truth", type=Path)
    p.add_argument("--reference", type=Path)
    p.add_argument("--cached", type=Path)
    opts = p.parse_args()
    print(json.dumps(decisions(read(**vars(opts))), indent=2, allow_nan=False))
