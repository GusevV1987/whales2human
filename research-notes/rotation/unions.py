"""Merge only observed repeated pulses with consistent assignments on both paths."""

from argparse import ArgumentParser
from collections import Counter, defaultdict, deque
from itertools import combinations
from pathlib import Path
import json


def paths(record):
    return [{t for t, j, v in record["events"] if j == side} for side in (0, 1)]


def components(rows):
    sides = list(map(paths, rows))
    adj = defaultdict(list)
    for i, j in combinations(range(len(rows)), 2):
        same, cross = (all(sides[i][k] & sides[j][k ^ flip] for k in (0, 1)) for flip in (0, 1))
        for flip, touch in enumerate([same, cross]):
            if touch:
                adj[i].append((j, flip))
                adj[j].append((i, flip))
    seen = set()
    for i in range(len(rows)):
        if i in seen:
            continue
        agenda = deque([i])
        phase = {i: 0}
        agree = True
        while agenda:
            a = agenda.popleft()
            for b, flip in adj[a]:
                expected = phase[a] ^ flip
                if b not in phase:
                    phase[b] = expected
                    agenda.append(b)
                elif phase[b] != expected:
                    agree = False
        merged = {}
        for j, flip in phase.items():
            for t, k, x in rows[j]["events"]:
                if merged.setdefault(t, (k ^ flip, x)) != (k ^ flip, x):
                    agree = False
        seen.update(phase)
        yield dict(
            anchors=sorted(rows[k]["t"] for k in phase),
            events=[(t, *merged[t]) for t in sorted(merged)],
            consistent=agree,
        )


def groups(path):
    cohorts = defaultdict(list)
    for r in map(json.loads, path.open()):
        if r["trial"] == "1.26" and r["label"] == "fit":
            cohorts[r["name"]].append(r)
    for f, rows in cohorts.items():
        for part in components(rows):
            yield dict(name=f, day=rows[0]["date"], **part)


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("records", type=Path)
    ap.add_argument("out", type=Path)
    opts = ap.parse_args()
    batch = list(groups(opts.records))
    stats = Counter((g["day"], len(g["anchors"]), len(g["events"]), g["consistent"]) for g in batch)
    print(stats)
    with opts.out.open("x") as stream:
        json.dump(batch, stream)
