"""Replay the 17 approximate video windows. Only the two locked public inputs are read."""

from datetime import datetime
from decimal import Decimal
from hashlib import sha256
import argparse
import re
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clock_windows import PLOTS, bounds, isolated, candidates, load, offset, selftest

HTML_PIN = "93d7e725f14ce6ac99bc478b17fc5cca98645565468193300a01ae14f38b94b4"
EPOCH = int(datetime.fromisoformat("2023-07-08T11:45:45-04:00").timestamp())


def page_windows(path):
    if sha256(path.read_bytes()).hexdigest() != HTML_PIN:
        raise ValueError("Project page differs from the pinned public version")
    entries = re.findall(
        r'<div class="ci-explorer-data-1-filename-key">(\d{13})</div>'
        r'<div class="ci-explorer-data-2-duration">(\d+):(\d\d)</div>'
        r'<div class="ci-explorer-data-3-minutes-since">(-?\d+(?:\.\d+)?) to (-?\d+(?:\.\d+)?) minutes since the birth completed</div>',
        path.read_text(),
    )
    if len(entries) != 17 or len({e[0] for e in entries}) != 17:
        raise ValueError("Expected 17 unique public clips")
    labels, identifiers = [], []
    for ident, m, s, start, end in entries:
        q = Decimal(ident) / 1000 - EPOCH
        labels.append((Decimal(start) * 60, Decimal(end) * 60))
        identifiers.append((q, q + int(m) * 60 + int(s)))
    return labels, identifiers


def envelope(events, regions, trim, radius):
    separate = {k: bounds(v, radius, trim, regions)[0] for k, v in events.items()}
    combined = bounds(
        sorted(t for v in events.values() for t in v), radius, trim, regions
    )[0]
    low, high = (sum(z) for z in zip(*separate.values()))
    assert low <= combined[0] <= combined[1] <= high
    return (
        low,
        high,
        combined,
        high - separate[279][1],
        {k: pair[1] for k, pair in separate.items() if pair[1]},
    )


def needed(events, regions, trim):
    def cap(r):
        return sum(
            bounds(v, r, trim, regions)[0][1] for k, v in events.items() if k != 279
        )

    lo, hi = -1, 1200
    if cap(hi) < 15:
        return None
    # Maximal overlap cannot decrease as allowable offsets increase.
    while lo + 1 < hi:
        m = (lo + hi) // 2
        if cap(m) >= 15:
            hi = m
        else:
            lo = m
    return hi


def report(files, regions):
    events = {
        k: [t + offset(k, x[0]) for t in isolated(candidates(x))]
        for k, x in files.items()
    }
    labels, names = regions
    print(
        "Largest endpoint discrepancies (seconds)",
        *[max(abs(a[i] - b[i]) for a, b in zip(labels, names)) for i in range(2)],
    )
    for source, windows, margin in [
        ("padded plot", PLOTS, 0),
        ("plot 20", PLOTS, 20),
        ("plot 60", PLOTS, 60),
        ("plot 80", PLOTS, 80),
        ("published clips", labels, 20),
        ("widened clips", labels, 8),
        ("ID and duration", names, 20),
    ]:
        print(
            source,
            "| first whole-second radius allowing 15 without 279:",
            needed(events, windows, margin),
        )
        print("±s | different shifts by file | one common shift | max without 279")
        for radius in (0, 30, 60, 120, 180, 300):
            low, high, common, without, each = envelope(events, windows, margin, radius)
            print(radius, (low, high), common, without)
            if radius == 120:
                print("  contributions to maximum", each)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", type=Path)
    p.add_argument("html", type=Path)
    args = p.parse_args()
    selftest()
    # When two clips overlap an event counts only once. A zero-length window
    # survives the inclusive boundary check and shorter intervals are absent.
    assert bounds([0], 1, 20, [(-20, 20), (-20, 20), (-10, 10)])[0] == (0, 1)
    assert bounds([0], 1, 20, [(-10, 10)])[0] == (0, 0)
    report(load(args.csv), page_windows(args.html))
