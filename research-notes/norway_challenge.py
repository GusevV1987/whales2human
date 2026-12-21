"""Post-score limits. Nothing here changes the locked decision in norway.py."""

from collections import Counter
from dataclasses import replace
from math import log
from pathlib import Path
import json
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from norway import (
    START,
    END,
    M,
    BOTH,
    load,
    fit,
    sources,
    opportunities,
    assignments,
    score_table,
    forecast,
    iso,
)


def inconsistent(first, second):
    """Minute indicators of a common set of instants must allow a hit on both clocks."""
    counts = Counter()
    for t, r in first.items():
        if t < START or t + M > END or not r.eligible or r.buzz != 1:
            continue
        counts["positive_windows"] += 1
        overlap = [
            (u, s.buzz)
            for u, s in second.items()
            if u < t + M and t < u + M and s.eligible and s.buzz in (0, 1)
        ]
        if sum(min(t + M, u + M) - max(t, u) for u, _ in overlap) != M:
            counts["incomplete"] += 1
        elif any(x for _, x in overlap):
            counts["possible"] += 1
        else:
            counts["contradiction"] += 1
    return {
        k: counts[k]
        for k in ("positive_windows", "possible", "contradiction", "incomplete")
    }


def check(data):
    conflicts = {}
    for k in ("254a", *BOTH):
        for a, b in [("255d", k), (k, "255d")]:
            conflicts[a + " to " + b] = inconsistent(data[a], data[b])
    model, _ = fit(data)

    def cases(extra):
        ops, _ = opportunities(data, model, extra)
        scored, _ = assignments(ops, sources(data))
        return scored

    first, later = cases(0), cases(1)
    single = len({r.source for r, s in first})
    by_hour = {}
    for tag in BOTH:
        for s in (-1, 1):
            for k in range(4):
                rows = [
                    r
                    for r, sgn in first
                    if s == sgn and tag == r.tag and (r.time - START) // (60 * M) == k
                ]
                if not rows:
                    continue
                v = [forecast(r, s) for r in rows]
                by_hour[f"{tag} {s} {9 + k:02d}"] = dict(
                    n=len(rows),
                    actual=sum(r.y for r in rows),
                    history=mean(p[0] for p in v),
                    cue=mean(p[1] for p in v),
                )

    def delta(x):
        r, s = x
        p = forecast(r, s)
        return (r.y - p[0]) ** 2 - (r.y - p[1]) ** 2

    r0, s0 = min(first, key=delta)
    miss = dict(utc=iso(r0.time), tag=r0.tag, y=r0.y, sign=s0, values=forecast(r0, s0))
    alt = [(replace(r, logodds=log(r.rate / (1 - r.rate))), s) for r, s in first]

    def index(events):
        return {(r.tag, r.time): (r, s) for r, s in events}

    orig, new = index(first), index(later)
    keys = sorted(orig.keys() & new.keys())
    overlap = dict(
        both=len(keys),
        changed_sign=sum(orig[k][1] != new[k][1] for k in keys),
        lost=len(orig) - len(keys),
        gained=len(new) - len(keys),
        primary=score_table([orig[k] for k in keys])["balanced"],
        lagged=score_table([new[k] for k in keys])["balanced"],
    )
    return dict(
        contradictions=conflicts,
        distinct_minutes=single,
        by_hour=by_hour,
        miss=miss,
        rate_modification=score_table(alt),
        reused_opportunities=overlap,
    )


if __name__ == "__main__":
    print(json.dumps(check(load(Path(sys.argv[1]))), indent=2, allow_nan=False))
