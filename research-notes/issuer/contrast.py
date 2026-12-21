"""Conditional comparison of two possible source roles in the same recorded history."""

from argparse import ArgumentParser
from bisect import bisect_right
from collections import defaultdict, Counter
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from math import log, log1p
from pathlib import Path
from statistics import mean
import json
import sys

src = Path(__file__).resolve().parents[1] / "onset"
if (
    sha256((src / "compare.py").read_bytes()).hexdigest()
    != "2cadd42aa7918e6e330716fa3439a3e9dec3e79f7baba0449526b1798f797004"
):
    raise ValueError("Use the pinned annotation parser")
sys.path.insert(0, str(src))
import compare as c  # noqa:E402

D = c.D
STAGES = ("tag", "voice", "cluster", "age", "prior")


@dataclass(frozen=True)
class Pause:
    origin: int
    length: int
    hit: bool
    voice: tuple
    cluster: int


def cohort(track, names, censor):
    ends = {}
    for r in track:
        k = len(ends)
        if not k or r.start > ends[k] + 30 * D:
            k += 1
        r.cluster = k
        ends[k] = max(r.last, ends.get(k, r.last))
    streams = defaultdict(list)
    blocked = [r.last for r in track if r.role == "1.0" and not r.complete]
    flags = [r for r in track if r.taken]
    skipped = Counter()
    for r in track:
        if not r.role:
            skipped["unassigned"] += 1
        if r.role == "0.0":
            streams[names[r.index]].append(r)
    kept = []
    for key, rows in streams.items():
        for i, a in enumerate(rows):
            b = rows[i + 1] if i + 1 < len(rows) else None
            t = a.last
            event = (
                b is not None and b.cluster == a.cluster and t < b.start <= t + 60 * D
            )
            stop = b.start if event else min(t + 60 * D, ends[a.cluster])
            for z in blocked + [v.start for v in flags]:
                if t < z < stop:
                    stop, event = z, False
            # A different row censoring the interval at the exact target
            # time does not erase that event. A flagged target itself does.
            marked = b is not None and b.taken and b.start <= stop
            veto = marked and not censor
            if censor and marked:
                event = False
            if not a.complete:
                reason = "unknown_end"
            elif (
                a.taken
                or veto
                or any(v.start <= t and v.last >= t - 60 * D for v in flags)
            ):
                reason = "duplicate"
            elif b and b.start <= t:
                reason = "overlap"
            elif any(z <= t < z + 3 * D for z in blocked):
                reason = "blocked"
            elif stop <= t:
                reason = "no_followup"
            else:
                kept.append(Pause(t, stop - t, event, key, a.cluster))
                reason = "event" if event else "censored"
            skipped[reason] += 1
    return kept, skipped


def risk(pauses, dt):
    return [p for p in pauses if p.length >= dt]


def onset_set(track, names):
    return [
        (
            r.start,
            None if r.role == "1.0" else names[r.index],
            names[r.index][0],
            r.cluster,
        )
        for r in track
        if not r.taken and r.role
    ]


def prepare(root, censor):
    names = {
        i: (r["REC"], r["Whale"])
        for i, r in enumerate(
            c.table(root / "S88A/dswp-2014-2016-retagged-maor-2025.csv", c.RETAG), 2
        )
    }
    day, tracks = c.load(root)
    total = Counter()
    tables = []
    obs = 0
    want = Fraction(0)
    for tag, rows in sorted(tracks.items()):
        pauses, counts = cohort(rows, names, censor)
        total.update(counts)
        if not pauses:
            continue
        records = onset_set(rows, names)
        tables.append((day[tag], records, pauses))
        w = [t for t, k, rec, g in records if k is None]

        def exposed(t):
            return bisect_right(w, t) > bisect_right(w, t - D)

        for p in pauses:
            if not p.hit:
                continue
            choices = risk(pauses, p.length)
            obs += int(exposed(p.origin + p.length))
            want += Fraction(
                sum(exposed(x.origin + p.length) for x in choices), len(choices)
            )
    n = total["event"] + total["censored"]
    print(
        "Censor target", censor, dict(total), n, obs, round(float(want), 5), flush=True
    )
    assert (n, total["event"], obs) == (1779 if censor else 1774, 1617, 275)
    assert round(float(want), 2) == (156.12 if censor else 156.35)
    return tables, dict(
        counts=dict(total), intervals=n, observed=obs, expected=float(want)
    )


def source(rows, starts, p, dt, lead):
    cut = p.origin + dt - lead
    start = bisect_right(starts, cut - D)
    marks = [
        (t, k)
        for t, k, rec, g in rows[start : bisect_right(starts, cut)]
        if k != p.voice
    ]
    if len(marks) != 1:
        return None
    t, k = marks[0]
    # At lag L the history is (t_decision-60-L+.25,t_decision-1-L].
    seen = set()
    for _, a, rec, g in rows[bisect_right(starts, cut - 60 * D + D // 4) : start]:
        if rec == p.voice[0] and g == p.cluster and a != p.voice:
            seen.add(a is None)
    return (int(k is None), p.voice, p.cluster, int(cut - t >= D // 2), len(seen) == 2)


def gains(y, w, n):
    f = w / n
    return (y * log(1.5) - log1p(0.5 * f), -y * log(1.5) - log1p(-f / 3))


def collect(tables, lead):
    eligible = [Counter() for _ in STAGES]
    cases = [defaultdict(list) for _ in STAGES]
    for day, rows, pauses in tables:
        starts = [r[0] for r in rows]
        for p in pauses:
            if not p.hit:
                continue
            dt = p.length
            a = source(rows, starts, p, dt, lead)
            if a is None:
                continue
            pool = [source(rows, starts, q, dt, lead) for q in risk(pauses, dt)]
            options = [u for u in pool if u is not None]
            for j in range(len(STAGES)):
                if j:
                    if j == 4 and not a[j]:
                        break
                    options = [q for q in options if q[j] == a[j]]
                assert a in options
                n = len(options)
                w = sum(u[0] for u in options)
                eligible[j]["events"] += 1
                eligible[j]["rivals"] += int(n > 1)
                if 0 < w < n:
                    cases[j][day].append((a[0], w, n))
    return {s: stats(cases[i], eligible[i]) for i, s in enumerate(STAGES)}


def stats(byday, counts):
    details = {}
    for k, rows in sorted(byday.items()):
        z = sum(y for y, w, n in rows)
        e = sum(Fraction(w, n) for y, w, n in rows)
        direct, reverse = zip(*(gains(*r) for r in rows))
        details[k] = dict(
            n=len(rows),
            wearer=z,
            expected=float(e),
            gain=mean(direct),
            reverse=mean(reverse),
            derivative_sign=(1 if z > e else -1 if z < e else 0),
        )
    ds = list(details.values())
    n = sum(v["n"] for v in ds)
    good = [v for v in ds if v["n"] >= 5]
    z = sum(v["wearer"] for v in ds)
    table = dict(
        counts=counts,
        informative=n,
        wearer=z,
        large_dates=len(good),
        dates=len(ds),
        by_date=details,
        status="inconclusive",
    )
    if not ds:
        return table
    wins = True
    for key in ["gain", "reverse"]:
        table[key] = mean(v[key] for v in ds)
        table[key + "_event"] = sum(v["n"] * v[key] for v in ds) / n
    signs = set(v["derivative_sign"] for v in ds)
    table["no_common_gain"] = 0 in signs or len(signs) > 1
    if len(ds) > 1:
        table["worst_date_omission"] = min(
            mean(b["gain"] for b in ds if b is not a) for a in ds
        )
    if n >= 40 and len(good) >= 4 and min(z, n - z) >= 10:
        wins = all(
            table["gain" + s] > max(0, table["reverse" + s]) for s in ("", "_event")
        )
        table["status"] = (
            "lead" if wins and all(v["gain"] > 0 for v in good) else "retire"
        )
    return table


def toy():
    v = ("rec", "2")
    p = Pause(D, 2 * D, True, v, 1)
    a = c.Event(1, "tag", "0.0", 0, 2, (D,))
    b = c.Event(2, "tag", "0.0", 2 * D, 2, (D,))
    x = c.Event(3, "tag", "1.0", 2 * D, 2, (D,), taken=True)
    ns = {1: v, 2: v, 3: ("rec", "1")}
    assert cohort([a, b, x], ns, False)[0][0].hit
    b.taken = True
    assert not cohort([a, b, x], ns, True)[0][0].hit
    assert not cohort([a, b, x], ns, False)[0]
    assert risk([p, Pause(0, D, False, v, 1)], D)[1].hit is False
    rows = [
        (0, None, "rec", 1),
        (D // 2, ("rec", "3"), "rec", 1),
        (D, v, "rec", 1),
        (2 * D, None, "rec", 1),
        (2 * D + 1, None, "rec", 1),
    ]
    starts = [r[0] for r in rows]
    assert source(rows, starts, p, D + D // 4, D // 4) == (1, v, 1, 0, True)
    assert source(rows, starts, p, D + D // 4 + 1, D // 4) is None
    assert source(rows, starts, p, D // 4, D // 4) == (0, v, 1, 1, False)
    assert abs(gains(1, 2, 2)[0]) < 1e-15 and gains(0, 0, 2) == (0, 0)
    for y in [0, 1]:
        assert abs(gains(y, 1, 3)[0] - gains(1 - y, 2, 3)[1]) < 1e-15
    mix = [(int(i < 3), 1, 2) for i in range(5)]
    assert sum(gains(*r)[0] for r in mix) > 0 > sum(gains(*r)[1] for r in mix)
    fake = stats({"first": [(1, 1, 2)], "last": [(0, 1, 2)]}, {})
    assert fake["no_common_gain"] and fake["status"] == "inconclusive"
    print("Synthetic checks passed", flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    p = ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path, nargs="?")
    p.add_argument("report", type=Path, nargs="?")
    args = p.parse_args()
    toy()
    if args.data:
        assert args.report and not args.report.exists()
        results = {}
        for alternative in [False, True]:
            series, check = prepare(args.data, alternative)
            results["censor" if alternative else "exclude"] = dict(
                startup=check,
                leads={str(k): collect(series, k * D // 1000) for k in [250, 0, 500]},
            )
        with args.report.open("x") as f:
            json.dump(results, f, indent=2, allow_nan=False)
