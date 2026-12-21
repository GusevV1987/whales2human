#!/usr/bin/env python3
"""Portable 5I replay of the Norway paired movement-uncertainty plan."""

from __future__ import annotations
import argparse
import json
import warnings
from collections import Counter, defaultdict
from hashlib import sha256
from math import isfinite, log, pi
from pathlib import Path
import numpy as np
import rdata

PIN = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
M, RIDGE = 600, 5.0
PAIRS = {1: ("241a", "241b"), 3: ("244a", "245a"), 8: ("255b", "255c"), 9: ("259a", "259b")}


def finite(*xs):
    return all(isfinite(float(x)) for x in xs)


def load(path: Path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("hash mismatch")
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message='Missing constructor for R class "POSIX')
        raw = rdata.read_rda(path)
    frame, mask = raw["mtab"], raw["fitBool_baseline"]
    if frame.shape != (17710, 21) or len(mask) != len(frame) or np.ma.is_masked(mask):
        raise ValueError("unexpected release")
    out = {}
    for short in [t for p in PAIRS.values() for t in p]:
        sel = frame.ind.eq("sw19_" + short).to_numpy()
        sub = frame.loc[
            sel, ["datetime", "BUZZ_pres", "depth_first", "fluken", "DW_2h", "UPAS_2h", "TS"]
        ]
        order = np.argsort(sub.datetime.to_numpy())
        t = np.round(10 * sub.datetime.to_numpy()[order]).astype(np.int64)
        if len(t) != len(set(t.tolist())) or set(np.diff(t).tolist()) != {M}:
            raise ValueError(("clock", short))

        def g(c):
            return sub[c].to_numpy()[order].astype(float)

        out[short] = dict(
            t=t,
            base=np.asarray(mask[sel], bool)[order],
            buzz=g("BUZZ_pres"),
            depth=g("depth_first"),
            strokes=g("fluken"),
            dw=g("DW_2h"),
            upas=g("UPAS_2h"),
            ts=g("TS"),
            index={int(v): i for i, v in enumerate(t)},
        )
    return out


def b_ok(b, i):
    if (
        i < 10
        or i + 1 >= len(b["t"])
        or (not b["base"][i])
        or (not finite(b["depth"][i], b["depth"][i + 1]))
    ):
        return False
    for k in range(1, 11):
        j = i - k
        if (
            (not b["base"][j])
            or b["buzz"][j] not in (0.0, 1.0)
            or (not finite(b["depth"][j], b["strokes"][j], b["dw"][j], b["upas"][j], b["ts"][j]))
        ):
            return False
    return finite(b["depth"][i - 1], b["depth"][i - 2])


def a_window(a, t):
    right = int(np.searchsorted(a["t"], t - 1200, side="right") - 1)
    if right < 0:
        return None
    latest = int(a["t"][right])
    if not (t - 1800 < latest <= t - 1200):
        return None
    rows = []
    for s in [latest - M * k for k in range(10)] + [latest - 10 * M]:
        i = a["index"].get(s)
        if (
            i is None
            or (not a["base"][i])
            or a["buzz"][i] not in (0.0, 1.0)
            or (not finite(a["depth"][i], a["strokes"][i]))
        ):
            return None
        rows.append(i)
    return rows


def changes(a, rows):
    last, seq = a["buzz"][rows[10]], []
    for i in reversed(rows[:10]):
        seq.append(1.0 if a["buzz"][i] != last else 0.0)
        last = a["buzz"][i]
    return np.array(list(reversed(seq)), float)


def features(b, i, a, rows, ch):
    last = b["depth"][i] - b["depth"][i - 1]
    xm = np.array(
        [
            b["depth"][i],
            last,
            abs(last),
            b["depth"][i] - b["depth"][i - 3],
            b["strokes"][i - 1],
            float(np.mean(b["strokes"][i - 3 : i])),
            b["buzz"][i - 1],
            float(np.mean(b["buzz"][i - 10 : i])),
            b["dw"][i - 1],
            b["upas"][i - 1],
            b["ts"][i - 1],
            a["depth"][rows[0]],
            a["depth"][rows[0]] - a["depth"][rows[9]],
            abs(a["depth"][rows[0]] - b["depth"][i]),
            float(np.mean([a["buzz"][j] for j in rows[:10]])),
            float(np.mean(ch)),
            float(np.mean([a["strokes"][j] for j in rows[:10]])),
        ],
        float,
    )
    xv = np.array(
        [
            abs(last),
            b["depth"][i],
            b["strokes"][i - 1],
            float(np.sum(ch)),
            float(np.mean([a["buzz"][j] for j in rows[:10]])),
            abs(a["depth"][rows[0]] - b["depth"][i]),
        ],
        float,
    )
    return dict(
        y=float(b["depth"][i + 1] - b["depth"][i]),
        x_mean=xm,
        x_motion=xm[:11],
        x_depth=np.concatenate([xm[:11], xm[11:14]]),
        x_var=xv,
        z1=float(ch[0] - np.mean(ch)),
        change_count=float(np.sum(ch)),
        last_abs=abs(last),
        last_buzz=float(b["buzz"][i - 1]),
        persist=float(last),
        a_idx=np.array(rows[:10], int),
    )


def collect(data, lag=0):
    rows, flow = [], {}
    for exp, (ta, tb) in PAIRS.items():
        for recip, donor in ((ta, tb), (tb, ta)):
            b, a, c = data[recip], data[donor], Counter()
            for i, t in enumerate(b["t"]):
                c["minutes"] += 1
                if not b_ok(b, i):
                    c["drop_b"] += 1
                    continue
                win = a_window(a, int(t) - lag)
                if win is None:
                    c["drop_a"] += 1
                    continue
                feat = features(b, i, a, win, changes(a, win))
                feat.update(exp=exp, recip=recip, donor=donor)
                rows.append(feat)
                c["kept"] += 1
            flow[f"{exp}:{recip}"] = dict(c)
    return rows, flow


def ridge(x, y, penalty=RIDGE):
    x, y = np.asarray(x, float), np.asarray(y, float)
    center, scale = x.mean(0), x.std(0)
    scale[scale == 0] = 1.0
    z = (x - center) / scale
    d = np.column_stack([np.ones(len(z)), z])
    beta = np.linalg.solve(d.T @ d + np.diag([0.0] + [penalty] * z.shape[1]), d.T @ y)
    return dict(center=center, scale=scale, beta=beta)


def check_ridge():
    rng = np.random.default_rng(5)
    x = rng.normal(size=(40, 3))
    y = 1.5 + x @ np.array([0.4, -0.2, 0.1]) + rng.normal(scale=0.3, size=40)
    model = ridge(x, y, 5.0)
    z = (x - model["center"]) / model["scale"]
    d = np.column_stack([np.ones(len(z)), z])
    grad = d.T @ (d @ model["beta"] - y) + np.array([0.0, 5.0, 5.0, 5.0]) * model["beta"]
    if float(np.max(np.abs(grad))) > 1e-8:
        raise AssertionError(("ridge gradient", grad))
    beta10 = np.linalg.solve(d.T @ d + np.diag([0.0, 10.0, 10.0, 10.0]), d.T @ y)
    if float(np.max(np.abs(d.T @ (d @ beta10 - y) + np.array([0.0, 5.0, 5.0, 5.0]) * beta10))) < 1e-6:
        raise AssertionError("10I accidentally satisfied 5I stationarity")


def predict(model, x):
    z = (np.asarray(x, float) - model["center"]) / model["scale"]
    return model["beta"][0] + z @ model["beta"][1:]


def nll(resid, scale):
    s = np.maximum(scale, 1e-6)
    return 0.5 * (log(2 * pi) + 2 * np.log(s) + (resid / s) ** 2)


def fit_scale(x, resid):
    return ridge(x, np.log(np.asarray(resid, float) ** 2 + 1.0))


def scale_of(model, x):
    return np.sqrt(np.maximum(np.exp(predict(model, x)) - 1.0, 1e-6))


def stack(rows, key):
    return np.vstack([r[key] for r in rows])


def v_saving(train, test, mean_key="x_mean", var_slice=None, extra_z=True):
    m0 = ridge(stack(train, mean_key), [r["y"] for r in train])
    r_tr = np.array([r["y"] for r in train]) - predict(m0, stack(train, mean_key))
    xtr = stack(train, "x_var") if var_slice is None else stack(train, "x_var")[:, var_slice]
    xte = stack(test, "x_var") if var_slice is None else stack(test, "x_var")[:, var_slice]
    v0 = fit_scale(xtr, r_tr)
    resid = np.array([r["y"] for r in test]) - predict(m0, stack(test, mean_key))
    nv0 = nll(resid, scale_of(v0, xte))
    if not extra_z:
        return nv0, None, None, resid, m0, v0
    v1 = fit_scale(np.column_stack([xtr, [r["z1"] for r in train]]), r_tr)
    nv1 = nll(resid, scale_of(v1, np.column_stack([xte, [r["z1"] for r in test]])))
    return nv0, nv1, v1, resid, m0, v0


def evaluate(rows):
    by_exp = {e: [r for r in rows if r["exp"] == e] for e in PAIRS}
    out = {"experiments": {}, "support": True, "reasons": []}
    n0, n1, slopes, pvar, mn, dn = [], [], [], [], [], []
    already, second = {"quiet_travel": [], "no_last_buzz": []}, {}
    for held in PAIRS:
        train, test = [r for r in rows if r["exp"] != held], by_exp[held]
        nv0, nv1, v1, resid, m0, v0 = v_saving(train, test)
        recips, zvar, sd = (
            {r["recip"] for r in test},
            sum(r["z1"] != 0 for r in test),
            float(np.std(resid)),
        )
        ok = len(test) >= 30 and recips == set(PAIRS[held]) and zvar >= 10 and sd > 1.0
        if not ok:
            out["support"] = False
            out["reasons"].append(dict(exp=held, n=len(test), roles=sorted(recips), zvar=zvar, sd=sd))
        n_m = v_saving(train, test, "x_motion", slice(0, 3), extra_z=False)[0]
        n_d = v_saving(train, test, "x_depth", extra_z=False)[0]
        pers = np.array([r["y"] - r["persist"] for r in test])
        med = float(np.median([r["last_abs"] for r in train]))
        quiet = [k for k, r in enumerate(test) if r["last_abs"] <= med]
        nobuzz = [k for k, r in enumerate(test) if r["last_buzz"] == 0]
        buckets = defaultdict(lambda: {"pos": [], "neg": []})
        for r, e in zip(test, np.abs(resid)):
            (
                buckets[int(r["change_count"])]["pos"]
                if r["z1"] > 0
                else buckets[int(r["change_count"])]["neg"]
            ).append(float(e))
        diffs = [
            float(np.median(g["pos"]) - np.median(g["neg"]))
            for g in buckets.values()
            if len(g["pos"]) >= 5 and len(g["neg"]) >= 5
        ]
        second[held] = dict(
            n_strata=len(diffs), median_diff=float(np.median(diffs)) if diffs else None
        )
        sav_q = float(np.mean(nv0[quiet] - nv1[quiet])) if quiet else None
        sav_b = float(np.mean(nv0[nobuzz] - nv1[nobuzz])) if nobuzz else None
        already["quiet_travel"].append(sav_q)
        already["no_last_buzz"].append(sav_b)
        rec = dict(
            n=len(test),
            roles=sorted(recips),
            z1_nonzero=int(zvar),
            m0_resid_sd=sd,
            nll_v0=float(np.mean(nv0)),
            nll_v1=float(np.mean(nv1)),
            saving=float(np.mean(nv0 - nv1)),
            slope_z1=float(v1["beta"][-1]),
            persist_var=float(np.var(pers)),
            motion_nll=float(np.mean(n_m)),
            depth_nll=float(np.mean(n_d)),
            quiet_saving=sav_q,
            nobuzz_saving=sav_b,
            supported=ok,
        )
        out["experiments"][held] = rec
        n0.append(rec["nll_v0"])
        n1.append(rec["nll_v1"])
        slopes.append(rec["slope_z1"])
        pvar.append(rec["persist_var"])
        mn.append(rec["motion_nll"])
        dn.append(rec["depth_nll"])
    out.update(
        equal_nll_v0=float(np.mean(n0)), equal_nll_v1=float(np.mean(n1)), slopes=slopes, second=second
    )
    out["equal_saving"] = out["equal_nll_v0"] - out["equal_nll_v1"]
    out["already"] = {k: [x for x in v if x is not None] for k, v in already.items()}
    out["comparisons"] = dict(
        persist_var=float(np.mean(pvar)), motion_nll=float(np.mean(mn)), depth_nll=float(np.mean(dn))
    )
    return out


def rotated(buzz, off):
    bz = buzz[(np.arange(len(buzz)) + off) % len(buzz)]
    ch = np.zeros(len(buzz), float)
    ch[1:] = (bz[1:] != bz[:-1]).astype(float)
    return ch


def score_shifts(rows, data):
    by_exp = {e: [r for r in rows if r["exp"] == e] for e in PAIRS}
    out = {}
    for held in PAIRS:
        train, test = [r for r in rows if r["exp"] != held], by_exp[held]
        nv0, nv1, v1, resid, m0, v0 = v_saving(train, test)
        true_saving = float(np.mean(nv0 - nv1))
        donors = sorted({r["donor"] for r in test})
        idx = {d: np.vstack([r["a_idx"] for r in test if r["donor"] == d]) for d in donors}
        donor_of = np.array([r["donor"] for r in test])
        n_usable = beat = 0
        lo = hi = None
        for off in range(10, min(len(data[d]["t"]) for d in donors) - 9):
            z1s, counts = np.empty(len(test)), np.empty(len(test))
            for d in donors:
                picked = rotated(data[d]["buzz"], off)[idx[d]]
                mask = donor_of == d
                z1s[mask], counts[mask] = picked[:, 0] - picked.mean(1), picked.sum(1)
            if int(np.sum(z1s != 0)) < 10:
                continue
            xvar = stack(test, "x_var").copy()
            xvar[:, 3] = counts
            sav = float(
                np.mean(
                    nll(resid, scale_of(v0, xvar))
                    - nll(resid, scale_of(v1, np.column_stack([xvar, z1s])))
                )
            )
            n_usable += 1
            beat += int(sav >= true_saving)
            lo, hi = (sav if lo is None else min(lo, sav)), (sav if hi is None else max(hi, sav))
        out[held] = dict(
            n_usable=n_usable,
            true_saving=true_saving,
            beat_or_tie=beat,
            upper_fraction=((1 + beat) / (1 + n_usable) if n_usable else None),
            shift_saving_span=[lo, hi] if n_usable else None,
        )
    return out


def decide(results):
    if not results["support"]:
        return "inadequate support"
    per = results["experiments"]
    if (
        results["equal_saving"] < 0.01
        or any(per[e]["saving"] <= 0 for e in PAIRS)
        or any(s >= 0 for s in results["slopes"])
    ):
        return "negative result"
    shifts = results.get("shifts_scored") or {}
    if any(
        (shifts[e]["n_usable"] < 20)
        or (shifts[e]["upper_fraction"] is None)
        or (shifts[e]["upper_fraction"] > 0.05)
        for e in PAIRS
    ):
        return "negative result"
    quiet = results["already"]["quiet_travel"]
    return "gain already underway" if quiet and float(np.mean(quiet)) <= 0 else "one-table lead only"


def planted():
    rng = np.random.default_rng(160)
    n, z1, x = 400, None, None
    z1 = rng.choice([-0.4, 0.6], size=n)
    x = rng.normal(size=(n, 3))
    y = x[:, 0] + rng.normal(scale=np.where(z1 > 0, 1.0, 3.0))
    r = y - predict(ridge(x, y), x)
    ones = np.ones((n, 1))
    v0, v1 = fit_scale(ones, r), fit_scale(np.column_stack([ones, z1]), r)
    s0 = scale_of(v0, ones)
    gain_i = float(np.mean(nll(r, s0) - nll(r, scale_of(v1, np.column_stack([ones, z1])))))
    y2 = x[:, 0] + 4.0 * (z1 > 0) + rng.normal(size=n)
    r2 = y2 - predict(ridge(x, y2), x)
    slope_ii = float(fit_scale(np.column_stack([ones, z1]), r2)["beta"][-1])
    z_shift = np.roll(z1, 37)
    gain_iii = float(
        np.mean(
            nll(r, s0)
            - nll(
                r,
                scale_of(
                    fit_scale(np.column_stack([ones, z_shift]), r), np.column_stack([ones, z_shift])
                ),
            )
        )
    )
    last = np.abs(x[:, 1])
    y4 = x[:, 0] + rng.normal(scale=0.5 + last)
    r4 = y4 - predict(ridge(x, y4), x)
    gain_iv = float(
        np.mean(
            nll(r4, scale_of(fit_scale(last.reshape(-1, 1), r4), last.reshape(-1, 1)))
            - nll(
                r4, scale_of(fit_scale(np.column_stack([last, z1]), r4), np.column_stack([last, z1]))
            )
        )
    )
    checks = dict(
        i_gain=gain_i,
        i_slope=float(v1["beta"][-1]),
        i_ok=gain_i > 0.05 and float(v1["beta"][-1]) < 0,
        ii_slope=slope_ii,
        ii_not_variance_gain=slope_ii > 0,
        iii_gain=gain_iii,
        iii_weaker=gain_iii < gain_i,
        iv_gain=gain_iv,
        iv_small=abs(gain_iv) < 0.05,
    )
    if not all(
        [checks["i_ok"], checks["ii_not_variance_gain"], checks["iii_weaker"], checks["iv_small"]]
    ):
        raise AssertionError(checks)
    return checks


def nll_only(rows):
    saves = []
    for held in PAIRS:
        train, test = [r for r in rows if r["exp"] != held], [r for r in rows if r["exp"] == held]
        if len(test) < 30:
            return None
        nv0, nv1, *_ = v_saving(train, test)
        saves.append(float(np.mean(nv0 - nv1)))
    return dict(equal_saving=float(np.mean(saves)), by_exp=saves)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("data", type=Path)
    p.add_argument("--out", type=Path, default=None)
    args = p.parse_args()
    check_ridge()
    plants = planted()
    data = load(args.data)
    rows, flow = collect(data)
    results = evaluate(rows)
    results["shifts_scored"] = score_shifts(rows, data)
    results["decision"] = decide(results)
    results.update(flow=flow, n=len(rows), planted=plants)
    results["sens_abs"] = nll_only([dict(r, y=abs(r["y"])) for r in rows])
    results["sens_lag"] = nll_only(collect(data, lag=M)[0])
    text = json.dumps(results, indent=2, default=float) + "\n"
    if args.out:
        with args.out.open("x") as stream:
            stream.write(text)
    print(
        json.dumps(
            {
                k: results[k]
                for k in ("n", "decision", "equal_saving", "equal_nll_v0", "equal_nll_v1", "support")
            },
            indent=2,
        )
    )
    print("experiments", json.dumps(results["experiments"], indent=2))
    print("shifts", json.dumps(results["shifts_scored"], indent=2))


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Run with assertions enabled")
    main()
