"""Separate sensitivity to a repeated waveform and to marks in the processing gap."""

from collections import Counter
from pathlib import Path
import sys
import argparse
import json
from scipy.signal import sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guadeloupe as g
import guadeloupe_report as rpt


def inspect(data, rows):
    counts = Counter()
    variants = []
    for row in rows:
        group = row["short"]["same"]
        if not group:
            continue
        raw, digest = data.raw(row["index"])
        if digest != row["sha256"]:
            raise ValueError("Unrecognized file")
        y = sosfilt(g.FILTER, g.decode(raw))
        del raw
        result = []
        for run in group:
            x = run["marks"]
            hits = sum(abs(g.similarity(y, a, b)[1]) >= 0.65 for a, b in zip(x, x[1:]))
            counts[hits] += 1
            eligible = [
                p - run["t"]
                for p, _, lag, _ in row["short"]["echoes"]
                if p > run["t"] + 60 * g.MS and abs(lag - run["lag"]) <= g.MS
            ]
            strict = g.phase_hits(eligible[:1], run["period"])
            result.append(dict(**run, adjacent_matches=hits, post_freeze=strict))
        variants.append(dict(index=row["index"], short={"same": result}))
        del y
    filtered = [
        dict(
            index=r["index"],
            short={
                "same": [z for z in r["short"]["same"] if z["adjacent_matches"] < 2]
            },
        )
        for r in variants
    ]
    return dict(
        match_counts=dict(counts),
        after_freeze=rpt.phase(variants, key="post_freeze"),
        without_repeated=rpt.phase(filtered),
        changed=sum(
            r["first"] != r["post_freeze"]
            for row in variants
            for r in row["short"]["same"]
        ),
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("records", type=Path)
    ap.add_argument("--manifest", type=Path)
    ap.add_argument("--remaining", action="store_true")
    cfg = ap.parse_args()
    records = rpt.table(cfg.records, rpt.NEW if cfg.remaining else rpt.CAL)
    print(
        json.dumps(
            inspect(g.Audio(cfg.source, cfg.manifest), records),
            allow_nan=False,
            indent=2,
        )
    )
