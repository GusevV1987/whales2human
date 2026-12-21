"""Test the solver and exact checks on synthetic projections, without recordings."""

from collections import Counter
from fractions import Fraction as Q
from math import pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rotation_gram as g  # noqa:E402


def challenge():
    # The two separate directions can each fit, but a shared turn conflicts.
    obs = [(Q(i), i % 2, Q(x, 2)) for i, x in enumerate((1, 1, -1, -1, 1))]
    args = (1, Q(1, 1000))
    for path in (obs[::2], obs[1::2]):
        assert g.screen(path, 29, *args)["status"] == "exclude"
        assert g.screen(path, 30, *args)["status"] == "fit"
    for rate in (30, 36, 37):
        cert = g.screen(obs, rate, *args)
        dim, edges = g.constraints(obs, rate, *args)
        assert g.check(dim, edges, cert)
        for broken in (
            None,
            {},
            {"status": "fit", "vectors": []},
            {"status": "exclude", "diag": [1]},
        ):
            assert not g.check(dim, edges, broken)
        if rate == 37:
            assert cert["status"] == "fit"
            cert["vectors"][0] = [0, 0, 0]
        else:
            assert cert["status"] == "exclude"
            cert["weights"] = [0] * len(edges)
            cert["diag"] = [0] * dim
        assert not g.check(dim, edges, cert)
    assert g.positive([[2, 1], [1, 2]])
    assert not g.positive([[2, 3], [3, 2]])
    assert not g.positive([[1, 1], [1, 1]])
    for degrees, z in [(0, 1), (60, Q(1, 2)), (90, 0), (120, Q(-1, 2)), (180, -1), (250, -1)]:
        lo, hi = g.cosine(Q(degrees))
        assert lo <= z <= hi and hi - lo < Q(1, 10**13)
    print("Five observations pass separately at 30 degrees/s. Joint exclusion at 36, fit at 37.")


def control():
    # Related to PR 443. Five staggered pulses on each of two fixed paths.
    factor = Q(15000, 91)
    times = sorted((Q(71 * i, 100), 0) for i in range(5)) + [
        (Q(17 + 80 * i, 100), 1) for i in range(5)
    ]
    counts = Counter()
    for period in (5, 10, 20, 40):
        for phase in range(360):
            obs = []
            for t, j in sorted(times):
                turn = sin(tau * float(t) / period + phase * pi / 180)
                relative = ((25 if j else -25) - turn) * pi / 180
                sample = round(96000 * sin(relative) / float(factor))
                obs.append((t, j, Q(sample, 96000)))
            result = g.screen(obs, Q(126, 100), factor, Q(25, 10**6))
            counts[result["status"]] += 1
    print("Sine controls", dict(counts))
    assert counts["fit"] == 1440


def coherence():
    # Test folding without knowing which orientation a solver will select.
    import numpy as np

    rng = np.random.default_rng(455)
    for _ in range(500):
        array = rng.normal(size=(13, 10))
        array /= np.linalg.norm(array, axis=1)[:, None]
        basis = np.linalg.qr(array[:2].T)[0]
        z = array @ basis
        folded = np.c_[z, np.linalg.norm(array - z @ basis.T, axis=1)]
        diff = folded @ folded.T - array @ array.T
        assert np.max(np.abs(diff[:2])) < 1e-12 and diff.min() > -1e-12
    print("500 dimension checks passed")


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Use assertions")
    challenge()
    coherence()
    control()
