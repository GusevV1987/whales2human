#!/usr/bin/env python3
"""Stand-alone both-return scan and shared-timeline completion check.

Toy rows only. No source tables. Missing marks stay unresolved.
"""
from __future__ import annotations

import math
from collections import defaultdict

DEC = 0.600
HIST = 30.0
LO = 0.100
HI = 12.0
SEP = 0.025


def log_ratio(a, b):
    if a is None or b is None or a <= 0 or b <= 0:
        return None
    return abs(math.log(a / b))


def complete_row(row):
    nclicks = row.get("nclicks")
    ici1 = row.get("ici1")
    dur = row.get("dur")
    if nclicks is None or ici1 is None or dur is None:
        return False
    if int(nclicks) != 2 or ici1 <= 0 or dur <= 0:
        return False
    return abs(float(dur) - float(ici1)) <= 1e-9


def group(rows):
    by = defaultdict(list)
    for i, raw in enumerate(rows):
        r = dict(raw)
        r.setdefault("src", i + 1)
        r["end"] = None if r.get("dur") is None else r["t"] + r["dur"]
        r["ici_complete"] = complete_row(r)
        by[(r["tag"], r["rec"])].append(r)
    for key in by:
        by[key].sort(key=lambda x: (x["t"], x["src"]))
    return by


def classify(A, rec_rows):
    tA = A["t"]
    d = tA + DEC
    history = [r for r in rec_rows if (tA - HIST) <= r["t"] < tA]
    latest = {}
    for r in history:
        if r["whale"] == A["whale"]:
            continue
        prev = latest.get(r["whale"])
        if prev is None or r["t"] > prev["t"] or (
            r["t"] == prev["t"] and r["src"] > prev["src"]
        ):
            latest[r["whale"]] = r
    ranked = sorted(latest.values(), key=lambda r: (r["t"], r["src"]), reverse=True)
    if len(ranked) < 2:
        return "few_roles", None
    times = [r["t"] for r in history] + [tA]
    if len(times) != len(set(times)):
        return "history_fail", None
    for r in history:
        if (not r["ici_complete"]) or r["end"] is None or r["end"] > tA:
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
    db = log_ratio(B["ici1"], A["ici1"])
    dc = log_ratio(C["ici1"], A["ici1"])
    pick = "B" if db is None or dc is None or db <= dc else "C"

    def first_return(role):
        for r in rec_rows:
            if r["whale"] == role and r["t"] > d:
                return r
        return None

    rb, rc = first_return(B["whale"]), first_return(C["whale"])

    def in_win(ret):
        return ret is not None and LO <= (ret["t"] - d) <= HI

    early = False
    if rb is not None and 0 < (rb["t"] - d) < LO:
        early = True
    if rc is not None and 0 < (rc["t"] - d) < LO:
        early = True
    both = in_win(rb) and in_win(rc)
    close = both and abs(rb["t"] - rc["t"]) <= SEP
    scored = both and (not close) and (not early)
    winner = None
    if scored:
        winner = "B" if rb["t"] < rc["t"] else "C"
    item = {
        "tag": A["tag"],
        "rec": A["rec"],
        "src_a": A["src"],
        "t_a": tA,
        "decision": d,
        "role_b": B["whale"],
        "role_c": C["whale"],
        "pick": pick,
        "ret_b": None if rb is None else rb["t"],
        "ret_c": None if rc is None else rc["t"],
        "early": early,
        "close": close,
        "scored": scored,
        "winner": winner,
    }
    return "issued", item


def scan(rows):
    grouped = group(rows)
    issued = []
    attr = defaultdict(int)
    for rec_rows in grouped.values():
        for A in rec_rows:
            stage, item = classify(A, rec_rows)
            attr[stage] += 1
            if item is not None:
                issued.append(item)
    attr["starts"] = len(rows)
    attr["issued"] = len(issued)
    return dict(attr), issued


def hits(issued):
    scored = [x for x in issued if x["scored"]]
    rec = sum(1 for x in scored if x["winner"] == "B")
    sim = sum(1 for x in scored if x["pick"] == x["winner"])
    return {
        "issued": len(issued),
        "scored": len(scored),
        "recency": rec,
        "resemblance": sim,
        "diff": rec - sim,
    }


def key(item):
    return (item["tag"], item["rec"], item["src_a"])


def apply_additions(rows, additions):
    existing = {(r["tag"], r["rec"], r["t"]) for r in rows}
    out = [dict(r) for r in rows]
    src = max((r.get("src", 0) for r in out), default=0) + 1
    for a in additions:
        t = float(a["t"])
        opening = float(a["ici1"])
        if opening <= 0:
            raise ValueError("opening must be positive")
        if (a["tag"], a["rec"], t) in existing:
            raise ValueError("added start collides with an existing time")
        existing.add((a["tag"], a["rec"], t))
        out.append(
            {
                "src": src,
                "tag": a["tag"],
                "rec": a["rec"],
                "whale": a["whale"],
                "t": t,
                "dur": opening,
                "ici1": opening,
                "nclicks": 2,
            }
        )
        src += 1
    return out


def preserve(before, after):
    orig = {key(x): x for x in before if x["scored"]}
    now = {key(x): x for x in after}
    lost = bc = winner = pick = moved = 0
    for k, x in orig.items():
        y = now.get(k)
        if y is None or not y["scored"]:
            lost += 1
            continue
        if y["role_b"] != x["role_b"] or y["role_c"] != x["role_c"]:
            bc += 1
        if y["winner"] != x["winner"]:
            winner += 1
        if y["pick"] != x["pick"]:
            pick += 1
        if y["ret_b"] != x["ret_b"] or y["ret_c"] != x["ret_c"]:
            moved += 1
    return {
        "lost_or_unscored": lost,
        "bc_changed": bc,
        "winner_changed": winner,
        "pick_changed": pick,
        "return_moved": moved,
        "orders_preserved": lost == winner == 0,
        "strict_preserve": lost == bc == winner == pick == moved == 0,
    }


def original_forecast_hits(before, after):
    keys = {key(x) for x in before}
    return hits([x for x in after if key(x) in keys])


def cover_count(issued, t, field="disagree_unresolved"):
    n = 0
    for x in issued:
        if field == "disagree_unresolved" and (x["scored"] or x["pick"] == "B"):
            continue
        if field == "issued" and False:
            continue
        d = x["decision"]
        if d + LO <= t <= d + HI:
            n += 1
    return n


def max_cover(issued, times, field="disagree_unresolved"):
    best = 0
    for t in times:
        best = max(best, cover_count(issued, t, field))
    return best
