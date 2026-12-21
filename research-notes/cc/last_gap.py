"""Apply the already chosen fractional change to the stronger last-gap forecast."""

from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
import json
import numpy as np


def challenge(records, ch, minimum):
    rows = defaultdict(list)
    for r in records:
        for row in r["original"]["rows"]:
            if row["status"] == "scored" and row["A"]:
                p = row["predictions"][ch]
                rows[r["date"]].append(
                    (
                        r["name"],
                        row["time"],
                        p["last"],
                        p["added"] / p["history"] - 1,
                        row["actual"][ch],
                    )
                )
    rng = np.random.default_rng(23)
    parts = {}
    null = []
    for day, values in sorted(rows.items()):
        if len(values) < minimum:
            continue
        _, _, b, delta, y = zip(*sorted(values))
        b, y, delta = np.array(b), np.array(y), np.array(delta)
        original = np.abs(y - b) / 96
        offsets = np.r_[0, rng.integers(len(b), size=999)]
        updates = delta[np.arange(len(b))[None, :] - offsets[:, None]]
        errors = np.abs(y - b * (1 + updates)) / 96
        savings = original - errors
        reverse = np.abs(y - b * (1 - delta)) / 96
        parts[day] = dict(
            n=len(b),
            base=original.mean(),
            update=errors[0].mean(),
            gain=savings[0].mean(),
            reverse=reverse.mean(),
            wins=int((savings[0] > 0).sum()),
            ties=int((savings[0] == 0).sum()),
        )
        null.append(savings.mean(axis=1))
    if not parts:
        return {}
    x = np.stack(null)
    overall = x.mean(axis=0)
    loo = (x[:, 0].sum() - x[:, 0]) / (len(x) - 1) if len(x) > 1 else np.array([])
    return dict(
        dates=parts,
        means={
            k: float(np.mean([s[k] for s in parts.values()]))
            for k in ("base", "update", "gain", "reverse")
        },
        drop=loo.tolist(),
        tail=float((1 + np.sum(overall[1:] >= overall[0] - 1e-10)) / 1000),
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("cases", type=Path)
    results = [json.loads(x) for x in p.parse_args().cases.read_text().splitlines()]
    print(
        json.dumps(
            {
                f"channel_{c}_min_{n}": challenge(results, c, n)
                for c in (0, 1)
                for n in (1, 20)
            },
            indent=2,
        )
    )
