#!/usr/bin/env python3
"""Independent replay of the same-wearer recency calibration. Does not import score.py."""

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
PAIRS = (("241a", "241b"), ("244a", "245a"), ("255b", "255c"), ("259a", "259b"))
SAME = (("248a", "248b"), ("250a", "250b"))


def nearest_millionth(p):
    x = float(p) * MILLION
    whole = int(np.floor(x))
    frac = x - whole
    if frac > 0.5:
        n = whole + 1
    elif frac < 0.5:
        n = whole
    else:
        n = whole if whole % 2 == 0 else whole + 1
    n = 1 if n < 1 else (MILLION - 1 if n > MILLION - 1 else n)
    return n / MILLION


def mean_logloss(prob, y):
    total = 0.0
    for p, yi in zip(prob, y):
        p = 1e-6 if p < 1e-6 else (1 - 1e-6 if p > 1 - 1e-6 else p)
        total += -(yi * log(p) + (1 - yi) * log(1 - p))
    return total / len(prob)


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
    for a, b in PAIRS + SAME:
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


def history(rec, t, need_mask):
    now = rec.get(t)
    if now is None or not isfinite(now["depth"]):
        return None
    if need_mask and not now["ok"]:
        return None
    prev = []
    for i in range(1, 11):
        row = rec.get(t - STEP * i)
        if not complete(row):
            return None
        if need_mask and not row["ok"]:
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


def donor_window(arec, t, need_mask):
    chosen = None
    for start in arec:
        end = start + STEP
        if t - 2 * STEP < end <= t - STEP:
            if chosen is None or end > chosen:
                chosen = end
    if chosen is None:
        return None
    newest = chosen - STEP
    rows = []
    for i in range(9, -1, -1):
        row = arec.get(newest - STEP * i)
        if not complete(row):
            return None
        if need_mask and not row["ok"]:
            return None
        rows.append(row)
    flags = tuple(int(r["buzz"]) for r in reversed(rows))
    ctx = np.array(
        [
            sum(flags) / 10.0,
            rows[-1]["depth"],
            rows[-1]["depth"] - rows[0]["depth"],
            sum(r["strokes"] for r in rows) / 10.0,
        ],
        float,
    )
    return flags, ctx, chosen


def newton(x, y, offset=None):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    mu = x.mean(0)
    sd = x.std(0)
    sd[sd == 0] = 1.0
    z = np.column_stack((np.ones(len(x)), (x - mu) / sd))
    pen = np.diag([0.0] + [10.0] * x.shape[1])
    w = np.zeros(z.shape[1])
    base = np.zeros(len(x)) if offset is None else np.asarray(offset, float)
    g = np.zeros_like(w)
    for _ in range(60):
        p = expit(base + z @ w)
        g = z.T @ (p - y) + pen @ w
        if float(np.max(np.abs(g))) < 1e-9:
            break
        h = (z.T * (p * (1 - p))) @ z + pen
        w = w - np.linalg.solve(h, g)
    else:
        raise SystemExit("fit")
    return mu, sd, w


def eta_of(mu, sd, w, x):
    return float(w[0] + ((np.asarray(x, float) - mu) / sd) @ w[1:])


def fit_b(data):
    xs, ys = [], []
    for tag in TRAIN:
        rec = data[tag]
        for t, row in rec.items():
            x = history(rec, t, True)
            if x is not None and row["ok"] and row["buzz"] in (0.0, 1.0):
                xs.append(x)
                ys.append(row["buzz"])
    mu, sd, w = newton(xs, ys)
    return mu, sd, w, len(xs), int(sum(ys))


def fit_shared(data, bfit):
    mu_b, sd_b, w_b = bfit[:3]
    xs, ys, off = [], [], []
    for a, b in PAIRS:
        for recip, donor in ((a, b), (b, a)):
            rec, arec = data[recip], data[donor]
            for t, row in rec.items():
                x = history(rec, t, True)
                win = donor_window(arec, t, True)
                if x is None or win is None or not row["ok"] or row["buzz"] not in (0.0, 1.0):
                    continue
                flags, ctx, _ = win
                xs.append(np.concatenate([ctx, [abs(ctx[1] - x[0])]]))
                ys.append(row["buzz"])
                off.append(eta_of(mu_b, sd_b, w_b, x))
    mu, sd, w = newton(xs, ys, offset=off)
    return mu, sd, w, len(xs), int(sum(ys))


def logit(p):
    p = 1e-6 if p < 1e-6 else (1 - 1e-6 if p > 1 - 1e-6 else p)
    return log(p / (1 - p))


def score_direction(data, bfit, sfit, donor, recip, need_mask):
    rec, arec = data[recip], data[donor]
    mu_b, sd_b, w_b = bfit[:3]
    mu_s, sd_s, w_s = sfit[:3]
    ys, pb, pr, ps, psr, vary = [], [], [], [], [], 0
    persist = lag = 0
    n = 0
    for t in sorted(rec):
        row = rec[t]
        if row["buzz"] not in (0.0, 1.0) or not isfinite(row["depth"]):
            continue
        if need_mask and not row["ok"]:
            continue
        x = history(rec, t, need_mask)
        win = donor_window(arec, t, False)
        if x is None or win is None:
            continue
        flags, ctx, end = win
        if not (t - 2 * STEP < end <= t - STEP):
            raise SystemExit("lag")
        eta_b = eta_of(mu_b, sd_b, w_b, x)
        xs = np.concatenate([ctx, [abs(ctx[1] - x[0])]])
        eta_s = eta_b + eta_of(mu_s, sd_s, w_s, xs)
        z1 = flags[0] - (sum(flags) / 10.0)
        p_b = nearest_millionth(float(expit(eta_b)))
        p_s = nearest_millionth(float(expit(eta_s)))
        p_r = nearest_millionth(float(expit(logit(p_b) + GAIN * z1)))
        p_sr = nearest_millionth(float(expit(logit(p_s) + GAIN * z1)))
        y = int(row["buzz"])
        ys.append(y)
        pb.append(p_b)
        pr.append(p_r)
        ps.append(p_s)
        psr.append(p_sr)
        vary += int(len(set(flags)) > 1)
        persist += int(int(rec[t - STEP]["buzz"]) != y)
        lag += int(flags[0] != y)
        n += 1
    if n == 0:
        return {"n": 0, "starts": 0, "vary": 0}
    log_b = mean_logloss(pb, ys)
    log_r = mean_logloss(pr, ys)
    return {
        "n": n,
        "starts": int(sum(ys)),
        "vary": vary,
        "persist_err": persist,
        "lagcopy_err": lag,
        "log_b": log_b,
        "log_r": log_r,
        "log_s": mean_logloss(ps, ys),
        "log_sr": mean_logloss(psr, ys),
        "save_r": log_b - log_r,
        "support": n >= 30 and sum(ys) >= 5 and n - sum(ys) >= 5 and vary >= 10,
    }


def close(a, b, tol=1e-12):
    return abs(float(a) - float(b)) <= tol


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
    bfit = fit_b(data)
    sfit = fit_shared(data, bfit)
    if bfit[3] != scored["train_b"]["n"] or bfit[4] != scored["train_b"]["starts"]:
        raise SystemExit(("train_b", bfit[3:], scored["train_b"]))
    if sfit[3] != scored["train_shared"]["n"] or sfit[4] != scored["train_shared"]["starts"]:
        raise SystemExit(("train_shared", sfit[3:], scored["train_shared"]))
    mismatches = []
    dep_saves = {}
    for a, b in SAME:
        dep = a[:3]
        saves = []
        for donor, recip in ((a, b), (b, a)):
            key = f"{donor}->{recip}"
            got = score_direction(data, bfit, sfit, donor, recip, False)
            exp = scored["primary"][dep][key]
            for field in ("n", "starts", "vary", "persist_err", "lagcopy_err"):
                if got[field] != exp[field]:
                    mismatches.append((key, field, got[field], exp[field]))
            for field, src in (
                ("log_b", exp["p_b"]["log"]),
                ("log_r", exp["p_r"]["log"]),
                ("log_s", exp["p_s"]["log"]),
                ("log_sr", exp["p_sr"]["log"]),
                ("save_r", exp["save_r"]),
            ):
                if not close(got[field], src, 5e-12):
                    mismatches.append((key, field, got[field], src))
            saves.append(got["save_r"])
            sens = score_direction(data, bfit, sfit, donor, recip, True)
            sexp = scored["mask_sensitivity"][dep][key]
            if sens["n"] != sexp["n"]:
                mismatches.append((key, "mask_n", sens["n"], sexp["n"]))
            if sens["n"] and not close(sens["save_r"], sexp["save_r"], 5e-12):
                mismatches.append((key, "mask_save", sens["save_r"], sexp["save_r"]))
        dep_saves[dep] = sum(saves) / 2.0
        if not close(dep_saves[dep], scored["deployment_save_r"][dep], 5e-12):
            mismatches.append((dep, "dep_save", dep_saves[dep], scored["deployment_save_r"][dep]))
    carries = all(dep_saves[d] > 0 for d in ("248", "250"))
    if carries != scored["carries_same_animal_information"]:
        mismatches.append(("carries", carries, scored["carries_same_animal_information"]))
    if mismatches:
        print("MISMATCH", len(mismatches))
        for row in mismatches:
            print(row)
        raise SystemExit(1)
    print("independent replay matched primary and mask tables")
    print("deployment_save_r", dep_saves)
    print("carries", carries)


if __name__ == "__main__":
    main()
