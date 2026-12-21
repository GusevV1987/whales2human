"""Receiver-only replication and fifth-mark control. See guadeloupe-plan.md.

Only local, pinned inputs and derived statistics. No playback. Open the publisher
ZIP directly or supply a folder of the identical WAVs and a SHA-256 manifest.
"""

from __future__ import annotations
import argparse
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta
from hashlib import sha256
import io
import json
from pathlib import Path
import zipfile
import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, sosfilt
import soundfile as sf

RATE = 256_000
MS = RATE // 1000
WIDTH = 64
SIDE = 192
REG = 128
FILTER = butter(4, (4000, 30000), "bandpass", fs=RATE, output="sos")
MODES = ("short", "positive", "long")
SIZE = 7_865_129_049
TAIL = "ead9f43e27dbd34a31a8b1a412938c41853f08b9a887583a35352a8229699e30"
DAY = datetime(2025, 3, 9, 12, 30)
ROOT = "Data_ATALANTE_Bruit_Guadeloupe/"


def filename(i):
    return (DAY + timedelta(minutes=i)).strftime("SBW1597_%Y%m%d_%H%M%S.wav")


class Audio:
    def __init__(self, path, pin=None):
        self.path = Path(path)
        self.pins = {}
        self.archive = None
        if pin:
            for line in Path(pin).read_text().splitlines():
                digest, name = line.split()
                self.pins[name] = digest
        if self.path.is_file():
            with self.path.open("rb") as f:
                f.seek(-131072, 2)
                if sha256(f.read()).hexdigest() != TAIL or f.tell() != SIZE:
                    raise ValueError("Archive size or published directory mismatch")
            self.archive = zipfile.ZipFile(self.path)
            names = sorted(self.archive.namelist())
            if names != [ROOT + filename(i) for i in range(241)]:
                raise ValueError("Wrong member list")
        elif not self.pins:
            raise ValueError("Directory replay needs manifest")

    def raw(self, i):
        name = filename(i)
        if self.archive is not None:
            info = self.archive.getinfo(ROOT + name)
            if info.file_size != 46_080_324 or info.compress_type != 8:
                raise ValueError("Wrong member size or type")
            data = self.archive.read(info)
        else:
            data = (self.path / name).read_bytes()
        digest = sha256(data).hexdigest()
        if self.pins and digest != self.pins.get(name):
            raise ValueError("Wrong WAV digest for " + name)
        return data, digest


def decode(data):
    with sf.SoundFile(io.BytesIO(data)) as s:
        if (s.channels, s.frames, s.samplerate, s.subtype) != (
            1,
            60 * RATE,
            RATE,
            "PCM_24",
        ):
            raise ValueError("Unexpected WAV format")
        return s.read(dtype="float64")


@dataclass(frozen=True)
class Echo:
    start: int
    other: int
    lag: int
    similarity: float


@dataclass(frozen=True)
class Run:
    marks: tuple
    period: int

    @property
    def end(self):
        return self.marks[-1].start

    @property
    def lag(self):
        return self.marks[-1].lag

    @property
    def footprint(self):
        return {x for e in self.marks for x in (e.start, e.other)}


def pulses(y):
    if len(y) % RATE:
        raise ValueError("Expected full seconds")
    frames = y.reshape((-1, WIDTH))
    # Use prior whole seconds only. A stable energy ceiling uses 3ms to either side.
    energy = np.sum(frames * frames, axis=1)
    cut = np.median(energy.reshape((-1, RATE // WIDTH)), axis=1)
    loud = energy.reshape((-1, RATE // WIDTH))[1:] >= 16 * cut[:-1, None]
    active = energy > 0
    active[: RATE // WIDTH] = False
    active[RATE // WIDTH :] &= loud.ravel()
    active &= energy == maximum_filter1d(energy, 2 * (3 * MS // WIDTH) + 1)
    centers = np.nonzero(active)[0] * WIDTH + WIDTH // 2
    return centers[centers < len(y) - 4 * MS]


def similarity(y, a, b, left=-REG, right=REG):
    """Best normalized waveform match over allowed sample shifts at b."""
    segment = y[a - SIDE : a + SIDE]
    patch = y[b - SIDE + left : b + SIDE + right]
    total = np.concatenate(([0.0], np.cumsum(np.square(patch))))
    power = total[2 * SIDE :] - total[: -2 * SIDE]
    direct = float(segment @ segment)
    if direct <= 0:
        return 0, 0.0, 0.0
    c = np.correlate(patch, segment, mode="valid") / np.sqrt(
        np.maximum(power, 1.0e-30) * direct
    )
    j = int(np.argmax(np.abs(c)))
    return left + j, float(c[j]), float(power[j] / direct)


def echoes(y, peaks):
    found = {m: [] for m in MODES}
    candidates = Counter()
    for name, lo, hi in (("short", 12 * MS, 54 * MS), ("long", 60 * MS, 102 * MS)):
        left_index = np.searchsorted(peaks, peaks + lo - REG)
        right_index = np.searchsorted(peaks, peaks + hi + REG, side="right")
        candidates[name] = int(sum(right_index - left_index))
        for p, first, last in zip(peaks, left_index, right_index, strict=True):
            if first == last:
                continue
            a = int(p)
            for q in peaks[first:last]:
                b = int(q)
                diff = b - a
                shift, c, ratio = similarity(
                    y, a, b, max(-REG, lo - diff), min(REG, hi - diff)
                )
                if abs(c) < 0.65 or not 0.07**2 <= ratio <= 1:
                    continue
                if name == "long" and c >= 0:
                    continue
                mode = "positive" if c > 0 else name
                found[mode].append(Echo(a, b, diff + shift, c))
    return candidates, found


def select(edges):
    left = Counter(e.start for e in edges)
    right = Counter(e.other for e in edges)
    used = []
    loss = Counter()
    for e in edges:
        if left[e.start] > 1:
            loss["duplicate_start"] += 1
        elif right[e.other] > 1:
            loss["shared_end"] += 1
        elif e.start in right:
            loss["earlier_reflection"] += 1
        else:
            used.append(e)
    assert len(used) + sum(loss.values()) == len(edges)
    assert len({p for e in used for p in (e.start, e.other)}) == len(used) * 2
    return used, loss


def histories(events):
    """One candidate per last mark, with its most recent qualifying predecessors."""
    out = []
    counts = Counter()
    for j, end in enumerate(events):
        previous = []
        for i in range(j - 1, -1, -1):
            if abs(events[i].lag - end.lag) <= MS:
                previous.append(events[i])
                if len(previous) == 3:
                    break
        for n in (2, 3, 4):
            if len(previous) < n - 1:
                continue
            group = tuple(reversed(previous[: n - 1])) + (end,)
            lag = [x.lag for x in group]
            if max(lag) - min(lag) > MS:
                continue
            counts[f"tight{n}"] += 1
            gaps = sorted(q.start - p.start for p, q in zip(group, group[1:]))
            median = (gaps[(n - 2) // 2] + gaps[(n - 1) // 2]) // 2
            if gaps[0] < 350 * MS or gaps[-1] > 1500 * MS:
                continue
            if 100 * max(abs(x - median) for x in gaps) > 15 * median:
                continue
            counts[f"regular{n}"] += 1
            if n == 4:
                out.append(Run(group, median))
    return out, counts


def lag_separation(a, b):
    x = [e.lag for e in a.marks]
    z = [e.lag for e in b.marks]
    return max(min(x) - max(z), min(z) - max(x))


def same_offset(a, b):
    shift = [x.start - y.start for x, y in zip(a.marks, b.marks, strict=True)]
    return max(shift) - min(shift) <= 3 * MS


def duplicate_check(a, b, y):
    duplicates = sum(
        abs(similarity(y, x.start, z.start)[1]) >= 0.65
        for x, z in zip(a.marks, b.marks, strict=True)
    )
    p, q = sorted((a.period, b.period))
    harmonic = any(
        100 * abs(q * den - p * num) <= 15 * p * num for num, den in ((3, 2), (2, 1))
    )
    residual = None
    if harmonic:
        times = sorted(e.start for g in (a, b) for e in g.marks)
        # Descriptive only. Allow either the shorter period or its half.
        residual = (
            min(
                max(abs((x - times[0] + d / 2) % d - d / 2) for x in times)
                for d in (p, p / 2)
            )
            / MS
        )
    return {
        "similar_directs": duplicates,
        "possible_copy": duplicates >= 3,
        "harmonic_ratio": harmonic,
        "phase_residual_ms": residual,
    }


def recent(runs):
    stats = Counter()
    accepted = []
    for j, b in enumerate(runs):
        picked = False
        for i in range(j - 1, -1, -1):
            a = runs[i]
            age = b.end - a.end
            if age >= 1500 * MS:
                break
            if age < 0:
                raise ValueError("Wrong history order")
            if age >= a.period:
                continue
            stats["recent"] += 1
            common = len(a.footprint & b.footprint)
            if common:
                stats["shared"] += 1
                stats[f"shared_{common // 2}"] += 1
            elif lag_separation(a, b) < 4 * MS:
                stats["similar_lag"] += 1
            elif same_offset(a, b):
                stats["parallel"] += 1
            else:
                stats["eligible_links"] += 1
                if not picked:
                    accepted.append((a, b))
                    picked = True
        if not picked:
            stats["no_other"] += 1
    assert len(runs) == stats["no_other"] + len(accepted)
    return accepted, stats


def later(b, events, horizon, lag):
    return [
        e.start - b.end
        for e in events
        if b.end < e.start <= b.end + horizon and abs(e.lag - lag) <= MS
    ]


def two_clocks(links, events, y, delay):
    rows = []
    for a, b in links:
        age = b.end - a.end
        delta = b.period + age - a.period
        near = 10 * MS <= abs(delta) <= 100 * MS
        sgn = 1 if delta > 0 else -1 if delta < 0 else 0
        final_gap = b.end - b.marks[-2].start
        row = dict(
            t=b.end,
            other=a.end,
            age=age,
            delta=delta,
            median=b.period,
            last=final_gap,
            direction=sgn,
            near=near,
            not_started=sgn * (final_gap - b.period) <= 0,
            **duplicate_check(a, b, y),
        )
        gap = later(b, events, 2 * RATE + 60 * MS, b.lag)
        if b.end + 2 * RATE + 60 * MS + delay > len(y):
            row["status"] = "edge"
        elif not gap or gap[0] > 2 * RATE:
            row["status"] = "missing"
        elif gap[0] <= delay:
            row["status"] = "early"
        elif len(gap) > 1 and gap[1] - gap[0] <= 60 * MS:
            row["status"] = "ambiguous"
        else:
            if near:
                assert sgn * (2 * delta - sgn * a.period) < 0
            forecasts = [
                b.period,
                b.period + 10 * MS * sgn,
                final_gap,
                b.period - 10 * MS * sgn,
            ]
            row.update(
                status="scored" if near else "far",
                observed=gap[0],
                errors_ms=[abs(x - gap[0]) / MS for x in forecasts],
            )
        rows.append(row)
    return rows


def phase_hits(gaps, period):
    # Exact comparisons with closed windows centered at 0.5, 1.0 and 1.5 P.
    return [
        int(any(abs(10 * d - k * period) <= period for d in gaps)) for k in (5, 10, 15)
    ]


def same_clock(runs, events, size, delay):
    supports = []
    used = set()
    for b in runs:
        if (size - b.end - delay) * 10 < 16 * b.period:
            continue
        disjoint = not (used & b.footprint)
        if disjoint:
            used.update(b.footprint)
        end = 16 * b.period // 10
        next_marks = later(b, events, end, b.lag)
        shifted = b.lag + (4 * MS if b.lag < 33 * MS else -4 * MS)
        wrong = later(b, events, end, shifted)
        supports.append(
            dict(
                t=b.end,
                lag=b.lag,
                period=b.period,
                marks=[x.start for x in b.marks],
                disjoint=disjoint,
                hits=phase_hits(next_marks, b.period),
                first=phase_hits(next_marks[:1], b.period),
                wrong=phase_hits(wrong, b.period),
            )
        )
    return supports


def detect(raw):
    y = sosfilt(FILTER, raw)
    pk = pulses(y)
    counts, edges = echoes(y, pk)
    return y, pk, counts, edges


def analyze(raw, return_marks=False):
    y, pk, counts, edges = detect(raw)
    result = {"peaks": len(pk), "tested": dict(counts)}
    for mode in MODES:
        events, loss = select(edges[mode])
        runs, stats = histories(events)
        links, reuse = recent(runs)
        delay = (110 if mode == "long" else 60) * MS
        pairs = two_clocks(links, events, y, delay)
        singles = same_clock(runs, events, len(y), delay)
        info = dict(
            kept=len(events),
            matches=len(edges[mode]),
            **loss,
            **stats,
            **reuse,
            paired=len(pairs),
            near=sum(p["near"] for p in pairs),
            scored=sum(p["status"] == "scored" for p in pairs),
            singles=len(singles),
        )
        block = {"n": info, "pairs": pairs, "same": singles}
        if return_marks:
            block["echoes"] = [
                [m.start, m.other, m.lag, round(m.similarity, 10)] for m in events
            ]
            block["runs"] = [[m.start for m in q.marks] for q in runs]
        result[mode] = block
    return result


def demo():
    r = [
        Echo(1000 + i * 200000, 1000 + i * 200000 + 5000, 5000, -1.0) for i in range(6)
    ]
    tr, count = histories(r)
    assert len(tr) == count["regular4"] == 3 and not recent(tr)[0]
    assert recent(tr)[1]["recent"] == 0
    assert phase_hits([90, 150], 100) == [0, 1, 1] and phase_hits(
        [39, 61, 89, 111, 161], 100
    ) == [0, 0, 0]
    assert same_clock(tr, r, RATE * 10, 60 * MS)[0]["first"] == [0, 1, 0]
    assert select([r[0], r[0], r[1]])[0] == [r[1]]
    print("Synthetic tests passed")


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, nargs="?")
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--one", type=int, action="append")
    parser.add_argument("--remaining", action="store_true")
    parser.add_argument("--marks", action="store_true")
    args = parser.parse_args()
    if not args.path:
        demo()
        return
    known = set(range(0, 241, 10))
    subset = sorted(known if not args.remaining else set(range(241)) - known)
    if args.one:
        if not set(args.one).issubset(subset):
            parser.error("Index is outside the selected split")
        subset = sorted(set(args.one))
    src = Audio(args.path, args.manifest)
    for i in subset:
        buf, digest = src.raw(i)
        x = decode(buf)
        del buf
        data = analyze(x, args.marks)
        print(
            json.dumps(
                dict(index=i, filename=filename(i), sha256=digest, **data),
                allow_nan=False,
            ),
            flush=True,
        )
        del x


if __name__ == "__main__":
    run()
