"""Tabulate a private transfer with the original score and controls."""

from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from replay import SCRIPTS, sha, verify


def summarize(trials, pace):
    out = dict(
        n=len(trials),
        dates=len({r["date"] for r in trials}),
        stations=len({r["drift"] for r in trials}),
        aligned=sum(r["alignment"]["ok"] for r in trials),
        shifted=sum(r["displaced"]["counts"].get("paired", 0) for r in trials),
    )
    rows = [r for f in trials for r in f["original"]["rows"]]
    pairs = [r for r in rows if r["A"]]
    both = [r for r in pairs if r["status"] == "scored"]
    out["all"] = Counter(r["status"] for r in rows)
    out["pairs"] = Counter(r["status"] for r in pairs)
    obs = pace.cohort(trials)
    strict = pace.cohort(trials, strict=True)
    days = pace.cohort(trials, single=True)
    keys = ["history", "last", "added", "opposite", "own"]
    out.update(
        paired_dates={t: len(g) for t, g in obs.items()},
        strict_dates={t: len(g) for t, g in strict.items()},
        main=pace.average(obs, keys),
        second=pace.average(obs, keys, 1),
        strict=pace.average(strict, keys),
        all_dates=len(days),
        continuity=pace.average(days, ["history", "last"]),
        improve=sum(pace.errors(r)["history"] > pace.errors(r)["added"] for r in both),
        censored_bound=pace.bound(trials),
    )
    if obs:
        out["rotation"] = pace.rotations(obs)
    return out


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("code", type=Path)
    c = p.parse_args()
    for f, v in SCRIPTS.items():
        verify(sha((c.code / f).read_bytes()) == v, "Use the pinned scorer")
    sys.path.insert(0, str(c.code.resolve()))
    import cc_pace

    result = {}
    for split in ("pilot", "test"):
        records = list(
            map(json.loads, (c.folder / (split + ".jsonl")).read_text().splitlines())
        )
        verify(len(records) == (3 if split == "pilot" else 18), "Missing record")
        result[split] = summarize(records, cc_pace)
    print(json.dumps(result, indent=2))
