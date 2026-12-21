"""After outcomes, give the fit every line on the grid, even lines chosen on the test."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sensors import FS, cc, line, measure  # noqa:E402
from pairs import stamp  # noqa:E402


def hits(a, b, j):
    # Independent vote method. Enumerate up to seven offsets within 6 ms.
    delta = (b[:, None] * 4000 - (j + 4000) * a[None, :]).ravel()
    total = np.zeros(18001, dtype=np.int64)
    lo = delta // 768000
    for z in range(-3, 4):
        k = lo + z
        take = (np.abs(delta - k * 768000) <= 2304000) & (abs(k) <= 9000)
        total += np.bincount(k[take] + 9000, minlength=18001)
    return total


def ceiling(trains):
    a, b = [np.array(z, dtype=np.int64) for z in trains]
    # In the test half allow A to predict just outside the window. This
    # relaxes the edge rule, so the in-window success count cannot be larger.
    counts = []
    for j in range(-24, 25):
        before = hits(a[a < 0], b[b < 0], j)
        after = hits(a[a >= 0], b[b >= 0], j)
        counts.append(np.stack([before, after]))
    train, test = np.hstack(counts)
    best = train == train.max()
    return dict(
        peak=int(train.max()),
        ties=int(np.sum(best)),
        among_ties=int(test[best].max()),
        training_eight=int(np.sum(train >= 8)),
        among_eight=int(test[train >= 8].max(initial=0)),
        unrestricted=int(test.max()),
        both_eight=int(np.sum((train >= 8) & (test >= 8))),
    )


def audit(folder, report, preroll):
    raw = report.read_bytes()
    if (
        sha256(raw).hexdigest()
        != "8bc79c3e9a90a29bae20275a229b7f34763a17a59a63c312110405d3b89242af"
    ):
        raise ValueError("Require the exact regenerated arrival report")
    rows = json.loads(raw)["pairs"]
    assert len(rows) == 5
    outcome = []
    for row in rows:
        starts = [stamp(name)[0] for name in row["files"]]
        windows = []
        for f, t in zip(row["files"], starts):
            data = cc.load(folder / f)
            mid = FS * (int((max(starts) - t).total_seconds()) + 2 + row["h"])
            if preroll:
                start = mid - row["h"] * FS - preroll * (FS // 1000)
                data = data[:, start : mid + row["h"] * FS].copy()
                mid -= start
            sample, stats = measure(data, mid, row["h"])
            if not preroll:
                assert row["flow"][len(windows)] == stats
            windows.append(sample)
            del data
        measured = line.check(*windows, row["h"])["forward"]
        cap = ceiling(windows)
        if not preroll:
            assert measured == row["forward"]
        assert (
            cap["peak"] == measured["train"] and cap["ties"] == measured["tied_lines"]
        )
        assert cap["among_ties"] >= measured["hits"]
        if preroll:
            counts = [[sum(x < 0 for x in a), sum(x >= 0 for x in a)] for a in windows]
            print(
                "Preroll",
                preroll,
                counts,
                measured["j"],
                measured["offset_ms"],
                measured["hits"],
            )
        print(row["files"][0], cap, flush=True)
        outcome.append(cap)
    return outcome


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("report", type=Path)
    p.add_argument("--preroll", type=int, choices=[1000, 1200], default=0)
    args = p.parse_args()
    audit(args.root / "overlap/audio", args.report, args.preroll)
