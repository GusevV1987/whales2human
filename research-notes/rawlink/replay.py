#!/usr/bin/env python3
"""Pressure at history-only intervals. Aggregates only. Rule: PLAN.md."""

import argparse
import hashlib
import importlib.util
import json
import os
import resource
import sys
from collections import Counter, defaultdict
from pathlib import Path

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import numpy as np
import soundfile as sf
import xlrd

NS = 1_000_000_000
MS = 1_000_000
FS = 60_000
FULL = 32767 / 32768
PLAN_SHA = "789551661d1df08c75de828315be651f697869a0a055e72d54f8f778293dfdd5"
AUDIT_SHA = "7269ecd95a238b750076505dd2659606818e4dfbe242fcb9206c251cc40ea831"
SHEET_MANIFEST = "8ef810577a9b998ba916342ca82635869a59a00d8d946768c404ca60b3edd3ca"
SHIFTS = (
    ("minus_1s", -NS),
    ("minus_0_25s", -250 * MS),
    ("plus_0_25s", 250 * MS),
    ("plus_1s", NS),
)
MARK_MS = (-1000, -250, -200, -150, -100, 0, 100, 150, 200, 250, 1000)
AUDIO = {
    "sw140a_Coda_15.flac": "577804ca0c4f31110a7b09d96b04c82d2824ce3c8c4f02a8b3ed37d246fc6048",
    "sw140a_Coda_16.flac": "fcffb271eef54456b40434d609c2083ffacc39e36a0ff8e7050b51f1b573ad52",
    "sw140a_Coda_2.flac": "4ec4cd5c66a3b1f0111e98f55346258a1cd9dbc87107b416679b971b9226145b",
    "sw140a_Coda_3.flac": "589fc7c78ce21e9e23f62784ccf7983f14803d216049e96a201e6a5980c6ce4d",
    "sw140b_Coda_11.flac": "796a876d337b8ecede3130d32481e3621d887577dc57976cb79df88c88747cf6",
    "sw140b_Coda_12.flac": "7b416d29e7e0771e93580d9953f105c186540c4fe9b92f6d7f041546fb559905",
    "sw140b_Coda_13.flac": "76b6dbbe10308dc6e41252b6cd67a9b0046b960a0320e9a96cc460479eaf002d",
    "sw140b_Coda_14.flac": "60047dd1806d92dd93a2b6b3f4b0a67bfb16c8d57b87915efb7ebfe0d1c73034",
    "sw140b_Coda_19.flac": "9066371a27f38d9aceedba0a9815ae30a6c04ac57f4dcf89d163ae49fe1817c1",
    "sw140b_Coda_21.flac": "8ce8a330d56a47679daf59c1a81f8d82de29700bc5ab2c5b61084bb8bf7d4802",
    "sw140b_Coda_25.flac": "554f19d76e826bab028887259e0635f820003c9a0448b669b9bdefdfbe552087",
    "sw140b_Coda_26.flac": "15b556994bd3897f26ce6b4d24bd95298dfac96f4f4fb9383d985355b461bfa7",
    "sw140b_Coda_27.flac": "d3edd51e6ef61723d626b478cb50713821feb881e2262722135ead9908221ed0",
    "sw140b_Coda_28.flac": "9ef20f33309f4653e9389234bcbbcfa28dc6973cbc38205af5bb69fecd147587",
    "sw140b_Coda_30.flac": "1bfaf860e24042890f89dc8e0c1d696b1dbeb7d75f9301905195c07640080de7",
    "sw140b_Coda_31.flac": "0d47148d0fad78a98e249ae3730b8f4b3947c12d27ef4b1b5398fd0d1337feb6",
    "sw140b_Coda_33.flac": "da0206adb08c117c4a6a020af64051769dcc14948ec0a8295cea3f08ba31a974",
    "sw140b_Coda_36.flac": "e0d60f4abc6d4a2fd6b5f06fa0cbe6ea39c8ba247991da7496902b03e4e94b92",
    "sw140b_Coda_38.flac": "d0c5071d48b8806817cf9977b305105621a2507a9dfbd855b49f70997e25d40d",
    "sw140b_Coda_7.flac": "f095dc509c80a2531616f19507913d7279a8acfbea0bb3801c6bae95330a9a7f",
    "sw140b_Coda_8.flac": "e73995c3925db12f06a0b293fe08a3308476cc3880745bd52f2b93d419e899ab",
}


def stop(message):
    print(message, file=sys.stderr)
    raise SystemExit(2)


def sha256_bytes(blob):
    return hashlib.sha256(blob).hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def bounds(lo, hi, nframes):
    """Closed nanosecond interval to inclusive samples, or None if not inside."""
    if lo < 0 or hi < lo:
        return None
    first = (lo * FS + NS - 1) // NS
    last = (hi * FS) // NS
    if first < 0 or last >= nframes or last < first:
        return None
    return first, last


def sample_count(lo, hi):
    if lo < 0 or hi < lo:
        return None
    first = (lo * FS + NS - 1) // NS
    last = (hi * FS) // NS
    if last < first:
        return None
    return last - first + 1


def self_check():
    if not __debug__:
        stop("assertions required")
    if bounds(0, 60 * MS, 10**9) != (0, 3600):
        stop("bounds")
    if bounds(-(60 * MS), -1, 10**9) is not None:
        stop("bounds pre")
    if bounds(NS, NS + 60 * MS, 10**9) != (60000, 63600):
        stop("bounds shift")
    if len(AUDIO) != 21:
        stop("audio table")


def load_audit(path):
    resolved = path.resolve()
    if resolved.name != "audit.py" or resolved.parent.name != "linkage":
        stop("audit path")
    if sha256_file(resolved) != AUDIT_SHA:
        stop("audit pin")
    spec = importlib.util.spec_from_file_location("maylink_audit", resolved)
    if spec is None or spec.loader is None:
        stop("audit load")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if module.NS != NS or module.MS != MS or module.TOL != 2 * MS:
        stop("audit units")
    return module


def load_sheets(directories):
    raw = {}
    for directory in directories:
        for path in sorted(directory.glob("sw140[ab]_Coda_*.xls")):
            if path.name in raw or path.stat().st_size >= 100_000:
                stop("sheet set")
            raw[path.name] = path.read_bytes()
    if len(raw) != 21:
        stop("sheet count")
    manifest = "".join(
        sha256_bytes(raw[name]) + "  " + name + "\n" for name in sorted(raw)
    )
    if sha256_bytes(manifest.encode()) != SHEET_MANIFEST:
        stop("sheet manifest")
    times = {}
    for name in sorted(raw):
        sheet = xlrd.open_workbook(file_contents=raw[name]).sheet_by_index(0)
        if str(sheet.cell_value(0, 4)).strip() != "ToA [sec]":
            stop("sheet header")
        for row in range(1, sheet.nrows):
            count, _focal, _a, _b, *vals = sheet.row_values(row)
            stamps = tuple(round(value * NS) for value in vals if value != "")
            if len(stamps) != count or any(left >= right for left, right in zip(stamps, stamps[1:])):
                stop("sheet row")
            times[(name, row + 1)] = stamps
    if len(times) != 675 or sum(map(len, times.values())) != 3986:
        stop("sheet rows")
    return times


def projections(module, times):
    anchors = module.index({key: stamps[:4] for key, stamps in times.items()})
    bound = 15 * module.MS
    issued = []
    for key, stamps in sorted(times.items()):
        if len(stamps) < 2:
            continue
        predicted = module.freeze(anchors, key[0], stamps[0], bound)
        windows = module.components(predicted, stamps[0], bound)
        ready = bool(predicted) and all(
            item.complete(stamps[1] - stamps[0], bound) for item in predicted
        )
        if not predicted:
            status = "no_history"
        elif len({item.file for item in predicted}) > 1:
            status = "multiple_sheets"
        elif len(windows) > 1:
            status = "multiple_intervals"
        elif not ready:
            status = "late"
        else:
            status = "one_interval"
        if status != "one_interval":
            continue
        remote, lo, hi = windows[0]
        if key[0][5] not in "ab" or remote[5] not in "ab" or key[0][5] == remote[5]:
            stop("projection side")
        issued.append(
            {
                "local": key[0],
                "remote": remote,
                "side": key[0][5],
                "lo": lo,
                "hi": hi,
                "t0": stamps[0],
                "opening": stamps[1] - stamps[0],
            }
        )
    return issued


class Clip:
    def __init__(self, path):
        self.handle = sf.SoundFile(path)
        self.n = int(self.handle.frames)
        if (
            self.handle.samplerate != FS
            or self.handle.channels != 1
            or self.handle.subtype != "PCM_16"
        ):
            stop("audio format")

    def read(self, first, last):
        self.handle.seek(first)
        samples = np.asarray(
            self.handle.read(last - first + 1, dtype="float64", always_2d=False),
            dtype=np.float64,
        )
        if samples.ndim != 1 or samples.size != last - first + 1:
            return None
        return samples

    def close(self):
        self.handle.close()


def open_audio(directories):
    found = {}
    for directory in directories:
        for path in directory.glob("sw140[ab]_Coda_*.flac"):
            if path.name in found:
                stop("duplicate audio")
            found[path.name] = path
    if set(found) != set(AUDIO):
        stop("audio set")
    for name, path in found.items():
        if sha256_file(path) != AUDIO[name]:
            stop("audio hash")
    return {name.replace(".flac", ".xls"): Clip(path) for name, path in found.items()}


def peak(samples):
    center = float(np.median(samples))
    return float(np.max(np.abs(samples - center)))


def clipped(samples):
    return bool(np.max(np.abs(samples)) >= FULL - 1e-12)


def pair_ratio(center, control, check_clip=True):
    # Full scale is a property of the 16-bit recordings. Synthetic noise is not.
    if control is None or center is None:
        return "read", None
    if check_clip and clipped(control):
        return "clip", None
    high = peak(center)
    low = peak(control)
    if low == 0.0 and high == 0.0:
        return "zero", None
    if low == 0.0:
        return "ok", 1e9
    return "ok", high / low


def span(clip, lo, hi):
    slot = bounds(lo, hi, clip.n)
    if slot is None:
        return None
    return clip.read(*slot)


def summarize(values):
    if not values:
        return {"n": 0, "n_gt2": 0, "median": None}
    array = np.asarray(values, dtype=np.float64)
    return {
        "n": int(array.size),
        "n_gt2": int(np.sum(array > 2.0)),
        "median": float(np.median(array)),
    }


def meets(summary, minimum):
    if summary["n"] < minimum or summary["median"] is None:
        return False
    return summary["n_gt2"] * 100 >= summary["n"] * 80 and summary["median"] >= 3.0


def synth_ok(summary, kind):
    if summary["n"] != 200 or summary["median"] is None:
        return False
    if kind in ("null", "both"):
        return summary["n_gt2"] * 10 <= summary["n"] and summary["median"] <= 1.5
    if kind in ("pos", "edge"):
        return summary["n_gt2"] * 100 >= summary["n"] * 95 and summary["median"] >= 4.0
    if kind == "disp":
        return summary["n_gt2"] * 10 <= summary["n"] and summary["median"] <= 0.5
    stop("synthetic kind")


def synthetics(counts):
    median_n = int(float(np.median(np.asarray(counts, dtype=np.float64))) + 0.5)
    minimum_n = int(min(counts))
    if median_n < 2 or minimum_n < 2:
        stop("synthetic length")
    rng = np.random.default_rng(1380249)
    kinds = ("null", "pos", "edge", "both", "disp")
    rows = []
    ok = True
    for length in (median_n, minimum_n):
        for kind in kinds:
            values = []
            for _ in range(200):
                left = rng.normal(size=length)
                right = rng.normal(size=length)
                if kind == "pos":
                    left[length // 2] += 20.0
                elif kind == "edge":
                    left[2] += 20.0
                elif kind == "both":
                    left[length // 2] += 20.0
                    right[length // 2] += 20.0
                elif kind == "disp":
                    right[length // 2] += 20.0
                values.append(pair_ratio(left, right, check_clip=False)[1])
            if any(value is None for value in values):
                ok = False
                summary = {"n": 0, "n_gt2": 0, "median": None}
            else:
                summary = summarize(values)
                ok = ok and synth_ok(summary, kind)
            rows.append({"length": length, "kind": kind, **pub(summary)})
    return {"median_n": median_n, "min_n": minimum_n, "ok": bool(ok), "rows": rows}


def pub(summary):
    median = summary["median"]
    return {
        "n": summary["n"],
        "n_gt2": summary["n_gt2"],
        "median": None if median is None else round(float(median), 6),
    }


def acoustics(issued, clips):
    abstain = Counter()
    primary = []
    shifts = {name: [] for name, _ in SHIFTS}
    cross = []
    local = []
    for item in issued:
        remote = clips[item["remote"]]
        origin = clips[item["local"]]
        lo, hi = item["lo"], item["hi"]
        width = hi - lo
        length = min(width, item["opening"] + 2 * MS)
        if length >= 2 * MS:
            status, value = pair_ratio(
                span(origin, item["t0"], item["t0"] + length - 1),
                span(origin, item["t0"] - length, item["t0"] - 1),
            )
            if status == "ok":
                local.append(value)
        center = span(remote, lo, hi)
        before = span(remote, lo - width, lo - 1)
        if center is None or before is None:
            abstain["coverage"] += 1
            continue
        status, value = pair_ratio(center, before)
        if status != "ok":
            abstain[status] += 1
            continue
        primary.append((value, item["remote"], item["side"]))
        for name, shift in SHIFTS:
            status, value = pair_ratio(center, span(remote, lo + shift, hi + shift))
            if status == "ok":
                shifts[name].append(value)
        status, value = pair_ratio(
            span(origin, lo, hi),
            span(origin, lo - width, lo - 1),
        )
        if status == "ok":
            cross.append(value)
    if len(primary) + sum(abstain.values()) != len(issued):
        stop("abstain accounting")
    return primary, shifts, cross, local, abstain


def fold_stats(primary):
    groups = defaultdict(list)
    sides = defaultdict(list)
    for value, remote, side in primary:
        groups[remote].append(value)
        sides[side].append(value)
    count = len(primary)
    share = max((len(values) / count for values in groups.values()), default=1.0)
    folds = []
    for dropped in groups:
        kept = [value for name, values in groups.items() if name != dropped for value in values]
        folds.append(summarize(kept))
    min_frac = None
    min_median = None
    min_n = None
    loo_ok = bool(folds)
    for fold in folds:
        frac = 0.0 if fold["n"] == 0 else fold["n_gt2"] / fold["n"]
        if min_frac is None or frac < min_frac:
            min_frac = frac
        if fold["median"] is not None and (min_median is None or fold["median"] < min_median):
            min_median = fold["median"]
        if min_n is None or fold["n"] < min_n:
            min_n = fold["n"]
        if not meets(fold, 30):
            loo_ok = False
    return {
        "n_remote_files": len(groups),
        "max_share": share,
        "share_ok": bool(count) and share <= 0.60,
        "loo_ok": loo_ok,
        "min_n": 0 if min_n is None else min_n,
        "min_frac": None if min_frac is None else round(min_frac, 6),
        "min_median": None if min_median is None else round(min_median, 6),
        "sides": {side: summarize(sides[side]) for side in ("a", "b")},
    }


def tally(items, lo, hi):
    count = sum(1 for stamp in items if lo <= stamp <= hi)
    return count


def identity(times, issued):
    starts = defaultdict(list)
    marks = defaultdict(set)
    for key, stamps in times.items():
        starts[key[0]].append(stamps[0])
        marks[key[0]].update(stamps)
    def buckets(table, shift, unique=False):
        empty = one = multi = 0
        for item in issued:
            rows = table[item["remote"]]
            count = tally(rows, item["lo"] + shift, item["hi"] + shift)
            if count == 0:
                empty += 1
            elif count == 1:
                one += 1
            else:
                multi += 1
        return {"empty": empty, "one": one, "multi": multi}
    start0 = buckets(starts, 0)
    mark_rows = {}
    for shift_ms in MARK_MS:
        mark_rows[str(shift_ms)] = buckets(marks, shift_ms * MS)
    mark0 = mark_rows["0"]
    minus = mark_rows["-1000"]
    plus_q = mark_rows["250"]
    plus = mark_rows["1000"]
    ok = (
        start0 == {"empty": 6, "one": 44, "multi": 0}
        and mark0 == {"empty": 5, "one": 45, "multi": 0}
        and minus["one"] + minus["multi"] == 0
        and plus_q["one"] + plus_q["multi"] == 28
        and plus["one"] + plus["multi"] == 9
    )
    return {"ok": bool(ok), "starts_0": start0, "marks": mark_rows}


def decide(ctx):
    if not ctx["identity_ok"]:
        return "window_identity_failed"
    if not ctx["synthetic_ok"] or not ctx["local_ok"]:
        return "detector_failed"
    if ctx["primary_n"] < 30:
        return "coverage_short"
    if not ctx["primary_ok"]:
        return "no_pressure_rise"
    if not ctx["share_ok"] or not ctx["loo_ok"]:
        return "rise_concentrated"
    if ctx["cross_n"] >= 20 and ctx["cross_ok"]:
        return "rise_not_recorder_specific"
    if ctx["cross_n"] < 20:
        return "pressure_rises_recorder_untested"
    if any(ctx["shift_n"][name] < 20 for name, _ in SHIFTS):
        return "pressure_rises_control_uncovered"
    if any(not ctx["shift_ok"][name] for name, _ in SHIFTS):
        return "rise_not_specific"
    if ctx["side_fail"]:
        return "rise_not_both_directions"
    return "localized_rise"


def main():
    self_check()
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--sheets", type=Path, action="append", required=True)
    parser.add_argument("--audio", type=Path, action="append", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if not __debug__ or (args.out / "results.json").exists():
        stop("Enable checks and use a fresh output folder")
    if sha256_file(args.plan) != PLAN_SHA:
        stop("plan pin")
    print("PLAN_OK")
    module = load_audit(args.audit)
    times = load_sheets(args.sheets)
    issued = projections(module, times)
    if len(issued) != 50:
        stop("projection count")
    counts = [sample_count(item["lo"], item["hi"]) for item in issued]
    if any(count is None or count < 2 for count in counts):
        stop("window length")
    print("PROJECTIONS 50")
    synthetic = synthetics(counts)
    clips = open_audio(args.audio)
    try:
        primary, shift_values, cross_values, local_values, abstain = acoustics(issued, clips)
        # Separate post hoc control. Shift both segments, including their
        # common boundary. This must never enter the registered decision.
        for name, shift in SHIFTS:
            ratios = []
            for r in issued:
                lo, hi = r["lo"] + shift, r["hi"] + shift
                trace = clips[r["remote"]]
                status, value = pair_ratio(span(trace, lo, hi), span(trace, 2*lo-hi, lo-1))
                if status == "ok":
                    ratios.append(value)
            print("BOTH_MOVED", name, json.dumps(summarize(ratios)))
    finally:
        for clip in clips.values():
            clip.close()
    folded = fold_stats(primary)
    primary_summary = summarize([value for value, _remote, _side in primary])
    shift_summary = {name: summarize(shift_values[name]) for name, _ in SHIFTS}
    cross_summary = summarize(cross_values)
    local_summary = summarize(local_values)
    named = identity(times, issued)
    shift_ok = {name: meets(shift_summary[name], 20) for name, _ in SHIFTS}
    side_fail = any(
        summary["n"] >= 10 and not meets(summary, 10)
        for summary in folded["sides"].values()
    )
    ctx = {
        "identity_ok": named["ok"],
        "synthetic_ok": synthetic["ok"],
        "local_ok": meets(local_summary, 30),
        "primary_n": primary_summary["n"],
        "primary_ok": meets(primary_summary, 30),
        "share_ok": folded["share_ok"],
        "loo_ok": folded["loo_ok"],
        "cross_n": cross_summary["n"],
        "cross_ok": meets(cross_summary, 20),
        "shift_n": {name: shift_summary[name]["n"] for name, _ in SHIFTS},
        "shift_ok": shift_ok,
        "side_fail": side_fail,
    }
    verdict = decide(ctx)
    interpreted = verdict not in {
        "window_identity_failed",
        "detector_failed",
        "coverage_short",
    }
    forecast = (
        verdict == "rise_not_specific"
        and ctx["primary_ok"]
        and shift_ok["minus_1s"]
        and shift_ok["plus_1s"]
        and not shift_ok["plus_0_25s"]
        and ctx["shift_n"]["plus_0_25s"] >= 20
    )
    widths = np.asarray([(item["hi"] - item["lo"]) / MS for item in issued], dtype=np.float64)
    rss_mib = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    payload = {
        "verdict": verdict,
        "interpreted": interpreted,
        "forecast": "rise_not_specific",
        "forecast_met": bool(forecast),
        "projections": 50,
        "width_ms": {
            "min": round(float(widths.min()), 6),
            "median": round(float(np.median(widths)), 6),
            "max": round(float(widths.max()), 6),
        },
        "primary": pub(primary_summary),
        "abstain": {key: int(abstain[key]) for key in ("coverage", "clip", "zero", "read")},
        "loo": {
            "ok": folded["loo_ok"],
            "min_n": folded["min_n"],
            "min_frac": folded["min_frac"],
            "min_median": folded["min_median"],
            "max_share": round(folded["max_share"], 6),
            "share_ok": folded["share_ok"],
            "n_remote_files": folded["n_remote_files"],
        },
        "sides": {side: pub(folded["sides"][side]) for side in ("a", "b")},
        "side_fail": bool(side_fail),
        "shifts": {name: pub(shift_summary[name]) for name, _ in SHIFTS},
        "shift_meets": {name: bool(shift_ok[name]) for name, _ in SHIFTS},
        "cross": pub(cross_summary),
        "local_trigger": pub(local_summary),
        "synthetic": synthetic,
        "identity": named,
        "versions": {
            "python": sys.version.split()[0],
            "numpy": np.__version__,
            "soundfile": sf.__version__,
            "xlrd": xlrd.__VERSION__,
        },
        "rss_mib": round(rss_mib, 1),
    }
    blob = json.dumps(payload, indent=2, sort_keys=True)
    if any(token in blob for token in ("/", "sw140", "home", "Coda")):
        stop("output leak")
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "results.json").write_text(blob + "\n", encoding="utf-8")
    print("VERDICT", verdict)
    print("RSS_MIB", round(rss_mib, 1))


if __name__ == "__main__":
    main()
