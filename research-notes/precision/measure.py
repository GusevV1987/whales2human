#!/usr/bin/env python3
"""Timing precision of history-only midpoints. Rules are PLAN.md. No remote marks."""

import argparse
import hashlib
import importlib.util
import json
import math
import os
import resource
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
sys.dont_write_bytecode = True

import numpy as np
import soundfile as sf

NS = 1_000_000_000
SR = 60_000
MS = 1_000_000
TAU = 3 * MS
H_LOCAL = 30 * MS
H_CODA = 250 * MS
H_NARROW = 100 * MS
CLIP = 32767
AUDIT_SHA = "7269ecd95a238b750076505dd2659606818e4dfbe242fcb9206c251cc40ea831"
PRE_PLAN_SHA = "36687fe879043e591f16e0de5c387dc2969dbe2826fb2c47e38ea4f890913784"
PORTABLE_PLAN_SHA = "9eb5d37c106d5b2e01ac1326eefd7ab0da237dc16af069bcc072df6184e1ba44"
SHIFTS = {
    "15": 15 * MS,
    "30": 30 * MS,
    "250": 250 * MS,
    "1000": 1000 * MS,
}
NARROW = (250 * MS, 1000 * MS)

def sample_ns(i):
    return (i * NS) // SR


def window_samples(lo, hi, nframes):
    lo = float(lo)
    hi = float(hi)
    if nframes <= 0 or lo > hi:
        return "empty"
    if lo < 0 or hi * SR >= nframes * NS:
        return "outside"
    a, b = 0, nframes
    while a < b:
        m = (a + b) // 2
        if sample_ns(m) < lo:
            a = m + 1
        else:
            b = m
    i0 = a
    a, b = 0, nframes
    while a < b:
        m = (a + b) // 2
        if sample_ns(m) <= hi:
            a = m + 1
        else:
            b = m
    i1 = a - 1
    if i0 > i1 or i0 < 0 or i1 >= nframes:
        return "empty"
    return i0, i1


def self_check_time():
    assert sample_ns(0) == 0
    assert sample_ns(SR) == NS
    assert sample_ns(1800) == 30 * MS
    assert sample_ns(900) == 15 * MS
    assert window_samples(0, 30 * MS, SR) == (0, 1800)
    assert window_samples(30 * MS, 30 * MS, SR) == (1800, 1800)
    assert window_samples(0, NS, SR) == "outside"
    assert window_samples(-1, 10, SR) == "outside"
    assert window_samples(10, 0, SR) == "empty"


def peak_index(values):
    dev = np.abs(np.asarray(values, dtype=np.float64) - float(np.median(values)))
    mx = float(dev.max())
    if mx == 0.0:
        return "flat"
    hits = np.flatnonzero(dev == mx)
    if int(hits[-1]) - int(hits[0]) != int(hits.size) - 1:
        return "split"
    return (int(hits[0]) + int(hits[-1])) / 2.0


def self_check_peak():
    z = np.zeros(3601)
    impulse = z.copy()
    impulse[1800] = 20
    assert peak_index(impulse) == 1800
    off = z.copy()
    off[2700] = 20
    assert peak_index(off) == 2700
    plateau = z.copy()
    plateau[10:13] = 5
    assert peak_index(plateau) == 11
    split = z.copy()
    split[10] = 5
    split[20] = 5
    assert peak_index(split) == "split"
    assert peak_index(z) == "flat"


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_hashes(text):
    found = {}
    for line in text.splitlines():
        parts = line.split()
        if len(parts) >= 2 and len(parts[0]) == 64:
            if all(c in "0123456789abcdef" for c in parts[0]):
                found[parts[-1].split("/")[-1]] = parts[0]
    return found


def load_audit(path):
    path = Path(path)
    primary = (path.parent / "PRIMARY.sha256").read_text().split()[0]
    digest = sha256_file(path)
    if digest != AUDIT_SHA or primary != AUDIT_SHA:
        raise SystemExit("integrity audit hash")
    spec = importlib.util.spec_from_file_location("linkage_audit", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, digest


def projections(module, sheets):
    times, _labels, _seven = module.inputs([Path(item) for item in sheets])
    anchors = module.index(times)
    counts = Counter()
    rows = []
    for key, marks in sorted(times.items()):
        if len(marks) < 2:
            counts["short_row"] += 1
            continue
        pred = module.freeze(anchors, key[0], marks[0], module.E0)
        windows = module.components(pred, marks[0], module.E0)
        files = {item.file for item in pred}
        complete = bool(pred) and all(item.complete(marks[1] - marks[0], module.E0) for item in pred)
        if not pred:
            status = "no_history"
        elif len(files) != 1:
            status = "multiple_sheets"
        elif len(windows) != 1:
            status = "multiple_intervals"
        elif not complete:
            status = "late"
        else:
            status = "one_interval"
        counts[status] += 1
        if status != "one_interval":
            continue
        remote, lo, hi = windows[0]
        if remote == key[0]:
            raise SystemExit("integrity same-file projection")
        width = int(hi) - int(lo)
        if not 54 * MS <= width <= 65 * MS:
            raise SystemExit("integrity width")
        rows.append({
            "side": module.side(key),
            "local": key[0],
            "remote": remote,
            "t0": int(marks[0]),
            "lo": int(lo),
            "hi": int(hi),
            "id": len(rows),
        })
    fingerprint = {
        "rows": len(times),
        "marks": sum(map(len, times.values())),
        "no_history": counts["no_history"],
        "one_interval": counts["one_interval"],
        "other": sum(counts.values()) - counts["no_history"] - counts["one_interval"],
        "side_a": sum(row["side"] == "a" for row in rows),
        "side_b": sum(row["side"] == "b" for row in rows),
        "remote_files": len({row["remote"] for row in rows}),
        "pairs": len({(row["side"], row["remote"]) for row in rows}),
    }
    lags = defaultdict(list)
    for row in rows:
        lags[(row["side"], row["remote"])].append((row["lo"] + row["hi"]) / 2 - row["t0"])
    spans = [max(values) - min(values) for values in lags.values()]
    fingerprint["pair_lag_span_ms_max"] = round(max(spans) / MS, 3)
    expected = {
        "rows": 675, "marks": 3986, "no_history": 625, "one_interval": 50,
        "other": 0, "side_a": 27, "side_b": 23, "remote_files": 4,         "pairs": 4,
    }
    if any(key not in fingerprint or fingerprint[key] != value for key, value in expected.items()):
        raise SystemExit("integrity fingerprint")
    return rows, fingerprint


def audio_map(directories):
    found = {}
    for directory in directories:
        for path in sorted(Path(directory).glob("*.flac")):
            previous = found.get(path.name)
            if previous is not None and sha256_file(previous) != sha256_file(path):
                raise SystemExit("integrity duplicate audio")
            found[path.name] = path
    return found


def flac_name(sheet):
    if not sheet.endswith(".xls"):
        raise SystemExit("integrity sheet name")
    return sheet[:-4] + ".flac"


def manifest_text(paths):
    parsed = {}
    digests = []
    for path in paths:
        raw = Path(path).read_bytes()
        digests.append(sha256_file(path))
        parsed.update(parse_hashes(raw.decode()))
    return parsed, digests


def check_audio(rows, paths, manifests):
    needed = sorted({flac_name(row["local"]) for row in rows} | {flac_name(row["remote"]) for row in rows})
    for name in needed:
        path = paths.get(name)
        if path is None or not path.is_file():
            raise SystemExit("integrity missing audio")
        if manifests.get(name) != sha256_file(path):
            raise SystemExit("integrity audio hash")
        info = sf.info(str(path))
        if (info.samplerate, info.channels, info.subtype, info.format) != (SR, 1, "PCM_16", "FLAC"):
            raise SystemExit("integrity audio format")
    return needed


class Reader:
    def __init__(self, path):
        self.handle = sf.SoundFile(str(path))
        self.nframes = self.handle.frames
        if (self.handle.samplerate, self.handle.channels, self.handle.subtype) != (SR, 1, "PCM_16"):
            self.handle.close()
            raise SystemExit("integrity audio format")

    def close(self):
        self.handle.close()

    def measure(self, lo, hi):
        spec = window_samples(lo, hi, self.nframes)
        if isinstance(spec, str):
            return {"status": spec}
        i0, i1 = spec
        count = i1 - i0 + 1
        if count > 40000:
            raise SystemExit("integrity window length")
        self.handle.seek(i0)
        samples = np.asarray(self.handle.read(count, dtype="int16", always_2d=False))
        if samples.dtype != np.int16 or samples.shape != (count,):
            return {"status": "short"}
        values = samples.astype(np.int32)
        clipped = bool(np.any(np.abs(values) >= CLIP))
        located = peak_index(values)
        height = 0.0 if located == "flat" else float(np.max(np.abs(values.astype(np.float64) - float(np.median(values)))))
        result = {"status": "ok", "clipped": clipped, "height": height, "n": count, "i0": i0, "i1": i1}
        if located in ("flat", "split"):
            result["status"] = located
            return result
        a = i0 + int(math.floor(located))
        b = i0 + int(math.ceil(located))
        result["time"] = (sample_ns(a) + sample_ns(b)) / 2.0
        return result


def timing(measure):
    if measure.get("status") != "ok":
        return measure.get("status", "missing"), None
    if measure.get("clipped"):
        return "clipped", None
    return "ok", measure["time"]


def open_group(paths, sheet_names):
    readers = {}
    for name in sorted(set(sheet_names)):
        readers[name] = Reader(paths[flac_name(name)])
    return readers


def close_all(readers):
    for reader in readers.values():
        reader.close()


def synth_error(noise, center, impulse):
    values = np.asarray(noise, dtype=np.float64).copy()
    if impulse is not None:
        values[impulse] += 20.0
    located = peak_index(values)
    if isinstance(located, str):
        return None
    if located != int(located):
        return None
    return ((int(located) - center) * NS) // SR


def synthetics():
    rng = np.random.default_rng(1380252)
    null_abs = []
    center_exact = 0
    off_exact = 0
    for _ in range(200):
        noise = rng.normal(0.0, 1.0, size=3601)
        empty = synth_error(noise, 1800, None)
        center = synth_error(noise, 1800, 1800)
        off = synth_error(noise, 1800, 2700)
        if empty is None or center is None or off is None:
            return {"finder_failed": True}
        null_abs.append(abs(empty))
        center_exact += center == 0
        off_exact += off == 15 * MS
    null_hits = sum(err <= TAU for err in null_abs)
    summary = {
        "draws": 200,
        "center_exact": center_exact,
        "off_exact": off_exact,
        "null_within_3ms": null_hits,
        "null_median_ms": round(median(null_abs) / MS, 3),
        "finder_failed": center_exact != 200 or off_exact != 200,
        "null_failed": null_hits * 100 > 200 * 25 or median(null_abs) < 10 * MS,
    }
    return summary


def meets(abs_errs, min_n, tau=TAU):
    n = len(abs_errs)
    if n < min_n:
        return False
    hits = sum(err <= tau for err in abs_errs)
    return hits * 100 >= n * 80 and median(abs_errs) <= tau


def pack(abs_errs):
    n = len(abs_errs)
    if n == 0:
        return {"n": 0, "median_ms": None, "q25_ms": None, "q75_ms": None,
                "within_2ms": 0, "within_3ms": 0, "within_15ms": 0}
    ordered = sorted(abs_errs)
    return {
        "n": n,
        "median_ms": round(median(abs_errs) / MS, 3),
        "q25_ms": round(ordered[n // 4] / MS, 3),
        "q75_ms": round(ordered[(3 * n) // 4] / MS, 3),
        "within_2ms": sum(err <= 2 * MS for err in abs_errs),
        "within_3ms": sum(err <= TAU for err in abs_errs),
        "within_15ms": sum(err <= 15 * MS for err in abs_errs),
    }


def local_phase(rows, paths):
    readers = open_group(paths, [row["local"] for row in rows])
    control_abs = []
    far_abs = []
    control_why = Counter()
    far_why = Counter()
    try:
        for row in rows:
            reader = readers[row["local"]]
            center = reader.measure(row["t0"] - H_LOCAL, row["t0"] + H_LOCAL)
            far = reader.measure(row["t0"] + NS - H_LOCAL, row["t0"] + NS + H_LOCAL)
            status, instant = timing(center)
            if status == "ok":
                control_abs.append(abs(instant - row["t0"]))
            else:
                control_why[status] += 1
            status, instant = timing(far)
            if status == "ok":
                far_abs.append(abs(instant - (row["t0"] + NS)))
            else:
                far_why[status] += 1
    finally:
        close_all(readers)
    if control_why["short"] or far_why["short"]:
        raise SystemExit("integrity short read")
    return {
        "control": pack(control_abs),
        "control_abstain": dict(control_why),
        "control_bar": meets(control_abs, 30),
        "far": pack(far_abs),
        "far_abstain": dict(far_why),
        "far_bar": meets(far_abs, 30),
    }


def freeze_control(payload, directory):
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "control.json"
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    fd = os.open(path, os.O_RDONLY)
    os.fsync(fd)
    os.close(fd)
    reread = json.loads(path.read_text())
    if reread.get("token") != "CONTROL_FROZEN" or "neighborhood" in reread:
        raise SystemExit("integrity control freeze")
    return reread


def remote_phase(rows, paths):
    readers = open_group(paths, [row["remote"] for row in rows])
    records = []
    try:
        for row in rows:
            reader = readers[row["remote"]]
            mid = (row["lo"] + row["hi"]) / 2.0
            width = row["hi"] - row["lo"]
            neighborhood = reader.measure(mid - H_CODA, mid + H_CODA)
            interval = reader.measure(row["lo"], row["hi"])
            pre = reader.measure(row["lo"] - width, row["lo"] - 1)
            narrow = {}
            for delta in NARROW:
                for sign in (-1, 1):
                    shift = sign * delta
                    narrow[shift] = reader.measure(mid + shift - H_NARROW, mid + shift + H_NARROW)
            records.append({
                "side": row["side"],
                "remote": row["remote"],
                "pair": (row["side"], row["remote"]),
                "order": (row["t0"], row["local"], row["id"]),
                "t0": row["t0"],
                "lo": row["lo"],
                "hi": row["hi"],
                "mid": mid,
                "width": width,
                "neighborhood": neighborhood,
                "interval": interval,
                "pre": pre,
                "narrow": narrow,
            })
    finally:
        close_all(readers)
    return records


def accepted_time(measure):
    status, instant = timing(measure)
    return instant if status == "ok" else None


def ratio_value(interval, pre):
    for measure in (interval, pre):
        if measure.get("status") in ("outside", "empty", "short"):
            return None, measure.get("status", "missing")
    if pre.get("clipped"):
        return None, "clipped_control"
    if "height" not in interval or "height" not in pre:
        return None, "unresolved"
    center = interval["height"]
    control = pre["height"]
    if control == 0 and center > 0:
        return math.inf, "ok"
    if control == 0:
        return None, "zero"
    return center / control, "ok"


def base_step(records):
    resolved = [row for row in records if row["error"] is not None]
    if len(resolved) < 30:
        return "coverage_short"
    inside = sum(row["inside"] for row in resolved)
    if inside * 100 < len(resolved) * 80:
        return "not_coarse"
    if not meets([abs(row["error"]) for row in resolved], 30):
        return "coarse_not_fine"
    return "fine_candidate"


def shared_improvement(pairs):
    """pairs are (baseline_abs, competitor_abs). Sharper is None below 20 rows."""
    if not pairs:
        return None, pack([]), pack([])
    base = [item[0] for item in pairs]
    comp = [item[1] for item in pairs]
    improved = None if len(pairs) < 20 else median(base) - median(comp) >= MS
    return improved, pack(base), pack(comp)


def bias_pairs(records):
    history = defaultdict(list)
    pairs = []
    for row in sorted(records, key=lambda item: item["order"]):
        error = row["error"]
        past = history[row["pair"]]
        if error is not None and len(past) >= 5:
            pairs.append((abs(error), abs(error - median(past))))
        if error is not None:
            past.append(error)
    return pairs


def later_pairs(records):
    grouped = defaultdict(list)
    for row in records:
        grouped[row["pair"]].append(row)
    pairs = []
    for group in grouped.values():
        group = sorted(group, key=lambda item: item["order"])
        for pos, row in enumerate(group):
            error = row["error"]
            later = [item["error"] for item in group[pos + 1:] if item["error"] is not None]
            if error is not None and len(later) >= 5:
                pairs.append((abs(error), abs(error - median(later))))
    return pairs


def slot_pairs(records):
    history = defaultdict(list)
    pairs = []
    for row in sorted(records, key=lambda item: item["order"]):
        lag = None if row["nb_time"] is None else row["nb_time"] - row["t0"]
        past = history[row["pair"]]
        if lag is not None and row["error"] is not None and len(past) >= 5:
            pairs.append((abs(row["error"]), abs(lag - median(past))))
        if lag is not None:
            past.append(lag)
    return pairs


def annotate(records):
    logic = False
    short = False
    for row in records:
        row["nb_time"] = accepted_time(row["neighborhood"])
        row["iv_time"] = accepted_time(row["interval"])
        row["error"] = None if row["nb_time"] is None else row["nb_time"] - row["mid"]
        row["inside"] = False if row["nb_time"] is None else (row["lo"] <= row["nb_time"] <= row["hi"])
        row["interval_error"] = None if row["iv_time"] is None else row["iv_time"] - row["mid"]
        if row["error"] is not None and abs(row["error"]) <= TAU and not row["inside"]:
            logic = True
        for measure in (row["neighborhood"], row["interval"], row["pre"], *row["narrow"].values()):
            if measure.get("status") == "short":
                short = True
        value, why = ratio_value(row["interval"], row["pre"])
        row["ratio"] = value
        row["ratio_why"] = why
        row["narrow_error"] = {}
        for shift, measure in row["narrow"].items():
            instant = accepted_time(measure)
            row["narrow_error"][shift] = None if instant is None else instant - (row["mid"] + shift)
    if short:
        raise SystemExit("integrity short read")
    return logic


def status_counts(measures):
    counts = Counter()
    for measure in measures:
        if measure.get("status") == "ok" and measure.get("clipped"):
            counts["clipped"] += 1
        else:
            counts[measure.get("status", "missing")] += 1
    return {key: counts[key] for key in counts if counts[key]}


def competitor_block(name, improved, comp_abs, unresolved_blocks=True):
    reasons = []
    if improved is None:
        if unresolved_blocks:
            reasons.append("unresolved:" + name)
        return reasons
    if improved:
        reasons.append("sharper:" + name)
    if meets(comp_abs, 20):
        reasons.append("meets_bar:" + name)
    return reasons


def evaluate(records):
    logic = annotate(records)
    resolved = [row for row in records if row["error"] is not None]
    errors = [abs(row["error"]) for row in resolved]
    inside = sum(row["inside"] for row in resolved)
    interval_rows = [row for row in records if row["interval_error"] is not None]
    interval_abs = [abs(row["interval_error"]) for row in interval_rows]
    widths = [row["width"] / 4 for row in interval_rows]
    uniform_ms = None if not widths else round(median(widths) / MS, 3)
    uniform_beaten = None
    if len(interval_abs) >= 20:
        uniform_beaten = median(interval_abs) + MS < median(widths)
    base = base_step(records)
    bias = bias_pairs(records)
    later = later_pairs(records)
    bias_flag, bias_base, bias_comp = shared_improvement(bias)
    later_flag, later_base, later_comp = shared_improvement(later)
    reasons = []
    reasons += competitor_block("bias", bias_flag, [item[1] for item in bias], True)
    # A bias correction blocks only when it is materially sharper. Meeting the
    # same bar with a near-zero correction is the same prediction.
    reasons = [item for item in reasons if not item.startswith("meets_bar:bias")]
    reasons += competitor_block("later", later_flag, [item[1] for item in later], True)
    reasons = [item for item in reasons if not item.startswith("meets_bar:later")]
    for label, delta in (("15", 15 * MS), ("30", 30 * MS)):
        for sign, name in ((1, "+" + label), (-1, "-" + label)):
            shifted = [abs(row["error"] - sign * delta) for row in resolved]
            improved = None if len(shifted) < 20 else median(errors) - median(shifted) >= MS
            reasons += competitor_block("shift" + name, improved, shifted, True)
    for delta in NARROW:
        for sign in (-1, 1):
            shift = sign * delta
            name = "narrow{0:+d}".format(shift // MS)
            narrow_abs = [abs(row["narrow_error"][shift]) for row in records if row["narrow_error"][shift] is not None]
            improved = None if len(narrow_abs) < 20 else False
            # Narrow searches block on the 3 ms bar or on being unresolved, not on sharpness.
            if len(narrow_abs) < 20:
                reasons.append("unresolved:" + name)
            elif meets(narrow_abs, 20):
                reasons.append("meets_bar:" + name)
            else:
                improved = False
    if uniform_beaten is None:
        reasons.append("unresolved:uniform")
    elif not uniform_beaten:
        reasons.append("not_beaten:uniform")
    slot = slot_pairs(records)
    _slot_flag, slot_base, slot_comp = shared_improvement(slot)
    point = {}
    for label, delta in SHIFTS.items():
        for sign, name in ((1, "+" + label), (-1, "-" + label)):
            point[name] = pack([abs(row["error"] - sign * delta) for row in resolved])
    narrow_pack = {}
    for delta in NARROW:
        for sign in (-1, 1):
            shift = sign * delta
            name = "{0:+d}".format(shift // MS)
            narrow_pack[name] = pack([abs(row["narrow_error"][shift]) for row in records if row["narrow_error"][shift] is not None])
    ratios = [row["ratio"] for row in records if row["ratio"] is not None]
    finite = [value for value in ratios if not math.isinf(value)]
    ratio_summary = {
        "n": len(ratios),
        "above_2": sum(value > 2 for value in ratios),
        "unbounded": sum(math.isinf(value) for value in ratios),
        "median": None if not ratios else ("unbounded" if math.isinf(median(ratios)) else round(median(ratios), 3)),
        "finite_median": None if not finite else round(median(finite), 3),
        "abstain": dict(Counter(row["ratio_why"] for row in records if row["ratio"] is None)),
    }
    loo_medians = []
    flipped = False
    for remote in sorted({row["remote"] for row in records}):
        kept = [row for row in records if row["remote"] != remote]
        kept_err = [abs(row["error"]) for row in kept if row["error"] is not None]
        if len(kept_err) < 30:
            continue
        loo_medians.append(median(kept_err))
        if base_step(kept) != base:
            flipped = True
    shares = Counter(row["remote"] for row in resolved)
    largest = 0 if not resolved else max(shares.values()) / len(resolved)
    sides = {}
    side_flags = {}
    for side in ("a", "b"):
        side_err = [abs(row["error"]) for row in resolved if row["side"] == side]
        side_inside = [row for row in resolved if row["side"] == side]
        sides[side] = pack(side_err)
        sides[side]["inside"] = sum(row["inside"] for row in side_inside)
        side_flags[side] = meets(side_err, 10) if len(side_err) >= 10 else None
    side_sensitive = side_flags["a"] is not None and side_flags["b"] is not None and side_flags["a"] != side_flags["b"]
    overlap = []
    for row in resolved:
        nb = row["neighborhood"]
        iv = row["interval"]
        if "i0" in nb and "i0" in iv and nb["n"]:
            left = max(nb["i0"], iv["i0"])
            right = min(nb["i1"], iv["i1"])
            overlap.append(max(0, right - left + 1) / nb["n"])
    return {
        "logic_failed": logic,
        "base": base,
        "blocks": reasons,
        "neighborhood": pack(errors),
        "inside": inside,
        "interval": pack(interval_abs),
        "uniform_median_ms": uniform_ms,
        "uniform_beaten": uniform_beaten,
        "bias": {"baseline": bias_base, "corrected": bias_comp, "sharper": bias_flag, "n": len(bias)},
        "later": {"baseline": later_base, "corrected": later_comp, "sharper": later_flag, "n": len(later)},
        "slot": {"baseline": slot_base, "constant": slot_comp, "n": len(slot)},
        "point": point,
        "narrow": narrow_pack,
        "ratio": ratio_summary,
        "abstain": status_counts([row["neighborhood"] for row in records]),
        "interval_abstain": status_counts([row["interval"] for row in records]),
        "loo_median_ms": None if not loo_medians else [round(min(loo_medians) / MS, 3), round(max(loo_medians) / MS, 3)],
        "loo_flipped": flipped,
        "largest_share": round(largest, 3),
        "sides": sides,
        "side_sensitive": side_sensitive,
        "chance_inside": None if not overlap else round(sum(overlap) / len(overlap), 3),
    }


def verdict_of(local, synth, remote):
    if synth["finder_failed"]:
        return "finder_failed"
    far_meets = local["far"]["n"] >= 30 and local["far_bar"]
    if synth["null_failed"] or far_meets:
        return "null_failed"
    if local["control"]["n"] < 30:
        return "control_unresolved"
    if not local["control_bar"]:
        return "control_failed"
    if local["far"]["n"] < 30:
        return "null_unresolved"
    if remote["logic_failed"]:
        return "logic_failed"
    if remote["base"] != "fine_candidate":
        name = remote["base"]
    elif remote["blocks"]:
        name = "fine_not_specific"
    else:
        name = "fine_timing"
    if name in ("coverage_short", "not_coarse", "coarse_not_fine", "fine_not_specific", "fine_timing"):
        if remote["loo_flipped"]:
            name += "_file_sensitive"
        if remote["side_sensitive"]:
            name += "_side_sensitive"
    return name


def rss_mb():
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)


def dump(path, payload):
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")


def need80(count):
    return (count * 80 + 99) // 100


def private_rows(records, directory):
    slim = []
    for row in records:
        slim.append({
            "side": row["side"],
            "remote": row["remote"],
            "error_ms": None if row["error"] is None else round(row["error"] / MS, 3),
            "inside": row["inside"] if row["error"] is not None else None,
            "interval_ms": None if row["interval_error"] is None else round(row["interval_error"] / MS, 3),
            "neighborhood": row["neighborhood"].get("status"),
            "clipped": bool(row["neighborhood"].get("clipped")),
        })
    dump(directory / "rows.json", slim)


def parse_args():
    parser = argparse.ArgumentParser(description="History-midpoint timing precision")
    parser.add_argument("--audit", required=True)
    parser.add_argument("--plan", required=True)
    parser.add_argument("--sheets", action="append", required=True)
    parser.add_argument("--audio", action="append", required=True)
    parser.add_argument("--manifest", action="append", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--diag", required=True)
    return parser.parse_args()


def main():
    args = parse_args()
    self_check_time()
    self_check_peak()
    plan_path = Path(args.plan)
    plan = plan_path.read_text()
    if "FROZEN-PRECISION-1" not in plan:
        raise SystemExit("integrity plan token")
    plan_sha = hashlib.sha256(plan.encode()).hexdigest()
    if not __debug__ or plan_sha != "9eb5d37c106d5b2e01ac1326eefd7ab0da237dc16af069bcc072df6184e1ba44":
        raise SystemExit("plan digest mismatch or assertions disabled")
    for f in [Path(args.out)/"REPORT.md", Path(args.out)/"results.json",
              Path(args.diag)/"control.json", Path(args.diag)/"rows.json"]:
        if f.exists():
            raise SystemExit("Use new output and diagnostic folders")
    print("PLAN_OK", plan_sha, flush=True)
    module, audit_sha = load_audit(args.audit)
    rows, fingerprint = projections(module, args.sheets)
    print("PROJECTIONS", len(rows), flush=True)
    paths = audio_map(args.audio)
    manifests, manifest_sha = manifest_text(args.manifest)
    check_audio(rows, paths, manifests)
    synth = synthetics()
    local = local_phase(rows, paths)
    diag = Path(args.diag)
    frozen = freeze_control({
        "token": "CONTROL_FROZEN",
        "plan_sha256": plan_sha,
        "synthetic": synth,
        "local": local,
    }, diag)
    print("CONTROL_FROZEN", flush=True)
    if frozen["plan_sha256"] != plan_sha:
        raise SystemExit("integrity control freeze")
    records = remote_phase(rows, paths)
    remote = evaluate(records)
    name = verdict_of(local, synth, remote)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    result = {
        "verdict": name,
        "plan_sha256": plan_sha,
        "plan_pre_portability_sha256": PRE_PLAN_SHA,
        "plan_role": (
            "pre_portability_freeze" if plan_sha == PRE_PLAN_SHA
            else "portability_edit" if plan_sha == PORTABLE_PLAN_SHA
            else "unrecorded_plan"
        ),
        "audit_sha256": audit_sha,
        "manifest_sha256": manifest_sha,
        "fingerprint": fingerprint,
        "synthetic": synth,
        "local_control": local["control"],
        "control_bar": local["control_bar"],
        "control_abstain": local["control_abstain"],
        "far_null": local["far"],
        "far_bar": local["far_bar"],
        "far_abstain": local["far_abstain"],
        "rss_mb": rss_mb(),
        **{key: remote[key] for key in remote},
    }
    dump(out / "results.json", result)
    private_rows(records, diag)
    print("VERDICT", name, flush=True)
    print("RSS_MB", result["rss_mb"], flush=True)


if __name__ == "__main__":
    main()
