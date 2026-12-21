#!/usr/bin/env python3
"""Independent circular-shift ranks. Does not import score.py."""

from __future__ import annotations

import argparse
from hashlib import sha256
from math import isfinite, log
from pathlib import Path
import json
import warnings

import numpy as np
import rdata
from scipy.special import expit

PIN = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
PLAN_PIN = "daf4199b55a75bd00069d73f1781147fcb327499ba3c1e3dc4d297bb0070f9bf"
STEP = 600
GAIN = log(1.25)
MILLION = 10**6
COLS = ("depth_first", "fluken", "DW_2h", "UPAS_2h", "TS")
TRAIN = ("241a", "241b", "243a", "244a", "245a", "254a", "255b", "255c", "259a", "259b")
SAME = (("248a", "248b"), ("250a", "250b"))


def nearest_millionth(p):
    n = int(np.clip(np.rint(float(p) * MILLION), 1, MILLION - 1))
    return n / MILLION


def mean_logloss(prob, y):
    p = np.clip(np.asarray(prob, float), 1e-6, 1 - 1e-6)
    y = np.asarray(y, float)
    return float(np.mean(-(y * np.log(p) + (1 - y) * np.log(1 - p))))


def load_tables(path):
    blob = Path(path).read_bytes()
    if sha256(blob).hexdigest() != PIN:
        raise SystemExit("digest")
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message='Missing constructor for R class "POSIX')
        raw = rdata.read_rda(path)
    table = raw["mtab"]
    mask = list(raw["fitBool_baseline"])
    wanted = set(TRAIN)
    for a, b in SAME:
        wanted.update((a, b))
    store = {k: {} for k in wanted}
    use = ["ind", "datetime", "BUZZ_pres", *COLS]
    for ok, rec in zip(mask, table[use].itertuples(index=False, name=None)):
        tag = str(rec[0]).replace("sw19_", "")
        if tag not in wanted:
            continue
        t = int(round(float(rec[1]) * 10))
        store[tag][t] = {
            "ok": bool(ok),
            "buzz": float(rec[2]),
            "depth": float(rec[3]),
            "strokes": float(rec[4]),
            "flags": tuple(float(v) for v in rec[5:]),
        }
    return store


def complete(row):
    return (
        row is not None
        and row["buzz"] in (0.0, 1.0)
        and isfinite(row["depth"])
        and isfinite(row["strokes"])
        and all(isfinite(v) for v in row["flags"])
    )


def history(rec, t):
    now = rec.get(t)
    if now is None or not isfinite(now["depth"]):
        return None
    prev = []
    for i in range(1, 11):
        row = rec.get(t - STEP * i)
        if not complete(row):
            return None
        prev.append(row)
    d0 = now["depth"]
    d1 = prev[0]["depth"]
    return np.array(
        [
            d0,
            d0 - d1,
            d0 - prev[2]["depth"],
            abs(d0 - d1),
            1.0 if d0 >= 50 else 0.0,
            1.0 if d0 >= 200 else 0.0,
            1.0 if d0 >= 600 else 0.0,
            prev[0]["strokes"],
            sum(r["strokes"] for r in prev[:3]) / 3.0,
            prev[0]["buzz"],
            sum(r["buzz"] for r in prev[:3]) / 3.0,
            sum(r["buzz"] for r in prev) / 10.0,
            *prev[0]["flags"],
        ],
        float,
    )


def newton(x, y):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    mu = x.mean(0)
    sd = x.std(0)
    sd[sd == 0] = 1.0
    z = np.column_stack((np.ones(len(x)), (x - mu) / sd))
    pen = np.diag([0.0] + [10.0] * x.shape[1])
    w = np.zeros(z.shape[1])
    for _ in range(60):
        p = expit(z @ w)
        g = z.T @ (p - y) + pen @ w
        if float(np.max(np.abs(g))) < 1e-9:
            break
        h = (z.T * (p * (1 - p))) @ z + pen
        w = w - np.linalg.solve(h, g)
    else:
        raise SystemExit("fit")
    return mu, sd, w


def fit_b(data):
    xs, ys = [], []
    for tag in TRAIN:
        rec = data[tag]
        for t, row in rec.items():
            x = history(rec, t)
            # training uses baseline mask; history() here does not, so check mask separately
            if x is None or not row["ok"] or row["buzz"] not in (0.0, 1.0):
                continue
            past_ok = all(rec[t - STEP * i]["ok"] for i in range(1, 11))
            if not past_ok:
                continue
            xs.append(x)
            ys.append(row["buzz"])
    return newton(xs, ys)


def donor_flags(arec, t, buzz):
    origin = min(arec)
    threshold = t - STEP - STEP
    newest = threshold - (threshold - origin) % STEP
    end = newest + STEP
    if not (t - 2 * STEP < end <= t - STEP):
        return None
    flags = []
    for i in range(0, 10):
        start = newest - STEP * i
        row = arec.get(start)
        flag = buzz.get(start)
        if (
            row is None
            or flag not in (0.0, 1.0)
            or not isfinite(row["depth"])
            or not isfinite(row["strokes"])
            or not all(isfinite(v) for v in row["flags"])
        ):
            return None
        flags.append(int(flag))
    return tuple(flags)


def logit(p):
    p = 1e-6 if p < 1e-6 else (1 - 1e-6 if p > 1 - 1e-6 else p)
    return log(p / (1 - p))


def eligible_b(data, recip):
    rec = data[recip]
    rows = []
    mu, sd, w = eligible_b.model
    for t in sorted(rec):
        row = rec[t]
        if row["buzz"] not in (0.0, 1.0) or not isfinite(row["depth"]):
            continue
        x = history(rec, t)
        if x is None:
            continue
        eta = float(w[0] + ((x - mu) / sd) @ w[1:])
        rows.append((t, int(row["buzz"]), nearest_millionth(float(expit(eta)))))
    return rows


def save_of(b_rows, arec, buzz):
    ys, pb, pr = [], [], []
    for t, y, p_b in b_rows:
        flags = donor_flags(arec, t, buzz)
        if flags is None:
            continue
        z1 = flags[0] - sum(flags) / 10.0
        p_r = nearest_millionth(float(expit(logit(p_b) + GAIN * z1)))
        ys.append(y)
        pb.append(p_b)
        pr.append(p_r)
    if len(ys) < 30:
        return None, len(ys)
    return mean_logloss(pb, ys) - mean_logloss(pr, ys), len(ys)


def overlap_starts(arec, brec):
    span_lo = max(min(arec), min(brec))
    span_hi = min(max(arec) + STEP, max(brec) + STEP)
    return [t for t in sorted(arec) if t < span_hi and t + STEP > span_lo]


def shift_buzz(arec, times, k):
    flags = [arec[t]["buzz"] for t in times]
    n = len(flags)
    k %= n
    rot = flags[-k:] + flags[:-k] if k else flags
    out = {t: arec[t]["buzz"] for t in arec}
    for t, flag in zip(times, rot):
        out[t] = flag
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rdata")
    ap.add_argument("--plan", required=True)
    ap.add_argument("--score", required=True)
    args = ap.parse_args()
    if sha256(Path(args.plan).read_bytes()).hexdigest() != PLAN_PIN:
        raise SystemExit("plan")
    scored = json.loads(Path(args.score).read_text())
    data = load_tables(args.rdata)
    eligible_b.model = fit_b(data)
    mismatches = []
    for a, b in SAME:
        dep = a[:3]
        for donor, recip in ((a, b), (b, a)):
            key = f"{donor}->{recip}"
            arec, brec = data[donor], data[recip]
            b_rows = eligible_b(data, recip)
            observed, n = save_of(b_rows, arec, {t: arec[t]["buzz"] for t in arec})
            exp = scored["primary"][dep][key]
            if n != exp["n"] or abs(observed - exp["save_r"]) > 5e-12:
                mismatches.append((key, "observed", n, observed, exp["n"], exp["save_r"]))
            times = overlap_starts(arec, brec)
            beat = usable = 0
            for k in range(1, len(times)):
                buzz = shift_buzz(arec, times, k)
                sav, nn = save_of(b_rows, arec, buzz)
                if sav is None:
                    continue
                usable += 1
                if sav >= observed - 1e-15:
                    beat += 1
            got = scored["shifts"][dep][key]
            if usable != got["usable"] or beat != got["beat_or_tie"]:
                mismatches.append((key, "shift", usable, beat, got["usable"], got["beat_or_tie"]))
            print(key, "n", n, "save", observed, "usable", usable, "beat", beat)
    if mismatches:
        print("MISMATCH")
        for row in mismatches:
            print(row)
        raise SystemExit(1)
    print("independent shift ranks matched")


if __name__ == "__main__":
    main()
