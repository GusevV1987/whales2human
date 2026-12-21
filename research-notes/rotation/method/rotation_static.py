"""Post-score check of a stationary baseline. Do not replace earlier numerical calls."""

from collections import Counter
from argparse import ArgumentParser
from fractions import Fraction as Q
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rotation_score import arguments, PIN  # noqa: E402
from hashlib import sha256  # noqa: E402


def fixed(obs, factor, tol):
    intervals = [(-Q(1), Q(1)), (-Q(1), Q(1))]
    for t, side, lag in obs:
        lo, hi = intervals[side]
        a, b = factor * (lag - tol), factor * (lag + tol)
        if a > 1 or b < -1:
            return "range", intervals
        intervals[side] = (max(lo, a), min(hi, b))
    return ("constant" if all(x <= y for x, y in intervals) else "varies"), intervals


def solve(raw):
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("Unexpected input")
    studies = json.loads(raw)
    # Post-score union suggested in PR 455. B is the band's original
    # index, A the opposite. Keep a reused B6 only if it is a history
    # mark or B5 in some scored question.
    (clip,) = [v for v in studies if v["site"] == "Mediterranean"]
    roster = {}
    for row in clip["rows"]:
        for t, side, lag in row["events"]:
            band = row["order"] if side == 1 else 1 - row["order"]
            assert roster.setdefault(t, (band, lag)) == (band, lag)
    for band in (0, 1):
        values = [lag for i, lag in roster.values() if i == band]
        # One sample is 20 microseconds. The extreme lags determine the
        # best constant prediction and its worst absolute error.
        center = 10 * (min(values) + max(values))
        error = max(abs(20 * v - center) for v in values)
        assert abs(center) <= 1220
        print(
            "Clip union",
            band,
            len(values),
            dict(Counter(values)),
            "midpoint us",
            center,
            "max error us",
            error,
        )
    for trial in ("1.26", "100us"):
        total = Counter()
        for f in studies:
            counts = Counter()
            for row in f["rows"]:
                obs, rate, factor, tol, _ = arguments(f["site"], row, trial)
                state, limits = fixed(obs, factor, tol)
                if state == "constant":
                    for _, side, x in obs:
                        center = sum(limits[side]) / 2
                        assert abs(center) <= 1 and abs(center / factor - x) <= tol
                if f["date"] == "2018-08-09":
                    print("9 August", trial, state, [(str(x), str(y)) for x, y in limits])
                counts[state] += 1
            if counts:
                print(trial, f["date"], dict(counts))
            if f["site"] == "California":
                total.update(counts)
        print(trial, "California total", dict(total))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    p = ArgumentParser(description=__doc__)
    p.add_argument("ledger", type=Path)
    args = p.parse_args()
    solve(args.ledger.read_bytes())
