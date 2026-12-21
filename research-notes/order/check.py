#!/usr/bin/env python3
"""Independent both-return rebuild and future-selection bounds.

Reads annotation tables as data. Does not execute third-party code.
Missing marks are unresolved, never silence.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
from collections import defaultdict
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 50

DEV_TAGS = ("sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a")
LATER_TAGS = ("sw091a", "sw097a", "sw100b", "sw103a", "sw115b", "sw133a", "sw134a")
LISTED = DEV_TAGS + LATER_TAGS
HEB_MONTH = {
    "מרץ": "03",
    "מאי": "05",
    "אפריל": "04",
    "ינואר": "01",
    "פברואר": "02",
    "יוני": "06",
    "יולי": "07",
    "אוגוסט": "08",
    "ספטמבר": "09",
    "אוקטובר": "10",
    "נובמבר": "11",
    "דצמבר": "12",
}
DECISION = 0.600
HIST = 30.0
RET_LO = 0.100
RET_HI = 12.0
SEP = 0.025
EXPECTED_S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
EXPECTED_S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def norm_date(raw: str) -> str:
    s = (raw or "").strip()
    if not s:
        return ""
    if len(s) >= 10 and s[4] == "-" and s[7] == "-":
        return s[:10]
    parts = s.replace("/", "-").split("-")
    if len(parts) != 3:
        return s
    a, b, c = parts
    if len(c) == 4 and a.isdigit() and b.isdigit():
        return f"{c}-{b.zfill(2)}-{a.zfill(2)}"
    if len(c) == 4 and a.isdigit() and b in HEB_MONTH:
        return f"{c}-{HEB_MONTH[b]}-{a.zfill(2)}"
    if len(a) == 4 and b.isdigit() and c.isdigit():
        return f"{a}-{b.zfill(2)}-{c.zfill(2)}"
    return s


def fnum(x):
    if x is None:
        return None
    s = str(x).strip()
    if s == "" or s.upper() in {"NA", "NAN", "NONE"}:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def load_s19a(path: Path):
    rows = []
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        for i, r in enumerate(reader):
            tag = (r.get("Tag") or "").strip()
            tsto = fnum(r.get("TsTo"))
            dur = fnum(r.get("Duration"))
            ici1 = fnum(r.get("ICI1"))
            nclicks = fnum(r.get("nClicks"))
            whale = (r.get("Whale") or "").strip()
            rec = (r.get("REC") or "").strip()
            date = norm_date(r.get("Date") or "")
            if tsto is None or not rec or not whale:
                continue
            end = None if dur is None else tsto + dur
            ici_complete = True
            if nclicks is None:
                ici_complete = False
            else:
                need = max(int(nclicks) - 1, 0)
                interval_sum = 0.0
                for k in range(1, need + 1):
                    key = f"ICI{k}"
                    if key not in r:
                        ici_complete = False
                        break
                    v = fnum(r.get(key))
                    if v is None or v <= 0:
                        ici_complete = False
                        break
                    interval_sum += v
                if ici_complete and dur is not None and abs(interval_sum - dur) > 1e-3:
                    ici_complete = False
            rows.append(
                {
                    "src": i + 2,
                    "tag": tag,
                    "rec": rec,
                    "date": date,
                    "whale": whale,
                    "t": tsto,
                    "dur": dur,
                    "end": end,
                    "ici1": ici1,
                    "nclicks": None if nclicks is None else int(nclicks),
                    "ici_complete": ici_complete,
                    "focal": (r.get("Focal") or "").strip(),
                    "tagon": (r.get("TagOnTime") or "").strip(),
                }
            )
    return rows


def load_s01(path: Path):
    rows = []
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        for i, r in enumerate(reader):
            rec = (r.get("REC") or "").strip()
            tsto = fnum(r.get("TsTo"))
            dur = fnum(r.get("Duration"))
            ici1 = fnum(r.get("ICI1"))
            nclicks = fnum(r.get("nClicks"))
            whale = (r.get("Whale") or "").strip()
            if tsto is None or not rec or not whale:
                continue
            tag = rec.split("_")[0][:6]
            end = None if dur is None else tsto + dur
            ici_complete = True
            if nclicks is None:
                ici_complete = False
            else:
                need = max(int(nclicks) - 1, 0)
                interval_sum = 0.0
                for k in range(1, need + 1):
                    key = f"ICI{k}"
                    if key not in r:
                        ici_complete = False
                        break
                    v = fnum(r.get(key))
                    if v is None or v <= 0:
                        ici_complete = False
                        break
                    interval_sum += v
                if ici_complete and dur is not None and abs(interval_sum - dur) > 1e-3:
                    ici_complete = False
            rows.append(
                {
                    "src": i + 2,
                    "tag": tag,
                    "rec": rec,
                    "date": tag,
                    "whale": whale,
                    "t": tsto,
                    "dur": dur,
                    "end": end,
                    "ici1": ici1,
                    "nclicks": None if nclicks is None else int(nclicks),
                    "ici_complete": ici_complete,
                    "focal": "",
                    "tagon": "",
                }
            )
    return rows


def log_ratio_dist(a, b):
    if a is None or b is None or a <= 0 or b <= 0:
        return None
    return abs(math.log(a / b))


def group_recs(rows, tags=None):
    by = defaultdict(list)
    for r in rows:
        if tags is not None and r["tag"] not in tags:
            continue
        by[(r["tag"], r["rec"])].append(r)
    for key in by:
        by[key].sort(key=lambda x: (x["t"], x["src"]))
    return by


def double_label_times(rec_rows):
    seen = defaultdict(int)
    for r in rec_rows:
        seen[r["t"]] += 1
    return {t for t, n in seen.items() if n > 1}


def classify_forecast(A, rec_rows, reverse=False):
    """Return attrition stage and, if issued, the forecast record.

    reverse=True uses a backward history scan and Decimal clocks.
    """
    tA = A["t"]
    d = tA + DECISION
    if reverse:
        tA_d = Decimal(str(A["t"]))
        d_d = tA_d + Decimal("0.600")
        hist_lo = tA_d - Decimal("30")
        history = []
        for r in reversed(rec_rows):
            rt = Decimal(str(r["t"]))
            if rt >= tA_d:
                continue
            if rt < hist_lo:
                break
            history.append(r)
        history.reverse()
    else:
        history = [r for r in rec_rows if (tA - HIST) <= r["t"] < tA]

    other_roles = []
    latest = {}
    for r in history:
        if r["whale"] == A["whale"]:
            continue
        prev = latest.get(r["whale"])
        if prev is None or r["t"] > prev["t"] or (r["t"] == prev["t"] and r["src"] > prev["src"]):
            latest[r["whale"]] = r
    ranked = sorted(latest.values(), key=lambda r: (r["t"], r["src"]), reverse=True)
    if len(ranked) < 2:
        return "few_roles", None

    times = [r["t"] for r in history] + [tA]
    tie = len(times) != len(set(times))
    incomplete_before = False
    for r in history:
        if (not r["ici_complete"]) or r["end"] is None or r["end"] > tA:
            incomplete_before = True
            break
    if tie or incomplete_before:
        return "history_fail", None

    if A["ici1"] is None or A["ici1"] <= 0 or (tA + A["ici1"]) > d + 1e-12:
        return "second_mark", None

    for r in rec_rows:
        if r is A:
            continue
        if tA <= r["t"] <= d:
            return "intervening", None

    B, C = ranked[0], ranked[1]
    if B["t"] == C["t"]:
        return "history_fail", None

    span_decision = False
    unknown_span = False
    for r in rec_rows:
        if r["whale"] not in {B["whale"], C["whale"]}:
            continue
        if r["t"] >= d:
            continue
        if r["end"] is None:
            unknown_span = True
        elif r["t"] < d < r["end"] or (r["t"] < d and r["end"] > d):
            span_decision = True

    doubles = double_label_times(rec_rows)
    touches_double = A["t"] in doubles or B["t"] in doubles or C["t"] in doubles

    prev_A = None
    for r in rec_rows:
        if r["whale"] == A["whale"] and r["t"] < tA:
            prev_A = r
        elif r["t"] >= tA:
            break

    dist_b = log_ratio_dist(B["ici1"], A["ici1"])
    dist_c = log_ratio_dist(C["ici1"], A["ici1"])
    if dist_b is None or dist_c is None:
        resemblance_pick = "B"
        resemblance_tie = True
        resemblance_defined = False
    elif dist_b < dist_c:
        resemblance_pick = "B"
        resemblance_tie = False
        resemblance_defined = True
    elif dist_c < dist_b:
        resemblance_pick = "C"
        resemblance_tie = False
        resemblance_defined = True
    else:
        resemblance_pick = "B"
        resemblance_tie = True
        resemblance_defined = True

    prev_pick = None
    if prev_A is not None and prev_A["ici1"] and B["ici1"] and C["ici1"]:
        db = log_ratio_dist(B["ici1"], prev_A["ici1"])
        dc = log_ratio_dist(C["ici1"], prev_A["ici1"])
        if db is None or dc is None or db == dc or db < dc:
            prev_pick = "B"
        else:
            prev_pick = "C"

    def first_return(role, after):
        for r in rec_rows:
            if r["whale"] == role and r["t"] > after:
                return r
        return None

    ret_b = first_return(B["whale"], d)
    ret_c = first_return(C["whale"], d)

    def in_window(ret):
        if ret is None:
            return False
        dt = ret["t"] - d
        return RET_LO <= dt <= RET_HI

    early = False
    if ret_b is not None and 0 < (ret_b["t"] - d) < RET_LO:
        early = True
    if ret_c is not None and 0 < (ret_c["t"] - d) < RET_LO:
        early = True

    both = in_window(ret_b) and in_window(ret_c)
    close = both and abs(ret_b["t"] - ret_c["t"]) <= SEP
    scored = both and not close and not early
    one_marked = (in_window(ret_b) ^ in_window(ret_c)) and not early
    none_marked = (not in_window(ret_b)) and (not in_window(ret_c)) and not early

    winner = None
    if scored:
        winner = "B" if ret_b["t"] < ret_c["t"] else "C"

    rec = {
        "tag": A["tag"],
        "date": A["date"] or A["tag"],
        "rec": A["rec"],
        "role_a": A["whale"],
        "role_b": B["whale"],
        "role_c": C["whale"],
        "t_a": tA,
        "decision": d,
        "ici_a": A["ici1"],
        "ici_b": B["ici1"],
        "ici_c": C["ici1"],
        "resemblance_pick": resemblance_pick,
        "resemblance_tie": resemblance_tie,
        "resemblance_defined": resemblance_defined,
        "prev_pick": prev_pick,
        "ret_b": None if ret_b is None else ret_b["t"],
        "ret_c": None if ret_c is None else ret_c["t"],
        "early": early,
        "both": both,
        "close": close,
        "scored": scored,
        "one_marked": one_marked,
        "none_marked": none_marked,
        "winner": winner,
        "span_decision": span_decision,
        "unknown_span": unknown_span,
        "touches_double": touches_double,
        "ici_complete_a": A["ici_complete"],
        "src_a": A["src"],
        "src_b_hist": B["src"],
        "src_c_hist": C["src"],
        "src_ret_b": None if ret_b is None else ret_b["src"],
        "src_ret_c": None if ret_c is None else ret_c["src"],
        "tagon": A["tagon"],
    }
    return "issued", rec


def scan_table(rows, tags, reverse=False, cue_role=None):
    grouped = group_recs(rows, tags)
    attrition = defaultdict(int)
    issued = []
    starts = 0
    clock = {
        "negative_starts": 0,
        "missing_tagon": 0,
        "tagon_values": set(),
        "min_t": None,
        "max_t": None,
    }
    for tag in tags:
        tag_rows = [r for r in rows if r["tag"] == tag]
        starts += len(tag_rows)
        for r in tag_rows:
            if r["t"] < 0:
                clock["negative_starts"] += 1
            if not r["tagon"]:
                clock["missing_tagon"] += 1
            else:
                clock["tagon_values"].add(r["tagon"])
            clock["min_t"] = r["t"] if clock["min_t"] is None else min(clock["min_t"], r["t"])
            clock["max_t"] = r["t"] if clock["max_t"] is None else max(clock["max_t"], r["t"])
        recs = sorted({r["rec"] for r in tag_rows})
        for rec in recs:
            rec_rows = grouped[(tag, rec)]
            for A in rec_rows:
                if cue_role is not None and A["whale"] != cue_role:
                    attrition["not_cue_role"] += 1
                    continue
                stage, item = classify_forecast(A, rec_rows, reverse=reverse)
                attrition[stage] += 1
                if item is not None:
                    issued.append(item)
    attrition["starts"] = starts
    clock["tagon_values"] = sorted(clock["tagon_values"])
    clock["n_tagon"] = len(clock["tagon_values"])
    return attrition, issued, clock


def hit(pick, winner):
    return int(pick == winner)


def score_issued(issued):
    scored = [x for x in issued if x["scored"]]
    recency_hits = sum(hit("B", x["winner"]) for x in scored)
    resemblance_hits = sum(hit(x["resemblance_pick"], x["winner"]) for x in scored)
    prev_known = [x for x in scored if x["prev_pick"] is not None]
    prev_hits = sum(hit(x["prev_pick"], x["winner"]) for x in prev_known)

    by_date = defaultdict(lambda: {"issued": 0, "scored": 0, "recency": 0, "resemblance": 0, "b_first": 0})
    for x in issued:
        d = x["date"]
        by_date[d]["issued"] += 1
        if x["scored"]:
            by_date[d]["scored"] += 1
            by_date[d]["recency"] += hit("B", x["winner"])
            by_date[d]["resemblance"] += hit(x["resemblance_pick"], x["winner"])
            by_date[d]["b_first"] += hit("B", x["winner"])

    def equal_date(field_hits, field_n="scored"):
        vals = []
        for d, rec in by_date.items():
            if rec[field_n] > 0:
                vals.append(rec[field_hits] / rec[field_n])
        return None if not vals else sum(vals) / len(vals)

    # first chronological non-reuse of either return
    used = set()
    first = []
    for x in sorted(scored, key=lambda z: (z["date"], z["t_a"], z["src_a"])):
        keys = []
        if x["src_ret_b"] is not None:
            keys.append((x["tag"], x["src_ret_b"]))
        if x["src_ret_c"] is not None:
            keys.append((x["tag"], x["src_ret_c"]))
        if any(k in used for k in keys):
            continue
        first.append(x)
        used.update(keys)

    # bounds on issued set
    resolved = [x for x in issued if x["scored"]]
    unresolved = [x for x in issued if not x["scored"]]
    d_res = 0
    rec_res = 0
    sim_res = 0
    for x in resolved:
        rec_res += hit("B", x["winner"])
        sim_res += hit(x["resemblance_pick"], x["winner"])
        d_res += hit("B", x["winner"]) - hit(x["resemblance_pick"], x["winner"])
    n_u = len(unresolved)
    disagree_u = [x for x in unresolved if x["resemblance_pick"] != "B"]
    agree_u = [x for x in unresolved if x["resemblance_pick"] == "B"]
    # recency hits on issued: resolved recency + unresolved Y
    rec_min = rec_res + 0
    rec_max = rec_res + n_u
    # resemblance: agree_u follows Y, disagree_u follows 1-Y
    sim_min = sim_res + 0
    sim_max = sim_res + n_u
    # difference recency - resemblance
    # agree unresolved: contrib 0
    # disagree unresolved: +1 if Y=B else -1
    d_min = d_res - len(disagree_u)
    d_max = d_res + len(disagree_u)

    # per-date issued bounds
    date_bounds = {}
    dates = sorted({x["date"] for x in issued})
    for date in dates:
        sub = [x for x in issued if x["date"] == date]
        rsl = [x for x in sub if x["scored"]]
        unr = [x for x in sub if not x["scored"]]
        d0 = sum(hit("B", x["winner"]) - hit(x["resemblance_pick"], x["winner"]) for x in rsl)
        dis = sum(1 for x in unr if x["resemblance_pick"] != "B")
        date_bounds[date] = {
            "issued": len(sub),
            "scored": len(rsl),
            "unresolved": len(unr),
            "disagree_unresolved": dis,
            "diff_resolved": d0,
            "diff_min": d0 - dis,
            "diff_max": d0 + dis,
            "recency_hits_scored": sum(hit("B", x["winner"]) for x in rsl),
            "resemblance_hits_scored": sum(hit(x["resemblance_pick"], x["winner"]) for x in rsl),
        }

    def lodo_scored():
        out = []
        dates_scored = sorted({x["date"] for x in scored})
        for drop in dates_scored:
            sub = [x for x in scored if x["date"] != drop]
            if not sub:
                continue
            rh = sum(hit("B", x["winner"]) for x in sub)
            sh = sum(hit(x["resemblance_pick"], x["winner"]) for x in sub)
            out.append(
                {
                    "drop": drop,
                    "n": len(sub),
                    "recency": rh,
                    "resemblance": sh,
                    "recency_leads": rh > sh,
                    "tie": rh == sh,
                }
            )
        return out

    def lodo_bounds():
        out = []
        for drop in dates:
            sub = [x for x in issued if x["date"] != drop]
            rsl = [x for x in sub if x["scored"]]
            unr = [x for x in sub if not x["scored"]]
            d0 = sum(hit("B", x["winner"]) - hit(x["resemblance_pick"], x["winner"]) for x in rsl)
            dis = sum(1 for x in unr if x["resemblance_pick"] != "B")
            out.append(
                {
                    "drop": drop,
                    "issued": len(sub),
                    "scored": len(rsl),
                    "diff_min": d0 - dis,
                    "diff_max": d0 + dis,
                    "reversal_possible": (d0 - dis) < 0 < (d0 + dis) or (d0 - dis) <= 0 <= (d0 + dis),
                    "sign_identified": (d0 - dis) > 0 or (d0 + dis) < 0,
                }
            )
        return out

    # shifted openings among issued, scored subset for control
    shift_hits = []
    groups = defaultdict(list)
    for x in issued:
        groups[(x["rec"], x["role_a"])].append(x)
    scored_shift_rec = 0
    scored_shift_n = 0
    actual_on_rot = 0
    for key, items in groups.items():
        items = sorted(items, key=lambda z: (z["t_a"], z["src_a"]))
        gaps = [z["ici_a"] for z in items]
        n = len(items)
        if n < 2:
            continue
        for rot in range(1, n):
            shifted = gaps[rot:] + gaps[:rot]
            for item, g in zip(items, shifted):
                if not item["scored"]:
                    continue
                db = log_ratio_dist(item["ici_b"], g)
                dc = log_ratio_dist(item["ici_c"], g)
                if db is None or dc is None or db <= dc:
                    pick = "B"
                else:
                    pick = "C"
                scored_shift_rec += hit(pick, item["winner"])
                scored_shift_n += 1
        for item in items:
            if item["scored"]:
                actual_on_rot += hit(item["resemblance_pick"], item["winner"])

    n_rot_groups = sum(1 for items in groups.values() if len(items) >= 2)
    mean_shift = None if scored_shift_n == 0 else scored_shift_rec / scored_shift_n

    status_counts = {
        "issued": len(issued),
        "scored_both": len(scored),
        "early": sum(1 for x in issued if x["early"]),
        "close": sum(1 for x in issued if x["close"] and not x["early"]),
        "one_marked": sum(1 for x in issued if x["one_marked"]),
        "none_marked": sum(1 for x in issued if x["none_marked"]),
        "incomplete_other": sum(
            1
            for x in issued
            if (not x["scored"])
            and (not x["early"])
            and (not x["close"])
            and (not x["one_marked"])
            and (not x["none_marked"])
        ),
        "span_decision": sum(1 for x in issued if x["span_decision"]),
        "unknown_span": sum(1 for x in issued if x["unknown_span"]),
        "touches_double": sum(1 for x in issued if x["touches_double"]),
        "resemblance_ties": sum(1 for x in issued if x["resemblance_tie"]),
        "resemblance_undefined": sum(1 for x in issued if not x["resemblance_defined"]),
        "scored_touches_double": sum(1 for x in scored if x["touches_double"]),
    }

    # one-return: marked role first is NOT identified
    one = [x for x in issued if x["one_marked"]]
    one_b = sum(1 for x in one if x["ret_b"] is not None and RET_LO <= (x["ret_b"] - x["decision"]) <= RET_HI)
    one_c = sum(1 for x in one if x["ret_c"] is not None and RET_LO <= (x["ret_c"] - x["decision"]) <= RET_HI)

    return {
        "status": status_counts,
        "scored_n": len(scored),
        "recency_hits": recency_hits,
        "resemblance_hits": resemblance_hits,
        "prev_n": len(prev_known),
        "prev_hits": prev_hits,
        "equal_date_recency": equal_date("recency"),
        "equal_date_resemblance": equal_date("resemblance"),
        "by_date": {k: dict(v) for k, v in sorted(by_date.items())},
        "first_nonreuse_n": len(first),
        "first_nonreuse_recency": sum(hit("B", x["winner"]) for x in first),
        "first_nonreuse_resemblance": sum(hit(x["resemblance_pick"], x["winner"]) for x in first),
        "issued_n": len(issued),
        "unresolved_n": n_u,
        "disagree_unresolved": len(disagree_u),
        "agree_unresolved": len(agree_u),
        "resolved_diff": d_res,
        "issued_diff_min": d_min,
        "issued_diff_max": d_max,
        "issued_recency_min": rec_min,
        "issued_recency_max": rec_max,
        "issued_resemblance_min": sim_min,
        "issued_resemblance_max": sim_max,
        "issued_sign_identified": d_min > 0 or d_max < 0,
        "issued_reversal_possible": d_min < 0 < d_max or d_min <= 0 <= d_max,
        "date_bounds": date_bounds,
        "lodo_scored": lodo_scored(),
        "lodo_bounds": lodo_bounds(),
        "shift_mean_hits": mean_shift,
        "shift_n": scored_shift_n,
        "rotatable_groups": n_rot_groups,
        "one_marked_b_only": one_b,
        "one_marked_c_only": one_c,
        "verified_coverage_cases": 0,
        "single_return_settled": 0,
    }


def make_synth_rows(kind: str):
    """Synthetic recordings with known order. One case per recording key."""
    rows = []
    src = 2
    rec_i = 0

    def add(rec, t, whale, ici1, dur=0.15):
        nonlocal src
        if ici1 >= DECISION:
            raise ValueError("synthetic opening must leave a second mark before decision")
        rows.append(
            {
                "src": src,
                "tag": "synth",
                "rec": rec,
                "date": "2015-01-01",
                "whale": whale,
                "t": t,
                "dur": dur,
                "end": t + dur,
                "ici1": ici1,
                "nclicks": 5,
                "ici_complete": True,
                "focal": "0",
                "tagon": "00:00:00",
            }
        )
        src += 1

    def case(c_open, b_open, a_open, returns):
        nonlocal rec_i
        rec_i += 1
        rec = f"synth{rec_i:03d}"
        add(rec, 10.0, "3", c_open)
        add(rec, 12.0, "2", b_open)
        add(rec, 20.0, "1", a_open)
        for dt, whale, opening in returns:
            add(rec, 20.0 + DECISION + dt, whale, opening)

    if kind == "recovery":
        # 1 both return, B first, both rules hit
        case(0.50, 0.20, 0.21, [(0.40, "2", 0.22), (1.40, "3", 0.48)])
        # 2 both return, C first, recency miss, resemblance miss (B closer)
        case(0.10, 0.41, 0.40, [(0.40, "3", 0.11), (1.40, "2", 0.39)])
        # 3 both return, B first, recency hit, resemblance miss (C closer)
        case(0.30, 0.45, 0.31, [(0.40, "2", 0.44), (1.90, "3", 0.29)])
        # 4 only B marked in window: unresolved without coverage
        case(0.33, 0.34, 0.34, [(0.60, "2", 0.34)])
        # 5 only C marked in window: unresolved without coverage
        case(0.12, 0.48, 0.13, [(0.90, "3", 0.12)])
    elif kind == "null":
        for i in range(20):
            c_open = 0.20 + 0.01 * (i % 3)
            b_open = 0.40 + 0.01 * (i % 2)
            if i % 2 == 0:
                case(c_open, b_open, 0.21, [(0.40, "2", 0.22), (1.40, "3", 0.22)])
            else:
                case(c_open, b_open, 0.21, [(0.40, "3", 0.22), (1.40, "2", 0.22)])
    elif kind == "selection_reversal":
        # Both-return: recency 3/4, resemblance 1/4.
        for _ in range(3):
            case(0.22, 0.45, 0.20, [(0.40, "2", 0.21), (1.90, "3", 0.22)])
        case(0.21, 0.45, 0.20, [(0.40, "3", 0.21), (1.90, "2", 0.44)])
        # Four one-return cases where resemblance picks C.
        for _ in range(4):
            case(0.21, 0.45, 0.20, [(0.60, "2", 0.44)])
    else:
        raise ValueError(kind)
    rows.sort(key=lambda r: (r["rec"], r["t"], r["src"]))
    return rows


def run_synthetic():
    out = {}
    rec_rows = make_synth_rows("recovery")
    attr, issued, clock = scan_table(rec_rows, {"synth"}, cue_role="1")
    sc = score_issued(issued)
    # recovery expectations
    scored = [x for x in issued if x["scored"]]
    recovery_ok = (
        sc["issued_n"] == 5
        and sc["scored_n"] == 3
        and sc["recency_hits"] == 2
        and sc["resemblance_hits"] == 1
        and sc["status"]["one_marked"] == 2
        and sc["single_return_settled"] == 0
        and sc["verified_coverage_cases"] == 0
    )
    # known winners
    winners = [x["winner"] for x in scored]
    recovery_ok = recovery_ok and winners == ["B", "C", "B"]

    null_rows = make_synth_rows("null")
    attr_n, issued_n, _ = scan_table(null_rows, {"synth"}, cue_role="1")
    sc_n = score_issued(issued_n)
    # 20 both-return, 10 B first. Recency always picks B so 10/20.
    null_ok = sc_n["scored_n"] == 20 and sc_n["recency_hits"] == 10

    rev_rows = make_synth_rows("selection_reversal")
    attr_r, issued_r, _ = scan_table(rev_rows, {"synth"}, cue_role="1")
    sc_r = score_issued(issued_r)
    # Recency wins three to one on the paired subset. Four missing
    # comparisons permit a two-hit loss or a six-hit gain overall.
    out["recovery"] = {
        "ok": recovery_ok,
        "attrition": dict(attr),
        "issued": sc["issued_n"],
        "scored": sc["scored_n"],
        "recency": sc["recency_hits"],
        "resemblance": sc["resemblance_hits"],
        "one_marked": sc["status"]["one_marked"],
        "winners": winners,
        "clock_min": clock["min_t"],
    }
    out["null"] = {
        "ok": null_ok,
        "scored": sc_n["scored_n"],
        "recency": sc_n["recency_hits"],
        "resemblance": sc_n["resemblance_hits"],
        "issued": sc_n["issued_n"],
    }
    out["selection_probe"] = {
        "issued": sc_r["issued_n"],
        "scored": sc_r["scored_n"],
        "recency": sc_r["recency_hits"],
        "resemblance": sc_r["resemblance_hits"],
        "diff_min": sc_r["issued_diff_min"],
        "diff_max": sc_r["issued_diff_max"],
        "one_marked": sc_r["status"]["one_marked"],
        "reversal_possible": sc_r["issued_reversal_possible"],
    }
    return out


def panel_report(rows, tags, reverse=False):
    attr, issued, clock = scan_table(rows, tags, reverse=reverse)
    scores = score_issued(issued)
    return {
        "attrition": {k: int(v) for k, v in attr.items()},
        "clock": clock,
        "scores": scores,
        "issued_n": len(issued),
    }


def compact_scores(block):
    s = block["scores"]
    return {
        "attrition": block["attrition"],
        "issued": s["issued_n"],
        "scored": s["scored_n"],
        "recency_hits": s["recency_hits"],
        "resemblance_hits": s["resemblance_hits"],
        "equal_date_recency": s["equal_date_recency"],
        "equal_date_resemblance": s["equal_date_resemblance"],
        "first_nonreuse_n": s["first_nonreuse_n"],
        "first_nonreuse_recency": s["first_nonreuse_recency"],
        "first_nonreuse_resemblance": s["first_nonreuse_resemblance"],
        "unresolved": s["unresolved_n"],
        "disagree_unresolved": s["disagree_unresolved"],
        "agree_unresolved": s["agree_unresolved"],
        "issued_diff_min": s["issued_diff_min"],
        "issued_diff_max": s["issued_diff_max"],
        "issued_sign_identified": s["issued_sign_identified"],
        "issued_reversal_possible": s["issued_reversal_possible"],
        "status": s["status"],
        "by_date": s["by_date"],
        "lodo_scored": s["lodo_scored"],
        "lodo_bounds": s["lodo_bounds"],
        "prev_hits": s["prev_hits"],
        "prev_n": s["prev_n"],
        "shift_mean_hits": s["shift_mean_hits"],
        "one_marked_b_only": s["one_marked_b_only"],
        "one_marked_c_only": s["one_marked_c_only"],
        "verified_coverage_cases": s["verified_coverage_cases"],
        "single_return_settled": s["single_return_settled"],
        "clock": {
            "negative_starts": block["clock"]["negative_starts"],
            "min_t": block["clock"]["min_t"],
            "max_t": block["clock"]["max_t"],
            "n_tagon": block["clock"]["n_tagon"],
        },
    }


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--s19a", type=Path)
    p.add_argument("--s01", type=Path)
    p.add_argument("--out", type=Path)
    p.add_argument("--synthetic-only", action="store_true")
    args = p.parse_args(argv)
    if not __debug__ or (args.out and args.out.exists()):
        p.error("Enable assertions and choose a new output path")
    if not args.synthetic_only:
        if args.s19a is None or sha256_file(args.s19a)!=EXPECTED_S19A:
            p.error("Use the pinned S19A table")
        if args.s01 is None or sha256_file(args.s01)!=EXPECTED_S01:
            p.error("Use the pinned S01 dialogue table")

    synth = run_synthetic()
    probe = synth["selection_probe"]
    selection_ok = probe == dict(issued=8, scored=4, recency=3, resemblance=1,
                                 diff_min=-2, diff_max=6, one_marked=4, reversal_possible=True)
    if not synth["recovery"]["ok"] or not synth["null"]["ok"] or not selection_ok:
        print("SYNTHETIC_FAIL", json.dumps(synth, indent=2))
        return 2
    print("SYNTHETIC_OK")

    result = {"synthetic": synth}
    if args.synthetic_only:
        if args.out:
            args.out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
        return 0

    if args.s19a is None:
        print("need --s19a", file=sys.stderr)
        return 2
    digest = sha256_file(args.s19a)
    result["s19a_sha256"] = digest
    result["s19a_hash_ok"] = digest == EXPECTED_S19A
    rows = load_s19a(args.s19a)

    dev = panel_report(rows, set(DEV_TAGS), reverse=False)
    later = panel_report(rows, set(LATER_TAGS), reverse=False)
    dev_r = panel_report(rows, set(DEV_TAGS), reverse=True)
    later_r = panel_report(rows, set(LATER_TAGS), reverse=True)

    def agree(a, b):
        keys = [
            "issued",
            "scored",
            "recency_hits",
            "resemblance_hits",
            "issued_diff_min",
            "issued_diff_max",
        ]
        ca, cb = compact_scores(a), compact_scores(b)
        return all(ca[k] == cb[k] for k in keys) and ca["attrition"] == cb["attrition"]

    result["development"] = compact_scores(dev)
    result["later"] = compact_scores(later)
    result["independent_reverse"] = {
        "development_agree": agree(dev, dev_r),
        "later_agree": agree(later, later_r),
        "development": compact_scores(dev_r),
        "later": compact_scores(later_r),
    }

    if args.s01 is not None:
        d1 = sha256_file(args.s01)
        result["s01_sha256"] = d1
        result["s01_hash_ok"] = d1 == EXPECTED_S01
        s01 = load_s01(args.s01)
        s01_dev_tags = set(DEV_TAGS)
        result["s01_development"] = compact_scores(panel_report(s01, s01_dev_tags, reverse=False))

    if not (agree(dev,dev_r) and agree(later,later_r)):
        raise ArithmeticError("Reverse enumeration differs")
    text = json.dumps(result, indent=2, sort_keys=True, default=str)
    if args.out:
        args.out.write_text(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
