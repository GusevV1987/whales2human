"""Rebuild synthetic mixtures once per seed for the additional coverage check.

The full-prefix run remains the reference. Verify all its recorded scores
rather than assuming the short prefix calculation is interchangeable.
"""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from bisect import bisect_left
import json
import sys

import numpy as np
from scipy.ndimage import maximum_filter1d

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trial  # noqa:E402
from trial import b  # noqa:E402
from coverage import stats  # noqa:E402


class Earlier:
    """Exact support of the original wide detector before a cut at sample d."""

    def __init__(self, x, floor, peaks):
        self.x, self.floor, self.peaks = x, floor, peaks
        self.times = [e.t for e in peaks]
        self.y, self.energy = b.signal(x)

    def __contains__(self, d):
        return b.CAL < d < 58 * b.FS

    def __getitem__(self, d):
        # The detector removes the last ten incomplete RMS centers. All
        # maxima at times t < d - 10 - 750 are unaffected by cutting.
        # For more recent centers recompute every comparison on the prefix.
        lo = d - 10 - 750
        earlier = self.peaks[: bisect_left(self.times, lo)]
        x, e, f, y = self.x, self.energy, self.floor, self.y
        start = lo - 750
        a = e[0, start : d - 10]
        hi = maximum_filter1d(a, 1501, mode="constant")
        for p in np.flatnonzero((a == hi) & (a >= 5 * f[0])):
            t = int(p) + start
            if not lo <= t < d - 96:
                continue
            template = y[0, t - 30 : t + 30]
            patch = y[1, t - 96 : t + 96]
            sums = np.cumsum(np.r_[0.0, patch * patch])
            energy = sums[60:] - sums[:-60]
            corr = np.correlate(patch, template, "valid") / np.sqrt(
                np.maximum(1e-30, (template @ template) * energy)
            )
            k = int(np.argmax(abs(corr)))
            rival = np.max(abs(corr[abs(np.arange(len(corr)) - k) > 4]))
            u = t + k - 66
            if corr[k] < 0.65 or corr[k] - rival < 0.10 or np.max(e[1, u - 5 : u + 6]) < 3 * f[1]:
                continue
            # Filter, energy and clipping tests are all inside the prefix.
            assert max(u + 30, u + 5 + 10, t + 96) <= d
            clipped = any(
                abs(x[j, v - 30 : v + 30]).max() >= 32767 / 32768 for j, v in enumerate((t, u))
            )
            earlier.append(b.Peak(t, u - t, clipped))
        return earlier


def evaluate(seed, rule, cached=True, audit=False):
    paths, _ = trial.emit(seed, rule)
    x = trial.stereo(seed, paths)
    floor = b.level(x)
    events = b.peaks(x, floor)
    fast = Earlier(x, floor, events) if cached else None
    if audit:
        # Compare complete peak lists, including peaks outside the two bands.
        for pos in [20.1, 39.3, 56.7]:
            d = round(b.FS * pos)
            assert fast[d] == b.peaks(x[:, :d], floor, prefix=True)
    try:
        flow, rows = b.questions(x, floor, events, cache=fast)
    except AssertionError:
        # If the cache assertion itself breaks, never turn that into a
        # failure of the test. Rerun without this code first.
        if cached:
            return evaluate(seed, rule, False)
        return dict(failed_prefix=True)
    return dict(failed_prefix=False, flow=flow, every=stats(rows), skip=stats(list(trial.skip(rows))))


def agrees(result, raw):
    result = json.loads(json.dumps(result, allow_nan=False))
    if raw["failed_prefix"] or result["failed_prefix"]:
        return raw["failed_prefix"] == result["failed_prefix"]
    return result["flow"] == raw["flow"] and all(
        result[s]["original"] == raw[s] for s in ("every", "skip")
    )


def main(out, reference):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    if reference and out.resolve() == reference.resolve():
        raise ValueError("Use separate directories")
    out.mkdir(exist_ok=True)
    checked = fallback = 0
    for seed in range(421000, 421200):
        for rule in trial.RULES:
            target = out / f"{seed}-{rule}.json"
            if target.exists():
                value = json.loads(target.read_text())
            else:
                value = evaluate(seed, rule, audit=seed in (421000, 421050, 421100, 421150))
            if reference:
                record = json.loads((reference / target.name).read_text())
                assert record["method"] == sha256(Path(trial.__file__).read_bytes()).hexdigest()
                assert (record["seed"], record["rule"]) == (seed, rule)
                if not agrees(value, record["pressure"]):
                    value = evaluate(seed, rule, False)
                    assert agrees(value, record["pressure"])
                    print("Full recheck required", seed, rule, flush=True)
                    fallback += 1
                checked += 1
            if not target.exists() or reference:
                scratch = target.with_suffix(".new")
                scratch.write_text(json.dumps(value, allow_nan=False, sort_keys=True))
                scratch.replace(target)
        if seed % 10 == 9:
            print("Completed", seed, flush=True)
    print("Verified reference comparisons", checked, "recomputed", fallback, flush=True)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--reference", type=Path)
    main(**vars(p.parse_args()))
