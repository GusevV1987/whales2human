"""A prefix cannot know that it is the end. Forecast before classifying any next mark."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import pairwise
import json
from pathlib import Path
from statistics import mean
import sys
import xlrd
import numpy as np

CODE = Path(__file__).resolve().parents[2] / "experiments"
sys.path.insert(0, str(CODE))
from third_click import read, Call, DAYS, micros  # noqa: E402


def primary(root):
    records = read(root / "S01/sperm-whale-dialogues.csv")
    return {key: v for key, v in records.items() if key[:6] in DAYS}


def extra(root):
    pins = {
        r.split()[1]: r.split()[0]
        for r in (CODE / "inputs.sha256").read_text().splitlines()
    }
    data = defaultdict(list)
    alt = defaultdict(list)
    fname = "S88A/dswp-2014-2016-retagged-maor-2025.csv"
    pins[fname] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    skip = Counter()
    for name in sorted(k for k in pins if k.startswith("S04/") or k == fname):
        path = root / name
        if sha256(path.read_bytes()).hexdigest() != pins[name]:
            raise ValueError(path.name)
        if name == fname:
            for i, r in enumerate(csv.DictReader(path.open(encoding="utf-8-sig")), 2):
                if r["Tag"] != "sw103a":
                    continue
                g = tuple(
                    micros(r["ICI" + str(j)])
                    for j in range(1, int(Decimal(r["nClicks"])))
                )
                data[r["REC"]].append(
                    Call(i, r["REC"], r["Whale"], micros(r["TsTo"]), g, "2016-04-12")
                )
            continue
        rec, tag = path.stem, path.name[:6]
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        if rec in ("sw140b_Coda_27", "sw143a_Coda_8"):
            skip["disputed"] += sheet.nrows - 1
            continue
        if not set(sheet.col_values(1, 1)) <= {0, 1}:
            skip["no role"] += sheet.nrows - 1
            continue
        dest = alt if tag == "sw140a" else data
        day = "2018-05-23" if tag == "sw143a" else "2018-05-20"
        for j in range(1, sheet.nrows):
            marks = [Decimal(str(x)) for x in sheet.row_values(j)[4:] if x != ""]
            gaps = tuple(micros(b - a) for a, b in pairwise(marks))
            dest[rec].append(
                Call(
                    j + 1,
                    rec,
                    str(int(sheet.cell_value(j, 1))),
                    micros(marks[0]),
                    gaps,
                    day,
                )
            )
    return (
        data,
        {**{k: v for k, v in data.items() if not k.startswith("sw140b")}, **alt},
        skip,
    )


@dataclass(frozen=True, order=True)
class Mark:
    t: int
    row: int
    click: int
    role: str
    start: int
    interval: int | None
    valid: bool


def listen(calls):
    stream = []
    for c in calls:
        for k, t in enumerate(c.clicks(), 1):
            stream.append(
                Mark(
                    t,
                    c.row,
                    k,
                    c.role,
                    c.start,
                    c.gaps[k - 2] if k > 1 else None,
                    c.valid(k - 1),
                )
            )
    return sorted(stream)


def propose(history):
    """Accepts only an ordered list of clicks through the prediction instant."""
    t = history[-1].t
    if len(history) > 1 and history[-2].t == t:
        return "anchor tie", None
    a = history[-1]
    if a.click < 3:
        return "before 3", None
    if not a.valid or not (30000 <= a.interval <= 230000):
        return "A pace", None
    if t - history[-2].t <= 2000:
        return "recent competing", None
    b = next((r for r in reversed(history[:-1]) if r.role != a.role), None)
    if b is None:
        return "no B", None
    if sum(r.t == b.t for r in history) != 1:
        return "B tie", None
    if b.start >= a.start:
        return "B already entered", None
    if not 50000 <= t - b.t <= 20000000:
        return "age", None
    if b.interval is None or not b.valid or not 30000 <= b.interval <= 230000:
        return "B pace", None
    P, Q = a.interval, b.interval
    delta = t + 15000 - b.t
    projected = b.t + ((delta + Q - 1) // Q) * Q - t
    assert 15000 <= projected < 15000 + Q
    return "different" if abs(P - Q) >= 20000 else "similar", dict(
        anchor=a.row,
        k=a.click,
        prior=b.row,
        bk=b.click,
        A=a.role,
        B=b.role,
        t=t,
        P=P,
        Q=Q,
        running=projected,
    )


def later(row, future, calls):
    """All fields here, including the source's ending, are outcomes or diagnostics."""
    if not future:
        return dict(kind="no later mark")
    z = future[0]
    dt = z.t - row["t"]
    if dt < 15000 or dt > 600000:
        return dict(kind="outside")
    if len(future) > 1 and future[1].t - z.t <= 2000:
        return dict(kind="tied or close")
    if z.row == row["anchor"]:
        kind = "A continues"
    elif z.role == row["A"]:
        kind = "other A"
    elif z.role != row["B"]:
        kind = "other role"
    elif z.click == 1:
        kind = "B entry"
    else:
        kind = "B continues"
    following = next((r for r in future if r.row == row["anchor"]), None)
    dx = following.t - row["t"] if following else None
    unsplit = False
    if kind == "B entry":
        c = calls[z.row]
        unsplit = (
            c.valid(2) and max(abs(x - row["P"]) for x in (dt, *c.gaps[:2])) > 10000
        )
    return dict(
        kind=kind, dt=dt, mark=z.row, mark_k=z.click, next_A=dx, nonsplit=unsplit
    )


def extract(tables):
    rows = []
    counts = Counter()
    for name, calls in sorted(tables.items()):
        lookup = {c.row: c for c in calls}
        assert len(lookup) == len(calls) and all(c.role for c in calls)
        seq = listen(calls)
        counts["calls"] += len(calls)
        counts["marks"] += len(seq)
        for i, a in enumerate(seq):
            if i + 1 < len(seq) and seq[i + 1].t == a.t:
                counts["anchor tie"] += 1
                continue
            label, record = propose(seq[: i + 1])
            counts[label] += 1
            if record is None:
                continue
            # Truncate every coda independently. No declaration of the last
            # click or remaining count is given to the input function.
            known = [m for m in seq if m.t <= a.t]
            assert propose(known) == (label, record)
            day = lookup[a.row].date or DAYS[name[:6]]
            result = later(record, seq[i + 1 :], lookup)
            rows.append(dict(day=day, rec=name, grade=label, **record, **result))
    keys = [(r["rec"], r["mark"]) for r in rows if r["kind"] == "B entry"]
    assert len(keys) == len(set(keys))
    return rows, counts


def partition(v, key):
    d = defaultdict(list)
    for r in v:
        d[key(r)].append(r)
    return d


def equal(v, func):
    if not v:
        return None
    return mean(
        mean(func(r) for r in g) for g in partition(v, lambda x: x["day"]).values()
    )


def errors(v):
    def absdiff(row, k):
        pred = dict(
            P=row["P"],
            Q=row["Q"],
            running=row["running"],
            early=row["P"] / 2,
            late=row["P"] * 1.5,
        )[k]
        return abs(pred - row["dt"])

    report = dict(
        n=len(v), days=len({x["day"] for x in v}), records=len({x["rec"] for x in v})
    )
    for c in ("P", "Q", "running", "early", "late"):
        report[c] = dict(
            ms=equal(v, lambda r: absdiff(r, c) / 1000),
            hit=equal(v, lambda r: absdiff(r, c) <= 10000),
            total=sum(absdiff(r, c) <= 10000 for r in v),
        )
    return report


def rotate(v):
    rng = np.random.default_rng(431)
    sums = defaultdict(lambda: np.zeros(10000))
    n = Counter()
    for key, g in sorted(partition(v, lambda r: (r["rec"], r["A"], r["B"])).items()):
        if len(g) < 2:
            continue
        d = g[0]["day"]
        actual = np.array([x["dt"] for x in g])
        forecast = np.array([x["P"] for x in g])
        e = np.array([abs(actual - np.roll(forecast, i)).sum() for i in range(len(g))])
        sums[d] += e[np.r_[0, rng.integers(0, len(g), size=9999)]]
        n[d] += len(g)
    if not n:
        return None
    scores = np.mean([sums[d] / n[d] for d in n], axis=0) / 1000
    return dict(
        n=sum(n.values()),
        days=len(n),
        actual_ms=float(scores[0]),
        reference=float(scores[1:].mean()),
        tail=float((1 + np.count_nonzero(scores[1:] <= scores[0] + 1e-10)) / 10000),
    )


def judge(rows, tally, grade="different"):
    v = [r for r in rows if r["grade"] == grade]
    target = [r for r in v if r["kind"] == "B entry"]
    sham = [r for r in v if r["kind"] == "A continues"]
    after = [r for r in target if r["next_A"] is not None]
    nonsplit = [r for r in target if r["nonsplit"]]
    observed = errors(target)
    fake = errors(sham)
    continued = errors(after)
    safe = errors(nonsplit)
    shift = rotate(target)
    own = equal(after, lambda r: abs(r["next_A"] - r["P"]) / 1000)
    dates = partition(target, lambda r: r["day"])
    omit = {}
    for day in dates:
        subset = [r for r in target if r["day"] != day]
        omit[day] = equal(
            subset, lambda r: (abs(r["Q"] - r["dt"]) - abs(r["P"] - r["dt"])) / 1000
        )
    support = observed["n"] >= 20 and observed["days"] >= 3
    hit = observed["P"]
    succeeds = bool(
        support
        and all(
            hit["ms"] + 5 <= observed[k]["ms"]
            and hit["hit"] + 0.1 <= observed[k]["hit"]
            for k in ("Q", "running")
        )
        and all(hit["ms"] < observed[k]["ms"] for k in ("late", "early"))
        and min(omit.values()) > 0
    )
    defend = bool(
        succeeds
        and fake["n"]
        and hit["hit"] > fake["P"]["hit"]
        and own is not None
        and continued["P"]["ms"] < own
        and all(
            e["n"] >= 20 and e["days"] >= 3 and e["P"]["ms"] < e["Q"]["ms"]
            for e in (continued, safe)
        )
        and shift
        and shift["n"] >= 20
        and shift["days"] >= 3
        and shift["tail"] <= 0.05
    )
    decision = (
        "inconclusive"
        if not support
        else "retire"
        if not succeeds
        else "fails guards"
        if not defend
        else "requires transfer"
    )
    return dict(
        verdict=decision,
        flow=tally,
        types=Counter(x["kind"] for x in v),
        entries=observed,
        sham=fake,
        continuation=continued,
        own_next_ms=own,
        nonsplit=safe,
        rotation=shift,
        omitting=omit,
        each_day={k: errors(q) for k, q in dates.items()},
    )


def test():
    b = Call(1, "x", "b", 0, (120000,))
    a = Call(2, "x", "a", 330000, (100000, 100000))
    label, row = propose(listen([a, b]))
    assert label == "different" and row["P"] == 100000 and row["running"] == 70000
    z = Call(3, "x", "b", 630000, (100000, 100000))
    future = listen([z])
    m = later(row, future, {3: z})
    assert m["kind"] == "B entry" and m["dt"] == 100000 and not m["nonsplit"]
    assert later(row, [], {})["kind"] == "no later mark"
    assert later(row, future[:1] + [future[0]], {})["kind"] == "tied or close"
    assert judge([], Counter())["verdict"] == "inconclusive"


if __name__ == "__main__":
    from contextlib import redirect_stdout

    p = ArgumentParser(description=__doc__)
    p.add_argument("root", nargs="?", type=Path)
    p.add_argument("--rows", type=Path)
    args = p.parse_args()
    test()
    if not args.root:
        print("Synthetic handoff and boundary checks passed")
        sys.exit(0)
    with redirect_stdout(sys.stderr):
        first = primary(args.root)
        main, alt, skipped = extra(args.root)
    report = dict(skipped=skipped)
    cases = []
    for label, table in (("dialogue", first), ("transfer", main), ("alternate", alt)):
        rows, total = extract(table)
        report[label] = dict(
            primary=judge(rows, total), similar=judge(rows, total, "similar")
        )
        cases.extend(dict(sample=label, **r) for r in rows)
    if args.rows:
        with args.rows.open("x", newline="") as f:
            w = csv.DictWriter(
                f, fieldnames=sorted(set().union(*(r.keys() for r in cases)))
            )
            w.writeheader()
            w.writerows(cases)
    print(json.dumps(report, indent=2, sort_keys=True))
