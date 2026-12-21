"""Compare anonymous pulse centroids on measurements from outside the initial matching window."""

from pathlib import Path
import hashlib
import csv
import json
import argparse
import math
from statistics import mean
from collections import defaultdict
import soundfile as sf
from scipy.signal import resample_poly
import numpy as np

FS = 96000
SHIFTS = (6, -12, 60)
LABELS = ("trail", "before", "remote")


def unit(v):
    a = np.linalg.norm(v)
    return v / a if a > 1e-12 else None


def feature(x, start):
    b = x[start : start + 576].astype("f8").reshape(24, 24)
    x = np.sqrt(np.mean(np.diff(b) ** 2, axis=1))
    v = np.log(np.maximum(x, 1 / 32768))
    return unit(v - v.mean())


def choose(profiles):
    """No time, absolute level, original labels, inter-sensor delay or gap enters scoring."""
    if any(v is None for v in profiles):
        return 0.0, True
    first = unit(np.sum(profiles[:4], axis=0))
    second = unit(np.sum(profiles[4:8], axis=0))
    if first is None or second is None:
        return 0.0, True
    return float(profiles[-1] @ (second - first)), False


def extract(folder, trial_file, year, split):
    cases = []
    skipped = 0
    with trial_file.open() as f:
        trials = [json.loads(q) for q in f]
    assert (
        len(trials)
        == {
            (2016, "pilot"): 3,
            (2016, "test"): 18,
            (2018, "pilot"): 4,
            (2018, "test"): 21,
        }[year, split]
    )
    for record in trials:
        selected = [
            r for r in record["original"]["rows"] if r["A"] and r["status"] == "scored"
        ]
        if not selected:
            continue
        name = record["name"]
        if Path(name).name != name or not name.endswith(".flac"):
            raise ValueError("Invalid file")
        # Each block begins at an exact second on both clocks. Retain the whole channel.
        with sf.SoundFile(folder / name) as handle:
            hz = handle.samplerate
            assert (
                hz == record["hz"]
                and handle.channels == 2
                and len(handle) == record["frames"]
            )
            x = handle.read(dtype="float32")[:, 0].copy()
        f = math.gcd(hz, FS)
        x = resample_poly(x, FS // f, hz // f)
        cache = {}
        for row in selected:
            a = row["A_marks"]
            b = row["B_marks"]
            y = row["target"]
            marks = a + b + [y]
            assert len(set(marks)) == 10
            if min(marks) - 1152 < 0 or y + 6336 > len(x):
                skipped += 1
                continue
            # Blind the order of the groups while computing dot products.
            swap = hashlib.sha256(f"{name} {y}".encode()).digest()[0] % 2
            ordered = (b + a[-4:] if swap else a[-4:] + b) + [y]
            obs = dict(
                year=year,
                split=split,
                file=name,
                day=record["date"],
                A=row["A"],
                B=row["B"],
                sample=row["time"],
                marks=marks,
            )
            for label, delta in zip(LABELS, SHIFTS):
                shifted = [t + delta * 96 for t in ordered]
                for start in shifted:
                    if start not in cache:
                        cache[start] = feature(x, start)
                score, flat = choose([cache[t] for t in shifted])
                obs[label + "_delta"] = -score if swap else score
                obs[label] = (
                    0.5 if abs(score) <= 1e-12 else float(obs[label + "_delta"] > 0)
                )
                obs[label + "_flat"] = flat
            cases.append(obs)
        del x
    return cases, skipped


def macro(rows):
    m = defaultdict(list)
    for r in rows:
        m[r["day"]].append(r)
    if not m:
        return {}
    return {k: mean(mean(r[k] for r in v) for v in m.values()) for k in LABELS}


def disjoint(rows, reverse):
    used = defaultdict(set)
    chosen = []
    for r in sorted(rows, key=lambda t: (t["file"], t["sample"]), reverse=reverse):
        u = used[r["file"]]
        if u.intersection(r["marks"]):
            continue
        u.update(r["marks"])
        chosen.append(r)
    return dict(n=len(chosen), **macro(chosen))


def result(rows):
    dirs = defaultdict(list)
    for r in rows:
        dirs[r["day"], r["A"], r["B"]].append(r)
    groups = []
    bydate = defaultdict(int)
    for (date, a, b), xs in sorted(dirs.items()):
        if a >= b or (date, b, a) not in dirs:
            continue
        ys = dirs[date, b, a]
        d = dict(day=date, paths=[a, b], sizes=[len(xs), len(ys)])
        for k in LABELS:
            d[k] = mean([mean(r[k] for r in group) for group in (xs, ys)])
        groups.append(d)
        bydate[date] += len(xs) + len(ys)
    score = macro(groups)
    regular = macro(rows)
    support = (
        sum(n >= 8 for n in bydate.values()) >= 3
        and len({m["year"] for m in rows if bydate[m["day"]] >= 8}) >= 2
    )
    early = disjoint(rows, False)
    late = disjoint(rows, True)
    days = sorted({x["day"] for x in groups})
    byday = {day: macro([q for q in groups if q["day"] == day]) for day in days}
    passes = bool(
        score
        and score["trail"] >= 0.65
        and all(g["trail"] > 0.5 for g in byday.values())
        and score["trail"] - max(score["before"], score["remote"]) >= 0.10
        and min(early["trail"], late["trail"]) > 0.5
    )
    return dict(
        n=len(rows),
        flat={k: sum(r[k + "_flat"] for r in rows) for k in LABELS},
        matches={k: sum(r[k] for r in rows) for k in LABELS},
        date_equal=regular,
        groups=groups,
        balanced=score,
        balanced_counts=dict(bydate),
        balanced_dates=byday,
        forward=early,
        backward=late,
        support=support,
        passes=passes,
    )


def main(root):
    alltest = []
    stats = {}
    full = []
    for year in [2018, 2016]:
        for phase in ["test", "pilot"]:
            if year == 2018:
                base = root / "cces" / "official"
                folder = root / "cces" / ("data" if phase == "pilot" else "reserved")
            else:
                base = root / "pascal"
                folder = base / "data"
            data, skipped = extract(folder, base / f"{phase}.jsonl", year, phase)
            stats[f"{year}-{phase}"] = dict(result(data), outside=skipped)
            full.extend(data)
            if phase == "test":
                alltest.extend(data)
    stats["all-test"] = result(alltest)
    out = root / "tails"
    out.mkdir(exist_ok=True)
    (out / "scores.json").write_text(json.dumps(stats, indent=2) + "\n")
    with (out / "scores.csv").open("w") as f:
        wr = csv.DictWriter(
            f, fieldnames=[k for k in full[0] if k != "marks"], extrasaction="ignore"
        )
        wr.writeheader()
        wr.writerows(full)
    print(stats["all-test"]["balanced_counts"], stats["all-test"]["balanced"])
    print(
        "support", stats["all-test"]["support"], "criteria", stats["all-test"]["passes"]
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    main(p.parse_args().root)
