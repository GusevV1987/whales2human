"""Cue rules and calibration for the frozen onset-versus-ending test.

Field recordings are not read here. Thresholds match FREEZE.md.
"""

from __future__ import annotations

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import numpy as np

LAG = 0.25
CUE = 2.0
SUPPORT_E = 8.0


def summarize(pairs):
    if not pairs:
        return {"n": 0, "O": 0.0, "E": 0.0, "ratio": None}
    observed = float(sum(z for z, _mean in pairs))
    expected = float(sum(mean for _z, mean in pairs))
    ratio = None if expected <= 1e-12 else observed / expected
    return {"n": len(pairs), "O": observed, "E": expected, "ratio": ratio}


def naive_ages(end, t):
    """Ages of annotated ends in (t-2, t]. Future ends do not count."""
    age = t - end
    if age < 0.0 or age >= CUE:
        return None
    return age


def knowable_onset(clicks, t):
    c = t - LAG
    onset = clicks[0]
    return (c - CUE) < onset <= c


def knowable_end(clicks, t):
    c = t - LAG
    seen = [x for x in clicks if x <= c + 1e-12]
    if not seen:
        return False
    latest = seen[-1]
    return (c - CUE) < latest <= (c - LAG)


def activity_bit(foreign_clicks, t, cluster_start):
    """Caller-blind. None means the window is not fully recorded."""
    c = t - LAG
    if c - CUE < cluster_start - 1e-9:
        return None
    heard = any((c - CUE) < x <= c for x in foreign_clicks)
    return 1 if heard else 0


def oe_at_events(elapsed, length, cue_at):
    """Same-tag style risk sets: cue_at(j, e) is the cue of interval j at elapsed e."""
    pairs = []
    for i, moment in enumerate(elapsed):
        if not np.isfinite(moment):
            continue
        values = []
        for j, follow in enumerate(length):
            if follow + 1e-12 >= moment:
                values.append(float(cue_at(j, moment)))
        if not values:
            continue
        pairs.append((float(cue_at(i, moment)), float(np.mean(values))))
    return summarize(pairs)


def cox_one(event_z, risk_lists, iters=40):
    """Unpenalised one-covariate Cox coefficient. Descriptive only."""
    beta = 0.0
    for _ in range(iters):
        grad = 0.0
        hess = 0.0
        for zi, raw in zip(event_z, risk_lists):
            values = np.asarray(raw, dtype=float)
            if values.size == 0:
                return None
            weights = np.exp(np.clip(beta * values, -40.0, 40.0))
            total = float(weights.sum())
            if total <= 0.0:
                return None
            mean = float((weights * values).sum() / total)
            second = float((weights * values * values).sum() / total)
            grad += float(zi) - mean
            hess += -(second - mean * mean)
        if abs(hess) < 1e-14:
            return None
        step = grad / hess
        beta -= step
        if abs(step) < 1e-10:
            break
    if not np.isfinite(beta):
        return None
    return {"beta": beta, "hr": float(np.exp(beta))}


def _draw_times(rng, hazard, dt):
    out = []
    for row in hazard:
        moment = None
        for i, rate in enumerate(row):
            if rng.random() < min(0.95, rate * dt):
                moment = (i + 0.5) * dt
                break
        out.append(moment)
    return out


def _planted_shortage(rng):
    n = 800
    dt = 0.05
    grid = np.arange(dt, 8.0 + 1e-9, dt)
    has_end = np.arange(n) < (n // 2)
    end_at = np.where(has_end, 2.0, np.nan)
    hazard = np.full((n, grid.size), 0.12)
    for i, moment in enumerate(grid):
        if has_end.any():
            age = moment - 2.0
            if 0.0 < age <= 2.0:
                hazard[has_end, i] *= 0.35
    elapsed = _draw_times(rng, hazard, dt)
    length = np.array([moment if moment is not None else 8.0 for moment in elapsed], dtype=float)
    event_e = np.array([moment if moment is not None else np.nan for moment in elapsed], dtype=float)

    def cue(j, moment):
        if not has_end[j]:
            return 0.0
        age = moment - end_at[j]
        return 1.0 if 0.0 <= age < 2.0 else 0.0

    pooled = oe_at_events(event_e, length, cue)
    ok = pooled["ratio"] is not None and pooled["ratio"] <= 0.75 and pooled["E"] >= 8
    return {"name": "planted_shortage", "ok": bool(ok), "pooled": pooled}


def _clock_null(rng):
    n = 800
    dt = 0.05
    grid = np.arange(dt, 10.0 + 1e-9, dt)
    has_end = np.arange(n) < (n // 2)
    hazard = np.full((n, grid.size), 0.03)
    for i, moment in enumerate(grid):
        if moment >= 3.0:
            hazard[:, i] = 0.18
    elapsed = _draw_times(rng, hazard, dt)
    length = np.array([10.0 for _ in elapsed], dtype=float)
    event_e = np.array([moment if moment is not None else np.nan for moment in elapsed], dtype=float)

    def cue(j, moment):
        if not has_end[j]:
            return 0.0
        age = moment - 4.0
        return 1.0 if 0.0 <= age < 2.0 else 0.0

    matched = oe_at_events(event_e, length, cue)
    event_rate = []
    exposure = []
    for j, moment in enumerate(event_e):
        exposure.append(float(np.mean([cue(j, t) for t in grid])))
        if np.isfinite(moment):
            event_rate.append(cue(j, moment))
    ignorant = None
    if exposure and event_rate and np.mean(exposure) > 0:
        ignorant = float(np.mean(event_rate) / np.mean(exposure))
    # Early-only endings. Events are forced late, so a clock-blind score
    # sees a shortage and the matched score sees no contrast.
    early = np.zeros(n, dtype=bool)
    early[:] = True
    hazard_early = np.full((n, grid.size), 0.0)
    for i, moment in enumerate(grid):
        if moment >= 3.0:
            hazard_early[:, i] = 0.25
    elapsed_early = _draw_times(rng, hazard_early, dt)
    event_early = np.array(
        [moment if moment is not None else np.nan for moment in elapsed_early], dtype=float
    )

    def cue_early(j, moment):
        age = moment - 0.4
        return 1.0 if 0.0 <= age < 2.0 else 0.0

    blind = oe_at_events(event_early, np.full(n, 10.0), cue_early)
    event_hits = [cue_early(j, moment) for j, moment in enumerate(event_early) if np.isfinite(moment)]
    time_hits = [cue_early(0, t) for t in grid]
    ignorant_early = float(np.mean(event_hits) / np.mean(time_hits)) if event_hits else None
    ok = (
        matched["ratio"] is not None
        and 0.80 <= matched["ratio"] <= 1.20
        and blind["O"] <= 1e-9
        and blind["E"] <= 1e-9
        and ignorant_early is not None
        and ignorant_early < 0.25
    )
    return {
        "name": "clock_null",
        "ok": bool(ok),
        "matched": matched,
        "ignorant_heterogeneous": ignorant,
        "blind_early_O": blind["O"],
        "blind_early_E": blind["E"],
        "ignorant_early": ignorant_early,
    }


def _age_split(rng):
    n = 1000
    dt = 0.05
    grid = np.arange(dt, 8.0 + 1e-9, dt)
    has_end = np.arange(n) < (n // 2)
    hazard = np.full((n, grid.size), 0.08)
    for i, moment in enumerate(grid):
        age = moment - 2.5
        if has_end.any() and 0.0 < age <= 0.25:
            hazard[has_end, i] *= 3.0
        elif has_end.any() and 0.25 < age <= 2.0:
            hazard[has_end, i] *= 0.30
    elapsed = _draw_times(rng, hazard, dt)
    length = np.full(n, 8.0)
    event_e = np.array([moment if moment is not None else np.nan for moment in elapsed], dtype=float)

    def make(lo, hi):
        def cue(j, moment):
            if not has_end[j]:
                return 0.0
            age = moment - 2.5
            return 1.0 if lo <= age < hi else 0.0

        return cue

    immediate = oe_at_events(event_e, length, make(0.0, 0.25))
    delayed = oe_at_events(event_e, length, make(0.25, 2.0))
    ok = (
        immediate["ratio"] is not None
        and delayed["ratio"] is not None
        and immediate["ratio"] > 1.3
        and delayed["ratio"] < 0.75
        and immediate["E"] >= 8
        and delayed["E"] >= 8
    )
    return {"name": "age_split", "ok": bool(ok), "immediate": immediate, "delayed": delayed}


def _unit_arrows():
    problems = []
    # A future annotated end is not a past cue.
    if naive_ages(10.0, 9.0) is not None:
        problems.append("future end counted")
    age = naive_ages(8.9, 9.0)
    if age is None or not (0.0 <= age < 0.25):
        problems.append("immediate end missed")
    delayed = naive_ages(7.1, 9.0)
    if delayed is None or delayed < 0.25:
        problems.append("delayed end missed")
    if naive_ages(7.0, 9.0) is not None:
        problems.append("window edge included")
    # Knowable ending can fire before the annotation's eventual last click.
    clicks = (1.0, 1.2, 5.0)
    if not knowable_end(clicks, 1.7):
        problems.append("confirmed quiet missed")
    if naive_ages(clicks[-1], 1.7) is not None:
        problems.append("future last click used as naive end")
    # The start itself needs no later click.
    if not knowable_onset((1.0, 1.4), 1.3):
        problems.append("onset missed")
    if knowable_end((1.0, 1.4), 1.3):
        problems.append("unconfirmed click called an ending")
    # Unrecorded prefix is abstention, not a zero.
    if activity_bit((0.1,), 1.5, 0.0) is not None:
        problems.append("short window was not abstention")
    bit = activity_bit((1.2,), 3.2, 0.0)
    if bit != 1:
        problems.append("covered click missed")
    if activity_bit((), 3.2, 0.0) != 0:
        problems.append("covered empty window was not zero")
    return {"name": "unit_arrows", "ok": not problems, "problems": problems}


def decide(immediate, delayed, ending, onset):
    """Pure verdict. Cutoffs are the freeze, not estimates."""
    if immediate["E"] < SUPPORT_E or delayed["E"] < SUPPORT_E or immediate["ratio"] is None or delayed["ratio"] is None:
        arrow = "inconclusive"
    elif immediate["ratio"] >= 1.0 and delayed["ratio"] < 1.0:
        arrow = "falsifies_immediate_holdback"
    elif immediate["ratio"] < 1.0 and delayed["ratio"] < 1.0:
        arrow = "shortage_in_both_bins"
    else:
        arrow = "mixed"
    if ending["E"] < SUPPORT_E or onset["E"] < SUPPORT_E or ending["ratio"] is None or onset["ratio"] is None:
        competitor = "inconclusive"
    elif ending["ratio"] <= 0.8 and onset["ratio"] >= 1.0:
        competitor = "ending_specific"
    elif ending["ratio"] >= 0.9:
        competitor = "prior_competitor_holds"
    elif ending["ratio"] < 1.0 and onset["ratio"] < 1.0 and onset["ratio"] <= ending["ratio"]:
        competitor = "onset_carries_shortage"
    else:
        competitor = "no_ending_specific_support"
    return {"arrow": arrow, "competitor": competitor}


def run_calibration(seed=20261221):
    rng = np.random.default_rng(seed)
    checks = [
        _unit_arrows(),
        _planted_shortage(rng),
        _clock_null(rng),
        _age_split(rng),
    ]
    # Decision function. A planted age split must be able to return the falsifying label.
    synthetic = decide(
        {"E": 20.0, "ratio": 1.4},
        {"E": 20.0, "ratio": 0.7},
        {"E": 20.0, "ratio": 0.95},
        {"E": 20.0, "ratio": 0.7},
    )
    decision_ok = synthetic == {
        "arrow": "falsifies_immediate_holdback",
        "competitor": "prior_competitor_holds",
    }
    checks.append({"name": "decision_labels", "ok": decision_ok, "labels": synthetic})
    return {"pass": all(item["ok"] for item in checks), "seed": seed, "checks": checks}
