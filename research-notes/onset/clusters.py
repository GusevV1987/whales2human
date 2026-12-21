"""Exploratory comparison added after the same-cluster update in PR 465."""

from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compare as c  # noqa:E402


def group_effect(vectors):
    # C=0,Z=1 cannot occur. Separate the two supported contrasts
    # from the comparison against the original reference class.
    assert np.max(vectors[:, 3] - vectors[:, 12]) <= 0
    return [(int(vectors[:, 12].sum() - vectors[:, 3].sum())), int(vectors[:, 3].sum())]


def localized(day, calls):
    out = defaultdict(list)
    for tag, track in sorted(calls.items()):
        risk, _ = c.intervals(track)
        column = c.inputs(track)
        # Equal cluster membership under the original fixed segmentation.
        where = {r.last: r.cluster for r in track if r.role == "1.0" and r.complete}
        for i, (start, length, observed) in enumerate(risk):
            if observed:
                choices = [i] + [
                    j
                    for j, (z, d, _) in enumerate(risk)
                    if i != j and d >= length and where[start] == where[z]
                ]
                out[day[tag]].append([column(risk[j][0] + length) for j in choices])
    return {
        k: (
            np.concatenate([np.asarray(x, float) for x in v]),
            np.cumsum([0] + [len(t) for t in v[:-1]]),
        )
        for k, v in sorted(out.items())
    }


def contrast(data):
    keys = c.MAIN + (3,)
    samples = c.subset(data, keys)

    def ratios(p):
        recent, end = p[-2:]
        return np.array([recent, recent + end, end])

    center = ratios(c.fit(samples))
    trials = np.stack([ratios(c.fit({k: g for k, g in samples.items() if k != d})) for d in samples])
    se = np.asarray([c.stdev_mean(r) for r in trials.T])
    estimates = np.exp(np.column_stack([center - 1.96 * se, center, center + 1.96 * se]))
    return {
        name: bounds.tolist()
        for name, bounds in zip(
            ("click_only_vs_no_recent", "ending_vs_no_recent", "ending_vs_click_only"), estimates
        )
    }


def compare(folder):
    source = c.load(folder)
    first = c.panels(*source)
    second = localized(*source)
    for k, (v, i) in first.items():
        v2, i2 = second[k]
        assert np.array_equal(v[i], v2[i2])
    y = np.vstack([v[i] for v, i in second.values()])
    count = sum(int(sum(np.diff(np.r_[i, len(x)]) > 1)) for x, i in second.values())
    observed = int(sum(y[:, 2]))
    expected = sum(
        float(np.sum(np.add.reduceat(x[:, 2], i) / np.diff(np.r_[i, len(x)])))
        for x, i in second.values()
    )
    assert len(y) == 959 and observed == 135 and count == 904 and round(expected, 2) == 160.26
    result = c.review(second)
    assert abs(result["original"]["ratio"] - 0.739) < 0.0006
    assert abs(result["original"]["per_event"] + 0.00119) < 0.00001
    return dict(
        competitors=count,
        events=group_effect(y),
        unmarked=len(y) - sum(group_effect(y)),
        expected=expected,
        cluster=result,
        contrasts={"tag": contrast(first), "cluster": contrast(second)},
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    p = ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("destination", type=Path)
    args = p.parse_args()
    outcome = compare(args.data)
    with args.destination.open("x") as f:
        json.dump(outcome, f, indent=2)
    print(outcome["contrasts"])
