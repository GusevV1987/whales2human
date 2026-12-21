"""Rebuild the one-channel shape test that suggested alternation."""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from fractions import Fraction
import json
import sys
import numpy as np

KEY = "f6c84dbb5407c5fbbf375d1cf35320916d7b139715d93cba1d2d22f558723784"


def predict(x, train, y):
    a = x[train]
    s = a.std(axis=0, ddof=1)
    z = (x - a.mean(axis=0))[:, s > 0] / s[s > 0]
    centers = np.stack([z[train & (y == k)].mean(axis=0) for k in (0, 1)])
    residual = z[train] - centers[y[train]]
    C = residual.T @ residual / (train.sum() - 2)
    w = np.linalg.solve((C + np.eye(C.shape[0])) / 2, centers[1] - centers[0])
    score = (z - centers.mean(axis=0)) @ w
    return np.where(abs(score) <= 1e-9, -1, (score > 0).astype(int))


def stats(holdout, y, pred):
    counts = [[int(np.sum(holdout & (y == k) & (pred == j))) for j in (0, 1, -1)] for k in (0, 1)]
    return dict(
        correct=str(sum(Fraction(row[i], sum(row)) for i, row in enumerate(counts)) / 2), counts=counts
    )


def run(code, wavs):
    if sha256((code / "bombyx.py").read_bytes()).hexdigest() != KEY:
        raise ValueError("Use the published BOMBYX detector")
    if not __debug__:
        raise ValueError("Enable assertions")
    sys.path.insert(0, str(code))
    import bombyx as b

    control, x = [b.read(p, key, 61) for p, key in zip(wavs, b.DIGEST, strict=True)]
    groups = b.split(b.peaks(x, b.level(x)), b.PAIR)
    seq = sorted((q.t, k) for k, g in enumerate(groups) for q in g)
    times = np.array([v[0] for v in seq])
    y = np.array([v[1] for v in seq])
    assert len(times) == 138 and np.diff(times).min() > 750
    assert min(times) > 575 and max(times) + 2500 < min(control.shape[1], x.shape[1])
    block = times // 1000000
    train = block == 0

    def segment(w, off):
        return np.stack([w[0, t + off : t + off + 500] ** 2 for t in times])

    def vectors(s):
        energies = s.reshape(-1, 20, 25).sum(axis=-1)
        assert np.all(energies.sum(axis=1) > 0)
        return energies / energies.sum(axis=1, keepdims=True)

    pulse = segment(x, 75)
    main = vectors(pulse)
    features = dict(
        tail=main,
        time=times[:, None],
        energy=np.log(pulse.sum(axis=1))[:, None],
        other=vectors(segment(control, 75)),
        wrong=vectors(segment(x, 1500)),
        future=vectors(segment(x, 2000)),
        before=vectors(segment(x, -575)),
        reverse=main[:, ::-1],
    )
    labels = {k: predict(x, train, y) for k, x in features.items()}
    assert np.array_equal(labels["tail"], predict(main[::-1], train[::-1], y[::-1])[::-1])
    labels["persistence"] = np.r_[-1, y[:-1]]
    ans = {name: [stats(block == j, y, p) for j in (1, 2)] for name, p in labels.items()}
    ans["local"] = [stats(times // 250000 == j, y, labels["tail"]) for j in range(4, 12)]
    return ans


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("code", type=Path)
    p.add_argument("wavs", type=Path, nargs=2)
    print(json.dumps(run(**vars(p.parse_args())), indent=2))
