"""Numerical and adversarial checks for geometry.md. No locations or archive required."""

from math import sqrt, dist, isclose
from random import Random
import json

# First gap, and channel 1 minus channel 0 for the two pulses (96 kHz grid).
CASES = {"A": (2422, -238, -520), "B": (2874, -248, -504), "C": (2014, -592, -270)}
R = 96000


def gaps(key):
    delta, a, b = CASES[key]
    return delta / R, (delta + b - a) / R


def caps(intervals, error_ms=0.1, spacing=10, velocity=10, c=1400):
    if spacing <= 0 or not 0 <= velocity < c or error_ms < 0 or min(intervals) <= 0:
        raise ValueError("physical domain")
    d = spacing * c / (c - velocity)
    high = (max(intervals) - 0.002 * error_ms) * (c - velocity)
    low = (min(intervals) + 0.002 * error_ms) * (c + velocity)
    if high <= low:
        return None
    plane = d * high / (high - low)
    point = d * d / 2 / (sqrt(high) - sqrt(low)) ** 2
    return {"planned": 2 * plane, "plane": plane, "last": point}


def bottom(k, d, c=1500):
    """Recover vertical image fits given both signed lags. All depths relative to phone 0."""
    dt, first, second = CASES[k]
    e, u, v = (w * c / R for w in (dt, first, second))
    # Direct distance to phone 0 is t. Both z coordinates are affine in t.
    z0 = (d * d - u * u) / (2 * d)
    z1 = (d * d - v * v - 2 * e * v) / (2 * d)
    a = (v * v - u * u) / (d * d)
    b = 2 * (z0 * u - z1 * v) / d - 2 * e
    h = z1 * z1 - z0 * z0 - e * e
    roots = (
        []
        if b * b < 4 * a * h
        else [(-b + sign * sqrt(b * b - 4 * a * h)) / (2 * a) for sign in (-1, 1)]
    )
    fits = []
    for t in roots:
        z = z0 - t * u / d
        image = z1 - t * v / d
        floor = (image + z) / 2
        if min(t, t + u, t + e + v) <= 0 or floor <= max(d, z) or abs(z) > t:
            continue
        r = sqrt(t * t - z * z)
        direct = [dist((0, i), (r, z)) for i in (0, d)]
        echo = [dist((0, i), (r, 2 * floor - z)) for i in (0, d)]
        values = (echo[0] - direct[0], direct[1] - direct[0], echo[1] - echo[0])
        err = max(abs(x - y) * R / c for x, y in zip(values, (e, u, v)))
        assert err < 1e-5
        fits.append(dict(radius=r, source=z, bottom=floor, max_error_samples=err))
    return fits


def tests(n=20000):
    rng = Random(20261221)
    assert caps((1, 1)) is None and caps((0.001, 0.002), 0.5) is None
    assert isclose(caps((8, 4), 0, 2, 0, 1)["plane"], 4)
    assert [len(bottom(k, d)) for k, d in [("A", 9.1), ("A", 10), ("B", 10), ("C", 10)]] == [
        1,
        1,
        1,
        0,
    ]

    def point():
        return tuple(rng.uniform(-200, 200) for _ in range(3))

    for _ in range(n):
        # A moving rigid receiver pair, direct arrivals computed by fixed point.
        # Observation consists of the first return via either of two stationary
        # objects, possibly with an upstream detour of fixed length.
        x = point()
        y = tuple(z + rng.uniform(-5, 5) for z in x)
        d = dist(x, y)
        source = point()
        scatters = [(point(), rng.uniform(0, 5)) for _ in range(2)]
        v = tuple(rng.uniform(-5, 5) for _ in range(3))
        u = dist((0, 0, 0), v)
        c = rng.uniform(1400, 1600)

        def position(z, t):
            return tuple(a + t * b for a, b in zip(z, v))

        def arrival(z, p, prior=0):
            t = 0
            for _ in range(10):
                t = (prior + dist(p, position(z, t))) / c
            return t

        def observe(z):
            t = arrival(z, source)
            e = min(arrival(z, p, dist(source, p) + extra) for p, extra in scatters)
            return e - t, position(z, t)

        values = sorted([observe(x), observe(y)])
        times = [z[0] for z in values]
        frozen = [z[1] for z in values]
        assert dist(*frozen) <= d * c / (c - u) + 1e-9

        def static(z):
            return min(
                (dist(source, p) + extra + dist(p, z) - dist(source, z), p) for p, extra in scatters
            )

        for obs, z in values:
            e = static(z)[0]
            assert (c - u) * obs - 1e-9 <= e <= (c + u) * obs + 1e-9
        limits = caps(times, 0, d, u, c)
        if limits:
            assert dist(static(frozen[0])[1], frozen[0]) <= limits["last"] + 1e-8
        # A second test uses static receivers and the exact image.
        points = [(a, b, abs(z) + 1) for a, b, z in (x, y)]
        a, b, z = source
        h = abs(z) + 1
        excess = [dist(p, (a, b, -h)) - dist(p, (a, b, h)) for p in points]
        limits = caps(excess, 0, dist(*points), 0, 1)
        if limits:
            assert max(p[2] for p in points) <= limits["plane"] + 1e-7
        # Equal offsets in each channel cancel. Larger error weakens the tests.
        if times[1] - times[0] > 0.001:
            first = caps(times, 0, d, 0, c)
            second = caps(times, 0.1, d, 0, c)
            assert all(first[k] < second[k] for k in first)
    # Negative control. Two different selected paths instead of a common
    # shortest reflection can force the inferred limit below both distances.
    x, y = (0.0, 0.0), (1.0, 0.0)
    direct = (0.0, 1.0)
    s1, s2 = (100.0, 100.0), (100.0, -160.0)

    def via(z, p):
        return dist(direct, p) + dist(z, p) - dist(direct, z)

    bad = caps((via(x, s1), via(y, s2)), 0, 1, 0, 1)
    assert bad["last"] < min(dist(x, s1), dist(y, s2))
    return n


def threshold(key, field, depth):
    lo, hi = 0.0, max(gaps(key)) * 500
    for _ in range(65):
        t = (hi + lo) / 2
        z = caps(gaps(key), t)
        if z and z[field] + 350 < depth:
            lo = t
        else:
            hi = t
    return lo


if __name__ == "__main__":
    table = {"random_trials": tests()}
    for key in CASES:
        depth = 2800 if key == "A" else 2300
        table[key] = dict(
            mirror=bottom(key, 10),
            static=caps(gaps(key), 0, 10, 0),
            extra={error: caps(gaps(key), error) for error in (0, 0.1, 0.25, 0.5)},
            limit_ms={f: threshold(key, f, depth) for f in ("planned", "plane", "last")},
        )
    table["A"]["mirror91"] = bottom("A", 9.1)
    print(json.dumps(table, indent=2))
