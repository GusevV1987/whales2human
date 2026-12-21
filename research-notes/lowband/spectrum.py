#!/usr/bin/env python3
"""Seven-sheet spectral window control.

Does not import or run any pull-request program. Writes aggregates and
per-link signs, not audio.
"""

import argparse
import hashlib
import json
import math
import os
import random
import resource
from collections import defaultdict
from itertools import combinations

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import numpy as np
import soundfile as sf
import xlrd

FS = 60000
N = 240
TOL = 0.002
OFFSET_TOL = 0.015
HANN = [0.5 - 0.5 * math.cos(2.0 * math.pi * i / 239.0) for i in range(N)]
LOW = range(2, 8)
HIGH = range(20, 60)

SEVEN = (
    "sw140a_Coda_2",
    "sw140a_Coda_3",
    "sw140a_Coda_15",
    "sw140a_Coda_16",
    "sw140b_Coda_19",
    "sw140b_Coda_21",
    "sw140b_Coda_26",
)
LAUNCH = (
    "sw140a_Coda_2",
    "sw140a_Coda_3",
    "sw140a_Coda_15",
    "sw140a_Coda_16",
    "sw140b_Coda_7",
    "sw140b_Coda_8",
    "sw140b_Coda_11",
    "sw140b_Coda_12",
    "sw140b_Coda_13",
    "sw140b_Coda_14",
    "sw140b_Coda_25",
    "sw140b_Coda_27",
    "sw140b_Coda_28",
    "sw140b_Coda_30",
    "sw140b_Coda_31",
    "sw140b_Coda_33",
    "sw140b_Coda_36",
    "sw140b_Coda_38",
)
EXTRA = ("sw140b_Coda_19", "sw140b_Coda_21", "sw140b_Coda_26")
LOCATORS = (("sw140a_Coda_16", 21), ("sw140b_Coda_21", 16))

# Public release lists at commit 9b775b2e58a29f6525a1ede16e9016eb78ed37f0.
HASHES = {
    "sw140a_Coda_15.xls": "15784ddca7b91745fc18204481eb48410d364f66e43b768788277e747941fc4d",
    "sw140a_Coda_16.xls": "2706d776de13d96da97ee740bcd3835fe5beb38d862cb53ce70e3f7814e99c09",
    "sw140a_Coda_2.xls": "6f1d46f0f1c9fdb0e351cfe2397b695cb4eef59f841145fb0ec354fbd24a9ae0",
    "sw140a_Coda_3.xls": "33da37776372256681f604c07197713effae2187f12f1e7aa7e27669531f08c0",
    "sw140b_Coda_19.xls": "899236241eaf8ebbba5df1648f170f94a2526aa5f1d841ba1b4874f18fd08aa6",
    "sw140b_Coda_21.xls": "c46ecc57ed14c8db3d431ca5daae0f24ffbe02e5961b6ce598ac75f64a693905",
    "sw140b_Coda_26.xls": "a72d80f5bac98c06c2448113b9089054c76db4dd2186da975b06e4679fd272ea",
    "sw140a_Coda_15.flac": "577804ca0c4f31110a7b09d96b04c82d2824ce3c8c4f02a8b3ed37d246fc6048",
    "sw140a_Coda_16.flac": "fcffb271eef54456b40434d609c2083ffacc39e36a0ff8e7050b51f1b573ad52",
    "sw140a_Coda_2.flac": "4ec4cd5c66a3b1f0111e98f55346258a1cd9dbc87107b416679b971b9226145b",
    "sw140a_Coda_3.flac": "589fc7c78ce21e9e23f62784ccf7983f14803d216049e96a201e6a5980c6ce4d",
    "sw140b_Coda_19.flac": "9066371a27f38d9aceedba0a9815ae30a6c04ac57f4dcf89d163ae49fe1817c1",
    "sw140b_Coda_21.flac": "8ce8a330d56a47679daf59c1a81f8d82de29700bc5ab2c5b61084bb8bf7d4802",
    "sw140b_Coda_26.flac": "15b556994bd3897f26ce6b4d24bd95298dfac96f4f4fb9383d985355b461bfa7",
    "sw140b_Coda_11.xls": "ac9e9fbd375c9e52836d6a4c971794310a75b3101588da27c0eb004866442512",
    "sw140b_Coda_12.xls": "ceaf06b8b3a91579ed3f82c0a7aa2478158b92882cfdb77e980e678fba4753f6",
    "sw140b_Coda_13.xls": "e6c378b5e38d76c603a0938629b594040564942d2ed6ab181e2c847d69cfc05f",
    "sw140b_Coda_14.xls": "202685478b3028b7de649b37c40ea595c69bc9f3ffc5ce5ccafa961fcdfcfb59",
    "sw140b_Coda_25.xls": "2a489f2ffd3d7c7cb9cd58c4973347c8ffc4e1fcac8d5d63cb8699febf0cd7cb",
    "sw140b_Coda_27.xls": "d815977baef3ef9188bb48fe00b18faf7f55e48969c7df3a00e435a2b74b890e",
    "sw140b_Coda_28.xls": "ea0dc60ee4b7b4c99c66fd92fc9e166a80f58326d418fb3f6a83e67fad9b3334",
    "sw140b_Coda_30.xls": "480c75a6a37796fc1f4ede3a37cc95b003dde97c8de1c3ed39c2dd5e3b09f270",
    "sw140b_Coda_31.xls": "dc1d9d3b57d408efe42f9a1a0166d003d8ddbf2009fa1dbd5669bf4b84743099",
    "sw140b_Coda_33.xls": "1b238fe91bf3a1a8283dc4af18018e002692bc546a51d1278ae57f08decf554e",
    "sw140b_Coda_36.xls": "40412697bf46928b7ecb5cc3ab13b7c0ec585fb646d35cce6a141e576279b1aa",
    "sw140b_Coda_38.xls": "312d0363be08e24528375dfeb9c7c620e017eec8f29267c594822c17a3fca60b",
    "sw140b_Coda_7.xls": "035ddd32df5504bf6a442b4b94acb31897685464c0fb4781d4ceeae3a75c5c0f",
    "sw140b_Coda_8.xls": "7263c83497bd7abcc43e18b2168ff41ffb65956d2aaed56769ca7c6b4642f0d2",
}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def median(values):
    ys = sorted(values)
    n = len(ys)
    if n == 0:
        raise ValueError("empty median")
    if n % 2:
        return ys[n // 2]
    return 0.5 * (ys[n // 2 - 1] + ys[n // 2])


def center_index(t):
    x = t * FS
    if x >= 0:
        return int(math.floor(x + 0.5))
    return int(math.ceil(x - 0.5))


def dft_power(windowed, ks):
    n = len(windowed)
    total = 0.0
    for k in ks:
        step = 2.0 * math.pi * k / n
        re = 0.0
        im = 0.0
        for i, value in enumerate(windowed):
            ang = step * i
            re += value * math.cos(ang)
            im -= value * math.sin(ang)
        total += re * re + im * im
    return total


def fft_power(windowed, ks):
    spec = np.fft.rfft(np.asarray(windowed, dtype=np.float64))
    power = spec.real * spec.real + spec.imag * spec.imag
    return float(sum(power[k] for k in ks))


def powers_close(a, b):
    return abs(a - b) <= 1e-6 * max(1.0, abs(a), abs(b))


def band_powers(raw, verify=False):
    if raw is None or len(raw) != N:
        return None
    clipped = bool(np.max(np.abs(raw)) >= 0.999)
    windowed = [HANN[i] * float(raw[i]) for i in range(N)]
    fft_low = fft_power(windowed, LOW)
    fft_high = fft_power(windowed, HIGH)
    match = True
    if verify:
        match = powers_close(fft_low, dft_power(windowed, LOW)) and powers_close(
            fft_high, dft_power(windowed, HIGH)
        )
    return {
        "low": fft_low,
        "high": fft_high,
        "clipped": clipped,
        "match": match,
    }


def ratio_of(low, high):
    if high > 0 and low > 0:
        return low / high
    if high > 0 and low == 0:
        return 0.0
    if high == 0 and low > 0:
        return math.inf
    return None


def residual_side(ratio_earlier, ratio_later, median_earlier, median_later):
    earlier = log10_or_none(ratio_earlier)
    later = log10_or_none(ratio_later)
    if None in (earlier, later, median_earlier, median_later):
        return None
    delta_earlier = earlier - median_earlier
    delta_later = later - median_later
    if abs(delta_earlier - delta_later) <= 1e-9:
        return "tie"
    return "earlier" if delta_earlier > delta_later else "later"


def higher_side(ratio_earlier, ratio_later):
    if ratio_earlier is None or ratio_later is None:
        return None
    if math.isinf(ratio_earlier) and math.isinf(ratio_later):
        return "tie"
    if math.isinf(ratio_earlier):
        return "earlier"
    if math.isinf(ratio_later):
        return "later"
    scale = max(1.0, abs(ratio_earlier), abs(ratio_later))
    if abs(ratio_earlier - ratio_later) <= 1e-12 * scale:
        return "tie"
    return "earlier" if ratio_earlier > ratio_later else "later"


def agrees(focal_on_earlier, side, reversed_rule):
    if side is None or side == "tie":
        return 0
    nonfocal_higher = (focal_on_earlier and side == "later") or (
        (not focal_on_earlier) and side == "earlier"
    )
    return 1 if nonfocal_higher == reversed_rule else 0


def gaps_match(a, b):
    if len(a) != len(b) or len(a) < 4:
        return False
    for i in range(len(a) - 1):
        if abs((a[i + 1] - a[i]) - (b[i + 1] - b[i])) > TOL:
            return False
    return True


def classify(flag_a, flag_b):
    if flag_a not in (0, 1) or flag_b not in (0, 1):
        return "unresolved"
    if flag_a == 1 and flag_b == 1:
        return "both"
    if flag_a == 0 and flag_b == 0:
        return "neither"
    return "exclusive"


def focal_header(sheet):
    hits = []
    for col in range(sheet.ncols):
        text = str(sheet.cell_value(0, col)).strip().lower()
        if text == "focal":
            hits.append(col)
        elif "focal" in text.split() and "nonfocal" not in text and "non-focal" not in text:
            hits.append(col)
    # Exact header wins over a whole-word fallback, but two exact headers abstain.
    exact = [
        col
        for col in range(sheet.ncols)
        if str(sheet.cell_value(0, col)).strip().lower() == "focal"
    ]
    if exact:
        return exact[0] if len(exact) == 1 else None
    return hits[0] if len(hits) == 1 else None


def flag_value(cell):
    if cell.ctype == xlrd.XL_CELL_EMPTY or cell.ctype == xlrd.XL_CELL_BLANK:
        return None
    if cell.ctype == xlrd.XL_CELL_NUMBER:
        if cell.value == 1:
            return 1
        if cell.value == 0:
            return 0
        return None
    if cell.ctype == xlrd.XL_CELL_TEXT:
        text = cell.value.strip().lower()
        if text in ("1", "focal", "yes", "true"):
            return 1
        if text in ("0", "no", "false", "nonfocal", "non-focal"):
            return 0
        return None
    if cell.ctype == xlrd.XL_CELL_BOOLEAN:
        return 1 if cell.value else 0
    return None


def read_sheet(path, name):
    book = xlrd.open_workbook(path)
    sheet = book.sheet_by_index(0)
    column = focal_header(sheet)
    series = []
    skipped = 0
    if column is None:
        return None, skipped
    for row in range(1, sheet.nrows):
        times = []
        stopped = False
        for col in range(4, sheet.ncols):
            cell = sheet.cell(row, col)
            if cell.ctype in (xlrd.XL_CELL_EMPTY, xlrd.XL_CELL_BLANK) or cell.value == "":
                stopped = True
                break
            if cell.ctype != xlrd.XL_CELL_NUMBER:
                stopped = True
                break
            times.append(float(cell.value))
        if stopped and not times:
            continue
        if len(times) < 4:
            skipped += 1
            continue
        size_cell = sheet.cell(row, 0)
        if size_cell.ctype == xlrd.XL_CELL_NUMBER:
            size = float(size_cell.value)
            if abs(size - round(size)) > 1e-6 or int(round(size)) != len(times):
                skipped += 1
                continue
        series.append(
            {
                "file": name,
                "row": row + 1,
                "raw": times,
                "flag": flag_value(sheet.cell(row, column)),
            }
        )
    return series, skipped


def apply_unit(series):
    gaps = []
    for item in series:
        raw = item["raw"]
        gaps.extend(raw[i + 1] - raw[i] for i in range(len(raw) - 1) if raw[i + 1] > raw[i])
    scale = 0.001 if gaps and median(gaps) > 1 else 1.0
    kept = []
    for item in series:
        times = [value * scale for value in item["raw"]]
        if any(times[i + 1] <= times[i] for i in range(len(times) - 1)):
            continue
        kept.append({**item, "times": times})
    return kept, ("milliseconds" if scale == 0.001 else "seconds")


def mutual_links(group_a, group_b):
    matches = []
    for left in group_a:
        for right in group_b:
            if gaps_match(left["times"], right["times"]):
                matches.append((left, right))
    left_hits = defaultdict(list)
    right_hits = defaultdict(list)
    for left, right in matches:
        left_hits[(left["file"], left["row"])].append(right)
        right_hits[(right["file"], right["row"])].append(left)
    unique = []
    for left, right in matches:
        if len(left_hits[(left["file"], left["row"])]) == 1 and len(
            right_hits[(right["file"], right["row"])]
        ) == 1:
            unique.append((left, right))
    return unique


def screen_window(unique):
    if len(unique) < 4:
        return []
    offsets = [right["times"][0] - left["times"][0] for left, right in unique]
    kept = []
    for index, (left, right) in enumerate(unique):
        others = [offsets[j] for j in range(len(offsets)) if j != index]
        residual = abs(offsets[index] - median(others))
        if residual <= OFFSET_TOL:
            kept.append((left, right, offsets[index], residual))
    return kept if len(kept) >= 4 else []


def alignment_shift_count(unique):
    if len(unique) < 4:
        return None
    offsets = [right["times"][0] - left["times"][0] for left, right in unique]
    center = median(offsets)
    out = {}
    for sign, label in ((1, "plus"), (-1, "minus")):
        shifted = center + sign * 1.0
        out[label] = sum(1 for offset in offsets if abs(offset - shifted) <= OFFSET_TOL)
    return out


def shift_times(series, delta):
    return [{**item, "times": [t + delta for t in item["times"]]} for item in series]


def file_groups(series):
    groups = defaultdict(list)
    for item in series:
        groups[item["file"]].append(item)
    return groups


def partner_counts(series):
    counts = defaultdict(int)
    for left, right in combinations(series, 2):
        if left["file"] == right["file"]:
            continue
        if gaps_match(left["times"], right["times"]):
            counts[(left["file"], left["row"])] += 1
            counts[(right["file"], right["row"])] += 1
    return counts


def load_clip(path):
    info = sf.info(path)
    clip = sf.SoundFile(path)
    return {
        "sr": info.samplerate,
        "channels": info.channels,
        "frames": info.frames,
        "handle": clip,
    }


def read_window(clip, start, stop):
    if clip["sr"] != FS or start < 0 or stop > clip["frames"] or stop - start != N:
        return None
    clip["handle"].seek(start)
    data = clip["handle"].read(N, dtype="float64", always_2d=True)
    if len(data) != N:
        return None
    return data[:, 0]


def click_measurement(clip, t, kind, verify=False):
    c = center_index(t)
    if kind == "primary":
        start = c - 120
    elif kind == "alt":
        start = c - 119
    elif kind == "background":
        start = c - 360
    elif kind == "m30":
        start = center_index(t - 0.030) - 120
    elif kind == "p1":
        start = center_index(t + 1.0) - 120
    elif kind == "m1":
        start = center_index(t - 1.0) - 120
    else:
        raise KeyError(kind)
    return band_powers(read_window(clip, start, start + N), verify=verify)


def sum_ratio(measurements):
    if any(item is None for item in measurements):
        partial_ok = all(item is None or item["match"] for item in measurements)
        return None, False, partial_ok
    low = sum(item["low"] for item in measurements)
    high = sum(item["high"] for item in measurements)
    clipped = any(item["clipped"] for item in measurements)
    match = all(item["match"] for item in measurements)
    return ratio_of(low, high), clipped, match


def mean_ratio(measurements):
    if any(item is None for item in measurements):
        return None
    ratios = [ratio_of(item["low"], item["high"]) for item in measurements]
    if any(item is None for item in ratios):
        return None
    if any(math.isinf(item) for item in ratios):
        return math.inf
    return sum(ratios) / len(ratios)


def plant_file(clip):
    if clip["sr"] != FS:
        return {"pass": False, "reason": "sample-rate"}
    for origin in (1.0, 2.0, 3.0):
        start = center_index(origin)
        noise = read_window(clip, start, start + N)
        if noise is None:
            continue
        if float(np.max(np.abs(noise))) >= 0.999:
            continue
        for amp in (0.2, 0.1):
            low = plant_ratio(noise, 1000.0, amp)
            high = plant_ratio(noise, 8000.0, amp)
            base = band_powers(noise, verify=True)
            if low is None or high is None or base is None:
                continue
            peak = max(low["peak"], high["peak"])
            if amp == 0.2 and peak >= 0.999:
                continue
            base_ratio = ratio_of(base["low"], base["high"])
            low_ratio = low["ratio"]
            high_ratio = high["ratio"]
            ok = (
                low_ratio is not None
                and high_ratio is not None
                and base_ratio is not None
                and low_ratio > base_ratio
                and low_ratio > high_ratio
                and low["match"]
                and high["match"]
                and base["match"]
            )
            return {
                "pass": bool(ok),
                "origin_s": origin,
                "amplitude": amp,
                "match": bool(low["match"] and high["match"] and base["match"]),
                "reason": "ok" if ok else "direction",
            }
    return {"pass": False, "reason": "no-excerpt"}


def plant_ratio(noise, freq, amp):
    burst = []
    peak = 0.0
    for i in range(N):
        sample = float(noise[i]) + amp * HANN[i] * math.sin(2.0 * math.pi * freq * i / FS)
        burst.append(sample)
        peak = max(peak, abs(sample))
    measured = band_powers(burst, verify=True)
    if measured is None:
        return None
    return {
        "ratio": ratio_of(measured["low"], measured["high"]),
        "match": measured["match"],
        "peak": peak,
    }


def log10_or_none(ratio):
    if ratio is None or ratio <= 0 or math.isinf(ratio):
        return None
    return math.log10(ratio)


def self_test():
    tone = [math.sin(2.0 * math.pi * 1000.0 * i / FS) for i in range(N)]
    low = band_powers(tone, verify=True)
    high_tone = [math.sin(2.0 * math.pi * 8000.0 * i / FS) for i in range(N)]
    high = band_powers(high_tone, verify=True)
    assert low["match"] and high["match"]
    assert ratio_of(low["low"], low["high"]) > ratio_of(high["low"], high["high"])
    def series(file, row, start, flag, gaps, gap_scale=1.0):
        times = [start]
        for gap in gaps:
            times.append(times[-1] + gap * gap_scale)
        return {"file": file, "row": row, "times": times, "flag": flag}
    patterns = [[0.20 + 0.01 * i, 0.30, 0.10] for i in range(4)]
    left = [series("a", i, 10 * i, 1, patterns[i]) for i in range(4)]
    right = [series("b", i, 10 * i + 5.0, 0, patterns[i]) for i in range(4)]
    assert len(screen_window(mutual_links(left, right))) == 4
    loose = [
        series("b", i, 10 * i + (5.02 if i == 3 else 5.0), 0, patterns[i]) for i in range(4)
    ]
    assert screen_window(mutual_links(left, loose)) == []
    decoy = right + [series("b", 9, 100.0, 0, patterns[0], gap_scale=1.05)]
    assert len(mutual_links(left, decoy)) == 4
    assert mutual_links([left[0]], [right[0], series("b", 8, 50.0, 0, patterns[0])]) == []
    empty = {"file": "a", "row": 1, "times": left[0]["times"], "flag": None}
    other = {"file": "b", "row": 1, "times": right[0]["times"], "flag": 1}
    assert classify(empty["flag"], other["flag"]) == "unresolved"
    assert agrees(1, "later", True) == 1
    assert agrees(1, "later", False) == 0
    assert alignment_shift_count(mutual_links(left, right)) == {"plus": 0, "minus": 0}


def compositions(n, k):
    for picks in combinations(range(n), k):
        bits = [0] * n
        for pick in picks:
            bits[pick] = 1
        yield bits


def relabel_fraction(windows):
    pools = []
    observed = 0
    total_links = 0
    for window in windows:
        bits = [link["focal_on_earlier"] for link in window]
        sides = [link["higher_click"] for link in window]
        if not bits:
            continue
        k = sum(bits)
        pools.append((list(compositions(len(bits), k)), sides, bits))
        observed += sum(agrees(bit, side, True) for bit, side in zip(bits, sides))
        total_links += len(bits)
    if not pools:
        return None
    sizes = [len(pool[0]) for pool in pools]
    total = 1
    for size in sizes:
        total *= size
    def score(choice):
        got = 0
        for bits, sides in choice:
            got += sum(agrees(bit, side, True) for bit, side in zip(bits, sides))
        return got
    if total <= 20000:
        hits = 0
        for product in _product([pool[0] for pool in pools]):
            choice = list(zip(product, [pool[1] for pool in pools]))
            if score(choice) >= observed:
                hits += 1
        return {"fraction": hits / total, "draws": total, "enumerated": True, "observed": observed}
    rng = random.Random(20261221)
    hits = 1  # identity is included
    for _ in range(19999):
        drawn = []
        for pool, sides, _bits in pools:
            drawn.append((pool[rng.randrange(len(pool))], sides))
        if score(drawn) >= observed:
            hits += 1
    return {"fraction": hits / 20000, "draws": 20000, "enumerated": False, "observed": observed}


def _product(pools):
    if not pools:
        yield []
        return
    for head in pools[0]:
        for tail in _product(pools[1:]):
            yield [head] + tail


def sham_max(links):
    n = len(links)
    if n < 2:
        return None
    best = 0
    for shift in range(1, n):
        got = 0
        for i, link in enumerate(links):
            other = links[(i + shift) % n]
            side = higher_side(link["ratio_earlier"], other["ratio_later"])
            got += agrees(link["focal_on_earlier"], side, True)
        best = max(best, got)
    return best


def verdict_of(payload):
    if not payload["plant_pass"] or payload["dft_mismatch"]:
        return "METHOD"
    scored = payload["unclipped"]
    if not scored:
        return "UNRESOLVED"
    target = sum(link["reversed"] for link in scored)
    controls = []
    for name in (
        "file_identity",
        "habitual_click",
        "background",
        "m30",
        "p1",
        "m1",
        "sham",
    ):
        item = payload["controls"][name]
        if item["eligible"]:
            controls.append(item["agree"])
    if any(agree >= target for agree in controls):
        return "WINDOW"
    needed = ("file_identity", "habitual_click", "background", "m30", "p1", "m1", "sham")
    residual_ok = (
        payload["earlier_only"]
        and target == len(scored)
        and payload["windows_with_exclusive"] >= 2
        and all(payload["controls"][name]["eligible"] for name in needed)
        and all(payload["controls"][name]["agree"] < target for name in needed)
        and payload["relabel_fraction"] is not None
        and payload["relabel_fraction"] < 0.05
        and payload["residual_perfect"]
        and payload["inclusive_ok"]
        and payload["alt_window_perfect"]
        and payload["alt_ratio_perfect"]
    )
    return "RESIDUAL" if residual_ok else "UNRESOLVED"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--launch", required=True)
    parser.add_argument("--extra", required=True)
    parser.add_argument("--audio-a", required=True)
    parser.add_argument("--audio-b", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    self_test()

    paths = {}
    hash_report = {}
    for name in LAUNCH:
        paths[name] = os.path.join(args.launch, name + ".xls")
    for name in EXTRA:
        paths[name] = os.path.join(args.extra, name + ".xls")
    audio_paths = {}
    for name in SEVEN:
        folder = args.audio_a if name.startswith("sw140a_") else args.audio_b
        audio_paths[name] = os.path.join(folder, name + ".flac")

    for name, path in list(paths.items()) + list(audio_paths.items()):
        base = os.path.basename(path)
        expected = HASHES[base]
        if not os.path.isfile(path):
            hash_report[base] = "missing"
            continue
        got = sha256_file(path)
        hash_report[base] = "match" if got == expected else "mismatch"

    if len(hash_report) != 28 or set(hash_report.values()) != {"match"}:
        raise ValueError("The 28 input digests must match before scoring")
    usable = list(LAUNCH) + list(EXTRA)
    raw = []
    skipped = {}
    abstain_focal = []
    for name in usable:
        parsed, skip = read_sheet(paths[name], name)
        skipped[name] = skip
        if parsed is None:
            abstain_focal.append(name)
            continue
        raw.extend(parsed)
    series, unit = apply_unit(raw)
    by_file = file_groups(series)
    seven_ok = [name for name in SEVEN if name in by_file and hash_report.get(name + ".xls") == "match"]

    pairs = []
    for left_name, right_name in combinations(sorted(seven_ok), 2):
        unique = mutual_links(by_file[left_name], by_file[right_name])
        kept = screen_window(unique)
        pairs.append(
            {
                "earlier": left_name,
                "later": right_name,
                "mutual": len(unique),
                "kept": kept,
                "unique_pairs": unique,
                "alignment": alignment_shift_count(unique) if len(unique) >= 4 else None,
            }
        )
    windows = [pair for pair in pairs if pair["kept"]]

    # Gap invariance shifts later-file times by one second and recounts.
    invariance = {"plus": 0, "minus": 0}
    for sign, label in ((1.0, "plus"), (-1.0, "minus")):
        for left_name, right_name in combinations(sorted(seven_ok), 2):
            shifted = shift_times(by_file[right_name], sign)
            invariance[label] += len(mutual_links(by_file[left_name], shifted))

    counts = partner_counts(series)
    locators = []
    for name, row in LOCATORS:
        found = next((item for item in series if item["file"] == name and item["row"] == row), None)
        partners = counts.get((name, row), 0) if found else None
        locators.append(
            {
                "file": name,
                "row": row,
                "parsed": found is not None,
                "partners": partners,
                "nonunique": None if partners is None else partners >= 2,
            }
        )

    exclusive_focal_ids = []
    for pair in windows:
        for left, right, _offset, _residual in pair["kept"]:
            if classify(left["flag"], right["flag"]) == "exclusive":
                focal = left if left["flag"] == 1 else right
                exclusive_focal_ids.append((focal["file"], focal["row"]))
    focal_unique = []
    for ident in exclusive_focal_ids:
        focal_unique.append(counts.get(ident, 0) < 2)

    clips = {}
    audio_meta = {}
    for name in SEVEN:
        base = name + ".flac"
        if hash_report.get(base) != "match":
            audio_meta[name] = {"status": hash_report.get(base, "missing")}
            continue
        clip = load_clip(audio_paths[name])
        audio_meta[name] = {
            "status": "match",
            "sample_rate": clip["sr"],
            "channels": clip["channels"],
            "frames": clip["frames"],
        }
        if clip["sr"] == FS:
            clips[name] = clip

    def two_click(item, kind, verify=False):
        return [
            click_measurement(clips[item["file"]], item["times"][i], kind, verify=verify)
            for i in (0, 1)
        ]

    series_ratio = {}
    series_background = {}
    dft_mismatch = False
    for name in clips:
        for item in by_file.get(name, []):
            measured = two_click(item, "primary")
            ratio, clipped_here, match = sum_ratio(measured)
            if ratio is not None and match and not clipped_here:
                series_ratio[(name, item["row"])] = ratio
            background = two_click(item, "background")
            bratio, _bclip, bmatch = sum_ratio(background)
            if bratio is not None and bmatch:
                series_background[(name, item["row"])] = bratio

    plant = {}
    for name, clip in clips.items():
        plant[name] = plant_file(clip)
    in_window_files = sorted({pair["earlier"] for pair in windows} | {pair["later"] for pair in windows})
    plant_pass = all(plant.get(name, {}).get("pass") for name in in_window_files) if in_window_files else True
    for name in in_window_files:
        if plant.get(name, {}).get("match") is False:
            dft_mismatch = True

    def file_median(source, names, excluded):
        values = []
        for ident, ratio in source.items():
            if ident[0] in names and ident not in excluded and ratio > 0 and not math.isinf(ratio):
                values.append(math.log10(ratio))
        if len(values) < 3:
            return None
        return median(values)

    window_payloads = []
    unclipped = []
    all_exclusive = []
    for pair in windows:
        excluded = set()
        links = []
        composition = defaultdict(int)
        for left, right, _offset, _residual in sorted(pair["kept"], key=lambda item: item[0]["times"][0]):
            kind = classify(left["flag"], right["flag"])
            composition[kind] += 1
            if kind != "exclusive":
                continue
            excluded.add((left["file"], left["row"]))
            excluded.add((right["file"], right["row"]))
            focal_on_earlier = left["flag"] == 1
            record = {
                "earlier_row": left["row"],
                "later_row": right["row"],
                "focal_on_earlier": int(focal_on_earlier),
                "span_focal_ms": None,
                "span_nonfocal_ms": None,
            }
            focal = left if focal_on_earlier else right
            other = right if focal_on_earlier else left
            record["span_focal_ms"] = (focal["times"][-1] - focal["times"][0]) * 1000.0
            record["span_nonfocal_ms"] = (other["times"][-1] - other["times"][0]) * 1000.0
            record["n_focal"] = len(focal["times"])
            record["n_nonfocal"] = len(other["times"])
            side_measures = {}
            for label, item in (("earlier", left), ("later", right)):
                if item["file"] not in clips:
                    side_measures[label] = None
                    continue
                side_measures[label] = {
                    "primary": two_click(item, "primary", verify=True),
                    "alt": two_click(item, "alt"),
                    "background": two_click(item, "background"),
                    "m30": two_click(item, "m30"),
                    "p1": two_click(item, "p1"),
                    "m1": two_click(item, "m1"),
                }
            if side_measures["earlier"] is None or side_measures["later"] is None:
                continue
            ratios = {}
            primary_clipped = False
            for key in ("primary", "background", "m30", "p1", "m1"):
                er, ec, em = sum_ratio(side_measures["earlier"][key])
                lr, lc, lm = sum_ratio(side_measures["later"][key])
                ratios[key] = (er, lr)
                if key == "primary":
                    primary_clipped = bool(ec or lc)
                    if not (em and lm):
                        dft_mismatch = True
            alt_e = mean_ratio(side_measures["earlier"]["primary"])
            alt_l = mean_ratio(side_measures["later"]["primary"])
            alt_window_e, alt_ce, alt_me = sum_ratio(side_measures["earlier"]["alt"])
            alt_window_l, alt_cl, alt_ml = sum_ratio(side_measures["later"]["alt"])
            if not (alt_me and alt_ml) or alt_ce or alt_cl:
                alt_window_e, alt_window_l = None, None
            record["clipped"] = int(primary_clipped)
            record["ratio_earlier"] = ratios["primary"][0]
            record["ratio_later"] = ratios["primary"][1]
            record["higher_click"] = higher_side(*ratios["primary"])
            record["higher_background"] = higher_side(*ratios["background"])
            record["higher_m30"] = higher_side(*ratios["m30"])
            record["higher_p1"] = higher_side(*ratios["p1"])
            record["higher_m1"] = higher_side(*ratios["m1"])
            record["higher_alt_window"] = higher_side(alt_window_e, alt_window_l)
            record["higher_alt_ratio"] = higher_side(alt_e, alt_l)
            record["reversed"] = agrees(focal_on_earlier, record["higher_click"], True)
            record["original"] = agrees(focal_on_earlier, record["higher_click"], False)
            links.append(record)
            all_exclusive.append(record)
            if not record["clipped"] and record["higher_click"] is not None:
                unclipped.append(record)
        # Medians exclude exclusive series in this window.
        earlier_ids = {pair["earlier"], pair["later"]}
        id_med = {}
        hab_med = {}
        back_med = {}
        earlier_only = True
        for name in (pair["earlier"], pair["later"]):
            first_exclusive = None
            for left, right, _o, _r in pair["kept"]:
                for item, other in ((left, right), (right, left)):
                    if item["file"] == name and classify(item["flag"], other["flag"]) == "exclusive":
                        first_exclusive = item["times"][0] if first_exclusive is None else min(
                            first_exclusive, item["times"][0]
                        )
            early_values = []
            for item in by_file[name]:
                if first_exclusive is None or item["times"][0] >= first_exclusive:
                    continue
                ratio = series_background.get((name, item["row"]))
                if ratio and not math.isinf(ratio) and ratio > 0:
                    early_values.append(math.log10(ratio))
            if len(early_values) >= 3:
                back_med[name] = median(early_values)
            else:
                earlier_only = False
                fallback = []
                for item in by_file[name]:
                    if (name, item["row"]) in excluded:
                        continue
                    ratio = series_background.get((name, item["row"]))
                    if ratio and not math.isinf(ratio) and ratio > 0:
                        fallback.append(math.log10(ratio))
                back_med[name] = median(fallback) if len(fallback) >= 3 else None
            click_values = []
            all_values = []
            for item in by_file[name]:
                ratio = series_ratio.get((name, item["row"]))
                if not ratio or math.isinf(ratio) or ratio <= 0:
                    continue
                all_values.append(math.log10(ratio))
                if (name, item["row"]) not in excluded:
                    click_values.append(math.log10(ratio))
            id_med[name] = median(all_values) if len(all_values) >= 3 else None
            hab_med[name] = median(click_values) if len(click_values) >= 3 else None
        identity_side = _median_side(id_med, pair)
        habitual_side = _median_side(hab_med, pair)
        earlier_side = _median_side(back_med, pair) if earlier_only else None
        for record in links:
            record["file_identity_side"] = identity_side
            record["habitual_side"] = habitual_side
            record["earlier_only_side"] = earlier_side
            record["higher_residual"] = residual_side(
                record["ratio_earlier"],
                record["ratio_later"],
                back_med.get(pair["earlier"]) if earlier_only else None,
                back_med.get(pair["later"]) if earlier_only else None,
            )
        window_payloads.append(
            {
                "earlier": pair["earlier"],
                "later": pair["later"],
                "mutual": pair["mutual"],
                "kept": len(pair["kept"]),
                "composition": dict(composition),
                "alignment_shift": pair["alignment"],
                "earlier_only": earlier_only and None not in (
                    back_med.get(pair["earlier"]),
                    back_med.get(pair["later"]),
                ),
                "links": [
                    {
                        "earlier_row": record["earlier_row"],
                        "later_row": record["later_row"],
                        "focal_on_earlier": record["focal_on_earlier"],
                        "clipped": record["clipped"],
                        "higher_click": record["higher_click"],
                        "higher_background": record["higher_background"],
                        "higher_m30": record["higher_m30"],
                        "higher_p1": record["higher_p1"],
                        "higher_m1": record["higher_m1"],
                        "higher_alt_window": record["higher_alt_window"],
                        "higher_alt_ratio": record["higher_alt_ratio"],
                        "file_identity_side": record["file_identity_side"],
                        "habitual_side": record["habitual_side"],
                        "earlier_only_side": record["earlier_only_side"],
                        "higher_residual": record["higher_residual"],
                        "ratio_earlier": _finite(record["ratio_earlier"]),
                        "ratio_later": _finite(record["ratio_later"]),
                        "span_focal_ms": round(record["span_focal_ms"], 6),
                        "span_nonfocal_ms": round(record["span_nonfocal_ms"], 6),
                        "n_focal": record["n_focal"],
                        "n_nonfocal": record["n_nonfocal"],
                        "reversed": record["reversed"],
                        "original": record["original"],
                    }
                    for record in links
                ],
            }
        )

    primary = []
    for window in window_payloads:
        for link in window["links"]:
            if link["clipped"] or link["higher_click"] is None:
                continue
            primary.append(link)
    def agree_from(link, field, rule=True):
        return agrees(link["focal_on_earlier"], link[field], rule)
    def control_from(field, predictor=False):
        if any(link[field] is None for link in primary):
            return {"eligible": False, "agree": None}
        return {
            "eligible": True,
            "agree": sum(agree_from(link, field, True) for link in primary),
        }
    controls = {
        "file_identity": control_from("file_identity_side"),
        "habitual_click": control_from("habitual_side"),
        "background": control_from("higher_background"),
        "m30": control_from("higher_m30"),
        "p1": control_from("higher_p1"),
        "m1": control_from("higher_m1"),
        "sham": {"eligible": False, "agree": None},
        "earlier_level": control_from("earlier_only_side"),
    }
    # Sham is within each window, summed. Ineligible if any contributing window has <2 primary links
    # and there is at least one primary link. A window with one link contributes no sham.
    sham_agree = 0
    sham_ok = bool(primary)
    grouped = defaultdict(list)
    for window in window_payloads:
        key = (window["earlier"], window["later"])
        for link in window["links"]:
            if not link["clipped"] and link["higher_click"] is not None:
                grouped[key].append(link)
    for links in grouped.values():
        if len(links) < 2:
            if links:
                sham_ok = False
            continue
        best = sham_max(
            [
                {
                    "focal_on_earlier": link["focal_on_earlier"],
                    "ratio_earlier": link["ratio_earlier"],
                    "ratio_later": link["ratio_later"],
                }
                for link in links
            ]
        )
        if best is None:
            sham_ok = False
        else:
            sham_agree += best
    if sham_ok and primary:
        controls["sham"] = {"eligible": True, "agree": sham_agree}

    relabel_windows = []
    for links in grouped.values():
        relabel_windows.append(links)
    relabel = relabel_fraction(relabel_windows) if primary else None

    earlier_flags = [window["earlier_only"] for window in window_payloads if window["links"]]
    earlier_only = all(earlier_flags) if earlier_flags else False
    all_exclusive_links = [link for window in window_payloads for link in window["links"]]
    inclusive = [link for link in all_exclusive_links if link["higher_click"] is not None]
    clipped_exclusive = [link for link in all_exclusive_links if link["clipped"]]
    inclusive_ok = (not clipped_exclusive) or all(
        link["higher_click"] is not None and link["reversed"] == 1 for link in all_exclusive_links
    )
    alt_window_perfect = bool(primary) and all(
        link["higher_alt_window"] is not None and agree_from(link, "higher_alt_window", True) == 1
        for link in primary
    )
    alt_ratio_perfect = bool(primary) and all(
        link["higher_alt_ratio"] is not None and agree_from(link, "higher_alt_ratio", True) == 1
        for link in primary
    )
    residual_perfect = bool(primary) and earlier_only and all(
        link.get("higher_residual") is not None and agree_from(link, "higher_residual", True) == 1
        for link in primary
    )
    payload = {
        "plant_pass": plant_pass,
        "dft_mismatch": dft_mismatch,
        "unclipped": [{"reversed": link["reversed"]} for link in primary],
        "controls": controls,
        "earlier_only": earlier_only,
        "windows_with_exclusive": sum(1 for links in grouped.values() if links),
        "relabel_fraction": None if relabel is None else relabel["fraction"],
        "residual_perfect": residual_perfect,
        "inclusive_ok": bool(inclusive_ok),
        "alt_window_perfect": alt_window_perfect,
        "alt_ratio_perfect": alt_ratio_perfect,
    }
    decision = verdict_of(payload)

    file_composition = {}
    for name in sorted(by_file):
        flags = [item["flag"] for item in by_file[name]]
        file_composition[name] = {
            "series": len(flags),
            "focal": sum(flag == 1 for flag in flags),
            "nonfocal": sum(flag == 0 for flag in flags),
            "unresolved": sum(flag not in (0, 1) for flag in flags),
        }

    exclusive_gap_db = []
    for window in window_payloads:
        # Diagnostic only. Both and neither are not in the links. The recomputation is omitted.
        # exclusive absolute gaps are reported from stored ratios.
        for link in window["links"]:
            if link["ratio_earlier"] and link["ratio_later"] and link["ratio_earlier"] > 0 and link["ratio_later"] > 0:
                exclusive_gap_db.append(abs(10.0 * math.log10(link["ratio_earlier"] / link["ratio_later"])))
    spans_f = [link["span_focal_ms"] for link in primary]
    spans_n = [link["span_nonfocal_ms"] for link in primary]
    rss_kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    result = {
        "unit": unit,
        "hashes": hash_report,
        "abstain_focal_files": abstain_focal,
        "audio": audio_meta,
        "plant": {name: plant[name] for name in plant},
        "plant_pass": plant_pass,
        "dft_mismatch": dft_mismatch,
        "file_composition": file_composition,
        "pairs": [
            {
                "earlier": pair["earlier"],
                "later": pair["later"],
                "mutual": pair["mutual"],
                "window": bool(pair["kept"]),
                "kept": len(pair["kept"]),
                "alignment_shift": pair["alignment"],
            }
            for pair in pairs
            if pair["mutual"]
        ],
        "gap_invariance_mutual_links": invariance,
        "windows": window_payloads,
        "counts": {
            "series": len(series),
            "windows": len(windows),
            "exclusive_unclipped": len(primary),
            "exclusive_scored": len(inclusive),
            "reversed_unclipped": sum(link["reversed"] for link in primary),
            "original_unclipped": sum(link["original"] for link in primary),
            "reversed_inclusive": sum(link["reversed"] for link in inclusive),
            "original_inclusive": sum(link["original"] for link in inclusive),
        },
        "controls": controls,
        "relabel": relabel,
        "locators": locators,
        "exclusive_focal_series": len(exclusive_focal_ids),
        "exclusive_focal_still_unique": sum(1 for item in focal_unique if item),
        "duration_ms": {
            "median_focal_minus_nonfocal": None
            if not spans_f
            else median(spans_f) - median(spans_n),
            "median_focal": None if not spans_f else median(spans_f),
            "median_nonfocal": None if not spans_n else median(spans_n),
        },
        "exclusive_abs_db": {
            "n": len(exclusive_gap_db),
            "min": None if not exclusive_gap_db else min(exclusive_gap_db),
            "max": None if not exclusive_gap_db else max(exclusive_gap_db),
        },
        "verdict": decision,
        "rss_kb": rss_kb,
        "over_memory": rss_kb > 700 * 1024,
    }
    for clip in clips.values():
        clip["handle"].close()
    os.makedirs(args.out, exist_ok=True)
    out_path = os.path.join(args.out, "results.json")
    with open(out_path, "x", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2, sort_keys=True)
        handle.write("\n")
    print(decision, result["counts"]["reversed_unclipped"], "/", result["counts"]["exclusive_unclipped"])


def _median_side(medians, pair):
    earlier = medians.get(pair["earlier"])
    later = medians.get(pair["later"])
    if earlier is None or later is None:
        return None
    if abs(earlier - later) <= 1e-12:
        return "tie"
    return "earlier" if earlier > later else "later"


def _finite(value):
    if value is None or math.isinf(value) or math.isnan(value):
        return None
    return value


if __name__ == "__main__":
    main()
