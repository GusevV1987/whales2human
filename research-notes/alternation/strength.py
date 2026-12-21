"""Exact circular alternation bounds when the stronger peak is unknown."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, pairwise, product
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from turns import cyclegaps, KEY, RADIUS, T  # noqa:E402


def switches(word):
    return sum(j != word[i - 1] for i, j in enumerate(word))


def mean_fraction(a, b, n):
    g, h = cyclegaps(a, n), cyclegaps(b, n)
    return Fraction(2 * sum(min(u, v) for u in g for v in h), n * (len(g) + len(h)))


def partitions(a, b, n, radius, offset):
    line = sorted([(x, 0) for x in a] + [((x + offset) % n, 1) for x in b])
    # Join the ends before deciding which pair, if any, straddles the seam.
    if line[0][0] + n - line[-1][0] <= radius:
        x, j = line.pop()
        line.insert(0, (x - n, j))
    blocks = []
    for i, (x, j) in enumerate(line):
        if i and x - line[i - 1][0] <= radius:
            assert len(blocks[-1]) == 1 and blocks[-1][0] != j
            blocks[-1] += (j,)
        else:
            blocks.append((j,))
    return blocks


def extrema(blocks, ties):
    # Keep the minimum and maximum switch counts conditional on the ends
    # and number of retained marks. These three values determine every
    # increment when adding a word or closing the circle.
    states = {(None, None, 0): (0, 0)}
    for block in blocks:
        choices = [(x,) for x in block]
        if ties and len(block) == 2:
            choices.append(block)
        new = {}
        for word in choices:
            for (first, last, num), (lo, hi) in states.items():
                ds = int(last is not None and last != word[0]) + len(word) - 1
                k = (first if num else word[0], word[-1], num + len(word))
                x, y = new.get(k, (lo + ds, hi + ds))
                new[k] = min(lo + ds, x), max(hi + ds, y)
        states = new
    return (
        min(Fraction(x + (a != b), m) for (a, b, m), (x, _) in states.items()),
        max(Fraction(y + (a != b), m) for (a, b, m), (_, y) in states.items()),
    )


def phase(a, b, n, radius):
    for seq in (a, b):
        if not seq or seq != sorted(seq) or not 0 <= seq[0] <= seq[-1] < n:
            raise ValueError("Each train must be nonempty, sorted and in range")
        if min(cyclegaps(seq, n)) <= 2 * radius:
            raise ValueError("A peak could collide with more than one opponent")
    initial = partitions(a, b, n, radius, 0)
    if any(len(w) > 1 for w in initial):
        raise ValueError("Reference already has a collision")
    ref = Fraction(switches([w[0] for w in initial]), len(initial))
    cuts = {0, n}
    for x, y in product(a, b):
        # Entry, tie, reversed order, exit. Rotation past the artificial
        # seam cannot change a circular count.
        cuts.update((x - y + k) % n for k in (-radius, 0, 1, radius + 1))
    raw = Counter()
    counts = {k: [0, 0] for k in ("one_winner", "allow_both")}
    for left, right in pairwise(sorted(cuts)):
        blocks = partitions(a, b, n, radius, left)
        val = switches([x for block in blocks for x in block])
        raw[val] += right - left
        for name, pair in counts.items():
            lo, hi = extrema(blocks, name == "allow_both")
            pair[0] += (right - left) * (lo >= ref)
            pair[1] += (right - left) * (hi >= ref)
    m = len(a) + len(b)
    assert sum(raw.values()) == n
    expected = mean_fraction(a, b, n)
    assert expected == Fraction(sum(x * y for x, y in raw.items()), m * n)
    return dict(events=m, observed=str(ref), mean=str(expected), raw=raw, bounds=counts)


def brute(a, b, n, r, ties):
    ref = Fraction(
        switches([j for t, j in sorted([(x, 0) for x in a] + [(x, 1) for x in b])]),
        len(a) + len(b),
    )
    raw = Counter()
    certain = possible = 0
    for k in range(n):
        points = [(x, 0) for x in a] + [((y + k) % n, 1) for y in b]
        raw[switches([j for t, j in sorted(points)])] += 1
        pairs = [
            (i, j)
            for i, (x, u) in enumerate(points)
            for j, (y, v) in enumerate(points)
            if u < v and min((x - y) % n, (y - x) % n) <= r
        ]
        options = []
        for drops in product(*[[i, j] + ([None] if ties else []) for i, j in pairs]):
            seq = [pt for i, pt in enumerate(points) if i not in drops]
            options.append(Fraction(switches([j for t, j in sorted(seq)]), len(seq)))
        certain += min(options) >= ref
        possible += max(options) >= ref
    return raw, [certain, possible]


def tests():
    trials = 0
    for n in range(4, 10):
        for r in (0, 1):
            valid = [
                list(xs)
                for size in range(1, 4)
                for xs in combinations(range(n), size)
                if min(cyclegaps(xs, n)) > 2 * r
            ]
            for a, b in product(valid, repeat=2):
                if 0 not in a or any(
                    min((x - y) % n, (y - x) % n) <= r for x, y in product(a, b)
                ):
                    continue
                calc = phase(a, b, n, r)
                for tag, ties in zip(("one_winner", "allow_both"), (False, True)):
                    raw, bounds = brute(a, b, n, r, ties)
                    assert raw == calc["raw"] and bounds == calc["bounds"][tag]
                trials += 1
    x, y = [0, 2, 4, 7], [0, 2, 5, 7]
    assert mean_fraction(x, y, 10) == mean_fraction(y, y, 10) == Fraction(9, 10)
    assert brute(x, y, 10, 0, False)[0] == {6: 4, 8: 6}
    assert brute(y, y, 10, 0, False)[0] == {4: 2, 8: 8}
    print("Small circles checked", trials, file=sys.stderr)


def run(code, wav):
    if sha256((code / "bombyx.py").read_bytes()).hexdigest() != KEY:
        raise ValueError("Use the published BOMBYX detector")
    if not __debug__:
        raise ValueError("Enable assertions")
    sys.path.insert(0, str(code))
    import bombyx as b

    x = b.read(wav, b.DIGEST[1], 61)
    groups = b.split(b.peaks(x, b.level(x)), b.PAIR)
    ans = []
    for left, ref in ((T, "6/7"), (2 * T, "9/10")):
        paths = [[m.t - left for m in g if left <= m.t < left + T] for g in groups]
        value = phase(*paths, T, RADIUS)
        assert value["observed"] == ref
        ans.append(value)
    return ans


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Use Python with assertions enabled")
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("code", type=Path, nargs="?")
    ap.add_argument("wav", type=Path, nargs="?")
    args = ap.parse_args()
    tests()
    if args.code:
        print(json.dumps(run(args.code, args.wav), indent=2))
