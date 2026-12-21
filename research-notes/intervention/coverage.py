"""Protect both directions when selecting non-overlapping timing windows."""

from argparse import ArgumentParser
from itertools import combinations
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trial  # noqa:E402
from trial import b  # noqa:E402


def best(options):
    return min(options, key=lambda p: (-len(p), p), default=())


def windows(rows):
    marks = {}
    out = []
    for i, r in enumerate(rows):
        if r["status"] != "scored":
            continue
        paths = [None, None]
        paths[r["j"]] = r["b"] + r["after"]
        paths[1 - r["j"]] = r["a"]
        for j, line in enumerate(paths):
            for v in line:
                if marks.setdefault(v.t, j) != j:
                    return None
        labels = tuple(tuple(v.t for v in g) for g in paths)
        assert sum(map(len, labels)) == 10
        out.append((i, r["j"], labels))
    return out


def follows(a, b):
    return all(x[-1] < y[0] for x, y in zip(a, b, strict=True))


def optimal(batch, m):
    # In time order any two disjoint windows have to be ordered on
    # both paths. Keep the best chain so far at every possible ending.
    chains = []
    for i, d, marks in batch:
        here = {(1 - d, d): (i,)}
        for prev, partial in chains:
            if not follows(prev, marks):
                continue
            for (x, y), seq in partial.items():
                key = min(m, x + (1 - d)), min(m, y + d)
                here[key] = best((here.get(key, ()), seq + (i,)))
        chains.append((marks, here))
    return best(h[(m, m)] for _, h in chains if (m, m) in h)


def brute(batch, m):
    # Independent test of optimality by enumerating the actual mark sets.
    for k in range(len(batch), 2 * m - 1, -1):
        for selected in combinations(batch, k):
            if not m <= sum(d for _, d, _ in selected) <= k - m:
                continue
            stamps = [t for i, d, lines in selected for line in lines for t in line]
            if len(set(stamps)) == 10 * k:
                return tuple(i for i, _, _ in selected)
    return ()


def outcome(rows, m, previous):
    batch = windows(rows)
    if batch is None:
        return dict(state="tie", passed=False)
    chosen = optimal(batch, m)
    picked = [rows[p] for p in chosen]
    stamps = [v.t for r in picked for v in r["a"] + r["b"] + r["after"]]
    assert len(set(stamps)) == len(stamps)
    previous_size = sum(previous["forward"])
    if not chosen or len(chosen) < previous_size:
        return dict(state="insufficient", passed=False, n=len(chosen))
    s = b.score(picked)
    delta = s["equal"]["median"] - s["equal"]["test"]
    support = [g["n"] for g in s["directions"]]
    assert min(support) >= m
    return dict(
        state="available",
        rows=list(chosen),
        n=len(chosen),
        support=support,
        saving=delta,
        passed=bool(previous["without_forward"] and delta > 0),
    )


def stats(rows):
    original = trial.timing(rows)
    return dict(original=original, one=outcome(rows, 1, original), two=outcome(rows, 2, original))


def test():
    rng = np.random.default_rng(219)
    n = 0
    for seed in range(14100, 14130):
        for rule in trial.RULES:
            g, _ = trial.emit(seed, rule)
            batch = windows(trial.known(g))
            if batch is None:
                continue
            for _ in range(3):
                subset = [batch[k] for k in sorted(rng.choice(len(batch), size=9, replace=False))]
                for m in (1, 2):
                    assert optimal(subset, m) == brute(subset, m)
                    n += 1
    print("Explicit subset checks", n, flush=True)


def main(out, wav):
    if not __debug__:
        raise ValueError("Enable assertions")
    test()
    if wav:
        x = b.read(wav, b.DIGEST[1], 61)
        floor = b.level(x)
        _, rows = b.questions(x, floor, b.peaks(x, floor))
        print("clip issues", len(rows), flush=True)
        for choices in (rows, list(trial.skip(rows))):
            result = stats(choices)
            print(result["original"]["decision"], result["one"], result["two"], flush=True)
    with out.open("x") as lines:
        for seed in range(421000, 421200):
            for rule in trial.RULES:
                groups, _ = trial.emit(seed, rule)
                rows = trial.known(groups)
                ans = dict(seed=seed, rule=rule, every=stats(rows), skip=stats(list(trial.skip(rows))))
                lines.write(json.dumps(ans) + "\n")
    print("600 timing tests complete", flush=True)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--wav", type=Path)
    main(**vars(p.parse_args()))
