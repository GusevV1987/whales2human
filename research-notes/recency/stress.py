"""Post-score falsification. No fitting or choices after a removal."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import replace
from fractions import Fraction as Q
from itertools import chain
import json
from math import log
from pathlib import Path
import sys

import numpy as np
from scipy.special import logit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cone import certificate  # noqa: E402
from records import PAIRS, MIN, load, nw, calibrate, gather  # noqa: E402
from score import evaluate, log_loss, prefixes, DENOM, PPM  # noqa: E402


def group_labels(rows):
    return np.array([i.group for i in rows])


def nested(rows, own, paired):
    # Leave the outer group out even of the data for choosing the blend.
    q = group_labels(rows)
    target = np.zeros(len(rows))
    weights = {}
    for fold in PAIRS:
        inner = [r for r in rows if r.group != fold]
        gl = group_labels(inner)
        labels = sorted(set(gl))
        assert len(labels) == 3 and fold not in labels
        y = np.array([r.y for r in inner])
        p, _ = calibrate(inner, False)
        p2, _ = calibrate(inner, True, labels)
        assert np.allclose(p, own[q != fold], rtol=0, atol=1e-14)
        step = p2 - p

        def grad(alpha):
            mix = p + alpha * step
            term = (mix - y) * step / (mix * (1 - mix))
            return np.mean([term[gl == g].mean() for g in labels])

        lo = 0.0
        hi = 1.0
        if grad(lo) >= 0:
            hi = 0.0
        elif grad(hi) < 0:
            lo = 1.0
        else:
            for _ in range(60):
                x = (lo + hi) / 2
                if grad(x) < 0:
                    lo = x
                else:
                    hi = x
        weights[fold] = hi
        target[q == fold] = (1 - hi) * own[q == fold] + hi * paired[q == fold]
    return weights, target


def compact(rows, p):
    r, u = evaluate(rows, p)
    return (
        dict(
            coverage=r["coverage"],
            equal=r["fixed"]["equal"],
            passes=r["fixed"]["passes"],
            gains=r["fixed"]["gain"],
            baseline=[g["baseline"]["log"] for g in r["fixed"]["groups"].values()],
            possible=[r["witness"][s]["feasible"] for s in (1, -1)],
            support=r["support"],
        ),
        r["gradients"],
        u,
    )


def mixture(a, b):
    # Exact, because each group's derivatives are affine in the baseline probability.
    values = {}
    for numerator in range(5):
        r = Q(numerator, 4)
        G = [
            [(1 - r) * x + r * y for x, y in zip(left, right)]
            for left, right in zip(a, b)
        ]
        values[str(r)] = [
            str(certificate([[s * v for v in row] for row in G])["margin"])
            for s in (1, -1)
        ]
    i = list(PAIRS).index(9)
    assert all(v < 0 for v in b[i])
    limits = [x / (x - y) if x > 0 else Q(0) for x, y in zip(a[i], b[i])]
    t = max(limits)
    assert max((1 - t) * x + t * y for x, y in zip(a[i], b[i])) == 0
    j = list(PAIRS).index(8)
    return dict(
        margins=values,
        block9=str(t),
        binding_prefix=limits.index(t) + 1,
        reverse8=bool(min(a[j] + b[j]) > 0),
    )


def possible(integer_matrix, sign):
    # Integer sums suffice for the existence of a positive direction. A positive
    # scaling of a whole row changes no inequality's sign.
    M = sign * integer_matrix
    if (M.max(axis=1) <= 0).any():
        return False
    if (M.min(axis=0) > 0).any():
        return True
    return certificate(M.tolist())["feasible"]


def deletions(rows, q):
    which = group_labels(rows)
    y = np.array([r.y for r in rows], dtype=np.int64)
    a = prefixes([r.flags for r in rows])
    contributions = (y * PPM - q)[:, None] * a
    assert contributions.dtype == np.int64 and len(rows) * DENOM * PPM < 2**63
    eta = logit(q / PPM)
    step = log(1.25) * a[:, 0] / DENOM
    chosen = log_loss(eta + step, y)
    diff = np.column_stack(
        [log_loss(eta, y) - chosen, log_loss(eta - step, y) - chosen]
    )
    sums = np.stack([contributions[which == g].sum(axis=0) for g in PAIRS])
    saved = np.stack([diff[which == g].sum(axis=0) for g in PAIRS])
    stats = np.column_stack(
        [
            np.ones(len(y), int),
            y,
            1 - y,
            [len(set(r.flags)) > 1 for r in rows],
            [int(r.wearer == PAIRS[r.group][0]) for r in rows],
            [int(r.wearer == PAIRS[r.group][1]) for r in rows],
        ]
    )
    assert np.array_equal(stats[:, 3], (a != 0).any(axis=1))
    base = np.stack([stats[which == g].sum(axis=0) for g in PAIRS])
    answer = {}
    for width in (0, 10, 60):
        blocks = defaultdict(list)
        for i, r in enumerate(rows):
            j = list(PAIRS).index(r.group)
            blocks[j, r.start // (MIN * width) if width else i].append(i)
        result = defaultdict(Counter)
        for (j, t), affected in blocks.items():
            g = rows[affected[0]].group
            result[g]["tested"] += 1
            left = base[j] - stats[affected].sum(axis=0)
            if min(left - np.array([30, 5, 5, 10, 1, 1])) < 0:
                result[g]["lost_support"] += 1
                continue
            grad = sums.copy()
            grad[j] -= contributions[affected].sum(axis=0)
            val = saved.copy()
            val[j] -= diff[affected].sum(axis=0)
            result[g]["plus"] += int(possible(grad, 1))
            result[g]["minus"] += int(possible(grad, -1))
            result[g]["fixed"] += int(val.min() > 0)
            # Check whether each single blocking group remains sufficient.
            result[g]["all9"] += int(grad[3].max() <= 0)
            result[g]["all8"] += int(grad[2].min() >= 0)
        answer[width] = dict(
            by_group=dict(result),
            total={
                k: sum(d[k] for d in result.values())
                for k in sorted(set(chain.from_iterable(result.values())))
            },
        )
    return answer


def report(path):
    data = load(path)
    base, _ = nw.fit(data)
    rows, _ = gather(data, base)
    own, _ = calibrate(rows, False)
    paired, _ = calibrate(rows, True)
    result = {}
    result["own"], a, _ = compact(rows, own)
    result["paired"], b, q = compact(rows, paired)
    for name, ix in (("intercept", ()), ("fraction", (0,)), ("movement", (1, 2, 3, 4))):
        restricted = [replace(r, context=tuple(r.context[j] for j in ix)) for r in rows]
        p, _ = calibrate(restricted, True)
        result[name] = compact(restricted, p)[0]
    weights, p = nested(rows, own, paired)
    result["nested"] = compact(rows, p)[0]
    result["weights"] = weights
    result["mix"] = mixture(a, b)
    for seat in (0, 1):
        use = [i for i, r in enumerate(rows) if r.wearer == PAIRS[r.group][seat]]
        result["wearer" + str(seat + 1)] = compact([rows[i] for i in use], paired[use])[
            0
        ]
    by_b = defaultdict(set)
    for r in rows:
        by_b[r.wearer].add(r.start - r.a_start - MIN)
    assert all(len(s) == 1 for s in by_b.values())
    seconds = {b: next(iter(s)) / 10 for b, s in by_b.items()}
    # Add delta seconds to each A start. A stays selected when
    # A_end + delta <= t - 60 < A_end + delta + 60.
    result["clocks"] = dict(
        end_to_start=seconds,
        open_lower=round(max(seconds.values()) - 120, 5),
        closed_upper=round(min(seconds.values()) - 60, 5),
    )
    result["omissions"] = deletions(rows, q)
    return result


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    assert not possible(np.array([[1, -2], [-2, 1]]), 1)
    assert possible(np.array([[1, -2], [-2, 1]]), -1)
    print(json.dumps(report(p.parse_args().data), indent=2))
