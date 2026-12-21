"""One vertically separated hydrophone pair. All times are arrivals in 96 kHz samples."""

from dataclasses import dataclass
from math import gcd, ceil
from pathlib import Path
from argparse import ArgumentParser
from bisect import bisect_left
from datetime import timedelta
from base64 import b64encode
from hashlib import md5, sha256
import json
import sys
from collections import Counter
from statistics import median
from itertools import combinations, product
import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d, maximum_filter1d
from scipy.signal import butter, resample_poly, sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cc_files as files

FS = 96000
MS = FS // 1000
SPACING = {4: 9.1, 7: 9.9, 8: 4.88, 10: 4.89, 12: 4.82, 14: 5.03, 17: 9.1, 19: 4.88, 23: 5.03}
GEOMETRIES = tuple(sorted(set(SPACING.values()) | {10.0}))


def load(path):
    """Resample in aligned blocks, with 50 ms padding on both sides."""
    with sf.SoundFile(path) as f:
        hz = f.samplerate
        if hz not in (256000, 288000, 576000) or f.channels != 2 or f.subtype != "PCM_16":
            raise ValueError("Unexpected recording format")
        step = gcd(FS, hz)
        blocks = []
        for i in range(0, len(f), 10 * hz):
            j = min(i + 10 * hz, len(f))
            a = max(i - hz // 20, 0)
            b = min(j + hz // 20, len(f))
            f.seek(a)
            raw = f.read(b - a, dtype="float32")
            if len(raw) != b - a:
                raise ValueError("Missing samples")
            y = resample_poly(raw.T, FS // step, hz // step, axis=1)
            blocks.append(y[:, (i - a) * FS // hz : (j - a) * FS // hz].copy())
        return np.concatenate(blocks, axis=1)


def band(x, lo, hi):
    sos = butter(3, (lo, hi), btype="bandpass", output="sos", fs=FS).astype("f4")
    return sosfilt(sos, x)


def power(x):
    e = np.sqrt(np.maximum(0, uniform_filter1d(x * x, 24)))
    floor = np.median(e[: len(e) // FS * FS].reshape(-1, FS)[:, ::24], axis=1)
    return e, np.maximum(floor, 1e-10)


def match(x, y, t, width):
    a = x[t - 48 : t + 96].astype(float)
    z = y[t - 48 - width : t + 96 + width].astype(float)
    en = np.cumsum(np.r_[0.0, z * z])
    corr = np.correlate(z, a) / np.sqrt(np.maximum((en[144:] - en[:-144]) * (a @ a), 1e-20))
    j = int(np.argmax(np.abs(corr)))
    rival = float(np.abs(corr)[np.abs(np.arange(len(corr)) - j) > 12].max())
    return j - width, float(corr[j]), rival


@dataclass(frozen=True)
class Mark:
    t: int
    lag: int
    sign: int
    level: float
    shape: np.ndarray
    spectrum: np.ndarray
    band_lags: tuple


def characterize(x, t):
    a = x[t - 48 : t + 96].astype(float)
    a /= max(1e-12, np.linalg.norm(a))
    # 17 equal-width bins covering 3 to 20 kHz, 500 Hz FFT spacing.
    v = np.abs(np.fft.rfft(a * np.hanning(len(a)), n=192)[6:40]).reshape(17, 2)
    spec = np.sqrt((v * v).sum(axis=1))
    spec /= max(1e-12, np.linalg.norm(spec))
    return a, spec


def detect(data, spacing):
    width = ceil(spacing / 1400 * FS)
    nominal = spacing / 1500 * FS
    x, y = band(data, 3000, 20000)
    e0, m0 = power(x)
    e1, m1 = power(y)
    local = maximum_filter1d(e0, size=10 * MS + 1)
    peaks = np.flatnonzero((local == e0) & (e0 > 0))
    peaks = peaks[(peaks > FS + 10 * MS) & (peaks < len(x) - 10 * MS)]
    peaks = peaks[e0[peaks] >= 4 * m0[peaks // FS - 1]]
    counts = Counter(peaks=len(peaks))
    active = []
    for t in map(int, peaks):
        lag, sim, rival = match(x, y, t, width)
        if abs(sim) < 0.65 or abs(sim) - rival < 0.10:
            counts["weak_or_multiple"] += 1
        elif not 0.30 * nominal <= -lag <= width:
            counts["direction"] += 1
        elif np.max(e1[t + lag - 15 : t + lag + 16]) < 3 * m1[t // FS - 1]:
            counts["weak_second"] += 1
        else:
            active.append((t, lag, 1 if sim >= 0 else -1, float(e0[t] / m0[t // FS - 1])))
    del e0, m0, e1, m1, local, y
    counts["full_band"] = len(active)
    delays = [[] for _ in active]
    for lo, hi in [(3000, 9000), (9000, 20000)]:
        u, v = band(data, lo, hi)
        for j, (t, lag, sign, level) in enumerate(active):
            offset, s, _ = match(u, v, t, width)
            if abs(offset - lag) <= 8 and s * sign >= 0.40:
                delays[j].append(offset)
        del u, v
    hits = []
    partial = []
    for (t, lag, sign, level), offsets in zip(active, delays):
        if len(offsets) != 2:
            counts["bands_disagree"] += 1
            partial.append((t, lag))
            continue
        hits.append(Mark(t, lag, sign, level, *characterize(x, t), tuple(offsets)))
    counts["kept"] = len(hits)
    return hits, partial, counts


def regular(gaps):
    return (
        min(gaps) >= 0.35 * FS
        and max(gaps) <= 1.30 * FS
        and max(abs(v - median(gaps)) for v in gaps) <= 0.20 * median(gaps)
    )


def gaps(seq, channel=0):
    t = [z.t + channel * z.lag for z in seq]
    return [v - u for u, v in zip(t, t[1:])]


def distinguish(a, b, nominal, moving):
    # Neither time offset nor shape by itself identifies an animal.
    cross = list(product(a, b))
    if min(abs(u.lag - v.lag) for u, v in cross) < 0.1 * nominal:
        return "delay"
    offsets = [u.t - v.t for u, v in cross]
    if any(sum(abs(q - d) <= 5 * MS for q in offsets) >= 3 for d in offsets):
        return "copy"
    own = list(combinations(a, 2)) + list(combinations(b, 2))

    def similarity(pairs):
        wave = [max(abs(np.correlate(u.shape, v.shape, "full")[119:168])) for u, v in pairs]
        power = [u.spectrum @ v.spectrum for u, v in pairs]
        return median(wave), median(power)

    # A common emitter may be moving. Compare all ordered triples with missed marks.
    for left, right in product(combinations(a, 3), combinations(b, 3)) if moving else ():
        if all(abs(x - y) <= 0.004 * FS + 0.02 * (x + y) for x, y in zip(gaps(left), gaps(right))):
            # Narrow time-only guard for filtered echoes. In the wider range
            # also require waveform evidence. Keep both earlier versions available.
            if moving == "guard":
                x, y = gaps(left), gaps(right)
                # Linear interpolation removes a constant difference in path rates.
                residual = abs(x[0] * y[1] - x[1] * y[0]) / min(sum(x), sum(y))
                if residual <= MS:
                    return "linear_copy"
            if moving in ("combined", "guard") and all(
                abs(x - y) <= 0.002 * FS + 0.01 * (x + y) for x, y in zip(gaps(left), gaps(right))
            ):
                return "moving_copy"
            shape, _ = similarity(list(zip(left, right)))
            if moving == "strict" or shape >= 0.65:
                return "moving_copy"
    if any(x >= y for x, y in zip(similarity(cross), similarity(own))):
        return "shape"
    return "separate"


def build(hits, spacing, length, minimum=60 * FS, maximum=118 * FS, moving="guard"):
    """Form histories in chronological order, independent of the next pulse."""
    active = {}
    serial = 0
    nominal = spacing * FS / 1500
    tol = 0.04 * nominal
    labels = {}
    queries = []
    counts = Counter()
    for z in hits:
        t = z.t
        active = {k: q for k, q in active.items() if t - q[-1].t <= 1.5 * FS}
        partners = [
            k for k, q in active.items() if abs(q[-1].lag - z.lag) <= tol and q[-1].sign == z.sign
        ]
        if len(partners) > 1:
            for k in partners:
                del active[k]
            counts["ambiguous"] += 1
            continue
        if not partners:
            serial += 1
            active[serial] = [z]
            labels[t] = serial
            continue
        key = partners[0]
        seq = active[key]
        if t - seq[-1].t <= 40 * MS:
            counts["near_repeat"] += 1
            continue
        labels[t] = key
        seq.append(z)
        if not minimum <= t < maximum:
            continue
        if t + FS * 1.5 + 20 * MS > length:
            counts["end"] += 1
            continue
        b = seq[-4:]
        if len(b) < 4 or not regular(gaps(b)):
            continue
        counts["B"] += 1
        choices = []
        for k, q in active.items():
            if k == key or len(q) < 5:
                continue
            a = q[-5:]
            g = gaps(a)
            if (
                not regular(g[:3])
                or not 0.35 * FS <= g[-1] <= 1.30 * FS
                or not 20 * MS <= t - a[-1].t < median(g[:3])
            ):
                continue
            test = distinguish(a, b, nominal, moving)
            counts[test] += 1
            if test == "separate":
                choices.append((a[-1].t, k, a))
        if choices:
            _, source, a = max(choices, key=lambda hit: hit[0])
            counts["paired"] += 1
        else:
            source, a = 0, []
        queries.append((key, b, source, a))
    counts["tracks"] = serial
    return queries, labels, counts


def predict(a, b, channel):
    g = gaps(b, channel)
    m = median(g)

    def update(change):
        return m * (1 + 0.1 * float(np.clip(change, -0.2, 0.2)))

    result = dict(history=m, last=g[-1], own=update(g[-1] / m - 1))
    if a:
        x = gaps(a, channel)
        change = x[-1] / median(x[:3]) - 1
        result.update(added=update(change), opposite=update(-change))
    return result


def verify(query, labels, hits, partial, spacing):
    """Search once from the anchor. Never select the outcome nearest a forecast."""
    key, b, source, a = query
    z = b[-1]
    tol = 0.04 * spacing * FS / 1500
    row = {
        "B": key,
        "A": source,
        "time": z.t,
        "B_marks": [v.t for v in b],
        "A_marks": [v.t for v in a],
        "predictions": [predict(a, b, i) for i in range(2)],
    }
    for v in hits:
        if v.t <= z.t:
            continue
        if v.t - z.t > 1.5 * FS:
            break
        if abs(v.lag - z.lag) > tol:
            continue
        if v.t - z.t <= 20 * MS or v.t + v.lag <= z.t + 20 * MS:
            row["status"] = "early"
        elif labels.get(v.t) != key:
            row["status"] = "ambiguous"
        elif any(z.t < t < v.t and abs(lag - z.lag) <= tol for t, lag in partial):
            row["status"] = "competing"
        else:
            row["status"] = "scored"
            row["target"] = v.t
            row["actual"] = [v.t - z.t, v.t + v.lag - z.t - z.lag]
        return row
    row["status"] = "missing"
    return row


def analyze(data, spacing, check_prefix=False):
    hits, partial, screen = detect(data, spacing)
    questions, labels, counts = build(hits, spacing, len(data[0]))
    if check_prefix and questions:
        # Prior to checking the following mark, discard every sample past the decision.
        def signature(u):
            return (u[0], u[2], [(e.t, e.lag, e.sign) for e in u[1] + u[3]], predict(u[3], u[1], 0))

        for q in [u for u in questions if u[2]] or questions[:1]:
            bound = q[1][-1].t + 20 * MS
            early = detect(data[:, :bound], spacing)[0]
            qs = build(early, spacing, len(data[0]))[0]
            v = next(u for u in qs if u[1][-1].t == q[1][-1].t)
            files.ensure(signature(v) == signature(q), "Prefix changed")
            counts["prefix"] += 1
    rows = [verify(q, labels, hits, partial, spacing) for q in questions]
    strict = build(hits, spacing, len(data[0]), moving="strict")[0]
    keep = {(b[-1].t, source) for _, b, source, a in strict if source}
    for row in rows:
        row["strict"] = (row["time"], row["A"]) in keep
    return dict(screen=screen, counts=counts, rows=rows)


def alignment(times, start, x):
    """File-level diagnostic on unique marks inside the first minute, never a track label."""
    subset = times[bisect_left(times, start) : bisect_left(times, start + timedelta(seconds=60))]
    idx = np.unique(np.rint([(t - start).total_seconds() * 1000 for t in subset]).astype(int))
    idx = idx[(idx >= 2000) & (idx < 58000)]
    result = dict(rows=len(subset), usable=len(idx), ok=False)
    if len(idx) < 20:
        return result
    e = power(band(x[: 60 * FS], 3000, 20000))[0].reshape(-1, MS).max(axis=1)
    base = np.median(e.reshape(-1, 500), axis=1).repeat(500)
    sal = maximum_filter1d(np.clip(np.log(np.maximum(e / np.maximum(2 * base, 1e-9), 1)), 0, 3), 3)
    vals = sal[idx[:, None] + np.arange(-1000, 1001)]
    i = int(np.argmax(vals[::2].mean(axis=0)))
    test = vals[1::2].mean(axis=0)
    rank = int(np.sum(test >= test[i]))
    gain = float(test[i] - np.median(test))
    return dict(result, offset=i - 1000, rank=rank, gain=gain, ok=(rank <= 20 and gain >= 0.25))


def measure(meta, root, times):
    path = root / meta["filename"]
    drift = int(meta["drift"])
    ss = SPACING[drift]
    head = sf.info(path)
    files.ensure(
        path.stat().st_size == int(meta["bytes"])
        and b64encode(md5(path.read_bytes()).digest()).decode() == meta["md5Hash"],
        "Audio changed",
    )
    data = load(path)
    start = files.origin(path.name)
    d = alignment(times[drift], start, data[0])
    if meta["set"] == "test":
        files.ensure(d["rows"] >= 50, "First-minute count")
    # The first and last second of the shifted signal never wrap.
    displaced = analyze(np.stack((data[0, :-FS], data[1, FS:])), ss)
    alternate = analyze(data, 10.0) if drift in (4, 17) else None
    return dict(
        name=path.name,
        date=str(start.date()),
        drift=drift,
        hz=head.samplerate,
        frames=head.frames,
        alignment=d,
        original=analyze(data, ss, True),
        displaced=displaced,
        alternate=alternate,
    )


def errors(r, ch=0):
    t = r["actual"][ch]
    return {k: abs(v - t) / MS for k, v in r["predictions"][ch].items()}


def cohort(results, version="original", single=False, strict=False):
    # Group by date (each test file is on a different day).
    selected = {}
    for r in results:
        key = r["date"]
        base = r.get(version) or r["original"]
        for q in base["rows"]:
            if q["status"] == "scored" and (single or (q["A"] and (not strict or q["strict"]))):
                selected.setdefault(key, []).append((r["drift"], q))
    return selected


def average(groups, keys, ch=0):
    if not groups:
        return {}
    return {
        k: float(np.mean([np.mean([errors(row, ch)[k] for _, row in rows]) for rows in groups.values()]))
        for k in keys
    }


def rotations(groups):
    rng = np.random.default_rng(23)
    effects = []
    for day in sorted(groups):
        rows = [row for _, row in groups[day]]
        pred = np.array([q["predictions"][0]["history"] for q in rows])
        change = np.array([q["predictions"][0]["added"] / p - 1 for q, p in zip(rows, pred)])
        target = np.array([q["actual"][0] for q in rows])
        indices = np.arange(len(rows))[None, :] - np.r_[0, rng.integers(len(rows), size=999)][:, None]
        diff = np.abs(target - pred) - np.abs(target - pred * (1 + change[indices]))
        effects.append(diff.mean(axis=1) / MS)
    mean = np.mean(effects, axis=0)
    return (1 + int(np.sum(mean[1:] >= mean[0] - 1e-10))) / 1000


def omissions(groups):
    """Remove one day, one drift or any use of a single local path."""
    scores = []
    for how in ("day", "drift", "path"):

        def ids(day, drift, q):
            if how == "day":
                return (day,)
            if how == "drift":
                return (drift,)
            return ((day, q["A"]), (day, q["B"]))

        items = {k for day, g in groups.items() for d, q in g for k in ids(day, d, q)}
        savings = []
        for k in sorted(items):
            left = {}
            for day, g in groups.items():
                for d, q in g:
                    if k not in ids(day, d, q):
                        left.setdefault(day, []).append((d, q))
            if left:
                loss = average(left, ["history", "added"])
                savings.append(loss["history"] - loss["added"])
        print(how, "omissions", len(savings), "range", (min(savings), max(savings)) if savings else None)
        if how != "path":
            scores.append(len(savings) == len(items) and bool(items) and min(savings) > 0)
    return all(scores)


def bound(results):
    byday = {}
    for r in results:
        for row in r["original"]["rows"]:
            if not row["A"] or row["status"] == "early":
                continue
            p = row["predictions"][0]
            width = abs(p["history"] - p["added"]) / MS
            lo, hi = -width, width
            if row["status"] == "scored":
                loss = errors(row)
                lo = hi = loss["history"] - loss["added"]
            byday.setdefault(r["date"], []).append([lo, hi])
    if byday:
        return np.mean([np.mean(v, axis=0) for v in byday.values()], axis=0).tolist()


def report(results, part, fresh_ok=False):
    keys = ["history", "added", "opposite", "own", "last"]
    files.ensure(
        part == "pilot" or len({r["date"] for r in results}) == len(results) == 21, "Incomplete dates"
    )
    for r in results:
        q = r["original"]["rows"]

        def summary(pairs):
            return dict(Counter(x["status"] for x in pairs))

        pair = [v for v in q if v["A"]]
        print(r["name"], r["hz"], r["alignment"], r["original"]["screen"], dict(r["original"]["counts"]))
        print("all", summary(q), "paired", summary(pair), "shifted", dict(r["displaced"]["counts"]))
        print(
            "scores", average(cohort([r]), keys), average(cohort([r], single=True), ["history", "last"])
        )
    own = cohort(results, single=True)
    print(
        "All history-only tests",
        sum(map(len, own.values())),
        len(own),
        average(own, ["history", "last"]),
    )
    print("Date-equal bound with unverifiable returns", bound(results))
    if part == "pilot":
        print("Development only")
        return
    groups = cohort(results)
    drifts = {d for g in groups.values() for d, q in g}
    support = sum(len(g) >= 20 for g in groups.values()) >= 4 and len(drifts) >= 2
    aligned = all(r["alignment"]["ok"] for r in results if r["date"] in groups)
    displaced = sum(r["displaced"]["counts"]["paired"] for r in results)
    print(
        "Dates with scores",
        len(groups),
        "drifts",
        len(drifts),
        "support",
        support,
        "contributing clocks",
        aligned,
        "shifted pairs",
        displaced,
    )
    if not groups:
        print("Inconclusive, no paired score")
        return
    main = average(groups, keys)
    diff = main["history"] - main["added"]
    other = average(groups, keys, 1)
    stable = omissions(groups)
    tail = rotations(groups)
    every = all(
        average({k: g}, keys)["history"] > average({k: g}, keys)["added"] for k, g in groups.items()
    )
    candidate = (
        diff >= 0.1
        and stable
        and every
        and tail <= 0.05
        and main["added"] < min(main[k] for k in keys if k != "added")
    )
    print("Primary MAE", main, "saving", diff, "tail", tail, "every date", every, "omissions", stable)
    print(
        "Second sensor MAE",
        other,
        "strict",
        average(cohort(results, strict=True), keys),
        "10 m for 4 and 17 only",
        average(cohort(results, version="alternate"), keys),
    )
    verdict = "Inconclusive"
    if support and aligned and displaced == 0 and fresh_ok:
        if diff <= 0:
            verdict = "Retire on channel 0"
        elif candidate and other["history"] - other["added"] >= 0.1:
            verdict = "Candidate on both sensors"
    print(verdict, "on the receiver test. Fresh controls passed:", fresh_ok)


def passes_controls(data):
    if set(data) != set(map(str, GEOMETRIES)):
        return False
    return all(
        d["variable16"]["pairs"] == 0 and d["pair0"]["files"] >= 1 and d["pair-wide0"]["files"] >= 8
        for d in data.values()
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("outside", type=Path)
    p.add_argument("set", choices=["pilot", "test"])
    p.add_argument("destination", type=Path, help="new JSONL file outside checkout")
    p.add_argument("--checks", type=Path, help="fresh controls JSON for the test")
    a = p.parse_args()
    fresh_ok = False
    if a.set == "test":
        if a.checks is None:
            p.error("Supply the controls JSON via --checks")
        raw = a.checks.read_bytes()
        print("Fresh controls SHA-256", sha256(raw).hexdigest())
        fresh_ok = passes_controls(json.loads(raw))
    times = files.marks(a.outside)
    all_results = []
    with a.destination.open("x") as out:
        for meta in files.table():
            if meta["set"] != a.set:
                continue
            result = measure(meta, a.outside, times)
            all_results.append(result)
            print(json.dumps(result, sort_keys=True), file=out, flush=True)
    report(all_results, a.set, fresh_ok)
