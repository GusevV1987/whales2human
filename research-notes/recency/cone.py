"""Can a common nonnegative combination improve every group's logistic loss?

Rows are group gradients, columns are the prefix contrasts. An exact finite
linear program, small enough to inspect. Returns both sides of a certificate.
"""

from fractions import Fraction as Q
from itertools import combinations


def equalize(matrix):
    """Solve M x = v * 1, sum(x)=1 using fractions. None for singular systems."""
    n = len(matrix)
    rows = [list(map(Q, row)) + [Q(-1), Q(0)] for row in matrix]
    rows.append([Q(1)] * n + [Q(0), Q(1)])
    for k in range(n + 1):
        i = next((i for i in range(k, n + 1) if rows[i][k]), None)
        if i is None:
            return None
        rows[k], rows[i] = rows[i], rows[k]
        pivot = rows[k][k]
        rows[k] = [v / pivot for v in rows[k]]
        for j in range(n + 1):
            if j != k and rows[j][k]:
                scale = rows[j][k]
                rows[j] = [a - scale * b for a, b in zip(rows[j], rows[k], strict=True)]
    return [r[-1] for r in rows[:-1]], rows[-1][-1]


def dot(row, weights):
    return sum((a * b for a, b in zip(row, weights, strict=True)), Q(0))


def expand(n, indices, values):
    result = [Q(0)] * n
    for i, w in zip(indices, values, strict=True):
        result[i] = w
    return result


def check(G, rows, cols, value):
    """Anyone with the gradients can check this without solving a program."""
    assert sum(cols) == sum(rows) == 1 and min(rows + cols) >= 0
    minimum = min(dot(r, cols) for r in G)
    maximum = max(dot(c, rows) for c in zip(*G, strict=True))
    if minimum != value or maximum != value:
        raise ValueError("Unequal certified bounds")
    return value > 0


def certificate(matrix):
    """Maximize v subject to G w >= v, w>=0, sum(w)=1.

    Enumerate small supports. Check the lower bound from the weights and
    the upper bound from the group mixture separately, over *all* entries.
    If a witness cannot be verified, make no claim.
    """
    G = [list(map(Q, r)) for r in matrix]
    m, n = len(G), len(G[0])
    if not n or any(len(r) != n for r in G):
        raise ValueError("Gradient matrix shape")
    for count in range(1, min(m, n) + 1):
        for ii in combinations(range(m), count):
            for jj in combinations(range(n), count):
                square = [[G[i][j] for j in jj] for i in ii]
                a = equalize(square)
                if a is None or min(a[0]) < 0:
                    continue
                x, v = a
                cols = expand(n, jj, x)
                if any(dot(row, cols) < v for row in G):
                    continue
                b = equalize(list(zip(*square)))
                if b is None or min(b[0]) < 0 or b[1] != v:
                    continue
                rows = expand(m, ii, b[0])
                if any(dot(col, rows) > v for col in zip(*G)):
                    continue
                feasible = check(G, rows, cols, v)
                return dict(
                    feasible=feasible,
                    margin=v,
                    weights=cols,
                    mixture=rows,
                    directions=[dot(r, cols) for r in G],
                    upper=[dot(c, rows) for c in zip(*G)],
                )
    raise ValueError("No rational certificate found")


def tests():
    cases = [
        ([[1], [-1]], -1),
        ([[0, 1], [0, -2]], 0),
        ([[2, -1], [-1, 2]], Q(1, 2)),
        ([[1, -2], [-2, 1]], Q(-1, 2)),
        ([[0, 0], [0, 0]], 0),
        ([[-2, -3], [-1, -4]], -2),
        ([[1, 7, 2], [1, -1, 0]], 1),
        ([[3, 1], [1, 3], [2, 2]], 2),
        ([[Q(1, 10**18)], [Q(1, 10**14)]], Q(1, 10**18)),
    ]
    for g, answer in cases:
        got = certificate(g)
        assert got["margin"] == answer and got["feasible"] == (answer > 0)
    # Over all convex mixtures of two columns, there is no positive
    # common derivative even though each group can improve separately.
    g = [[1, -2], [-2, 1]]
    assert not certificate(g)["feasible"]
    assert certificate([[-v for v in r] for r in g])["feasible"]


if __name__ == "__main__":
    tests()
    print("Exact gradient tests passed")
