"""Test the previously hashed rank-only bounds against the released intervals."""

import argparse
import csv
from collections import Counter
from decimal import Decimal
from hashlib import sha256
from statistics import mean, median
import json
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from interval_bounds import read, collect, S05, NS, summarize

BOUNDS = "72a42ebee2fe38f226f429e1cccbb9ddcf6eb1987dd8087d16fc8bfa8e33436d"


def measured(path):
    if sha256(path.read_bytes()).hexdigest() != S05:
        raise ValueError("Input mismatch")
    durations = {}
    marks = {}
    us = {}
    good = {}
    with path.open(encoding="utf-8-sig") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            us[i] = round(float(r["TfS"]) * 1_000_000)
            values = [r["ICI" + str(k)] or "0" for k in range(1, 40)]
            gaps = [round(float(v) * 1_000_000) for v in values]
            while gaps and not gaps[-1]:
                gaps.pop()
            good[i] = bool(gaps) and min(gaps) > 0
            cur = round(Decimal(r["TfS"]) * NS)
            clicks = [cur]
            for gap in values:
                clicks.append(clicks[-1] + round(Decimal(gap) * NS))
            if not all(x <= y for x, y in zip(clicks, clicks[1:])):
                raise ValueError("Decreasing times")
            durations[i] = clicks[-1] - cur
            marks[i] = set(clicks)
    return durations, marks, us, good


def assign(rows, durations, replace=None):
    live = []
    predicted = {}
    for r in rows:
        live = [(stop, k) for stop, k in live if stop >= r.t]
        k = max((q for _, q in live), default=0) + 1
        predicted[r.row] = k
        end = r.t + (
            replace[1] if replace and r.row == replace[0] else durations[r.row]
        )
        live.append((end, k))
    return predicted


def sharpness(files, limits, truth, past, marks):
    rng = random.Random(159)
    tested = Counter()
    records = {}
    witness = Counter()
    for recording, rows in files.items():
        labels = {r.row: r.k for r in rows}
        assert assign(rows, truth) == labels
        low = {r.row: limits[r.row].low for r in rows}
        high = {
            r.row: (
                limits[r.row].high - 1
                if limits[r.row].high is not None
                else rows[-1].t - r.t + NS
            )
            for r in rows
        }
        assert assign(rows, low) == labels and assign(rows, high) == labels
        for _ in range(16):
            inside = {i: rng.randint(low[i], high[i]) for i in low}
            assert assign(rows, inside) == labels
        for r in rows:
            i = r.row
            bound = limits[i]
            assert bound.low <= truth[i] and (
                bound.high is None or truth[i] < bound.high
            )
            tested["inside_actual"] += 1
            if bound.low > 0:
                assert assign(rows, truth, (i, bound.low - 1)) != labels
                tested["below_necessary"] += 1
            if bound.high is not None:
                assert assign(rows, truth, (i, bound.high)) != labels
                tested["upper_excluded"] += 1
            if i in past:
                prev = past[i]
                if r.t in marks[prev]:
                    tested["simultaneous_abstain"] += 1
                else:
                    tested["strict_future"] += 1
                    witness[prev] += 1
                    if max(marks[prev]) <= r.t:
                        tested["strict_fail"] += 1
            if bound.high is not None and bound.high <= NS:
                assert truth[i] < NS
            if bound.low >= NS:
                assert truth[i] >= NS
        records[recording] = summarize(limits[i] for i in labels)
    tested.update(
        distinct_witnesses=len(witness),
        reused_witnesses=sum(n >= 2 for n in witness.values()),
        most_uses=max(witness.values()),
        strict_fail=0,
    )
    widths = [b.high - b.low for b in limits.values() if b.high is not None]
    return dict(
        coverage=dict(tested),
        records=records,
        median_finite_width_ms=median(widths) / 1e6,
        narrowest_ms=min(widths) / 1e6,
    )


def neighbors(ids, k, i):
    current = k[ids[i]]
    left = next((q for q in range(i - 1, -1, -1) if k[ids[q]] == current), None)
    right = next((q for q in range(i + 1, len(ids)) if k[ids[q]] == current), None)
    return left, right


def eligible(seq, lft, i, right, us, good):
    if lft is None or right is None:
        return "edge"
    if max(us[seq[i]] - us[seq[lft]], us[seq[right]] - us[seq[i]]) > 30_000_000:
        return "long"
    if i == lft + 1 or right == i + 1:
        return "no_other"
    rows = seq[lft : right + 1]
    if not all(good[r] for r in rows):
        return "quality"
    if any(us[y] - us[x] <= 2000 for x, y in zip(rows, rows[1:])):
        return "tie"
    return "keep"


def mask_screen(files, truth, us, good, limits):
    stats = Counter()
    selected = []
    for rec, rows in files.items():
        seq = sorted([z.row for z in rows], key=lambda i: (us[i], f"S05:{i}"))
        classes = {r.row: r.k for r in rows}
        starts = {r.row: r.t for r in rows}
        options = []
        for i, _ in enumerate(seq):
            left, right = neighbors(seq, classes, i)
            status = eligible(seq, left, i, right, us, good)
            stats[status] += 1
            if status == "keep":
                options.append((right, left, i))
        last = -1
        for right, left, i in sorted(options):
            group = seq[left : right + 1]
            r = seq[i]
            disjoint = left > last
            if disjoint:
                last = right
            label = classes[r]
            # At a fixed onset, alter the endpoint only. We do not refit any published score.
            altered = assign(rows, truth, (r, 1000))
            assert altered[r] == label
            prev, nxt = neighbors(seq, altered, i)
            assert prev == left
            changed = altered != classes
            role_change = any(
                (classes[j] == label) != (altered[j] == label) for j in group
            )
            status = eligible(seq, prev, i, nxt, us, good)
            bound = limits[r]
            assert changed == (
                1000 < bound.low or (bound.high is not None and 1000 >= bound.high)
            )
            neighbor = seq[
                left if us[r] - us[seq[left]] <= us[seq[right]] - us[r] else right
            ]
            base = truth[neighbor]
            loose = starts[seq[right]] - starts[r]
            assert bound.high is not None and 0 < bound.high <= loose
            upper = min(base, loose - 1)
            limited = max(bound.low, min(base, bound.high - 1))
            errors = [abs(truth[r] - v) for v in (base, upper, limited)]
            assert errors[0] >= errors[1] >= errors[2]
            selected.append(
                dict(
                    row=r,
                    recording=rec,
                    disjoint=disjoint,
                    binary=len({classes[j] for j in group}) == 2,
                    role=label,
                    positive=bound.low > 0,
                    upper_tighter=bound.high < loose,
                    changed=changed,
                    partition_changed=role_change,
                    next_changed=nxt != right,
                    post=status,
                    errors_ns=errors,
                )
            )
    assert (
        len(selected) == 1419
        and sum(x["disjoint"] for x in selected) == 394
        and sum(x["binary"] for x in selected) == 754
    )
    return stats, selected


def score(items):
    if not items:
        return {"n": 0}
    info = {
        k: sum(r[k] for r in items)
        for k in (
            "positive",
            "upper_tighter",
            "changed",
            "partition_changed",
            "next_changed",
        )
    }
    return dict(
        n=len(items),
        **info,
        post=dict(Counter(r["post"] for r in items)),
        error_ms=[mean(v) / 1e6 for v in zip(*(r["errors_ns"] for r in items))],
        prediction_changed=sum(r["errors_ns"][0] != r["errors_ns"][2] for r in items),
    )


def report(cache, projection, src, save):
    if sha256(cache.read_bytes()).hexdigest() != BOUNDS:
        raise ValueError("Rerun the stripped-table check")
    files = read(projection)
    limits, parents = collect(files)
    with cache.open() as stored:
        entries = list(csv.DictReader(stored))
    assert len(entries) == len(limits) and all(
        (int(r["lower_ns"]), int(r["upper_ns"]) if r["upper_ns"] else None)
        == (limits[int(r["row"])].low, limits[int(r["row"])].high)
        for r in entries
    )
    truth, marks, us, good = measured(src)
    verified = sharpness(files, limits, truth, parents, marks)
    flow, items = mask_screen(files, truth, us, good, limits)
    if save:
        with save.open("x") as f:
            for x in items:
                print(json.dumps(x), file=f)
    results = {"all": score(items)}
    for k in ("disjoint", "binary"):
        results[k] = score([x for x in items if x[k]])
    for rec in files:
        results[rec] = score([x for x in items if x["recording"] == rec])
    omit = {}
    for rec in files:
        group = [x for x in items if x["recording"] != rec]
        other = [
            limits[r.row]
            for name, events in files.items()
            if name != rec
            for r in events
        ]
        omit[rec] = dict(mask=score(group), bounds=summarize(other))
    return dict(
        verification=verified,
        counts=summarize(limits.values()),
        mask_flow=flow,
        results=results,
        omissions=omit,
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("projection", type=Path)
    ap.add_argument("bounds", type=Path)
    ap.add_argument("source", type=Path)
    ap.add_argument("--rows", type=Path)
    args = ap.parse_args()
    print(
        json.dumps(
            report(args.bounds, args.projection, args.source, args.rows), indent=2
        )
    )
