#!/usr/bin/env python3
"""Assign the next marked click from the written rule, then apply frozen rivals.

Independent of the public pull-request program. Reads one directory of the
27 launch worksheets and matching mono recordings. Prints aggregate lines only.
"""

import hashlib
import math
import os
import sys

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import numpy as np
import soundfile as sf
import xlrd
from scipy import signal

FS = 60000
TIE = 1e-9
LAG = 15


def fail(message):
    print(message, file=sys.stderr)
    raise SystemExit(1)


def nearest(t):
    return int(math.floor(t * FS + 0.5))


def in_range(n, first, last):
    return first >= 0 and last < n


def max_abs(a, b, renorm=False):
    if a is None or b is None:
        return None
    n = len(a)
    m = len(b)
    best = None
    for k in range(-LAG, LAG + 1):
        i0 = max(0, k)
        i1 = min(n, m + k)
        if i1 <= i0:
            continue
        left = a[i0:i1]
        right = b[i0 - k : i1 - k]
        dot = float(np.dot(left, right))
        if renorm:
            ln = float(np.linalg.norm(left))
            rn = float(np.linalg.norm(right))
            if ln == 0.0 or rn == 0.0:
                continue
            dot /= ln * rn
        val = abs(dot)
        if best is None or val > best:
            best = val
    return best


def scipy_max_abs(a, b):
    corr = signal.correlate(a, b, mode="full", method="direct")
    mid = len(b) - 1
    window = corr[mid - LAG : mid + LAG + 1]
    return float(np.max(np.abs(window)))


def python_max_abs(a, b):
    best = 0.0
    n = len(a)
    for k in range(-LAG, LAG + 1):
        if k >= 0:
            total = 0.0
            for i in range(k, n):
                total += a[i] * b[i - k]
        else:
            total = 0.0
            for i in range(0, n + k):
                total += a[i] * b[i - k]
        val = abs(total)
        if val > best:
            best = val
    return best


def unit_of(samples):
    dem = samples - float(samples.mean())
    norm = float(np.linalg.norm(dem))
    if norm == 0.0:
        return None, dem, 0.0
    rms = norm / math.sqrt(len(dem))
    return dem / norm, dem, rms


def features_at(y, t):
    n = len(y)
    idx = nearest(t)
    out = {
        "ok": False,
        "peak": None,
        "unit": None,
        "dem": None,
        "rms": None,
        "adj": None,
        "nom": None,
        "cau": None,
        "overshoot": None,
        "search_past": None,
        "offset": None,
        "clip": False,
        "weak": False,
    }
    if not in_range(n, idx - 120, idx + 120):
        return out
    seg = y[idx - 120 : idx + 121]
    dev = np.abs(seg - float(seg.mean()))
    k = int(np.argmax(dev))
    center = idx - 120 + k
    peak = float(dev[k])
    deadline = int(math.floor((t + 0.003) * FS + 1e-12))
    out["peak"] = peak
    out["offset"] = center - idx
    out["search_past"] = (idx + 120) > deadline
    if not in_range(n, center - 60, center + 60):
        return out
    unit, dem, rms = unit_of(y[center - 60 : center + 61])
    out["unit"] = unit
    out["dem"] = dem
    out["rms"] = rms
    last = center + 60
    out["overshoot"] = max(0, last - deadline)
    a0, a1 = center - 181, center - 61
    if in_range(n, a0, a1):
        adj, _, _ = unit_of(y[a0 : a1 + 1])
        out["adj"] = adj
    if in_range(n, idx - 60, idx + 60):
        nom, _, _ = unit_of(y[idx - 60 : idx + 61])
        out["nom"] = nom
    end = min(center + 60, deadline)
    if in_range(n, center - 60, end) and (end - (center - 60) + 1) >= 30:
        cau, _, _ = unit_of(y[center - 60 : end + 1])
        out["cau"] = cau
    c0, c1 = idx - 180, idx + 180
    if in_range(n, c0, c1):
        out["clip"] = bool(np.max(np.abs(y[c0 : c1 + 1])) >= 0.999)
    w0, w1 = idx - 1200, idx - 300
    if in_range(n, w0, w1) and peak > 0.0:
        out["weak"] = bool(peak < 5.0 * float(np.std(y[w0 : w1 + 1])))
    out["ok"] = unit is not None and peak > 0.0
    return out


def read_marks(path):
    book = xlrd.open_workbook(str(path))
    sheet = book.sheet_by_index(0)
    header = " ".join(str(sheet.cell_value(0, c)) for c in range(min(5, sheet.ncols)))
    if "ToA" not in header:
        fail("unexpected worksheet header in %s" % path.name)
    marks = []
    rows = 0
    for r in range(1, sheet.nrows):
        size = sheet.cell_value(r, 0)
        if size == "":
            continue
        n = int(round(float(size)))
        if n < 1 or 4 + n > sheet.ncols:
            fail("coda length does not fit in %s row %d" % (path.name, r + 1))
        rows += 1
        for j in range(n):
            marks.append(
                {
                    "t": float(sheet.cell_value(r, 4 + j)),
                    "row": r + 1,
                    "click": j,
                }
            )
    marks.sort(key=lambda m: (m["t"], m["row"], m["click"]))
    return rows, marks


def pattern(rows):
    first = rows[0]
    if rows.count(first) != 2:
        return None
    other = [r for r in rows if r != first]
    if len(other) != 2 or other[0] != other[1]:
        return None
    code = tuple(0 if r == first else 1 for r in rows)
    if code not in ((0, 1, 0, 1), (0, 1, 1, 0)):
        return None
    return first, other[0]


def pick_lower(left, right):
    if left is None or right is None or abs(left - right) <= TIE:
        return None
    return "A" if left < right else "B"


def pick_higher(left, right):
    if left is None or right is None or abs(left - right) <= TIE:
        return None
    return "A" if left > right else "B"


def mean_cost(new, olds, log=True):
    if new is None or new <= 0.0 or any(v is None or v <= 0.0 for v in olds):
        return None
    if log:
        return 0.5 * sum(abs(math.log(new) - math.log(v)) for v in olds)
    return None


def gap_cost(times, target):
    prev = times[1] - times[0]
    new = target - times[1]
    if prev <= 0.0 or new <= 0.0:
        return None
    return abs(math.log(new / prev))


def shape_mean(new, olds, renorm=False):
    scores = [max_abs(new, old, renorm=renorm) for old in olds]
    if any(s is None for s in scores):
        return None
    return 0.5 * (scores[0] + scores[1])


def history(five, row):
    return [m for m in five[:4] if m["row"] == row]


def residual(unit, template):
    if unit is None or template is None:
        return None
    removed = unit - float(np.dot(unit, template)) * template
    norm = float(np.linalg.norm(removed))
    if norm < 1e-8:
        return None
    return removed / norm


def score_file(path, audio, funnel):
    sheet_rows, marks = read_marks(path)
    info = sf.info(str(audio))
    if info.samplerate != FS or info.channels != 1:
        fail("expected 60 kHz mono audio for %s" % path.name)
    if info.frames > 40000000:
        fail("recording is too long to read within the memory bound")
    y, rate = sf.read(str(audio), dtype="float64", always_2d=False)
    if rate != FS:
        fail("sample rate changed while reading %s" % path.name)
    if getattr(y, "ndim", 1) != 1:
        fail("expected one channel in %s" % path.name)
    equal_times = sum(1 for i in range(len(marks) - 1) if marks[i]["t"] == marks[i + 1]["t"])
    for mark in marks:
        mark["on"] = features_at(y, mark["t"])
        mark["earlier"] = features_at(y, mark["t"] - 0.030)
    del y
    stem = path.stem
    recorder = stem.split("_")[0]
    date = "2018-05-23" if recorder.startswith("sw143") else "2018-05-20"
    used = set()
    kept = []
    for start in range(len(marks) - 4):
        five = marks[start : start + 5]
        funnel["windows"] += 1
        rows = [m["row"] for m in five[:4]]
        found = pattern(rows)
        if found is None:
            funnel["pattern"] += 1
            continue
        if five[3]["t"] - five[0]["t"] > 0.6 or five[4]["t"] - five[3]["t"] > 0.6:
            funnel["span"] += 1
            continue
        if any(five[i + 1]["t"] - five[i]["t"] <= 0.006 for i in range(4)):
            funnel["gap"] += 1
            continue
        if any(not m["on"]["ok"] for m in five):
            funnel["coverage"] += 1
            continue
        row_a, row_b = found
        if row_a in used or row_b in used:
            funnel["reuse"] += 1
            continue
        used.add(row_a)
        used.add(row_b)
        prior = [m["on"]["unit"] for m in marks[:start] if m["on"]["unit"] is not None]
        template = None
        if len(prior) >= 8:
            mean = np.mean(np.stack(prior, axis=0), axis=0)
            norm = float(np.linalg.norm(mean))
            if norm > 0.0:
                template = mean / norm
        residues = [residual(m["on"]["unit"], template) for m in five]
        covered = template is not None and all(r is not None for r in residues)
        ha = history(five, row_a)
        hb = history(five, row_b)
        target = five[4]
        truth = "A" if target["row"] == row_a else "B" if target["row"] == row_b else "X"
        level = (
            mean_cost(target["on"]["peak"], [m["on"]["peak"] for m in ha]),
            mean_cost(target["on"]["peak"], [m["on"]["peak"] for m in hb]),
        )
        rhythm = (
            gap_cost([m["t"] for m in ha], target["t"]),
            gap_cost([m["t"] for m in hb], target["t"]),
        )
        volume = (
            mean_cost(target["on"]["rms"], [m["on"]["rms"] for m in ha]),
            mean_cost(target["on"]["rms"], [m["on"]["rms"] for m in hb]),
        )
        checks = {}

        def higher(key, source="on"):
            return (
                shape_mean(target[source][key], [m[source][key] for m in ha]),
                shape_mean(target[source][key], [m[source][key] for m in hb]),
            )

        shape = higher("unit")
        scale = (
            shape_mean(target["on"]["dem"], [m["on"]["dem"] for m in ha]),
            shape_mean(target["on"]["dem"], [m["on"]["dem"] for m in hb]),
        )
        adjacent = higher("adj")
        nominal = higher("nom")
        causal = higher("cau")
        earlier = higher("unit", source="earlier")
        if covered:
            by_row = {"A": [], "B": [], "T": []}
            for mark, resid in zip(five, residues):
                label = "A" if mark["row"] == row_a else "B" if mark["row"] == row_b else "T"
                if mark is target:
                    label = "T"
                by_row[label].append(resid)
            residual_scores = (
                shape_mean(by_row["T"][0], by_row["A"]),
                shape_mean(by_row["T"][0], by_row["B"]),
            )
        else:
            residual_scores = (None, None)
        renorm_scores = (
            shape_mean(target["on"]["unit"], [m["on"]["unit"] for m in ha], renorm=True),
            shape_mean(target["on"]["unit"], [m["on"]["unit"] for m in hb], renorm=True),
        )
        picks = {
            "level": pick_lower(*level),
            "rhythm": pick_lower(*rhythm),
            "shape": pick_higher(*shape),
            "scale": pick_higher(*scale),
            "volume": pick_lower(*volume),
            "adjacent": pick_higher(*adjacent),
            "nominal": pick_higher(*nominal),
            "causal": pick_higher(*causal),
            "earlier": pick_higher(*earlier),
            "residual": pick_higher(*residual_scores),
            "renorm": pick_higher(*renorm_scores),
        }
        scipy_shape = pick_higher(
            shape_mean_scipy(target, ha),
            shape_mean_scipy(target, hb),
        )
        python_shape = pick_higher(
            shape_mean_python(target, ha),
            shape_mean_python(target, hb),
        )
        kept.append(
            {
                "file": stem,
                "recorder": recorder,
                "date": date,
                "rank": start + 5,
                "row_a": row_a,
                "row_b": row_b,
                "truth": truth,
                "picks": picks,
                "costs": level + rhythm,
                "covered": covered,
                "overshoot": max(m["on"]["overshoot"] or 0 for m in five),
                "search_past": any(m["on"]["search_past"] for m in five),
                "clip": any(m["on"]["clip"] for m in five),
                "weak": target["on"]["weak"],
                "gaps": tuple(five[i + 1]["t"] - five[i]["t"] for i in range(4)),
                "scipy_shape": scipy_shape,
                "python_shape": python_shape,
            }
        )
    return sheet_rows, len(marks), equal_times, kept


def shape_mean_scipy(target, olds):
    scores = []
    for old in olds:
        a = target["on"]["unit"]
        b = old["on"]["unit"]
        if a is None or b is None or len(a) != len(b):
            return None
        scores.append(scipy_max_abs(a, b))
    return 0.5 * (scores[0] + scores[1])


def shape_mean_python(target, olds):
    scores = []
    for old in olds:
        a = target["on"]["unit"]
        b = old["on"]["unit"]
        if a is None or b is None or len(a) != len(b):
            return None
        scores.append(python_max_abs(a, b))
    return 0.5 * (scores[0] + scores[1])


def combine(level, rhythm, breaker):
    if level is None or rhythm is None:
        return None
    if level == rhythm:
        return level
    return breaker


def with_rule(record, breaker):
    return combine(record["picks"]["level"], record["picks"]["rhythm"], record["picks"][breaker])


def hits(records, choice):
    return sum(choice(record) == record["truth"] for record in records)


def disagreements(records):
    return [
        record
        for record in records
        if record["picks"]["level"]
        and record["picks"]["rhythm"]
        and record["picks"]["level"] != record["picks"]["rhythm"]
    ]


def weight_bound(records):
    cuts = [0.0, 1.0]
    usable = []
    for record in records:
        costs = record["costs"]
        if any(c is None for c in costs):
            continue
        usable.append(record)
        d_level = costs[0] - costs[1]
        d_rhythm = costs[2] - costs[3]
        den = d_rhythm - d_level
        if den != 0.0:
            w = d_rhythm / den
            if 0.0 < w < 1.0:
                cuts.append(w)
    cuts = sorted(set(cuts))
    tests = list(cuts)
    tests.extend(0.5 * (a + b) for a, b in zip(cuts, cuts[1:]))

    def at(record, w):
        d_level = record["costs"][0] - record["costs"][1]
        d_rhythm = record["costs"][2] - record["costs"][3]
        score = w * d_level + (1.0 - w) * d_rhythm
        if score < 0.0:
            return "A"
        if score > 0.0:
            return "B"
        return None

    best = 0
    for w in tests:
        best = max(best, sum(at(record, w) == record["truth"] for record in usable))
    return best, len(tests)


def emit(lines, key, value):
    lines.append("%s=%s" % (key, value))


def main():
    from pathlib import Path

    args = sys.argv[1:]
    audit = None
    if "--audit" in args:
        i = args.index("--audit")
        if i + 1 >= len(args):
            fail("Give --audit a file path")
        audit = args[i + 1]
        del args[i : i + 2]
    if len(args) != 1:
        fail("usage: score.py DIRECTORY [--audit private.tsv]")
    if not __debug__:
        fail("Use Python with assertions enabled")
    root = Path(args[0])
    inventory = Path(__file__).with_name("HASHES.txt").read_bytes()
    if hashlib.sha256(inventory).hexdigest() != "23aad94ffb6738d01cdab3247e43b517b2ad72b7e485e2bd09ee54b0317697d0":
        fail("Use the pinned input manifest")
    for line in inventory.decode().splitlines():
        expected, rel = line.split()
        path = root / Path(rel).name
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            fail("Source digest mismatch for " + path.name)

    sheets = sorted(root.glob("*.xls"))
    if len(sheets) != 27:
        fail("expected 27 worksheets, found %d" % len(sheets))
    funnel = {"windows": 0, "pattern": 0, "span": 0, "gap": 0, "coverage": 0, "reuse": 0}
    records = []
    sheet_rows = 0
    mark_count = 0
    equal_times = 0
    for sheet in sheets:
        audio = sheet.with_suffix(".flac")
        if not audio.exists():
            fail("missing audio for %s" % sheet.name)
        rows, marks, ties, kept = score_file(sheet, audio, funnel)
        sheet_rows += rows
        mark_count += marks
        equal_times += ties
        records.extend(kept)
    if len(records) != funnel["windows"] - sum(
        funnel[k] for k in ("pattern", "span", "gap", "coverage", "reuse")
    ):
        fail("retained count does not match the exclusion funnel")

    def choice(name):
        return lambda record: with_rule(record, name)

    combined = {
        "shape": choice("shape"),
        "volume": choice("volume"),
        "scale": choice("scale"),
        "adjacent": choice("adjacent"),
        "nominal": choice("nominal"),
        "causal": choice("causal"),
        "earlier": choice("earlier"),
        "residual": choice("residual"),
        "renorm": choice("renorm"),
    }
    level_hits = hits(records, lambda record: record["picks"]["level"])
    rhythm_hits = hits(records, lambda record: record["picks"]["rhythm"])
    shape_hits = hits(records, lambda record: record["picks"]["shape"])
    disagree = disagreements(records)
    bound, bound_tests = weight_bound(records)
    checker_bad = sum(
        record["picks"]["shape"] != record["scipy_shape"]
        or record["picks"]["shape"] != record["python_shape"]
        for record in records
    )
    digest = hashlib.sha256(
        "\n".join(
            "|".join(
                [
                    record["file"],
                    str(record["rank"]),
                    record["truth"],
                    str(record["picks"]["level"]),
                    str(record["picks"]["rhythm"]),
                    str(with_rule(record, "shape")),
                    str(with_rule(record, "volume")),
                    str(with_rule(record, "adjacent")),
                    str(with_rule(record, "scale")),
                    str(with_rule(record, "causal")),
                    str(with_rule(record, "residual")),
                ]
            )
            for record in sorted(records, key=lambda record: (record["file"], record["rank"]))
        ).encode()
    ).hexdigest()
    duplicates = 0
    for i, left in enumerate(records):
        for right in records[i + 1 :]:
            if left["date"] != right["date"] or left["file"] == right["file"]:
                continue
            if all(abs(a - b) <= 0.002 for a, b in zip(left["gaps"], right["gaps"])):
                duplicates += 1
    by_count = {}
    for record in records:
        by_count[record["file"]] = by_count.get(record["file"], 0) + 1
    largest = sorted(by_count, key=lambda name: (-by_count[name], name))[0]
    covered = [record for record in records if record["covered"]]
    overshoot = [record for record in records if record["overshoot"] > 0]
    search_past = sum(record["search_past"] for record in records)
    clip_only = sum(record["clip"] and not record["weak"] for record in records)
    weak_only = sum(record["weak"] and not record["clip"] for record in records)
    both = sum(record["clip"] and record["weak"] for record in records)
    clean = sum(not record["clip"] and not record["weak"] for record in records)

    def pack(subset):
        return {
            "n": len(subset),
            "level": hits(subset, lambda record: record["picks"]["level"]),
            "shape_rule": hits(subset, combined["shape"]),
            "volume_rule": hits(subset, combined["volume"]),
            "adjacent_rule": hits(subset, combined["adjacent"]),
            "causal_rule": hits(subset, combined["causal"]),
            "residual_rule": hits(subset, combined["residual"]),
        }

    groups = {
        "all": pack(records),
        "drop_sw140b": pack([r for r in records if r["recorder"] != "sw140b"]),
        "drop_largest": pack([r for r in records if r["file"] != largest]),
        "residual_subset": pack(covered),
        "may20": pack([r for r in records if r["date"] == "2018-05-20"]),
        "may23": pack([r for r in records if r["date"] == "2018-05-23"]),
    }
    for recorder in ("sw140a", "sw140b", "sw143a"):
        groups[recorder] = pack([r for r in records if r["recorder"] == recorder])
    d_shape = hits(disagree, lambda record: record["picks"]["shape"])
    d_level = hits(disagree, lambda record: record["picks"]["level"])
    d_scale = hits(disagree, lambda record: record["picks"]["scale"])
    d_causal = hits(disagree, lambda record: record["picks"]["causal"])
    published_funnel = (
        mark_count == 4421
        and sheet_rows == 758
        and funnel["windows"] == 4313
        and funnel["pattern"] == 3910
        and funnel["span"] == 69
        and funnel["gap"] == 8
        and funnel["reuse"] == 199
        and len(records) == 127
        and funnel["coverage"] == 0
    )
    earlier_hits = hits(records, combined["earlier"])
    published_scores = (
        level_hits == 112
        and rhythm_hits == 102
        and shape_hits == 114
        and groups["all"]["shape_rule"] == 120
        and earlier_hits == 110
        and len(disagree) == 36
        and d_level == 22
        and hits(disagree, lambda record: record["picks"]["rhythm"]) == 12
        and d_shape == 30
        and hits(disagree, lambda record: with_rule(record, "earlier")) == 20
    )
    gates = []

    def gate(name, ok):
        gates.append((name, ok))

    all_g = groups["all"]
    drop_b = groups["drop_sw140b"]
    drop_f = groups["drop_largest"]
    resid = groups["residual_subset"]
    gate("over_level", all_g["shape_rule"] > all_g["level"])
    gate("over_volume", all_g["shape_rule"] > all_g["volume_rule"])
    gate("over_adjacent", all_g["shape_rule"] > all_g["adjacent_rule"])
    gate("scale_not_better", d_scale <= d_shape)
    gate(
        "without_sw140b",
        drop_b["shape_rule"] > drop_b["level"]
        and drop_b["shape_rule"] > drop_b["volume_rule"]
        and drop_b["shape_rule"] > drop_b["adjacent_rule"],
    )
    gate(
        "without_largest_file",
        drop_f["shape_rule"] > drop_f["volume_rule"]
        and drop_f["shape_rule"] > drop_f["adjacent_rule"],
    )
    gate(
        "recording_residual",
        len(covered) >= 0.80 * len(records)
        and resid["residual_rule"] > resid["level"]
        and resid["residual_rule"] > resid["volume_rule"],
    )
    if search_past:
        gate("deadline", False)
    elif not overshoot:
        gate("deadline", True)
    else:
        gate(
            "deadline",
            all_g["causal_rule"] > all_g["level"] and d_causal > d_level,
        )
    fragile = 0
    for name in by_count:
        subset = [r for r in records if r["file"] != name]
        if not (
            hits(subset, combined["shape"]) > hits(subset, combined["volume"])
            and hits(subset, combined["shape"]) > hits(subset, combined["adjacent"])
        ):
            fragile += 1
    lines = []
    emit(lines, "files", 27)
    emit(lines, "sheet_rows", sheet_rows)
    emit(lines, "marks", mark_count)
    emit(lines, "equal_mark_times", equal_times)
    emit(lines, "five_mark_windows", funnel["windows"])
    emit(lines, "excluded_pattern", funnel["pattern"])
    emit(lines, "excluded_span", funnel["span"])
    emit(lines, "excluded_gap", funnel["gap"])
    emit(lines, "excluded_coverage_or_energy", funnel["coverage"])
    emit(lines, "excluded_reuse", funnel["reuse"])
    emit(lines, "retained", len(records))
    emit(lines, "may20", groups["may20"]["n"])
    emit(lines, "may23", groups["may23"]["n"])
    emit(lines, "level", level_hits)
    emit(lines, "rhythm", rhythm_hits)
    emit(lines, "shape_alone", shape_hits)
    emit(lines, "shape_rule", all_g["shape_rule"])
    emit(lines, "volume_rule", all_g["volume_rule"])
    emit(lines, "scale_rule", hits(records, combined["scale"]))
    emit(lines, "adjacent_rule", all_g["adjacent_rule"])
    emit(lines, "nominal_rule", hits(records, combined["nominal"]))
    emit(lines, "causal_rule", all_g["causal_rule"])
    emit(lines, "earlier_rule", earlier_hits)
    emit(lines, "residual_rule", hits(records, combined["residual"]))
    emit(lines, "renorm_rule", hits(records, combined["renorm"]))
    emit(lines, "disagree", len(disagree))
    emit(lines, "disagree_level", d_level)
    emit(lines, "disagree_rhythm", hits(disagree, lambda record: record["picks"]["rhythm"]))
    emit(lines, "disagree_shape", d_shape)
    emit(lines, "disagree_volume", hits(disagree, lambda record: record["picks"]["volume"]))
    emit(lines, "disagree_scale", d_scale)
    emit(lines, "disagree_adjacent", hits(disagree, lambda record: record["picks"]["adjacent"]))
    emit(lines, "disagree_nominal", hits(disagree, lambda record: record["picks"]["nominal"]))
    emit(lines, "disagree_causal", d_causal)
    emit(lines, "disagree_earlier", hits(disagree, lambda record: record["picks"]["earlier"]))
    emit(lines, "disagree_residual", hits(disagree, lambda record: record["picks"]["residual"]))
    emit(lines, "overshoot_windows", len(overshoot))
    emit(lines, "overshoot_max_samples", max((r["overshoot"] for r in records), default=0))
    emit(lines, "search_past_deadline", search_past)
    emit(lines, "template_windows", len(covered))
    emit(lines, "template_fraction", "%.4f" % (len(covered) / len(records) if records else 0))
    emit(lines, "residual_subset_level", resid["level"])
    emit(lines, "residual_subset_volume", resid["volume_rule"])
    emit(lines, "residual_subset_residual", resid["residual_rule"])
    emit(lines, "drop_sw140b_n", drop_b["n"])
    emit(lines, "drop_sw140b_level", drop_b["level"])
    emit(lines, "drop_sw140b_shape", drop_b["shape_rule"])
    emit(lines, "drop_sw140b_volume", drop_b["volume_rule"])
    emit(lines, "drop_sw140b_adjacent", drop_b["adjacent_rule"])
    emit(lines, "largest_file", largest)
    emit(lines, "largest_n", by_count[largest])
    emit(lines, "drop_largest_n", drop_f["n"])
    emit(lines, "drop_largest_shape", drop_f["shape_rule"])
    emit(lines, "drop_largest_volume", drop_f["volume_rule"])
    emit(lines, "drop_largest_adjacent", drop_f["adjacent_rule"])
    emit(lines, "files_fragile_to_removal", fragile)
    emit(lines, "posthoc_weight_bound", bound)
    emit(lines, "posthoc_weight_tests", bound_tests)
    emit(lines, "cross_file_duplicate_histories", duplicates)
    emit(lines, "diag_clip_only", clip_only)
    emit(lines, "diag_weak_only", weak_only)
    emit(lines, "diag_clip_and_weak", both)
    emit(lines, "diag_clean", clean)
    for recorder in ("sw140a", "sw140b", "sw143a"):
        item = groups[recorder]
        emit(lines, recorder + "_n", item["n"])
        emit(lines, recorder + "_shape", item["shape_rule"])
        emit(lines, recorder + "_level", item["level"])
        emit(lines, recorder + "_volume", item["volume_rule"])
        emit(lines, recorder + "_adjacent", item["adjacent_rule"])
    emit(lines, "checker_mismatches", checker_bad)
    emit(lines, "decision_sha256", digest)
    emit(lines, "reproduction_funnel", "yes" if published_funnel else "no")
    emit(lines, "reproduction_scores", "yes" if published_scores else "no")
    for name, ok in gates:
        emit(lines, "gate_" + name, "pass" if ok else "fail")
    survived = all(ok for _, ok in gates) and checker_bad == 0
    if not published_scores:
        verdict = "not_a_confirmation"
    elif survived:
        verdict = "advantage_survives_on_these_recordings"
    else:
        verdict = "advantage_does_not_survive"
    emit(lines, "verdict", verdict)
    print("\n".join(lines))
    if audit:
        with open(audit, "w", encoding="utf-8") as handle:
            handle.write(
                "file\trank\trow_a\trow_b\ttruth\tlevel\trhythm\tshape\tcombined\tvolume\tadjacent\tscale\tcausal\n"
            )
            for record in records:
                handle.write(
                    "%s\t%d\t%d\t%d\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n"
                    % (
                        record["file"],
                        record["rank"],
                        record["row_a"],
                        record["row_b"],
                        record["truth"],
                        record["picks"]["level"],
                        record["picks"]["rhythm"],
                        record["picks"]["shape"],
                        with_rule(record, "shape"),
                        record["picks"]["volume"],
                        record["picks"]["adjacent"],
                        record["picks"]["scale"],
                        record["picks"]["causal"],
                    )
                )
    if checker_bad:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
