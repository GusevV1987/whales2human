"""Summarize matched waveforms and compare the pilot to the recorded depth."""

from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import csv
import json
from statistics import median

DIGEST = "22f04b539e1893a3b89b76659b06a6c75010772a5b972e26b150d0a210bd98c9"


def pressure(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("NOAA drift 4 OpenTag revision")
    with path.open() as f:
        data = [
            (row["File_Name"], row["DateTime_UTC"], float(row["Depth_m"]))
            for row in csv.DictReader(f)
            if "2018-08-10 04:29:00" <= row["DateTime_UTC"] < "2018-08-10 04:37:00"
        ]
    vals = [r[2] for r in data]
    assert len(vals) == 96 and len({r[0] for r in data}) == 1
    assert all(x[1] < y[1] for x, y in zip(data, data[1:]))
    print(len(vals), "depth min / median / max", min(vals), median(vals), max(vals))


def describe(path):
    pulses = json.loads(path.read_text())
    assert len(pulses) == 17
    for k in ("mirror", "wrong", "before", "offset"):
        all_hits = [r[k]["bounded"] for r in pulses if r[k]["bounded"]]
        passed = [r for r in all_hits if r["score"] >= 0.50]
        print(k, len(passed), "passed, top score", max(d["score"] for d in all_hits))
        if k == "mirror":
            for hit in passed:
                print(
                    "lags (ms)",
                    [hit[j] / 96 for j in ("p", "q", "e")],
                    "relative RMS",
                    hit["power0"],
                    hit["power1"],
                )
                print(
                    "h bounds (m)",
                    hit["hmin"],
                    hit["hmax"],
                    "10 m upper",
                    hit["hmax"] * 10 / 9.1,
                )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("pilot", type=Path)
    p.add_argument("ot", type=Path)
    a = p.parse_args()
    describe(a.pilot)
    pressure(a.ot)
