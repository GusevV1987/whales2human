#!/usr/bin/env python3
"""Regenerate and verify the 15-insertion shared-timeline certificate.

Loads pinned tables through the sibling order checker. Prints aggregates
only. Missing marks stay unresolved. The completion is hypothetical.
"""
from __future__ import annotations

import argparse
import importlib.util
import hashlib
import math
import sys
from collections import defaultdict
from pathlib import Path

DEC = 0.600
HIST = 30.0
LO = 0.100
HI = 12.0
SEP = 0.025
OPENING = 0.20
DEV = ("sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a")
LATER = ("sw091a", "sw097a", "sw100b", "sw103a", "sw115b", "sw133a", "sw134a")
# Frozen regeneration order: published development views, starting at sw090a.
SEARCH_TAGS = DEV[6:] + DEV[:6]
EXPECTED_S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
EXPECTED_S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


def load_checker(path: Path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != "bc5ff104c75a333cd555d681dbb0610aa0df19cd825cc1f2eb898f320a01bb82":
        raise ValueError("Expected the pinned sibling loader")
    spec = importlib.util.spec_from_file_location("order_check", path)
    if spec is None or spec.loader is None:
        raise SystemExit("cannot load input checker")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def log_ratio(a, b):
    if a is None or b is None or a <= 0 or b <= 0:
        return None
    return abs(math.log(a / b))


def group(rows, tags):
    by = defaultdict(list)
    wanted = set(tags)
    for r in rows:
        if r["tag"] in wanted:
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
        return None
    times = [r["t"] for r in history] + [tA]
    if len(times) != len(set(times)):
        return None
    for r in history:
        if (not r["ici_complete"]) or r["end"] is None or r["end"] > tA:
            return None
    if A["ici1"] is None or A["ici1"] <= 0 or (tA + A["ici1"]) > d + 1e-12:
        return None
    for r in rec_rows:
        if r is A:
            continue
        if tA <= r["t"] <= d:
            return None
    B, C = ranked[0], ranked[1]
    if B["t"] == C["t"]:
        return None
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

    early = (rb is not None and 0 < (rb["t"] - d) < LO) or (
        rc is not None and 0 < (rc["t"] - d) < LO
    )
    both = in_win(rb) and in_win(rc)
    close = both and abs(rb["t"] - rc["t"]) <= SEP
    scored = both and (not close) and (not early)
    winner = None if not scored else ("B" if rb["t"] < rc["t"] else "C")
    return {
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
        "scored": scored,
        "winner": winner,
    }


def scan(rows, tags):
    grouped = group(rows, tags)
    issued = []
    starts = 0
    for tag in tags:
        starts += sum(1 for r in rows if r["tag"] == tag)
        recs = sorted({r["rec"] for r in rows if r["tag"] == tag})
        for rec in recs:
            rec_rows = grouped[(tag, rec)]
            for A in rec_rows:
                item = classify(A, rec_rows)
                if item is not None:
                    issued.append(item)
    return starts, issued, grouped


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
    src = max((r["src"] for r in out), default=0) + 1
    date_of = {(r["tag"], r["rec"]): r.get("date", "") for r in rows}
    for a in additions:
        t = float(a["t"])
        opening = float(a["ici1"])
        if opening <= 0:
            raise SystemExit("opening must be positive")
        mark = (a["tag"], a["rec"], t)
        if mark in existing:
            raise SystemExit("added start collides with an existing time")
        existing.add(mark)
        out.append(
            {
                "src": src,
                "tag": a["tag"],
                "rec": a["rec"],
                "date": date_of.get((a["tag"], a["rec"]), ""),
                "whale": a["whale"],
                "t": t,
                "dur": opening,
                "end": t + opening,
                "ici1": opening,
                "nclicks": 2,
                "ici_complete": True,
            }
        )
        src += 1
    return out


def local_scan(rows, tag, rec):
    local = [r for r in rows if r["tag"] == tag and r["rec"] == rec]
    local.sort(key=lambda r: (r["t"], r["src"]))
    issued = []
    for A in local:
        item = classify(A, local)
        if item is not None:
            issued.append(item)
    return issued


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
        "strict_preserve": lost == bc == winner == pick == moved == 0,
    }


def original_hits(before, after):
    keys = {key(x) for x in before}
    return hits([x for x in after if key(x) in keys])


def evaluate(base_rows, base_issued, additions):
    if not additions:
        issued = base_issued
    else:
        rows = apply_additions(base_rows, additions)
        issued = list(base_issued)
        touched = []
        seen = set()
        for a in additions:
            mark = (a["tag"], a["rec"])
            if mark not in seen:
                seen.add(mark)
                touched.append(mark)
        for tag, rec in touched:
            issued = [x for x in issued if not (x["tag"] == tag and x["rec"] == rec)]
            issued.extend(local_scan(rows, tag, rec))
    return {
        "issued": issued,
        "preserve": preserve(base_issued, issued),
        "orig": original_hits(base_issued, issued),
        "all": hits(issued),
    }


def propose(x):
    adds = [
        {
            "tag": x["tag"],
            "rec": x["rec"],
            "whale": x["role_c"],
            "t": x["decision"] + LO,
            "ici1": OPENING,
        }
    ]
    tb = x["ret_b"]
    tc = x["decision"] + LO
    need_b = tb is None or tb <= tc + SEP or not (LO <= (tb - x["decision"]) <= HI)
    if need_b:
        adds.append(
            {
                "tag": x["tag"],
                "rec": x["rec"],
                "whale": x["role_b"],
                "t": x["decision"] + 0.200,
                "ici1": OPENING,
            }
        )
    return adds


def search_order(issued):
    ordered = []
    for tag in SEARCH_TAGS:
        ordered.extend([x for x in issued if x["tag"] == tag])
    return ordered


def regenerate(rows, issued):
    current = []
    base = evaluate(rows, issued, current)
    existing = {(r["tag"], r["rec"], r["t"]) for r in rows}
    for x in search_order(issued):
        if x["scored"] or x["pick"] == "B" or x["early"]:
            continue
        adds = propose(x)
        if any((a["tag"], a["rec"], a["t"]) in existing for a in adds):
            continue
        ev = evaluate(rows, issued, current + adds)
        if not ev["preserve"]["strict_preserve"]:
            continue
        if ev["orig"]["diff"] < base["orig"]["diff"] or (
            ev["orig"]["diff"] == base["orig"]["diff"]
            and ev["all"]["diff"] < base["all"]["diff"]
        ):
            current = current + adds
            base = ev
            for a in adds:
                existing.add((a["tag"], a["rec"], a["t"]))
            if base["orig"]["diff"] <= -1 and base["all"]["diff"] <= -1:
                break
    changed = True
    while changed and current:
        changed = False
        for i in range(len(current)):
            trial = current[:i] + current[i + 1 :]
            ev = evaluate(rows, issued, trial)
            if (
                ev["preserve"]["strict_preserve"]
                and ev["orig"]["diff"] <= -1
                and ev["all"]["diff"] <= -1
            ):
                current = trial
                changed = True
                break
    return current


def full_verify(rows, issued, additions):
    new_rows = apply_additions(rows, additions)
    _, new_issued, _ = scan(new_rows, DEV)
    existing = {(r["tag"], r["rec"], r["t"]) for r in rows}
    collisions = sum(
        1 for a in additions if (a["tag"], a["rec"], float(a["t"])) in existing
    )
    return {
        "additions": len(additions),
        "recordings": len({(a["tag"], a["rec"]) for a in additions}),
        "openings": sorted({float(a["ici1"]) for a in additions}),
        "time_collisions": collisions,
        "issued": len(new_issued),
        "original_forecasts": original_hits(issued, new_issued),
        "completed_table": hits(new_issued),
        "preserve": preserve(issued, new_issued),
    }


def expect(cond, message):
    if not cond:
        raise SystemExit(message)


def main(argv=None):
    here = Path(__file__).resolve().parent
    p = argparse.ArgumentParser()
    p.add_argument("--s19a", type=Path, required=True)
    p.add_argument("--s01", type=Path, required=True)
    p.add_argument("--loader", type=Path, default=here.parent / "order" / "check.py")
    args = p.parse_args(argv)

    expect(args.loader.is_file(), "missing sibling input loader")
    checker = load_checker(args.loader)
    expect(checker.sha256_file(args.s19a) == EXPECTED_S19A, "retagged table hash mismatch")
    expect(checker.sha256_file(args.s01) == EXPECTED_S01, "dialogue table hash mismatch")
    print("HASH_OK")

    rows = checker.load_s19a(args.s19a)
    starts, issued, _ = scan(rows, DEV)
    base = hits(issued)
    expect(starts == 2462, "development start count changed")
    expect(base["issued"] == 256 and base["scored"] == 77, "issued or paired count changed")
    expect(base["recency"] == 47 and base["resemblance"] == 37, "baseline score changed")
    print("BASELINE", base)

    _, later, _ = scan(rows, LATER)
    later_hits = hits(later)
    expect(
        later_hits["issued"] == 27
        and later_hits["scored"] == 4
        and later_hits["recency"] == 2
        and later_hits["resemblance"] == 2,
        "later baseline changed",
    )
    print("LATER", later_hits)

    s01_rows = checker.load_s01(args.s01)
    _, s01_issued, _ = scan(s01_rows, DEV)
    s01_hits = hits(s01_issued)
    expect(
        s01_hits["issued"] == 290
        and s01_hits["scored"] == 96
        and s01_hits["recency"] == 57
        and s01_hits["resemblance"] == 43,
        "dialogue baseline changed",
    )
    print("DIALOGUE", s01_hits)

    empty = evaluate(rows, issued, [])
    expect(empty["orig"]["diff"] == 10 and empty["all"]["diff"] == 10, "empty control failed")
    print("EMPTY_CONTROL", empty["orig"])

    additions = regenerate(rows, issued)
    cert = full_verify(rows, issued, additions)
    expect(cert["additions"] == 15, "regenerated insertion count is not 15")
    expect(cert["recordings"] == 4, "regenerated recording count is not 4")
    expect(cert["openings"] == [0.2], "opening gap changed")
    expect(cert["time_collisions"] == 0, "regenerated starts collide")
    expect(cert["preserve"]["strict_preserve"], "observed paired orders were not preserved")
    expect(
        cert["original_forecasts"]
        == {"issued": 256, "scored": 101, "recency": 55, "resemblance": 56, "diff": -1},
        "original-forecast certificate changed",
    )
    expect(cert["issued"] == 293, "completed issued count changed")
    expect(
        cert["completed_table"]
        == {"issued": 293, "scored": 104, "recency": 58, "resemblance": 59, "diff": -1},
        "completed-table certificate changed",
    )
    print("CERTIFICATE", cert)
    print("CERTIFICATE_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
