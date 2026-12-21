"""Observe the past of the putative 133b tag time. No future behavior is scored."""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import sys
import json
from math import ceil
import numpy as np
from scipy.io import loadmat
import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import checked, integer, PINS, read, valid


def assign(data):
    a = data["sw133a"]
    b = data["sw133b"]
    linked = []
    for x in filter(valid, a):
        for y in filter(valid, b):
            if x["n"] == y["n"] and all(
                abs(u - v) <= 1000 for u, v in zip(x["word"], y["word"])
            ):
                linked.append((x, y))
    c = Counter(v["line"] for q in linked for v in q)
    return [(x, y) for x, y in linked if c[x["line"]] == c[y["line"]] == 1]


def before(depth, fs, us, spread, smooth=False):
    # An integral onset tick of 1/fs seconds for whole rates. For 12.5
    # the two sample indices change at alternating 40 ms boundaries.
    factor = 2 if fs == 12.5 else 1
    ticks = int(fs * factor)
    lo = (us - spread * 10**6) * ticks // 10**6
    hi = (us + spread * 10**6) * ticks // 10**6
    candidates = np.arange(lo, hi + 1)

    def sample(sec):
        idx = (candidates - sec * ticks) // factor
        length = ceil(0.5 * fs) if smooth else 1
        if idx.min() < length - 1 or idx.max() >= len(depth):
            raise ValueError("Outside data")
        a = depth[idx[:, None] - np.arange(length)]
        if not np.isfinite(a).all() or a.min() < -2 or a.max() > 1500:
            raise ValueError("Invalid depth in pre-arrival window")
        return np.median(a, axis=1)

    rates = (sample(1) - sample(6)) / 5
    return [float(rates.min()), float(rates.max())]


def rate(depth, fs, t, window, smoothed=False):
    try:
        return before(depth, fs, t, window, smoothed)
    except ValueError:
        return None


def run(d):
    book = d / "Shane_Annotations.xlsx"
    data, _ = read(book, "workbook")
    xlsx = openpyxl.load_workbook(
        book, read_only=True, data_only=True, keep_links=False
    )
    sheet = iter(xlsx["AllCodas"].values)
    headers = next(sheet)
    labels = {n: dict(zip(headers, v)) for n, v in enumerate(sheet, 2)}
    xlsx.close()
    tag = d / "tags/sw16_133bprh13.mat"
    checked(book, PINS["workbook"])
    checked(tag, "83efd20d38baf9c3dd0131ffb616bd80c40177200eba8d43f29887a542768cd3")
    mat = loadmat(tag, variable_names=["p", "fs"])
    p = mat["p"].ravel()
    fs = mat["fs"].item()
    assert fs == 12.5
    results = []
    for x, y in assign(data):
        a = labels[x["line"]]
        b = labels[y["line"]]
        assert str(a["Name"]).lower() == "jocasta" and str(b["Name"]).lower() == "jonah"
        t = integer(y["t"])
        results.append(
            dict(
                a=x["line"],
                b=y["line"],
                a_focal=a["Focal"],
                b_focal=b["Focal"],
                a_label=a["Whale"],
                b_label=b["Whale"],
                seconds_b=t / 1e6,
                difference=float(x["t"] - y["t"]),
                count=y["n"],
                opening_us=sum(y["word"][:4]),
                native={r: rate(p, fs, t, r) for r in [0, 2, 10, 30, 60]},
                robust=rate(p, fs, t, 0, True),
                wrong=rate(p, 10, t, 0),
            )
        )
    assert len(results) == 9
    return results


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("directory", type=Path)
    print(json.dumps(run(ap.parse_args().directory), indent=2))
