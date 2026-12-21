"""Measure the journal PDF in memory. Report summary numbers only."""

import argparse
from collections import Counter
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from pypdf import PdfReader

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clock_windows import CENTERS, SECOND, load

PDF = "3885f619b8f3d084bed29b8b6d3d0c1abf8f3e3619941f39a1756eb15040b0d8"


def figure(doc, page):
    image = doc.pages[page - 1]["/Resources"]["/XObject"]["/Im0"]
    if image["/Filter"] != "/DCTDecode":
        raise ValueError("unexpected figure encoding")
    return np.asarray(Image.open(BytesIO(image.get_data())), dtype=float)


def ticks(values, near, units):
    observed = []
    for approx in near:
        ix = np.arange(approx - 4, approx + 5)
        observed.append(np.average(ix, weights=255 - values[ix]))
    fit = np.polyfit(units, observed, 1)
    print(
        "Fit, slope and origin in px",
        *fit,
        "max residual px",
        max(abs(np.polyval(fit, units) - observed)),
    )
    return fit


def hist(times, anchor):
    values = [(t - anchor) // (60 * SECOND) for t in times]
    # Restrict to the full minutes between the first and last marks.
    return np.bincount(values)[:-1]


def bars(figure, dy, y0):
    levels = np.arange(1, 81)
    y = np.rint(y0 + dy * (levels - 0.5)).astype(int)
    foreground = figure[y, :, :].min(axis=2) < 195
    return (foreground * levels[:, None]).max(axis=0)


def evaluate(files, heights, dx):
    print("Approximate centers from a visual inspection before coverage counts.")
    print(
        "ID  bins  absolute differences across bins: first mark / file zero / reverse / first with parity check"
    )
    totals = Counter()
    for k, times in files.items():
        expected = hist(times, times[0])
        n = len(expected)
        # Keep the two origin alternatives on the same number of complete bars.
        zero = hist(times, 0)[:n]
        pred = heights[np.rint(CENTERS[k] + np.arange(n) * dx).astype(int)]
        err = abs(pred - expected)
        alternatives = []
        for other, x in CENTERS.items():
            if other != k and x + dx * n < 1932:
                seq = heights[np.rint(x + np.arange(n) * dx).astype(int)]
                alternatives.append(int(sum(abs(seq - expected))))
        if k in (279, 283, 294):
            print("Wrong recording check", k, "best other", min(alternatives))
        # A small horizontal adjustment learned only from alternate bins. This
        # diagnostic cannot establish a true subpixel absolute calibration.
        alt = np.array(
            [
                heights[np.rint(CENTERS[k] + d + np.arange(n) * dx).astype(int)]
                for d in [0, -1, 1, -2, 2]
            ]
        )
        check = np.zeros(n, dtype=int)
        for fold in range(2):
            train = np.arange(n) % 2 != fold
            best = np.argmin(abs(alt - expected)[:, train].sum(axis=1))
            check[~train] = alt[best, ~train]
        score = [
            sum(err),
            sum(abs(pred - zero)),
            sum(abs(pred - expected[::-1])),
            sum(abs(check - expected)),
        ]
        print(k, n, *score)
        totals.update(
            dict(
                first=int(score[0]),
                zero=int(score[1]),
                reverse=int(score[2]),
                parity=int(score[3]),
                bins=n,
                starts=int(sum(expected)),
                best_origin=int(sum(err) < min(alternatives)),
                exact=int(sum(err == 0)),
                off_one=int(sum(err == 1)),
                off_more=int(sum(err > 1)),
            )
        )
    print("Overall", dict(totals))


def main(files, source):
    if sha256(source.read_bytes()).hexdigest() != PDF:
        raise ValueError("Expected PMC13022504.1.pdf")
    doc = PdfReader(source)
    a = figure(doc, 8)
    b = figure(doc, 9)
    minutes = np.arange(-50, 201, 50)
    dx, x0 = ticks(
        a[1008:1013].mean(axis=(0, 2)), [241, 552, 863, 1174, 1485, 1796], minutes
    )
    dy, y0 = ticks(
        a[:, 141:146].mean(axis=(1, 2)),
        [1006, 891, 777, 662, 547, 433, 318, 204, 89],
        np.arange(0, 81, 10),
    )
    dx7, _ = ticks(
        b[900:910].mean(axis=(0, 2)), [289, 601, 912, 1224, 1535, 1846], minutes
    )
    print("Seconds per pixel on Figs 6 and 7", 60 / dx, 60 / dx7)
    print(
        "First and last leading bar approximate minutes from birth",
        *[(CENTERS[k] - x0) / dx for k in (277, 294)],
    )
    evaluate(files, bars(a, dy, y0), dx)
    ids = [k for k, v in files.items() for _ in v]
    windows = [set(ids[i : i + 150]) for i in range(0, len(ids) - 149, 15)]
    print(
        "If pooled in recording order, number of 150-start windows and number spanning files",
        len(windows),
        sum(len(s) > 1 for s in windows),
    )
    print(
        "Files with no complete 150-start window on their own",
        [k for k in files if {k} not in windows],
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv", type=Path)
    ap.add_argument("pdf", type=Path)
    args = ap.parse_args()
    main(load(args.csv), args.pdf)
