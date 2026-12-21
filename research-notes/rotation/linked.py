"""Can one turning receiver fit an entire component? See extension-plan.md."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction as Q
from math import sqrt
from pathlib import Path
import itertools
import json
import sys

import clarabel as cb
import numpy as np
from scipy import sparse


def solve(gr, n, edges):
    # Only two source directions are needed. Each pair of consecutive
    # receivers sees the same two sources. The cliques form a chain.
    blocks = [[0, 1, i, i + 1] for i in range(2, n - 1)]
    terms = [[(i, j) for j in block for i in block if i <= j] for block in blocks]
    variables = sorted(set(itertools.chain.from_iterable(terms)))
    index = {pair: i for i, pair in enumerate(variables)}
    ncols = len(index) + 1
    rows = []
    cols = []
    vals = []
    rhs = []

    def put(i, x):
        rows.append(len(rhs))
        cols.append(i)
        vals.append(x)

    for i in range(n):
        put(index[i, i], 1.0)
        rhs.append(1.0)
    for e in edges:
        put(index[e.i, e.j], -e.sign)
        put(ncols - 1, e.scale)
        rhs.append(-float(e.lower + e.upper) / 2)
    cones = [cb.ZeroConeT(n), cb.NonnegativeConeT(len(edges))]
    for block in terms:
        for i, j in block:
            put(index[i, j], -1.0 if i == j else -sqrt(2))
            rhs.append(0.0)
        cones.append(cb.PSDTriangleConeT(4))
    settings = cb.DefaultSettings()
    settings.verbose = False
    settings.max_threads = 1
    settings.tol_gap_abs = settings.tol_gap_rel = settings.tol_feas = 1e-10
    matrix = sparse.csc_matrix((vals, (rows, cols)), shape=(len(rhs), ncols))
    result = cb.DefaultSolver(
        sparse.csc_matrix((ncols, ncols)),
        np.r_[np.zeros(ncols - 1), -1.0],
        matrix,
        np.asarray(rhs),
        cones,
        settings,
    ).solve()
    if not (np.all(np.isfinite(result.x)) and np.all(np.isfinite(result.z))):
        return {"status": "unknown"}

    def dot(i, j):
        return result.x[index[i, j]]

    q = max(-1.0 + 1e-10, min(dot(0, 1), 1.0 - 1e-10))
    b = sqrt(1.0 - q * q)
    coords = [[1.0, 0.0, 0.0], [q, b, 0.0]]
    for j in range(2, n):
        x = dot(0, j)
        y = (dot(1, j) - q * x) / b
        coords.append([x, y, sqrt(max(0.0, 1.0 - x * x - y * y))])
    made = dict(status="fit", vectors=np.rint(np.array(coords) * 1e13).astype("int64").tolist())
    if gr.check(n, edges, made):
        return made
    dual = result.z[: n + len(edges)]
    scale = max(map(abs, dual))
    if not scale:
        return {"status": "unknown"}
    ints = [round(t / scale * 1e14) for t in dual]
    diag = ints[:n]
    weights = [max(0, w) for w in ints[n:]]
    gap = sum(w * e.lower for e, w in zip(edges, weights)) - sum(diag)
    if gap > 0:
        cert = dict(status="exclude", weights=weights, diag=[x + gap // (2 * n) for x in diag])
        if gr.check(n, edges, cert):
            return cert
    return gr.refine(n, edges, np.array(coords))


def run(code, site, source, out):
    sys.path.insert(0, str(code.resolve()))
    import rotation_gram as gr
    from rotation_static import fixed

    records = json.loads(source.read_bytes())
    fs, d = (96000, Q("9.1")) if site == "California" else (50000, Q("1.83"))
    scale = Q(1500) / d
    totals = Counter()
    with out.open("x") as stream:
        for component in records:
            day = component["day"]
            n = len(component["anchors"])
            if n == 1 or not component["consistent"]:
                totals[day, "single" if n == 1 else "inconsistent"] += 1
                continue
            obs = [(Q(t, fs), k, Q(lag, fs)) for t, k, lag in component["events"]]
            for mode, rate, tol in (
                ("main", Q("1.26"), Q(25, 10**6)),
                ("wide", Q("2.52"), Q(100, 10**6)),
            ):
                static, limits = fixed(obs, scale, tol)
                payload = {}
                for k in ("all", 0, 1):
                    events = [x for x in obs if k == "all" or x[1] == k]
                    size, conditions = gr.constraints(events, rate, scale, tol)
                    result = solve(gr, size, conditions)
                    if result["status"] != "unknown":
                        assert gr.check(size, conditions, result)
                    payload[str(k)] = result
                verdicts = [x["status"] for x in payload.values()]
                assert verdicts[0] != "fit" or "exclude" not in verdicts
                if static == "constant":
                    assert "exclude" not in verdicts
                totals[day, mode, static, *verdicts] += 1
                print(day, mode, n, len(obs), static, verdicts, flush=True)
                stream.write(
                    json.dumps(dict(**component, trial=mode, static=static, proofs=payload)) + "\n"
                )
    print("Summary", totals)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Run with assertions enabled")
    p = ArgumentParser(description=__doc__)
    p.add_argument("code", type=Path)
    p.add_argument("site", choices=["California", "Mediterranean"])
    p.add_argument("source", type=Path)
    p.add_argument("out", type=Path)
    run(**vars(p.parse_args()))
