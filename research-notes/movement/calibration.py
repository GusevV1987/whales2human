"""Test a common spread recalibration and recheck the Gaussian scores directly."""

from math import inf
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import movement as m  # noqa: E402


def interval(lines):
    """Strictly positive m with a*m+b > 0 for every row, or None."""
    lo, hi = 0.0, inf
    for a, b in lines:
        if a > 0:
            lo = max(lo, -b / a)
        elif a < 0:
            hi = min(hi, -b / a)
        elif b <= 0:
            return None
    return (lo, hi) if lo < hi else None


def scales(rows, base, adjusted):
    x = m.stack(rows, "x_var")
    w = np.column_stack((x, [r["z1"] for r in rows]))
    return m.scale_of(base, x), m.scale_of(adjusted, w)


def run(source):
    rows, _ = m.collect(m.load(source))
    assert len(rows) == 3821
    lines, losses = [], []
    for held in m.PAIRS:
        tr = [r for r in rows if r["exp"] != held]
        te = [r for r in rows if r["exp"] == held]
        n0, n1, v1, e, mu, v0 = m.v_saving(tr, te)
        x, y = scales(te, v0, v1)
        u, v = scales(tr, v0, v1)
        rt = np.array([r["y"] for r in tr]) - m.predict(mu, m.stack(tr, "x_mean"))
        f, g = (np.mean((rt / q) ** 2) for q in (u, v))
        assert f > 0 and g > 0
        for q, factor in ((u, f), (v, g)):
            assert np.isclose(np.mean((rt / (q * np.sqrt(factor))) ** 2), 1.0)
            assert all(
                np.mean(m.nll(rt, q * np.sqrt(factor)))
                < np.mean(m.nll(rt, q * np.sqrt(factor * s)))
                for s in (0.99, 1.01)
            )
        a = float(np.mean(np.log(x / y)))
        b = float(np.mean(e**2 * (x**-2 - y**-2)) / 2)
        for factor in (1, 2, 4, 10, f):
            assert (
                abs(
                    np.mean(m.nll(e, x * np.sqrt(factor)) - m.nll(e, y * np.sqrt(factor)))
                    - (a + b / factor)
                )
                < 1e-12
            )
        assert abs(a + b - np.mean(n0 - n1)) < 1e-12
        lines.append((a, b))
        tests = (np.sqrt(np.mean(rt * rt)), x * np.sqrt(f), y * np.sqrt(f), y * np.sqrt(g))
        scores = np.array([m.nll(e, sigma).mean() for sigma in tests])
        losses.append(scores)
        print(
            held,
            len(te),
            "variance factors",
            round(f, 6),
            round(g, 6),
            "A B",
            a,
            b,
            "boundary",
            -b / a if a else None,
            "losses",
            scores,
        )
    print(
        "Equal experiments, constant / adjusted scale V0 / same factor V1 / separate factor V1",
        np.mean(losses, axis=0),
    )
    print("Open interval", interval(lines))


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Enable assertions")
    assert interval([(1, -1), (-2, 4)]) == (1, 2)
    assert interval([(1, -1), (-2, 2)]) is None
    assert interval([(0, 0)]) is None
    assert interval([(0, 1)]) == (0, inf)
    run(Path(sys.argv[1]))
