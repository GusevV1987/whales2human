#!/usr/bin/env python3
"""Toy tests for the shared-timeline completion check."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import order as O


def row(tag, rec, whale, t, opening, src):
    return {
        "src": src,
        "tag": tag,
        "rec": rec,
        "whale": whale,
        "t": t,
        "dur": opening,
        "ici1": opening,
        "nclicks": 2,
    }


def cue_at(issued, t):
    found = [x for x in issued if abs(x["t_a"] - t) < 1e-9]
    assert len(found) == 1, (t, found)
    return found[0]


def history_and_cue(rec, src0, cue_t, cue_open=0.40, b_open=0.20, c_open=0.40):
    # C older, B more recent. Cue opening closer to C, so resemblance picks C.
    return [
        row("toy", rec, "C", cue_t - 8.0, c_open, src0),
        row("toy", rec, "B", cue_t - 4.0, b_open, src0 + 1),
        row("toy", rec, "A", cue_t, cue_open, src0 + 2),
    ]


def test_rebuild_and_picks():
    rows = history_and_cue("obs", 1, 10.0)
    rows += [
        row("toy", "obs", "B", 12.0, 0.20, 4),
        row("toy", "obs", "C", 13.0, 0.40, 5),
    ]
    _, issued = O.scan(rows)
    item = cue_at(issued, 10.0)
    assert item["scored"] is True
    assert item["pick"] == "C"
    assert item["winner"] == "B"
    assert item["role_b"] == "B" and item["role_c"] == "C"


def test_early_return_not_skipped():
    rows = history_and_cue("early", 1, 10.0)
    rows += [
        row("toy", "early", "B", 10.65, 0.20, 4),
        row("toy", "early", "C", 13.0, 0.40, 5),
        row("toy", "early", "B", 14.0, 0.20, 6),
    ]
    _, issued = O.scan(rows)
    item = cue_at(issued, 10.0)
    assert item["early"] is True
    assert item["scored"] is False
    assert item["ret_b"] == 10.65


def test_one_addition_completes_pair():
    rows = history_and_cue("one", 1, 10.0)
    rows.append(row("toy", "one", "B", 12.0, 0.20, 4))
    _, before = O.scan(rows)
    assert cue_at(before, 10.0)["scored"] is False
    after_rows = O.apply_additions(
        rows, [{"tag": "toy", "rec": "one", "whale": "C", "t": 13.0, "ici1": 0.40}]
    )
    _, after = O.scan(after_rows)
    item = cue_at(after, 10.0)
    assert item["scored"] is True
    assert item["winner"] == "B"


def test_overlap_one_start_two_forecasts():
    rows = history_and_cue("ov", 1, 10.0)
    rows += [
        row("toy", "ov", "B", 12.0, 0.20, 4),
        row("toy", "ov", "A", 14.0, 0.40, 5),
        row("toy", "ov", "B", 16.0, 0.20, 6),
    ]
    _, issued = O.scan(rows)
    a = cue_at(issued, 10.0)
    b = cue_at(issued, 14.0)
    assert a["scored"] is False and a["pick"] == "C"
    assert b["scored"] is False and b["pick"] == "C"
    assert O.cover_count([a, b], 17.0, "disagree_unresolved") == 2
    after_rows = O.apply_additions(
        rows, [{"tag": "toy", "rec": "ov", "whale": "C", "t": 17.0, "ici1": 0.40}]
    )
    _, after = O.scan(after_rows)
    assert cue_at(after, 10.0)["scored"] is True
    assert cue_at(after, 14.0)["scored"] is True


def test_history_coupling_can_change_later_labels():
    rows = history_and_cue("hist", 1, 10.0)
    rows += [
        row("toy", "hist", "B", 12.0, 0.20, 4),
        row("toy", "hist", "C", 13.0, 0.40, 5),
        row("toy", "hist", "C", 32.0, 0.40, 6),
        row("toy", "hist", "B", 36.0, 0.20, 7),
        row("toy", "hist", "A", 40.0, 0.40, 8),
        row("toy", "hist", "B", 42.0, 0.20, 9),
        row("toy", "hist", "C", 43.0, 0.40, 10),
    ]
    _, before = O.scan(rows)
    later = cue_at(before, 40.0)
    assert later["scored"] is True
    assert later["role_b"] == "B" and later["role_c"] == "C"
    after_rows = O.apply_additions(
        rows, [{"tag": "toy", "rec": "hist", "whale": "D", "t": 38.0, "ici1": 0.20}]
    )
    _, after = O.scan(after_rows)
    later2 = cue_at(after, 40.0)
    assert later2["role_b"] != later["role_b"] or later2["role_c"] != later["role_c"]


def test_collision_rejected():
    rows = history_and_cue("col", 1, 10.0)
    try:
        O.apply_additions(
            rows, [{"tag": "toy", "rec": "col", "whale": "C", "t": 10.0, "ici1": 0.40}]
        )
    except ValueError:
        return
    raise AssertionError("collision should be rejected")


def scored_miss(rec, src0, cue_t):
    rows = history_and_cue(rec, src0, cue_t)
    rows += [
        row("toy", rec, "B", cue_t + 2.0, 0.20, src0 + 3),
        row("toy", rec, "C", cue_t + 3.0, 0.40, src0 + 4),
    ]
    return rows


def unresolved_b_only(rec, src0, cue_t):
    rows = history_and_cue(rec, src0, cue_t)
    rows.append(row("toy", rec, "B", cue_t + 2.0, 0.20, src0 + 3))
    return rows


def test_multi_addition_can_reverse_and_keep_order():
    rows = scored_miss("obs", 1, 10.0)
    rows += unresolved_b_only("u1", 10, 10.0)
    rows += unresolved_b_only("u2", 20, 10.0)
    _, before = O.scan(rows)
    obs = [x for x in before if x["rec"] == "obs" and abs(x["t_a"] - 10.0) < 1e-9][0]
    u1 = [x for x in before if x["rec"] == "u1" and abs(x["t_a"] - 10.0) < 1e-9][0]
    u2 = [x for x in before if x["rec"] == "u2" and abs(x["t_a"] - 10.0) < 1e-9][0]
    assert obs["scored"] is True and obs["winner"] == "B" and obs["pick"] == "C"
    assert u1["scored"] is False and u2["scored"] is False
    base_named = O.hits([obs])
    assert base_named["diff"] == 1
    adds = [
        {"tag": "toy", "rec": "u1", "whale": "C", "t": 11.2, "ici1": 0.40},
        {"tag": "toy", "rec": "u2", "whale": "C", "t": 11.2, "ici1": 0.40},
    ]
    after_rows = O.apply_additions(rows, adds)
    _, after = O.scan(after_rows)
    obs2 = [x for x in after if x["rec"] == "obs" and abs(x["t_a"] - 10.0) < 1e-9][0]
    u1b = [x for x in after if x["rec"] == "u1" and abs(x["t_a"] - 10.0) < 1e-9][0]
    u2b = [x for x in after if x["rec"] == "u2" and abs(x["t_a"] - 10.0) < 1e-9][0]
    assert obs2["scored"] is True and obs2["winner"] == "B"
    assert u1b["scored"] is True and u1b["winner"] == "C"
    assert u2b["scored"] is True and u2b["winner"] == "C"
    post = O.hits([obs2, u1b, u2b])
    assert post["recency"] == 1 and post["resemblance"] == 2 and post["diff"] == -1


def test_one_addition_cannot_erase_lead_when_cover_is_small():
    rows = scored_miss("m1", 1, 10.0)
    rows += scored_miss("m2", 10, 10.0)
    rows += unresolved_b_only("u1", 20, 10.0)
    _, before = O.scan(rows)
    named = [
        x
        for x in before
        if abs(x["t_a"] - 10.0) < 1e-9 and x["rec"] in {"m1", "m2", "u1"}
    ]
    base = O.hits([x for x in named if x["scored"]])
    assert base["scored"] == 2 and base["diff"] == 2
    unresolved = [x for x in named if (not x["scored"]) and x["pick"] == "C"]
    assert len(unresolved) == 1
    after_rows = O.apply_additions(
        rows, [{"tag": "toy", "rec": "u1", "whale": "C", "t": 11.2, "ici1": 0.40}]
    )
    _, after = O.scan(after_rows)
    named2 = [
        x
        for x in after
        if abs(x["t_a"] - 10.0) < 1e-9 and x["rec"] in {"m1", "m2", "u1"}
    ]
    post = O.hits(named2)
    assert all(x["scored"] for x in named2)
    assert post["diff"] == 1


def main():
    tests = [
        test_rebuild_and_picks,
        test_early_return_not_skipped,
        test_one_addition_completes_pair,
        test_overlap_one_start_two_forecasts,
        test_history_coupling_can_change_later_labels,
        test_collision_rejected,
        test_multi_addition_can_reverse_and_keep_order,
        test_one_addition_cannot_erase_lead_when_cover_is_small,
    ]
    for fn in tests:
        fn()
        print("PASS", fn.__name__)
    print("TOYS", len(tests), "passed")


if __name__ == "__main__":
    main()
