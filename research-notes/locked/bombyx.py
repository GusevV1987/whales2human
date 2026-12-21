"""BOMBYX two-interval test. Input: two unmodified published WAVs. No network."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import pairwise, product
import json
from math import sin, tau
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple
import wave

import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfilt

FS = 50000
MS = 50
CAL = 20 * FS
SOLO, PAIR = (18,), (-26, 1)
SOS = butter(4, [2500, 18000], fs=FS, btype="bandpass", output="sos")
DIGEST = (
    "e51b6cae13fa897689dde42bdd70959d52e17686a144454c09fddde54513acbc",
    "9da84abf0897127e17d0159729de51ff3b6a027220cb89a0a9d3b9c73843586e",
)


def read(p, key, seconds):
    if sha256(p.read_bytes()).hexdigest() != key:
        raise ValueError("Expected the original WAVs in order")
    with wave.open(str(p)) as f:
        assert (f.getframerate(), f.getnchannels(), f.getsampwidth()) == (FS, 2, 2)
        samples = f.readframes(seconds * FS)
    return np.frombuffer(samples, "<i2").reshape(-1, 2).T.astype(float) / 32768


class Peak(NamedTuple):
    t: int
    lag: int
    clipped: bool

    def at(self, ch):
        return self.t + ch * self.lag


def signal(x):
    y = sosfilt(SOS, x)
    return y, np.sqrt(np.maximum(0, uniform_filter1d(y * y, 20, axis=1)))


def level(x):
    return np.median(signal(x[:, :CAL])[1], axis=1)


def peaks(x, floor, radius=750, prefix=False):
    y, e = signal(x)
    # Only complete RMS values can veto a maximum at decision time.
    hi = e[0, :-10]
    is_peak = (hi == maximum_filter1d(hi, 2 * radius + 1, mode="constant")) & (hi >= 5 * floor[0])
    stop = x.shape[1] - (96 if prefix else 20 * MS)
    out = []
    for t in map(int, np.flatnonzero(is_peak)):
        if not 20 * MS <= t < stop:
            continue
        a, b = y[0, t - 30 : t + 30], y[1, t - 96 : t + 96]
        sq = np.cumsum(np.r_[0.0, b * b])
        r = np.correlate(b, a, "valid") / np.sqrt(np.maximum(1e-30, (a @ a) * (sq[60:] - sq[:-60])))
        i = int(abs(r).argmax())
        u = t + i - 66
        if r[i] < 0.65 or r[i] - abs(r[abs(np.arange(len(r)) - i) > 4]).max() < 0.10:
            continue
        if e[1, u - 5 : u + 6].max() < 3 * floor[1]:
            continue
        clip = any(abs(x[j, v - 30 : v + 30]).max() >= 32767 / 32768 for j, v in enumerate((t, u)))
        out.append(Peak(t, i - 66, clip))
    return out


def split(events, centers, keep_clip=False):
    return [[r for r in events if abs(r.lag - c) <= 6 and (keep_clip or not r.clipped)] for c in centers]


def blocks(events):
    return len({v.t // (5 * FS) for v in events})


def support(g):
    return len(g) >= 8 and blocks(g) >= 3


def audit(events, centers):
    result = []
    for start in range(0, 60 * FS, CAL):
        piece = [r for r in events if start <= r.t < start + CAL]
        groups = split(piece, centers)
        other = [r for r in piece if all(abs(r.lag - c) > 6 for c in centers)]
        extra = any(
            support(split(other, [c])[0])
            for c in range(-66, 67)
            if min(abs(c - x) for x in centers) >= 8
        )
        result.append(
            dict(
                total=len(piece),
                clip=sum(r.clipped for r in piece),
                counts=list(map(len, groups)),
                blocks=list(map(blocks, groups)),
                extra=extra,
                stable=all(map(support, groups)),
            )
        )
    return result


def collapse(g):
    keep = []
    for v in g:
        if not keep or v.t - keep[-1].t > 750:
            keep.append(v)
    return keep


def check_reuse(narrow, centers):
    stats = []
    for lo, hi in [(0, CAL), (CAL, 3 * CAL)]:
        a, b = split([r for r in narrow if lo <= r.t < hi], centers)
        shared = [v for v in a if any(abs(v.at(1) - z.at(1)) <= 20 for z in b)]
        close = [v for v in a if v not in shared and any(abs(v.t - z.t) <= 750 for z in b)]
        stats.append(
            dict(
                first=len(a),
                second=len(b),
                blocks=blocks(a),
                reuse=len(shared),
                close=len(close),
                distinct=len(collapse(a)),
                remaining=len(collapse([v for v in a if v not in shared])),
            )
        )
    return stats


def gaps(seq, ch=0):
    return [v.at(ch) - u.at(ch) for u, v in pairwise(seq)]


def issue(groups, v, j):
    a, b = ([u for u in g if u.t <= v.t][-4:] for g in (groups[1 - j], groups[j]))
    if min(len(a), len(b)) < 4:
        return "history"
    for seq in (a, b):
        g = gaps(seq)
        if (
            min(g) < FS // 4
            or max(g) > 14 * FS // 10
            or max(abs(z - median(g)) for z in g) * 5 > median(g)
        ):
            return "pace"
    if not 5 * MS <= v.t - a[-1].t <= median(gaps(a)) or a[-1].at(1) >= v.at(1):
        return "phase"
    return a, b


def reciprocal(groups, x, prefix):
    """Post-score check. Exchange sensors. Demand a unique match each way."""
    mirror = split(peaks(x[::-1], level(x[::-1]), prefix=prefix), tuple(-c for c in PAIR))

    def match(u, v):
        return abs(u.t - v.at(1)) <= 20 and abs(v.t - u.at(1)) <= 20

    def unique(u, g, h):
        pairs = [v for v in h if match(u, v)]
        return len(pairs) == 1 and sum(match(w, pairs[0]) for w in g) == 1

    return [[u for u in g if unique(u, g, h)] for g, h in zip(groups, mirror)]


def questions(x, floor, events, keep_clip=False, mode="primary", extra=None, cache=None):
    count = Counter()

    def assign(nodes, raw, prefix):
        centers = tuple(-c for c in PAIR) if mode == "swapped" else PAIR
        if extra is not None and extra + 96 < raw.shape[1]:
            nodes = sorted(nodes + [Peak(extra, 0, False)])
        groups = split(nodes, centers, keep_clip)
        return reciprocal(groups, raw, prefix) if mode == "mutual" else groups

    groups = assign(events, x, False)
    rows = []
    for j, g in enumerate(groups):
        for i, v in enumerate(g):
            if not CAL <= v.t < 57 * FS:
                continue
            count["anchors"] += 1
            past = issue(groups, v, j)
            if isinstance(past, str):
                count[past] += 1
                continue
            decision = v.t + 20 * MS
            if cache is not None and decision in cache:
                prefix = cache[decision]
            else:
                prefix = peaks(x[:, :decision], floor, prefix=True)
                if cache is not None:
                    cache[decision] = prefix
            early = assign(prefix, x[:, :decision], True)
            assert v in early[j] and issue(early, v, j) == past
            if any(z.t > v.t for line in early for z in line):
                count["buffer"] += 1
                continue
            # Forecast exactly here. Nothing following v is used as a predictor.
            a, b = past
            count["issued"] += 1
            after = g[i + 1 : i + 3]
            if any(v.t < z.t <= decision for line in groups for z in line):
                why = "late_buffer"
            elif len(after) != 2:
                why = "end"
            elif any(not 150 * MS <= d <= 1500 * MS for d in gaps([v] + after)):
                why = "gap"
            else:
                why = "scored"
            count[why] += 1
            rows.append(dict(t=v.t, j=j, a=a, b=b, after=after, status=why))
    return dict(count), sorted(rows, key=lambda r: r["t"])


def terms(row, ch):
    a, b = row["a"], row["b"]
    p, q = median(gaps(b, ch)), median(gaps(a, ch))
    phase = (b[-1].at(ch) + p - a[-1].at(ch)) / q
    return p / MS, gaps(b, ch)[-1] / MS, 10 * sin(tau * phase)


def losses(p, last, x, y, z):
    return dict(
        median=(abs(y - p) + abs(z - p)) / 2,
        last=(abs(y - last) + abs(z - last)) / 2,
        test=(abs(y - p - x) + abs(z - p + x)) / 2,
        reset=(abs(y - p - x) + abs(z - p)) / 2,
        sustained=(abs(y - p - x) + abs(z - p - x)) / 2,
        reverse=(abs(y - p + x) + abs(z - p - x)) / 2,
        first=abs(y - p) - abs(y - p - x),
        second=abs(z - p) - abs(z - p + x),
        B6=abs(y + z - 2 * p),
    )


def score(rows, ch=0):
    sides = []
    for j in (0, 1):
        scores = []
        bounded = []
        for row in rows:
            if row["j"] != j:
                continue
            p, last, x = terms(row, ch)
            if row["status"] != "scored":
                bounded.append(-abs(x))
                continue
            y, z = (d / MS for d in gaps(row["b"][-1:] + row["after"], ch))
            s = losses(p, last, x, y, z)
            scores.append(s)
            bounded.append(s["median"] - s["test"])
        side = dict(n=len(scores), bound=mean(bounded) if bounded else None)
        if scores:
            side.update({k: mean(s[k] for s in scores) for k in scores[0]})
        sides.append(side)
    avg = (
        {k: (sides[0][k] + sides[1][k]) / 2 for k in sides[0] if k != "n"}
        if all(t["n"] for t in sides)
        else {}
    )
    return {"directions": sides, "equal": avg}


def shifts(rows):
    scores = []
    for j in (0, 1):
        keep = [v for v in rows if v["j"] == j and v["status"] == "scored"]
        if not keep:
            return None
        data = [(*terms(r, 0), *[d / MS for d in gaps(r["b"][-1:] + r["after"])]) for r in keep]
        scores.append(
            [
                mean(
                    losses(p, lst, data[i - k][2], y, z)["test"]
                    for i, (p, lst, _, y, z) in enumerate(data)
                )
                for k in range(len(data))
            ]
        )
    actual = sum(s[0] for s in scores) / 2
    values = [(a + b) / 2 for a, b in product(*scores)]
    return [sum(s <= actual + 1e-9 for s in values), len(values)]


def disjoint(rows):
    seen = set()
    for r in rows:
        marks = {p.t for p in r["a"] + r["b"] + r["after"]}
        if r["status"] == "scored" and marks.isdisjoint(seen):
            assert len(marks) == 10
            yield r
            seen.update(marks)


def block(r):
    return r["t"] // (10 * FS) - 2


def analyze(rows):
    kept = [r for r in rows if r["status"] == "scored"]
    return dict(
        score=score(rows),
        secondary=score(rows, 1),
        rotation=shifts(rows),
        blocks=[[sum(block(r) == k and r["j"] == j for r in kept) for k in range(4)] for j in (0, 1)],
        omit=[score([v for v in rows if block(v) != n])["equal"] for n in range(4)],
        forward=score(list(disjoint(rows))),
        backward=score(list(disjoint(reversed(rows)))),
    )


def synthetic():
    # Independent origins, fixed periods. Shifting B5 alone moves the next
    # interval back automatically. Copying that jitter into x is a cheat.
    r = np.random.default_rng(421)
    x = 10 * np.sin(tau * r.random(10000))
    noise = r.normal(0, 10, len(x))
    e = np.abs(noise)
    assert np.allclose((700 + noise) + (700 - noise), 1400)
    return dict(valid=float(np.mean(e - abs(noise - x))), leaked=float(np.mean(e)))


def decide(out):
    study = out["main"]
    if not all(sum(m) >= 8 and sum(c > 0 for c in m) >= 3 for m in study["blocks"]):
        return "Inconclusive coverage"
    e = study["score"]["equal"]
    if any(e[m] - e["test"] < 0.5 for m in ("median", "last", "sustained", "reset", "reverse")):
        return "Retire on gap error"
    hits, n = study["rotation"]
    if hits * 20 > n or min(e["first"], e["second"], e["bound"]) <= 0:
        return "Retire on intervals, shifts or missing cases"
    checks = [
        *study["score"]["directions"],
        study["secondary"]["equal"],
        *study["omit"],
        study["forward"]["equal"],
        out["with_clip"]["score"]["equal"],
    ]
    if not all(z and z["median"] > z["test"] for z in checks):
        return "Fails robustness requirements"
    for key in ("solo", "pair"):
        conf = out[key]
        if not conf["audit"][0]["stable"] or any(s["extra"] for s in conf["audit"] + conf["single"]):
            return "Source control failed"
        if any(s["stable"] or s["extra"] for s in conf["shifted"]):
            return "Shift control failed"
    return "Quantitative screen only. Independent assignment and interference checks required"


def hindsight(rows):
    """Post-score. Grant each row its best possible signed shift."""
    result = []
    wins = Counter()
    for j in (0, 1):
        cases = []
        bounded = []
        for r in rows:
            if r["j"] != j:
                continue
            p, last, _ = terms(r, 0)
            if r["status"] != "scored":
                # Maximum possible advantage over repeating last, |x|<=10.
                bounded.append(-max(abs(p - last), 10))
                continue
            y, z = (d / MS for d in gaps(r["b"][-1:] + r["after"]))
            e = losses(*terms(r, 0), y, z)
            win = e["median"] - e["test"]
            wins["tie" if abs(win) < 1e-9 else "win" if win > 0 else "loss"] += 1
            # Mean of the two absolute errors equals
            # max(|y+z-2p|/2, |(y-z)/2 - x|). The first part cannot move.
            lower = e["B6"] / 2
            cap = max(lower, abs(y - z) / 2 - 10)
            bounded.append(cap - e["last"])
            q = median(gaps(r["a"])) / MS
            alt = 10 * sin(tau * ((r["t"] - r["a"][-1].t) / MS + last) / q)
            cases.append(
                dict(
                    floor=lower,
                    cap=cap,
                    last_floor=abs(y + z - 2 * last) / 2,
                    last_phase=losses(last, last, alt, y, z)["test"],
                )
            )
        if not cases:
            return {}
        result.append(
            dict(all_cap_margin=mean(bounded), **{k: mean(r[k] for r in cases) for k in cases[0]})
        )
    equal = {k: mean(z[k] for z in result) for k in result[0]}
    kept = [r for r in rows if r["status"] == "scored"]
    return dict(
        equal=equal,
        win_vs_median=wins,
        returns=len({v.t for r in kept for v in r["after"]}),
        distinct=len({v.t for r in kept for v in r["a"] + r["b"] + r["after"]}),
    )


def competing(x, wide, floor):
    """Post-score checks from @vezmenov, PR 421 comment 7897338917."""
    y = sosfilt(SOS, x)
    t = 1322675

    def correlations(w):
        a = y[0, t - w : t + w]
        windows = np.lib.stride_tricks.sliding_window_view(y[1, t - w - 66 : t + w + 66], 2 * w)
        c = (windows @ a) / (np.linalg.norm(a) * np.linalg.norm(windows, axis=1))
        return [float(c[66]), float(c[41]), float(max(abs(c[abs(np.arange(133) - 66) > 4])))]

    def internal(g, ch, block):
        values = []
        for v in g:
            if v.t // CAL != block:
                continue
            i = v.at(ch)
            snippet = y[ch, i - 400 : i + 1000]
            r = np.correlate(snippet, snippet, "full")[len(snippet) - 1 :]
            values.append(abs(r / r[0]))
        if not values:
            return None
        smoothed = gaussian_filter1d(np.mean(values, axis=0), 1.3)
        return (150 + int(np.argmax(smoothed[150:450]))) / MS

    # Insert one suggested arrival. Re-issue every decision. Only the
    # primary detector prefix, never modified labels, can be reused.
    cache = {}

    def insert(u):
        return questions(x, floor, wide, extra=u, cache=cache)

    count, rows = insert(t)
    grid = [score(insert(u)[1])["equal"] for u in range(t - 20, t + 21)]
    return dict(
        correlation60=correlations(30),
        correlation40=correlations(20),
        structure=[[[internal(g, ch, k) for k in range(3)] for ch in (0, 1)] for g in split(wide, PAIR)],
        flow=count,
        score=score(rows),
        rotation=shifts(rows),
        hindsight=hindsight(rows),
        range={k: [f(r[k] for r in grid) for f in (min, max)] for k in ("test", "last")},
    )


def run(paths, calibration=False, challenge=False, details=False):
    if not __debug__:
        raise RuntimeError("Run without -O to enable replay checks")
    out = {"jitter": synthetic()}
    for name, p, key, centers in zip(("solo", "pair"), paths, DIGEST, (SOLO, PAIR), strict=True):
        x = read(p, key, 20 if calibration else 61)
        floor = level(x)
        wide = peaks(x, floor)
        narrow = peaks(x, floor, 20)
        advanced = np.array([x[0, :-2500], x[1, 2500:]])
        copy = np.stack([x[0], np.r_[np.zeros(18), x[0, :-18]]])
        out[name] = dict(
            samples=x.shape[1],
            audit=audit(wide, centers),
            shifted=audit(peaks(advanced, level(advanced)), centers),
            single=audit(peaks(copy, level(copy)), SOLO),
            reuse=check_reuse(narrow, (-27, 18) if name == "solo" else PAIR),
        )
        if name == "solo" and challenge:
            other = peaks(x[::-1], level(x[::-1]), 20)
            out["reversed_solo_near_minus27"] = len(split(other, (27,))[0])
        if name == "pair" and not calibration:
            count, rows = questions(x, floor, wide)
            keep, more = questions(x, floor, wide, True)
            out.update(flow=count, main=analyze(rows), with_clip=dict(flow=keep, score=score(more)))
            out["posthoc"] = hindsight(rows)
            if details:
                out["cases"] = rows
            if challenge:
                out["competing"] = competing(x, wide, floor)
                for mode in ("swapped", "mutual"):
                    z = x[::-1] if mode == "swapped" else x
                    check, alt = questions(z, level(z), peaks(z, level(z)), mode=mode)
                    out[mode] = dict(flow=check, study=analyze(alt))
    if not calibration:
        out["decision"] = decide(out)
    return out


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("wav", type=Path, nargs=2)
    ap.add_argument("--calibration", action="store_true")
    ap.add_argument(
        "--challenge",
        action="store_true",
        help="redo sensor order, reciprocal assignment and competing mark",
    )
    ap.add_argument(
        "--details",
        action="store_true",
        help="show local sample indices, lag and saturation per forecast",
    )
    cfg = ap.parse_args()
    print(
        json.dumps(run(cfg.wav, cfg.calibration, cfg.challenge, cfg.details), sort_keys=True, indent=2)
    )
