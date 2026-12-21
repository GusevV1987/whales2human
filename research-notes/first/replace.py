"""Swap the assigned onset for a prior click-stream flag with coefficients frozen."""

import argparse
import json
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import start  # noqa:E402
from start import c  # noqa:E402


def interpolate(base, step, index):
    lengths = np.diff(np.r_[index, len(base)])

    def probability(eta):
        high = np.maximum.reduceat(eta, index)
        w = np.exp(eta - np.repeat(high, lengths))
        return w / np.repeat(np.add.reduceat(w, index), lengths)

    q = probability(base)
    slope = step[index] - np.add.reduceat(step * q, index)

    def gain(weight):
        return np.log(probability(base + weight * step)[index] / q[index])

    gains = gain(1)
    assert np.all(gains <= slope + 1.0e-10)
    return dict(
        derivative=float(slope.mean()),
        small=float(gain(1 / 64).mean()),
        full=float(gains.mean()),
    )


def calibration():
    i = np.array([0, 2])
    base = np.zeros(4)
    for k in [-1, 0, 1]:
        step = np.array([k, 0, k, 0], float)
        v = interpolate(base, step, i)
        assert np.sign(v["full"]) == np.sign(v["small"]) == k
        assert abs(v["derivative"] - k / 2) < 1e-12
    assert interpolate(base, np.array([2, 2, -2, -2]), i)["full"] == 0
    h = np.array([1, 0, -1, 0])
    a = interpolate(base, h, i)
    assert a["full"] < a["derivative"] == 0
    print("Small steps and ties passed", flush=True)


def evaluate(training, testing=None):
    keys, k = start.MODELS["primary"]
    assert keys[-1] == 12 and k == 13

    def fit(d):
        return c.fit(c.subset(d, keys)), c.fit(c.subset(d, keys + (k,)))

    if testing is not None:
        fixed = fit(training)
    out = {}
    for day, (x, i) in (training if testing is None else testing).items():
        if testing is None:
            alpha, beta = fit({date: v for date, v in training.items() if date != day})
        else:
            alpha, beta = fixed
        raw = x[:, keys]
        z, f = x[:, k], x[:, keys[-1]]
        b = raw @ alpha
        g = raw @ beta[:-1] + beta[-1] * f
        a = raw @ beta[:-1] + beta[-1] * z
        diff = z - f
        spans = np.maximum.reduceat(diff, i) - np.minimum.reduceat(diff, i)
        total = interpolate(b, a - b, i)
        gain = interpolate(g, beta[-1] * diff, i)
        calibration_gain = interpolate(b, g - b, i)["full"]
        assert abs(total["full"] - gain["full"] - calibration_gain) < 1.0e-12
        out[day] = {
            "starts": len(i),
            "z_only": int(sum(diff[i] == 1)),
            "f_only": int(sum(diff[i] == -1)),
            "both": int(sum(z[i] * f[i])),
            "any_difference": int(sum(np.maximum.reduceat(abs(diff), i) > 0)),
            "informative": int(sum(spans > 0)),
            "tagged_choices": len(diff),
            "discordant_choices": int(sum(diff != 0)),
            "total": total,
            "refit": calibration_gain,
            "label": gain,
        }
    return out


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable checks")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("paths", type=Path, nargs="*")
    args = p.parse_args()
    calibration()
    if args.paths:
        root, extra, fitted, out = args.paths
        reference = json.loads(fitted.read_text())
        ds = start.development(root)
        result = {"development": evaluate(ds)}
        for name, omit in [("may", True), ("inclusive", False)]:
            result[name] = evaluate(ds, start.may(root, extra, omit))
        for name, rows in result.items():
            check = (
                reference[name] if name == "development" else reference[name]["test"]
            )["primary"]["daily"]
            assert set(check) == set(rows)
            assert all(
                abs(v["total"]["full"] - check[k]) < 1e-12 for k, v in rows.items()
            )
        with out.open("x") as f:
            json.dump(result, f, indent=2, allow_nan=False)
