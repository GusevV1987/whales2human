"""Minimum cue age for direct contrasts, allowing arbitrary choices on both sides."""

from argparse import ArgumentParser
from bisect import bisect_right
from collections import defaultdict
import json
from math import inf, isfinite
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contrast import prepare, D, Pause  # noqa:E402


def thresholds(records, pauses, lead):
    by_voice = defaultdict(list)
    for p in pauses:
        by_voice[p.voice].append(p)
    for key, choices in by_voice.items():
        wearer = [s for s, k, _, _ in records if k is None]
        third = [s for s, k, _, _ in records if k is not None and k != key]

        def pair(t):
            for stamps in (wearer, third):
                j = bisect_right(stamps, t - lead)
                yield (t - stamps[j - 1]) if j else inf

        for p in choices:
            if not p.hit:
                continue
            w, r = pair(p.origin + p.length)
            required = inf
            for q in choices:
                if p is q or q.length < p.length:
                    continue
                w2, r2 = pair(q.origin + p.length)
                required = min(required, max(w, r2), max(r, w2))
            yield required


def report(tables, lead):
    days = defaultdict(list)
    for d, r, p in tables:
        days[d].extend(thresholds(r, p, lead))
    assert sum(map(len, days.values())) == 1617
    fifths = sorted(sorted(v)[4] for v in days.values() if len(v) >= 5)
    minimum = fifths[3]
    if isfinite(minimum):
        assert sum(sum(e < minimum for e in day) >= 5 for day in days.values()) < 4
        assert sum(sum(e <= minimum for e in day) >= 5 for day in days.values()) >= 4
    counts = {d: sum(v < 2 * D for v in values) for d, values in sorted(days.items())}
    return dict(
        infimum_ticks=minimum if isfinite(minimum) else None,
        n=sum(counts.values()),
        with_five=sum(v >= 5 for v in counts.values()),
        other=sum(v for d, v in counts.items() if d != "2015-03-02"),
        by_date=counts,
    )


def test():
    p = Pause(0, 5, True, "B", 1)
    q = Pause(10, 5, False, "B", 2)
    r = [(3, None, "r", 1), (5, "B", "r", 1), (11, "C", "r", 2), (14, "C", "r", 2)]
    assert list(thresholds(r, [p, q], 1)) == [2]
    assert list(thresholds(r, [p, q], 2)) == [4]
    assert list(thresholds(r, [p, q], 3)) == [inf]
    assert list(thresholds(r, [p, Pause(10, 4, False, "B", 1)], 1)) == [inf]
    assert list(thresholds(r, [p, Pause(10, 5, False, "C", 1)], 1)) == [inf]
    assert list(thresholds(r, [p], 1)) == [inf]


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    test()
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    results = {}
    for k, flag in [("corrected", True), ("original", False)]:
        data, _ = prepare(args.root, flag)
        results[k] = {str(j): report(data, j * D // 1000) for j in [250, 0]}
    with args.output.open("x") as f:
        json.dump(results, f, indent=2, allow_nan=False)
