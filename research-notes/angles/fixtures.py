"""Exercise unseen-date, one-sided and closure logic without field observations."""

from pathlib import Path
from itertools import accumulate
from statistics import mean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s  # noqa: E402


def marks(t, delay, gaps):
    return [[int(i), delay, -1] for i in accumulate(gaps, initial=t - sum(gaps))]


def clip(tag, group, fs, n=40):
    rng = np.random.default_rng(tag)
    rows = []
    for k in range(n):
        u = fs // 1000
        t = (6 + k * 4) * fs
        a = marks(t - 150 * u, -2 * u, [int(v) * u for v in rng.integers(560, 740, size=4)])
        b = marks(t, -4 * u, [int(v) * u for v in rng.integers(450, 600, size=3)])

        def future(seq):
            y = seq[-1][0]
            last = y - seq[-2][0]
            gain = int(rng.choice([0.84, 0.97, 1.01, 1.23]) * last)
            return [
                [y + gain, seq[0][1], -1],
                [y + gain + int(rng.choice([1.16, 1, 0.86]) * last), seq[0][1], -1],
            ]

        af, bf = future(a), future(b)
        rows.append(
            dict(
                a=a,
                b=b,
                af=af[: 0 if k == 0 else 2],
                bf=bf[: 1 if k == 0 else 2],
                A=1,
                B=2,
                issue=t + 20 * u,
                strict=True,
                astop="ok" if k else "end",
                bstop="ok" if k else "end",
            )
        )
    return dict(name=group + str(tag), day=str(tag), drift=tag, fs=fs, rows=rows, group=group)


def tests():
    s.test()
    files = [clip(k, "cces", 96000) for k in range(6)] + [clip(20, "bombyx", 50000)]
    first = files[0]
    row = first["rows"][0]
    z = s.features(first, row, 0)
    assert "break" in z and "first" not in z and "second" not in z and "variance" not in z
    test = s.matrix(files, 0)
    assert len(test) == 280
    v = s.train(test, "break")
    for i in (0, 72, 120, 230, 266):
        r = v[i]
        own = r["own"]
        train = [t for t in test if t["group"] == "cces" and t["day"] != r["day"]]
        assert len(train) == r["train"] == (240 if r["group"] == "bombyx" else 200)
        best = sorted(
            train,
            key=lambda t: round(sum(abs(a - b) for a, b in zip(t["own"], own)), 12),
        )[:31]
        assert abs((sum(row["break"] for row in best) + 1) / 33 - r["history"]) < 1e-14
    for name in s.KEYS[:3]:
        before = s.train(test, name)
        altered = [
            dict(q, **{name: 1 - q[name]}) if name in q and q["day"] == "1" else q for q in test
        ]
        after = s.train(altered, name)
        assert [(a["base"], a["history"]) for a in before if a["day"] == "1"] == [
            (b["base"], b["history"]) for b in after if b["day"] == "1"
        ]
    data = s.solve(files)
    assert data["bombyx"]["first"]["decision"] == "inconclusive"
    for k in s.KEYS:
        x = data["cces"][k]
        assert abs(x["total"]["test"] - mean(d["test"] for d in x["dates"].values())) < 1e-12
        assert x["forward"]["n"] == x["total"]["n"] == x["backward"]["n"]
        assert x["total"] == x["strict"]
        if k != "second":
            assert abs(x["total"]["test"] - x["secondary"]["test"]) < 1e-14
        assert x["shift"]["n"] <= x["total"]["n"]
    for a in np.arange(-3.0, 3.0, 0.5):
        p = 1 / (1 + np.exp(-a))
        for y in [0.0, 1.0]:
            for z in [-1, -0.5, 0, 0.5, 1]:

                def logistic_gain(step):
                    return np.logaddexp(0, (1 - 2 * y) * a) - np.logaddexp(
                        0, (1 - 2 * y) * (a + step * z)
                    )

                assert abs((logistic_gain(1e-5) - logistic_gain(-1e-5)) / 2e-5 - z * (y - p)) < 1e-8
    # A good aggregate cannot override a loss on one deletion.
    passing = dict(shared=1.0, test=0.8, own=0.95, against=1.05, recipient=0.96)
    days = {str(i): dict(passing) for i in range(4)}
    example = dict(
        total=passing,
        supported=list(days),
        dates=days,
        omit={k: dict(t) for k, t in days.items()},
        secondary=passing,
        forward=passing,
        backward=passing,
        strict=passing,
        shift=dict(n=100, dates=4, tail=0.005),
    )
    assert s.verdict(example, "break") == "passes numerical screen"
    example["omit"]["1"]["test"] = 1.0
    assert s.verdict(example, "break") == "fails date omission"
    print(
        "Passed 280 invented opportunities, 120 derivative checks and outcome swaps on a held date."
    )


if __name__ == "__main__":
    tests()
