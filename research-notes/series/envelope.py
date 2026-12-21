"""Exact sensitivity to a common signed phase coefficient, no floating breakpoints.

Inputs are integers in quarter samples. Each day counts once. Report the
unconstrained line, line limited to legal issue times, and a forecast with a
floor as distinct questions. See bound-plan.md.
"""

from collections import Counter, defaultdict
from fractions import Fraction as Q

TICKS = 384  # quarter samples per millisecond at 96 kHz


def positive_piece(left, right):
    """Could all days be positive at the same position on this open segment?"""
    low, high = Q(0), Q(1)
    for a, b in zip(left, right, strict=True):
        if max(a, b) <= 0:
            return False
        if min(a, b) > 0:
            continue
        zero = Q(a, a - b)
        if b > a:
            low = max(low, zero)
        else:
            high = min(high, zero)
    return low < high


def solve(records):
    """day, base, residual to the observation, phase, issue floor."""
    if not records:
        return {}
    counts = Counter(t[0] for t in records)
    days = sorted(counts)
    slots = {g: i for i, g in enumerate(days)}
    # The legal linear interval contains a neighborhood of zero.
    cuts = defaultdict(Counter)
    floors = defaultdict(Counter)
    knots = {Q(0), Q(-1, 2), Q(1, 2)}
    derivative = defaultdict(lambda: [0, 0])
    bounds = []
    for day, b, r, x, u in records:
        assert all(type(v) is int for v in (b, r, x, u))
        assert b > u and b + r > u
        i = slots[day]
        slope = (x if r > 0 else -x) if r else -abs(x)
        derivative[day][0] += slope
        derivative[day][1] += -slope if r else -abs(x)
        if not x:
            continue
        root, h = Q(r, x), Q(u - b, x)
        knots.update((root, h))
        cuts[root][i] -= 2 * abs(x)
        floors[h][i] += abs(x)
        bounds.append(h)
    ordered = sorted(knots)
    lo = max([h for h in bounds if h < 0], default=ordered[0])
    hi = min([h for h in bounds if h > 0], default=ordered[-1])

    def macro(values):
        return sum(Q(v, counts[d]) for v, d in zip(values, days, strict=True)) / len(
            days
        )

    results = {}
    # Analytic sweep using sums within dates. Every change in slope is integral.
    for clipped, names in [(False, ("line", "legal")), (True, ("floor", "half"))]:
        first = ordered[0]
        slopes = [0] * len(days)
        values = [Q(0)] * len(days)
        for day, b, r, x, u in records:
            i = slots[day]
            prediction = b + x * first
            if clipped:
                prediction = max(prediction, u)
            values[i] += abs(r) - abs(b + r - prediction)
            if not clipped or x < 0:
                slopes[i] += abs(x)
        previous = None

        def allowed(name, c):
            if name == "legal":
                return lo <= c <= hi
            if name == "half":
                return abs(c) <= Q(1, 2)
            return True

        for c in ordered:
            if previous is not None:
                delta = c - previous
                last = values
                values = [v + m * delta for v, m in zip(values, slopes, strict=True)]
            if c == 0:
                assert not any(values)
            gain = macro(values)
            for method in names:
                if not allowed(method, c):
                    continue
                p = results.setdefault(
                    method, dict(best=None, coefficient=Q(0), all_dates=False)
                )
                if p["best"] is None or (gain, -abs(c), -c) > (
                    p["best"],
                    -abs(p["coefficient"]),
                    -p["coefficient"],
                ):
                    p.update(best=gain, coefficient=c)
                if min(values) > 0 or (
                    previous is not None
                    and allowed(method, previous)
                    and positive_piece(last, values)
                ):
                    p["all_dates"] = True
            for i, w in cuts.get(c, {}).items():
                slopes[i] += w
            if clipped:
                for i, w in floors.get(c, {}).items():
                    slopes[i] += w
            previous = c
    plus, minus = ([derivative[d][i] for d in days] for i in (0, 1))
    both = min(plus) > 0 or min(minus) > 0
    assert results["line"]["all_dates"] == results["legal"]["all_dates"] == both
    assert (
        results["floor"]["best"]
        >= results["line"]["best"]
        >= results["legal"]["best"]
        >= 0
    )
    assert results["floor"]["best"] >= results["half"]["best"] >= 0
    assert (results["line"]["best"] > 0) == (max(macro(plus), macro(minus)) > 0)
    return dict(
        fits=results,
        days={d: derivative[d] for d in days},
        mean_direction=[macro(plus), macro(minus)],
        strict_later=bool(min(plus) > 0),
        strict_earlier=bool(min(minus) > 0),
    )


def compact(records):
    r = solve(records)
    if not r:
        return {}
    return dict(
        n=len(records),
        days=len(r["days"]),
        right=float(r["mean_direction"][0] / TICKS),
        left=float(r["mean_direction"][1] / TICKS),
        signs=[r["strict_later"], r["strict_earlier"]],
        fits={
            name: dict(
                best_ms=float(v["best"] / TICKS),
                exact_ticks=str(v["best"]),
                coefficient=str(v["coefficient"]),
                each=v["all_dates"],
            )
            for name, v in r["fits"].items()
        },
    )


def tests():
    assert positive_piece([-1, 2], [2, -1])
    assert not positive_piece([-1, 1], [1, -1])
    r = solve([("one", 10, 5, 10, 0)] * 2 + [("two", 10, -1, 1, 0)] * 100)
    assert r["mean_direction"][0] == Q(9, 2) and not r["strict_later"]
    assert solve([("x", 900, 0, 200, 0)])["mean_direction"] == [-200, -200]
    assert solve([("x", 900, 30000, 1, 1)])["fits"]["line"]["coefficient"] == 30000
    assert solve([("x", 900, 7, 0, 0)])["fits"]["legal"]["best"] == 0
    # A floor breaks concavity. Moving right initially hurts, then helps
    # after an otherwise illegal prediction stops moving at its floor.
    rows = [("x", 100, 60, 1, 90), ("x", 100, 20, -3, 99)]
    r = solve(rows)
    assert r["mean_direction"][0] < 0
    assert r["fits"]["floor"]["coefficient"] == 60 and r["fits"]["floor"]["best"] == Q(
        59, 2
    )
    assert r["fits"]["legal"]["best"] < r["fits"]["floor"]["best"]
    # Check all vertices independently on small random multi-date inputs.
    import random

    rng = random.Random(374)
    for _ in range(125):
        r = [
            (str(i % 3), 40, rng.randrange(-24, 25), rng.randrange(-8, 9), 15)
            for i in range(9)
        ]
        sol = solve(r)
        points = {Q(-1, 2), Q(1, 2), Q(0)}
        for _, b, y, x, u in r:
            if x:
                points.update([Q(y, x), Q(u - b, x)])
        for name, entry in sol["fits"].items():

            def gain(c):
                if name == "half" and abs(c) > Q(1, 2):
                    return Q(0)
                if name == "legal" and any(b + c * x < u for _, b, y, x, u in r):
                    return Q(0)
                total = Q(0)
                for day, b, y, x, u in r:
                    pred = b + c * x
                    if name in ("floor", "half"):
                        pred = max(u, pred)
                    total += abs(y) - abs(b + y - pred)
                return total / len(r)

            assert entry["best"] == max(map(gain, points))
            assert gain(entry["coefficient"]) == entry["best"]


if __name__ == "__main__":
    tests()
    print("Exact envelope tests passed")
