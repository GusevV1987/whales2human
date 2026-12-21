"""Compare call fingerprints and time bases without choosing a clock by behavior."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from itertools import combinations
from statistics import median
from pathlib import Path
import csv
import hashlib
import json
import re
from math import floor
import openpyxl
import numpy as np
from scipy.io import loadmat, whosmat

PINS = {
    "dialogue": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "workbook": "88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d",
    "retag": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}


def checked(path, pin):
    if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError("Input digest mismatch")


def integer(x):
    return int(
        (Decimal(str(x)) * 1000000).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    )


def read(path, source):
    checked(path, PINS[source])
    if source == "workbook":
        book = openpyxl.load_workbook(
            path, data_only=True, read_only=True, keep_links=False
        )
        rows = iter(book["AllCodas"].values)
        columns = next(rows)
        data = [dict(zip(columns, r)) for r in rows]
        book.close()
    else:
        with path.open(encoding="utf-8-sig") as f:
            data = list(csv.DictReader(f))
    result = defaultdict(list)
    skip = Counter()
    for i, r in enumerate(data, 2):
        rec = str(r.get("REC"))
        if not rec.startswith("sw") or r.get("TsTo") in (None, ""):
            skip["invalid_including_blanks"] += 1
            continue
        n = int(float(r["nClicks"]))
        try:
            word = tuple(integer(r["ICI" + str(j)]) for j in range(1, n))
            if n <= 0:
                raise ValueError
        except (KeyError, ValueError, ArithmeticError):
            word = None
            skip["incomplete_or_truncated"] += 1
        result[rec[:6]].append(
            dict(
                line=i,
                rec=rec,
                word=word,
                n=n,
                t=Decimal(str(r["TsTo"])),
                clock=str(r.get("TagOnTime")),
                name=str(r.get("Name")),
            )
        )
    return result, dict(skip)


def grouped(rows):
    buckets = defaultdict(list)
    for r in rows:
        if r["word"] is not None:
            buckets[(r["rec"], r["n"], r["word"])].append(r)
    return buckets


def linked(a, b):
    x, y = grouped(a), grouped(b)
    common = x.keys() & y.keys()
    ids = [k for k in sorted(common) if len(x[k]) == len(y[k]) == 1]
    pairs = [(x[k][0], y[k][0]) for k in ids]
    differences = [u["t"] - v["t"] for u, v in pairs]
    rounded = Counter(
        str(t.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)) for t in differences
    )
    return dict(
        left=len(a),
        right=len(b),
        matched=len(pairs),
        ambiguous_left=sum(len(x[k]) for k in common if k not in ids),
        ambiguous_right=sum(len(y[k]) for k in common if k not in ids),
        unmatched_left=len(a) - sum(len(x[k]) for k in common),
        unmatched_right=len(b) - sum(len(y[k]) for k in common),
        lo=str(min(differences, default="")),
        hi=str(max(differences, default="")),
        at_ms=rounded,
    ), pairs


def valid(r):
    return (
        r["word"] is not None
        and r["n"] >= 5
        and all(15000 <= x <= 600000 for x in r["word"])
    )


def cross(a, b, tol, reverse=False):
    choices = []
    count = Counter()
    for x in filter(valid, a):
        for y in filter(valid, b):
            if x["n"] != y["n"]:
                continue
            if (
                max(
                    abs(p - q)
                    for p, q in zip(
                        x["word"], y["word"][::-1] if reverse else y["word"]
                    )
                )
                <= tol
            ):
                choices.append((x, y))
                count[x["line"]] += 1
                count[y["line"]] += 1
    keep = [(x, y) for x, y in choices if count[x["line"]] == count[y["line"]] == 1]
    delta = [float(x["t"] - y["t"]) for x, y in keep]
    u = [float(x["t"]) for x, y in keep]
    v = [float(y["t"]) for x, y in keep]
    na = len({x["rec"] for x, y in keep})
    nb = len({y["rec"] for x, y in keep})
    span = min(max(u) - min(u), max(v) - min(v)) if u else 0
    return dict(
        raw=len(choices),
        mutual=len(keep),
        recordings=[na, nb],
        span=span,
        support=len(keep) >= 5 and na >= 2 and nb >= 2 and span >= 120,
        median=median(delta) if delta else None,
        within1=sum(abs(q) <= 1 for q in delta),
        lo=min(delta, default=None),
        hi=max(delta, default=None),
    )


def pressure(p, fs, rows):
    onsets = [float(r["t"]) for r in rows]
    at = [floor(r * fs) for r in onsets]
    depths = [p[t] for t in at if 0 <= t < len(p) and np.isfinite(p[t])]
    out = dict(
        n=len(rows), range=[min(onsets), max(onsets)], unscorable=len(at) - len(depths)
    )
    for m in [10, 20, 30]:
        where = np.flatnonzero(p > m)
        if not len(where):
            continue
        end = int(where[-1]) / fs
        out[str(m)] = dict(
            last=end,
            after=sum(v > end for v in onsets),
            deep=sum(int(v > m) for v in depths),
        )
    return out


def check(path, files):
    data = {}
    out = {"read": {}, "linked": {}, "cross": {}, "sensors": {}, "indices": {}}
    for k, p in files.items():
        data[k], skips = read(p, k)
        out["read"][k] = dict(
            tags=len(data[k]), rows=sum(map(len, data[k].values())), skips=skips
        )
        out["indices"][k] = {}
        for tag, v in data[k].items():
            residual = [
                float(r["t"]) - int(r["rec"].rsplit("_", 1)[1])
                for r in v
                if re.search(r"_\d+$", r["rec"])
            ]
            out["indices"][k][tag] = dict(
                n=len(v),
                in_file=[
                    min(residual, default=None),
                    median(residual) if residual else None,
                    max(residual, default=None),
                ],
            )
    for a, b in combinations(data, 2):
        bytag = out["linked"][a + "-" + b] = {}
        for tag in sorted(data[a].keys() & data[b].keys()):
            bytag[tag], _ = linked(data[a][tag], data[b][tag])
    out["workbook_tag_clock"] = {
        tag: dict(
            clock=Counter(r["clock"] for r in records),
            name=Counter(r["name"] for r in records),
        )
        for tag, records in data["workbook"].items()
    }
    for key, table in data.items():
        pairs = out["cross"][key] = {}
        for a, b in combinations(sorted(table), 2):
            if a[:5] != b[:5]:
                continue
            checks = pairs[a + "-" + b] = {}
            for tol in [500, 1000, 2000]:
                checks[str(tol)] = {
                    label: cross(table[a], table[b], tol, rev)
                    for label, rev in [("normal", False), ("reverse", True)]
                }
    with (path / "tag-list.tsv").open() as f:
        for row in csv.DictReader(f, delimiter="\t"):
            name = row["name"]
            p = path / "tags" / name
            checked(p, row["sha256"])
            fields = [q[0] for q in whosmat(p)]
            mat = loadmat(p, variable_names=["fs", "p"])
            fs = float(mat["fs"].item())
            depth = mat["p"].ravel()
            entry = out["sensors"][name] = dict(
                fs=fs, samples=len(depth), span=len(depth) / fs, field_names=fields
            )
            tag = "sw" + name[5:9]
            if tag in ("sw133a", "sw133b", "sw134a"):
                entry["tables"] = {
                    k: pressure(depth, fs, t[tag]) for k, t in data.items() if tag in t
                }
                if tag == "sw133a":
                    entry["tail_median"] = float(np.nanmedian(depth[int(23800 * fs) :]))
    return out


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("dialogue", type=Path)
    p.add_argument("retag", type=Path)
    c = p.parse_args()
    print(
        json.dumps(
            check(
                c.folder,
                dict(
                    dialogue=c.dialogue,
                    workbook=c.folder / "Shane_Annotations.xlsx",
                    retag=c.retag,
                ),
            ),
            indent=2,
        )
    )
