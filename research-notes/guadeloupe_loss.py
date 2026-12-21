"""Diagnose the fixed artificial overlap comparison, including alternative levels."""

from collections import Counter
import argparse
import json
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guadeloupe as g
from guadeloupe_mix import designs, extract, recovered

NAMES = ["direct", "echo_candidate", "inverted_hit", "unique", "history"]


def failures(x, truth):
    _, peaks, _, edges = g.detect(x)
    hits = edges["short"]
    unique, _ = g.select(hits)
    fours, _ = g.histories(unique)
    verdict = []
    for expected in truth:

        def inside(e, t, lag):
            return 2 * abs(e.start - t) <= g.MS and 10 * abs(e.lag - lag) <= g.MS

        rows = []
        for t, lag in expected:
            direct = peaks[2 * np.abs(peaks - t) <= g.MS]
            possible = any(
                (10 * np.abs(peaks - p - lag) <= g.MS + 10 * g.REG).any()
                for p in direct
            )
            hit = any(inside(e, t, lag) for e in hits)
            keep = any(inside(e, t, lag) for e in unique)
            a = [int(bool(len(direct))), int(possible), int(hit), int(keep)]
            if sorted(a, reverse=True) != a:
                raise ValueError("Check mark accounting")
            rows.append(a)
        final = any(recovered(q, expected) for q in fours)
        counts = np.sum(rows, axis=0).tolist() + [int(final) * 4]
        assert sorted(counts, reverse=True) == counts
        verdict.append(counts)
    return verdict


def counts(data, records):
    groups = {"reference": [], "weaker_a": [], "stronger_a": [], "half_period": []}
    for (i, a), (j, b) in designs(records):
        end = 6 * g.RATE + g.WIDTH // 2
        prior = end - (a.period - b.period + 65 * g.MS)
        far = end - (a.period - b.period // 2)
        u, ua = extract(data, i, a, prior)
        z, za = extract(data, i, a, far)
        v, vb = extract(data, j, b, end)
        for label, p, known, factor in [
            ("reference", u, ua, 1.0),
            ("weaker_a", u, ua, 0.5),
            ("stronger_a", u, ua, 2.0),
            ("half_period", z, za, 1.0),
        ]:
            outcomes = failures(p * factor + v, [known, vb])
            groups[label].append(
                dict(idx=[i, j], history=[a.end, b.end], recovered=outcomes)
            )
    return groups


def results(items):
    stages = np.array([r["recovered"] for r in items])
    a = stages.sum(axis=1)
    both = a == 8
    assert all(all(y <= x for x, y in zip(v, v[1:])) for v in a)
    mins = {i for r in items for i in r["idx"]}
    examples = {(i, j) for r in items for i, j in zip(r["idx"], r["history"])}
    return dict(
        mixtures=len(items),
        minutes=len(mins),
        distinct_runs=len(examples),
        pulse_counts=dict(zip(NAMES[:-1], a.sum(0)[:-1].tolist())),
        paired=dict(zip(NAMES, both.sum(0).tolist())),
        histories_by_arm=(stages[:, :, -1] == 4).sum(0).tolist(),
        recovered_runs=dict(Counter(map(int, (stages[:, :, -1] == 4).sum(1)))),
        omissions={
            i: [
                int(sum(both[j, -1] for j, r in enumerate(items) if i not in r["idx"])),
                sum(i not in r["idx"] for r in items),
            ]
            for i in sorted(mins)
        },
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("known", type=Path)
    ap.add_argument("--manifest", type=Path)
    ap.add_argument("--cases", type=Path)
    args = ap.parse_args()
    data = g.Audio(args.source, args.manifest)
    records = [json.loads(s) for s in args.known.read_text().splitlines()]
    if [r["index"] for r in records] != list(range(0, 241, 10)):
        raise ValueError("Only the 25-minute calibration")
    choices = counts(data, records)
    if args.cases:
        with args.cases.open("x") as out:
            json.dump(choices, out, indent=2)
    report = {key: results(group) for key, group in choices.items()}
    assert (
        report["reference"]["mixtures"] == 38
        and report["reference"]["paired"]["history"] == 3
    )
    print(json.dumps(report, indent=2))
