#!/usr/bin/env python3
"""Same-wearer calibration of the exact recency cue. See plan.md."""

from __future__ import annotations

import argparse
from collections import Counter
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
M = 600  # deciseconds
EFFECT = log(1.25)
PPM = 1_000_000
FIELDS = ("depth_first", "fluken", "DW_2h", "UPAS_2h", "TS")

TRAIN_B = (
    "241a",
    "241b",
    "243a",
    "244a",
    "245a",
    "254a",
    "255b",
    "255c",
    "259a",
    "259b",
)
TRAIN_PAIRS = {
    1: ("241a", "241b"),
    3: ("244a", "245a"),
    8: ("255b", "255c"),
    9: ("259a", "259b"),
}
SAME = {
    248: ("248a", "248b"),
    250: ("250a", "250b"),
}


def round_ppm(p):
    n = int(np.clip(np.rint(float(p) * PPM), 1, PPM - 1))
    return n / PPM


def logloss(p, y):
    p = np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6)
    y = np.asarray(y, float)
    return float(np.mean(-(y * np.log(p) + (1 - y) * np.log(1 - p))))


def brier(p, y):
    return float(np.mean((np.asarray(p, float) - np.asarray(y, float)) ** 2))


class Row:
    __slots__ = ("eligible", "buzz", "depth", "strokes", "flags")

    def __init__(self, eligible, buzz, depth, strokes, flags):
        self.eligible = eligible
        self.buzz = buzz
        self.depth = depth
        self.strokes = strokes
        self.flags = flags


def load(path):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("Input digest mismatch")
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message='Missing constructor for R class "POSIX')
        d = rdata.read_rda(path)
    frame = d["mtab"]
    base = np.asarray(d["fitBool_baseline"])
    if frame.shape != (17710, 21) or len(base) != len(frame):
        raise ValueError("Unexpected source format")
    tags = set(TRAIN_B)
    for a, b in list(TRAIN_PAIRS.values()) + list(SAME.values()):
        tags.update((a, b))
    data = {k: {} for k in tags}
    cols = ["ind", "datetime", "BUZZ_pres", *FIELDS]
    for ok, row in zip(base, frame[cols].itertuples(index=False, name=None), strict=True):
        ind, time, buzz, depth, strokes, *flags = row
        name = str(ind).removeprefix("sw19_")
        if name not in tags:
            continue
        t = int(round(float(time) * 10))
        if abs(t / 10 - float(time)) > 1e-5 or t in data[name]:
            raise ValueError(("clock", name, t))
        data[name][t] = Row(
            bool(ok),
            float(buzz),
            float(depth),
            float(strokes),
            tuple(map(float, flags)),
        )
    for name, rec in data.items():
        steps = set(np.diff(sorted(rec)))
        if steps != {M}:
            raise ValueError(("missing clock steps", name, steps))
    return data


def measured(row):
    return (
        row is not None
        and row.buzz in (0.0, 1.0)
        and isfinite(row.depth)
        and isfinite(row.strokes)
        and all(map(isfinite, row.flags))
    )


def predictors(rec, t, require_mask):
    now = rec.get(t)
    past = [rec.get(t - M * i) for i in range(1, 11)]
    if now is None or not isfinite(now.depth):
        return None
    if require_mask and not now.eligible:
        return None
    for r in past:
        if not measured(r):
            return None
        if require_mask and not r.eligible:
            return None
    d = now.depth
    slope = d - past[0].depth
    return np.array(
        [
            d,
            slope,
            d - past[2].depth,
            abs(slope),
            float(d >= 50),
            float(d >= 200),
            float(d >= 600),
            past[0].strokes,
            float(np.mean([r.strokes for r in past[:3]])),
            past[0].buzz,
            float(np.mean([r.buzz for r in past[:3]])),
            float(np.mean([r.buzz for r in past])),
            *past[0].flags,
        ],
        float,
    )


def latest_start(t, origin, delay=M):
    """Start of the latest A minute whose end is <= t-delay and > t-delay-60s."""
    threshold = t - delay - M
    return threshold - (threshold - origin) % M


def a_window(arec, t, require_mask, origin=None):
    if origin is None:
        origin = min(arec)
    newest = latest_start(t, origin, M)
    end = newest + M
    if not (end <= t - M and end > t - 2 * M):
        return None
    starts = [newest - M * i for i in range(9, -1, -1)]  # oldest -> newest
    rows = []
    for s in starts:
        row = arec.get(s)
        if not measured(row):
            return None
        if require_mask and not row.eligible:
            return None
        rows.append(row)
    newest_first = list(reversed(rows))
    flags = tuple(int(r.buzz) for r in newest_first)
    ctx = np.array(
        [
            float(np.mean(flags)),
            newest_first[0].depth,
            newest_first[0].depth - rows[0].depth,
            float(np.mean([r.strokes for r in rows])),
        ],
        float,
    )
    return flags, ctx, end


def z1_of(flags):
    x = np.asarray(flags, float)
    return float(x[0] - x.mean())


def fit_logistic(x, y, offset=None):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    center = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale == 0] = 1.0
    design = np.column_stack((np.ones(len(x)), (x - center) / scale))
    penalty = np.diag([0.0] + [10.0] * x.shape[1])
    beta = np.zeros(design.shape[1])
    off = np.zeros(len(x)) if offset is None else np.asarray(offset, float)
    grad = np.zeros_like(beta)
    for _ in range(60):
        p = expit(off + design @ beta)
        grad = design.T @ (p - y) + penalty @ beta
        if np.max(np.abs(grad)) < 1e-9:
            break
        hess = (design.T * (p * (1 - p))) @ design + penalty
        beta -= np.linalg.solve(hess, grad)
    else:
        raise ValueError("No convergence")
    return center, scale, beta, float(np.max(np.abs(grad)))


def apply_model(center, scale, beta, x):
    x = np.asarray(x, float)
    return float(beta[0] + (x - center) / scale @ beta[1:])


def train_b(data):
    xs, ys = [], []
    counts = {}
    for tag in TRAIN_B:
        rec = data[tag]
        n0 = len(xs)
        for t, row in rec.items():
            pred = predictors(rec, t, require_mask=True)
            if pred is not None and row.buzz in (0.0, 1.0) and row.eligible:
                xs.append(pred)
                ys.append(row.buzz)
        counts[tag] = len(xs) - n0
    center, scale, beta, g = fit_logistic(xs, ys)
    return {
        "center": center,
        "scale": scale,
        "beta": beta,
        "n": len(xs),
        "starts": int(sum(ys)),
        "by_tag": counts,
        "grad": g,
    }


def train_shared(data, bmodel):
    xs, ys, offsets = [], [], []
    counts = {}
    for exp, (a, b) in TRAIN_PAIRS.items():
        for wearer, other in ((a, b), (b, a)):
            rec, arec = data[wearer], data[other]
            origin = min(arec)
            n0 = len(xs)
            for t, row in rec.items():
                pred = predictors(rec, t, require_mask=True)
                win = a_window(arec, t, require_mask=True, origin=origin)
                if pred is None or win is None:
                    continue
                if not (row.eligible and row.buzz in (0.0, 1.0)):
                    continue
                flags, ctx, _ = win
                depth_gap = abs(ctx[1] - pred[0])
                xs.append(np.concatenate([ctx, [depth_gap]]))
                ys.append(row.buzz)
                offsets.append(apply_model(bmodel["center"], bmodel["scale"], bmodel["beta"], pred))
            counts[f"{other}->{wearer}"] = len(xs) - n0
    center, scale, beta, g = fit_logistic(xs, ys, offset=offsets)
    return {
        "center": center,
        "scale": scale,
        "beta": beta,
        "n": len(xs),
        "starts": int(sum(ys)),
        "by_dir": counts,
        "grad": g,
    }


def logit_safe(p):
    p = min(max(p, 1e-6), 1 - 1e-6)
    return log(p / (1 - p))


def gather_pair(data, bmodel, smodel, donor, recip, require_b_mask, buzz_override=None):
    rec, arec = data[recip], data[donor]
    origin = min(arec)
    if buzz_override is not None:
        arec = {
            t: Row(r.eligible, float(buzz_override[t]), r.depth, r.strokes, r.flags)
            for t, r in arec.items()
        }
    rows = []
    flow = Counter()
    lag_ok = True
    for t, row in sorted(rec.items()):
        flow["minutes"] += 1
        if row.buzz not in (0.0, 1.0) or not isfinite(row.depth):
            flow["target"] += 1
            continue
        if require_b_mask and not row.eligible:
            flow["b_mask"] += 1
            continue
        pred = predictors(rec, t, require_mask=require_b_mask)
        if pred is None:
            flow["b_history"] += 1
            continue
        win = a_window(arec, t, require_mask=False, origin=origin)
        if win is None:
            flow["a_window"] += 1
            continue
        flags, ctx, a_end = win
        if not (a_end <= t - M and a_end > t - 2 * M):
            lag_ok = False
        eta_b = apply_model(bmodel["center"], bmodel["scale"], bmodel["beta"], pred)
        depth_gap = abs(ctx[1] - pred[0])
        x_s = np.concatenate([ctx, [depth_gap]])
        eta_s = eta_b + apply_model(smodel["center"], smodel["scale"], smodel["beta"], x_s)
        z1 = z1_of(flags)
        p_b = round_ppm(expit(eta_b))
        p_s = round_ppm(expit(eta_s))
        p_r = round_ppm(expit(logit_safe(p_b) + EFFECT * z1))
        p_v = round_ppm(expit(logit_safe(p_b) - EFFECT * z1))
        p_sr = round_ppm(expit(logit_safe(p_s) + EFFECT * z1))
        rows.append(
            {
                "t": t,
                "y": int(row.buzz),
                "z1": z1,
                "flags": flags,
                "p_b": p_b,
                "p_s": p_s,
                "p_r": p_r,
                "p_v": p_v,
                "p_sr": p_sr,
                "prev_b": int(rec[t - M].buzz),
                "lag_a": int(flags[0]),
                "vary": int(len(set(flags)) > 1),
                "a_end": a_end,
            }
        )
    flow["lag_ok"] = int(lag_ok)
    return rows, flow


def summarize(rows):
    y = np.array([r["y"] for r in rows], float)
    out = {
        "n": len(rows),
        "starts": int(y.sum()) if len(rows) else 0,
        "vary": int(sum(r["vary"] for r in rows)),
        "persist_err": int(sum(r["prev_b"] != r["y"] for r in rows)),
        "lagcopy_err": int(sum(r["lag_a"] != r["y"] for r in rows)),
    }
    if not rows:
        return out
    for key in ("p_b", "p_s", "p_r", "p_v", "p_sr"):
        p = np.array([r[key] for r in rows], float)
        out[key] = {"log": logloss(p, y), "brier": brier(p, y)}
    out["save_r"] = out["p_b"]["log"] - out["p_r"]["log"]
    out["save_v"] = out["p_b"]["log"] - out["p_v"]["log"]
    out["save_s"] = out["p_b"]["log"] - out["p_s"]["log"]
    out["save_sr"] = out["p_s"]["log"] - out["p_sr"]["log"]
    return out


def support_ok(s):
    return s["n"] >= 30 and s["starts"] >= 5 and (s["n"] - s["starts"]) >= 5 and s["vary"] >= 10


def overlap_starts(arec, brec):
    span_lo = max(min(arec), min(brec))
    span_hi = min(max(arec) + M, max(brec) + M)
    return [t for t in sorted(arec) if t < span_hi and t + M > span_lo]


def shift_overlap(arec, brec, k):
    times = overlap_starts(arec, brec)
    flags = [arec[t].buzz for t in times]
    n = len(flags)
    k = k % n
    rot = flags[-k:] + flags[:-k] if k else flags
    out = {t: arec[t].buzz for t in arec}
    for t, flag in zip(times, rot):
        out[t] = flag
    return out


def reverse_flags_rows(rows):
    out = []
    for r in rows:
        flags = tuple(reversed(r["flags"]))
        z1 = z1_of(flags)
        p_r = round_ppm(expit(logit_safe(r["p_b"]) + EFFECT * z1))
        q = dict(r)
        q["flags"] = flags
        q["z1"] = z1
        q["p_r"] = p_r
        q["lag_a"] = int(flags[0])
        out.append(q)
    return out


def clock_screen(data):
    out = {}
    for dep, (a, b) in SAME.items():
        out[str(dep)] = {}
        for name in (a, b):
            rec = data[name]
            times = sorted(rec)
            phase = times[0] % M
            out[str(dep)][name] = {
                "n": len(rec),
                "phase_ds": int(phase),
                "baseline": int(sum(r.eligible for r in rec.values())),
            }
        out[str(dep)]["overlap_a"] = len(overlap_starts(data[a], data[b]))
        out[str(dep)]["overlap_b"] = len(overlap_starts(data[b], data[a]))
    return out


def run(path, plan_path, do_shifts=True):
    if sha256(Path(plan_path).read_bytes()).hexdigest() != PLAN_PIN:
        raise ValueError("Plan digest mismatch")
    data = load(path)
    bmodel = train_b(data)
    smodel = train_shared(data, bmodel)
    result = {
        "plan_sha256": PLAN_PIN,
        "data_sha256": PIN,
        "clocks": clock_screen(data),
        "train_b": {
            "n": bmodel["n"],
            "starts": bmodel["starts"],
            "by_tag": bmodel["by_tag"],
            "grad": bmodel["grad"],
        },
        "train_shared": {
            "n": smodel["n"],
            "starts": smodel["starts"],
            "by_dir": smodel["by_dir"],
            "grad": smodel["grad"],
        },
        "primary": {},
        "mask_sensitivity": {},
        "order_reverse": {},
        "shifts": {},
    }
    supported_saves = {248: [], 250: []}
    for dep, (a, b) in SAME.items():
        result["primary"][str(dep)] = {}
        result["mask_sensitivity"][str(dep)] = {}
        result["order_reverse"][str(dep)] = {}
        result["shifts"][str(dep)] = {}
        for donor, recip in ((a, b), (b, a)):
            key = f"{donor}->{recip}"
            rows, flow = gather_pair(data, bmodel, smodel, donor, recip, False)
            summ = summarize(rows)
            summ["flow"] = {k: int(v) for k, v in flow.items()}
            summ["support"] = support_ok(summ)
            result["primary"][str(dep)][key] = summ
            if summ["support"]:
                supported_saves[dep].append(summ["save_r"])

            rows_m, flow_m = gather_pair(data, bmodel, smodel, donor, recip, True)
            sm = summarize(rows_m)
            sm["flow"] = {k: int(v) for k, v in flow_m.items()}
            sm["support"] = support_ok(sm)
            result["mask_sensitivity"][str(dep)][key] = sm

            rev = summarize(reverse_flags_rows(rows))
            result["order_reverse"][str(dep)][key] = {
                "n": rev["n"],
                "save_r": rev.get("save_r"),
                "p_r": rev.get("p_r"),
            }

            if not do_shifts:
                continue
            arec = data[donor]
            brec = data[recip]
            n_ov = len(overlap_starts(arec, brec))
            observed = summ.get("save_r")
            beat = 0
            usable = 0
            offsets = list(range(1, n_ov))
            for k in offsets:
                ov = shift_overlap(arec, brec, k)
                srows, _ = gather_pair(data, bmodel, smodel, donor, recip, False, ov)
                ss = summarize(srows)
                if ss["n"] >= 30:
                    usable += 1
                    if ss.get("save_r", -1e9) >= observed - 1e-15:
                        beat += 1
            result["shifts"][str(dep)][key] = {
                "n_overlap": n_ov,
                "n_offsets": len(offsets),
                "usable": usable,
                "beat_or_tie": beat,
                "rank_fraction": None if usable == 0 else (beat + 1) / (usable + 1),
            }

    dep_save = {}
    dep_supported = {}
    for dep in (248, 250):
        vals = [result["primary"][str(dep)][k]["save_r"] for k in result["primary"][str(dep)]]
        dep_save[str(dep)] = float(np.mean(vals))
        dep_supported[str(dep)] = (
            None if not supported_saves[dep] else float(np.mean(supported_saves[dep]))
        )
    result["deployment_save_r"] = dep_save
    result["equal_deployment_save_r"] = float(np.mean(list(dep_save.values())))
    result["supported_deployment_save_r"] = dep_supported
    both_supported = all(
        all(result["primary"][str(d)][k]["support"] for k in result["primary"][str(d)])
        for d in (248, 250)
    )
    result["all_pairs_supported"] = both_supported
    result["carries_same_animal_information"] = bool(
        both_supported and all(dep_save[str(d)] > 0 for d in (248, 250))
    )
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rdata")
    ap.add_argument("--plan", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-shifts", action="store_true")
    args = ap.parse_args()
    if not __debug__ or Path(args.out).exists():
        raise ValueError("Enable checks and choose a new output")
    result = run(args.rdata, args.plan, do_shifts=not args.no_shifts)
    Path(args.out).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print("wrote", args.out)
    print("train_b", result["train_b"]["n"], result["train_b"]["starts"])
    print("equal_deployment_save_r", result["equal_deployment_save_r"])
    print("carries", result["carries_same_animal_information"])


if __name__ == "__main__":
    main()
