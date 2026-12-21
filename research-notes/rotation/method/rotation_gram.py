"""Fixed directions seen by a rotating two-sensor baseline. No identity assumption."""

from dataclasses import dataclass
from fractions import Fraction as Q
from functools import lru_cache
from itertools import pairwise
from math import sqrt
import numpy as np
from scipy import sparse
from scipy.optimize import least_squares
import clarabel as cb


@dataclass(frozen=True)
class Edge:
    i: int
    j: int
    sign: int
    lower: Q
    upper: Q
    scale: float


@lru_cache(maxsize=32000)
def cosine(degrees):
    """Outward rational enclosure of cos(min(pi, angle)), angle in degrees."""
    assert isinstance(degrees, Q) and degrees >= 0
    if degrees >= 180:
        return Q(-1), Q(-1)
    if degrees == 0:
        return Q(1), Q(1)
    # On [0, pi], the tail terms decrease from order 2 onward.
    low, high = Q(314159265358979323846, 10**20), Q(314159265358979323847, 10**20)

    def bound(x, n):
        z = (x * degrees / 180) ** 2
        ans = Q(1)
        for k in range(n, 0, -1):
            ans = 1 - ans * z / ((2 * k - 1) * (2 * k))
        return ans

    grid = 10**19
    lo = bound(high, 15)
    hi = bound(low, 14)
    return max(Q(-1), Q(lo * grid // 1, grid)), min(Q(1), -Q(-hi * grid // 1, grid))


def constraints(observations, rate, factor, tolerance, clock=0):
    """Observations are (time in seconds, label 0 or 1, signed lag in seconds).
    Rate in degrees/s, factor = sound speed / phone spacing, errors in seconds.
    When clock>0, use extra time for each turn as a relaxation only.
    """
    factor, rate, tolerance, clock = map(Q, (factor, rate, tolerance, clock))
    assert rate > 0 and factor > 0 and tolerance > 0 and clock >= 0
    if not __debug__:
        raise ValueError("Run with assertions enabled")
    assert all(isinstance(t, Q) and isinstance(lag, Q) for t, _, lag in observations)
    assert len(observations) >= 2 and all(i[0] < j[0] for i, j in pairwise(observations))
    edges = []
    for i, (time, label, lag) in enumerate(observations, 2):
        assert label in (0, 1)
        for sign in (1, -1):
            bound = factor * (sign * lag - tolerance)
            edges.append(Edge(label, i, sign, bound, bound, float(tolerance * factor)))
        if i > 2:
            lo, hi = cosine(rate * (time - observations[i - 3][0] + 2 * clock))
            if lo > -1:
                edges.append(Edge(i - 1, i, 1, lo, hi, max(1e-6, float(1 - lo))))
    return len(observations) + 2, edges


def fits(v, edge):
    a, b = v[edge.i], v[edge.j]
    dot = edge.sign * sum(x * y for x, y in zip(a, b, strict=True))
    u = sum(x * x for x in a) * sum(y * y for y in b)
    t = edge.upper
    if not u:
        return False
    if t <= -1:
        return True
    if dot < 0 <= t:
        return False
    if dot >= 0 >= t:
        return True
    left = (dot * t.denominator) ** 2
    right = t.numerator**2 * u
    return left >= right if dot >= 0 else left <= right


def positive(matrix):
    """Check positive definiteness via exact leading principal minors."""
    a = [r.copy() for r in matrix]
    last = 1
    for i in range(len(a)):
        pivot = a[i][i]
        if pivot <= 0:
            return False
        for j in range(i + 1, len(a)):
            for k in range(i + 1, len(a)):
                top = a[j][k] * pivot - a[j][i] * a[i][k]
                assert top % last == 0
                a[j][k] = top // last
        last = pivot
    return True


def check(dim, edges, certificate):
    """Never treat missing/invalid output as a scientific exclusion."""
    if not __debug__:
        raise RuntimeError("Run without optimization")
    try:
        return validate(dim, edges, certificate)
    except (TypeError, KeyError, ValueError, IndexError, AssertionError):
        return False


def validate(dim, edges, certificate):
    kind = certificate["status"]
    if kind == "fit":
        v = certificate["vectors"]
        return (
            len(v) == dim
            and all(len(x) == 3 and any(x) and all(type(t) is int for t in x) for x in v)
            and all(fits(v, e) for e in edges)
        )
    if kind != "exclude":
        return False
    weights, diag = certificate["weights"], certificate["diag"]
    assert len(weights) == len(edges) and len(diag) == dim
    assert all(type(t) is int for t in weights + diag) and min(weights) >= 0
    if sum(w * e.lower for w, e in zip(weights, edges, strict=True)) <= sum(diag):
        return False
    mat = [[0] * dim for _ in range(dim)]
    for i, z in enumerate(diag):
        mat[i][i] = 2 * z
    for e, w in zip(edges, weights, strict=True):
        mat[e.i][e.j] -= e.sign * w
        mat[e.j][e.i] -= e.sign * w
    return positive(mat)


def pack(dim, edges):
    # The optimization just proposes certificates. Validate either independently.
    def idx(i, j):
        return j * (j + 1) // 2 + i

    n = dim * (dim + 1) // 2
    values = []
    row = []
    column = []
    b = []

    def put(i, x):
        row.append(len(b))
        column.append(i)
        values.append(x)

    for i in range(dim):
        put(idx(i, i), 1)
        b.append(1)
    for e in edges:
        put(idx(e.i, e.j), -e.sign)
        put(n, e.scale)
        b.append(-float((e.lower + e.upper) / 2))
    for j in range(dim):
        for i in range(j + 1):
            put(idx(i, j), -1.0 if i == j else -sqrt(2))
            b.append(0)
    cones = [cb.ZeroConeT(dim), cb.NonnegativeConeT(len(edges)), cb.PSDTriangleConeT(dim)]
    options = cb.DefaultSettings()
    options.verbose = False
    options.max_threads = 1
    options.tol_gap_abs = options.tol_gap_rel = options.tol_feas = 1e-10
    options.chordal_decomposition_enable = False
    a = sparse.csc_matrix((values, (row, column)), shape=(len(b), n + 1))
    objective = np.zeros(n + 1)
    objective[-1] = -1
    result = cb.DefaultSolver(
        sparse.csc_matrix((n + 1, n + 1)), objective, a, np.array(b), cones, options
    ).solve()
    if not (np.all(np.isfinite(result.x)) and np.all(np.isfinite(result.z))):
        return dict(status="unknown")
    gram = np.zeros((dim, dim))
    for j in range(dim):
        for i in range(j + 1):
            gram[i, j] = gram[j, i] = result.x[idx(i, j)]
    lam, base = np.linalg.eigh(gram)
    v = base * np.sqrt(np.maximum(lam, 0))
    # Keep the span of both directions, then place all perpendicular
    # residuals on the same ray. Adjacent inner products cannot decrease.
    frame = np.linalg.qr(v[:2].T)[0]
    z = v @ frame
    coords = np.column_stack((z, np.linalg.norm(v - z @ frame.T, axis=1)))
    candidate = dict(status="fit", vectors=np.rint(coords * 10**13).astype("int64").tolist())
    if check(dim, edges, candidate):
        return candidate
    dual = result.z[: dim + len(edges)]
    size = max(map(abs, dual))
    if not size:
        return dict(status="unknown")
    ints = [round(z / size * 10**14) for z in dual]
    diag = ints[:dim]
    weights = [max(0, w) for w in ints[dim:]]
    spare = sum(w * e.lower for e, w in zip(edges, weights)) - sum(diag)
    if spare > 0:
        bump = spare // (2 * dim)
        candidate = dict(status="exclude", weights=weights, diag=[x + bump for x in diag])
        if check(dim, edges, candidate):
            return candidate
    return refine(dim, edges, coords)


def refine(dim, edges, coords):
    # A nearly singular Gram matrix may round just outside the admissible
    # angles. Try to move the axes slightly inside the same constraints.
    # Acceptance is still by the original integer test.
    i, j, sign, lower, scale = (
        np.asarray(values)
        for values in zip(*[(e.i, e.j, e.sign, float(e.upper), e.scale) for e in edges])
    )

    def unit(f):
        x = f.reshape(-1, 3)
        return x / np.maximum(1e-15, np.linalg.norm(x, axis=1, keepdims=True))

    def residual(f):
        v = unit(f)
        actual = sign * np.sum(v[i] * v[j], axis=1)
        return np.minimum((actual - lower) / scale - 1e-5, 0.0)

    solved = least_squares(residual, coords.ravel(), max_nfev=60, gtol=1e-10)
    cert = dict(status="fit", vectors=np.rint(unit(solved.x) * 10**13).astype("int64").tolist())
    return cert if check(dim, edges, cert) else dict(status="unknown")


def screen(*args):
    n, edges = constraints(*args)
    cert = pack(n, edges)
    if cert["status"] != "unknown" and not check(n, edges, cert):
        raise ArithmeticError("Certificate failed")
    return cert
