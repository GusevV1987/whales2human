#!/usr/bin/env python3
"""Held-stream check of the PR 636 pulse-shape rule.

Does not run that pull request's program. Launch files must match the
public S04 manifests. Held files are the three May views the launch list
omits. Rules for those views are FREEZE.md, hashed before scoring.

  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nice -n 18 \\
    python3 -I -B held_stream.py LAUNCH_DIR HELD_XLS_DIR HELD_AUDIO_DIR \\
    --out OUT_DIR --freeze FREEZE.md
"""

import argparse
import hashlib
import math
import os
import resource
import sys
from collections import Counter

import numpy as np
import soundfile as sf
import xlrd
from scipy import signal

SR = 60000
SEARCH = 120
PULSE = 60
SHIFT = 15
SPAN = 0.600
GAP_MIN = 0.006
TIE = 1e-9
EARLY = int(0.030 * SR)
GAP_MATCH = 0.002

LAUNCH = (
    "sw140a_Coda_2", "sw140a_Coda_3", "sw140a_Coda_15", "sw140a_Coda_16",
    "sw140b_Coda_7", "sw140b_Coda_8", "sw140b_Coda_11", "sw140b_Coda_12",
    "sw140b_Coda_13", "sw140b_Coda_14", "sw140b_Coda_25", "sw140b_Coda_27",
    "sw140b_Coda_28", "sw140b_Coda_30", "sw140b_Coda_31", "sw140b_Coda_33",
    "sw140b_Coda_36", "sw140b_Coda_38",
    "sw143a_Coda_1", "sw143a_Coda_2", "sw143a_Coda_3", "sw143a_Coda_4",
    "sw143a_Coda_5", "sw143a_Coda_6", "sw143a_Coda_7", "sw143a_Coda_8",
    "sw143a_Coda_9",
)
HELD = ("sw140b_Coda_19", "sw140b_Coda_21", "sw140b_Coda_26")

# Published mistake patterns, without ranks or row numbers.
# Columns: target, level, rhythm, shape, combined.
EXPECTED_MISTAKES = Counter({
    ("sw140a_Coda_15", "B", "A", "B", "A", "A"): 1,
    ("sw140b_Coda_11", "A", "B", "B", "A", "B"): 1,
    ("sw140b_Coda_11", "B", "A", "B", "A", "A"): 2,
    ("sw140b_Coda_25", "X", "B", "A", "A", "A"): 1,
    ("sw140b_Coda_30", "A", "A", "B", "B", "B"): 1,
    ("sw140b_Coda_36", "X", "A", "B", "A", "A"): 1,
})

XLS_MANIFEST = """
15784ddca7b91745fc18204481eb48410d364f66e43b768788277e747941fc4d sw140a_Coda_15.xls
2706d776de13d96da97ee740bcd3835fe5beb38d862cb53ce70e3f7814e99c09 sw140a_Coda_16.xls
6f1d46f0f1c9fdb0e351cfe2397b695cb4eef59f841145fb0ec354fbd24a9ae0 sw140a_Coda_2.xls
33da37776372256681f604c07197713effae2187f12f1e7aa7e27669531f08c0 sw140a_Coda_3.xls
ac9e9fbd375c9e52836d6a4c971794310a75b3101588da27c0eb004866442512 sw140b_Coda_11.xls
ceaf06b8b3a91579ed3f82c0a7aa2478158b92882cfdb77e980e678fba4753f6 sw140b_Coda_12.xls
e6c378b5e38d76c603a0938629b594040564942d2ed6ab181e2c847d69cfc05f sw140b_Coda_13.xls
202685478b3028b7de649b37c40ea595c69bc9f3ffc5ce5ccafa961fcdfcfb59 sw140b_Coda_14.xls
2a489f2ffd3d7c7cb9cd58c4973347c8ffc4e1fcac8d5d63cb8699febf0cd7cb sw140b_Coda_25.xls
d815977baef3ef9188bb48fe00b18faf7f55e48969c7df3a00e435a2b74b890e sw140b_Coda_27.xls
ea0dc60ee4b7b4c99c66fd92fc9e166a80f58326d418fb3f6a83e67fad9b3334 sw140b_Coda_28.xls
480c75a6a37796fc1f4ede3a37cc95b003dde97c8de1c3ed39c2dd5e3b09f270 sw140b_Coda_30.xls
dc1d9d3b57d408efe42f9a1a0166d003d8ddbf2009fa1dbd5669bf4b84743099 sw140b_Coda_31.xls
1b238fe91bf3a1a8283dc4af18018e002692bc546a51d1278ae57f08decf554e sw140b_Coda_33.xls
40412697bf46928b7ecb5cc3ab13b7c0ec585fb646d35cce6a141e576279b1aa sw140b_Coda_36.xls
312d0363be08e24528375dfeb9c7c620e017eec8f29267c594822c17a3fca60b sw140b_Coda_38.xls
035ddd32df5504bf6a442b4b94acb31897685464c0fb4781d4ceeae3a75c5c0f sw140b_Coda_7.xls
7263c83497bd7abcc43e18b2168ff41ffb65956d2aaed56769ca7c6b4642f0d2 sw140b_Coda_8.xls
b33de8a882c1676fdfd52422abcb0bf4dee08293e42806aa3c205ee3e6043ae3 sw143a_Coda_1.xls
40c31b7ea8861c0380782aff18b457d0c8d36804085c73bc64be97ddd9f31ec6 sw143a_Coda_2.xls
77c141dbb3587a5c688997f8d80420a5bec83d62d8b91107b55234b635c8badb sw143a_Coda_3.xls
718bc0f670728dedad385c03e156b3ee665deb4596c8f8dcb494ce5d26bd328e sw143a_Coda_4.xls
c0f11e38cabe3a80a0cc4d79b4f3b251201a2190f2d0f14026781e87b70087d6 sw143a_Coda_5.xls
b53b65ebefc59aa2aef8a3d751fe143090e1ce641b611dc8266601303eda35b8 sw143a_Coda_6.xls
5adf065b6c90102085e2688296f3b35149ba02d08aed77c92e11885da012e4f2 sw143a_Coda_7.xls
db693ab7ae36c3b1f634ae1a51ef20765f83a66f473e227c8de7f9bd56a7b7ff sw143a_Coda_8.xls
8cc3a8962a9965972e1c660634d9cee756c696486c0295804a030c5923f5e85e sw143a_Coda_9.xls
"""

FLAC_MANIFEST = """
577804ca0c4f31110a7b09d96b04c82d2824ce3c8c4f02a8b3ed37d246fc6048 sw140a_Coda_15.flac
fcffb271eef54456b40434d609c2083ffacc39e36a0ff8e7050b51f1b573ad52 sw140a_Coda_16.flac
4ec4cd5c66a3b1f0111e98f55346258a1cd9dbc87107b416679b971b9226145b sw140a_Coda_2.flac
589fc7c78ce21e9e23f62784ccf7983f14803d216049e96a201e6a5980c6ce4d sw140a_Coda_3.flac
796a876d337b8ecede3130d32481e3621d887577dc57976cb79df88c88747cf6 sw140b_Coda_11.flac
7b416d29e7e0771e93580d9953f105c186540c4fe9b92f6d7f041546fb559905 sw140b_Coda_12.flac
76b6dbbe10308dc6e41252b6cd67a9b0046b960a0320e9a96cc460479eaf002d sw140b_Coda_13.flac
60047dd1806d92dd93a2b6b3f4b0a67bfb16c8d57b87915efb7ebfe0d1c73034 sw140b_Coda_14.flac
554f19d76e826bab028887259e0635f820003c9a0448b669b9bdefdfbe552087 sw140b_Coda_25.flac
d3edd51e6ef61723d626b478cb50713821feb881e2262722135ead9908221ed0 sw140b_Coda_27.flac
9ef20f33309f4653e9389234bcbbcfa28dc6973cbc38205af5bb69fecd147587 sw140b_Coda_28.flac
1bfaf860e24042890f89dc8e0c1d696b1dbeb7d75f9301905195c07640080de7 sw140b_Coda_30.flac
0d47148d0fad78a98e249ae3730b8f4b3947c12d27ef4b1b5398fd0d1337feb6 sw140b_Coda_31.flac
da0206adb08c117c4a6a020af64051769dcc14948ec0a8295cea3f08ba31a974 sw140b_Coda_33.flac
e0d60f4abc6d4a2fd6b5f06fa0cbe6ea39c8ba247991da7496902b03e4e94b92 sw140b_Coda_36.flac
d0c5071d48b8806817cf9977b305105621a2507a9dfbd855b49f70997e25d40d sw140b_Coda_38.flac
f095dc509c80a2531616f19507913d7279a8acfbea0bb3801c6bae95330a9a7f sw140b_Coda_7.flac
e73995c3925db12f06a0b293fe08a3308476cc3880745bd52f2b93d419e899ab sw140b_Coda_8.flac
b26f7249df2a76a3979d9330e73e7d17a6e0a516010736fc49c8aca69c853c07 sw143a_Coda_1.flac
cd3506bebd38f540ec00896492a5fcb6a007e7f19b0c92a794fb38fb89c81bc1 sw143a_Coda_2.flac
556acca7e00245d9fdfafd13ddce2ef51084700e3452eb7556fa187599e33691 sw143a_Coda_3.flac
1c36369352feab6bc5e324420002bb4011101e0480dcb619dbecd1cf7c8a3f9e sw143a_Coda_4.flac
9ce898b87048f76771edc2033abe9b12dc6ce7caea9eb6406493b01480479880 sw143a_Coda_5.flac
d1afc0c84d86f333b904ce372a64646c55524f4fb9714a0d259a18423c4787d0 sw143a_Coda_6.flac
e607ae6d920c23e6f6fd423da7962b9c1a6870cd3663844e22ec9641bf3ba32f sw143a_Coda_7.flac
3aecb39d9218477a42153c017d31fa514a5a0923df82f20452b76c459148277d sw143a_Coda_8.flac
eb480f5913d52fc99bf739972842fe44f3d7e365da4b0c2d5860bd9deebd18f0 sw143a_Coda_9.flac
"""


def parse_manifest(text):
    found = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        digest, name = line.split()
        found[name] = digest
    return found


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def snap_index(t, mode):
    value = float(t) * SR
    nearest = round(value)
    if abs(value - nearest) < 1e-6:
        value = float(nearest)
    if mode == "away":
        if value >= 0:
            return int(math.floor(value + 0.5))
        return int(math.ceil(value - 0.5))
    if mode == "floor":
        return int(math.floor(value + 1e-12))
    raise ValueError(mode)


def sheet_rows(path):
    sheet = xlrd.open_workbook(path).sheet_by_index(0)
    rows = []
    for r in range(1, sheet.nrows):
        times = []
        for c in range(4, sheet.ncols):
            if sheet.cell_type(r, c) == xlrd.XL_CELL_NUMBER:
                times.append(float(sheet.cell_value(r, c)))
        if times:
            rows.append((r + 1, sorted(times)))
    return rows


def marks_of(rows):
    marks = []
    for excel_row, times in rows:
        for t in times:
            marks.append((t, excel_row))
    marks.sort(key=lambda item: (item[0], item[1]))
    return marks


def pattern_of(rows4):
    first, second = rows4[0], rows4[1]
    if first == second:
        return None
    if rows4 == [first, second, first, second]:
        return "ABAB"
    if rows4 == [first, second, second, first]:
        return "ABBA"
    return None


def select_windows(marks):
    used = set()
    buckets = {"other": 0, "span": 0, "close": 0, "reuse": 0, "keep": 0}
    kept = []
    for i in range(len(marks) - 4):
        window = marks[i:i + 5]
        rows4 = [item[1] for item in window[:4]]
        kind = pattern_of(rows4)
        if kind is None:
            buckets["other"] += 1
            continue
        times = [item[0] for item in window]
        if (times[3] - times[0]) > SPAN or (times[4] - times[3]) > SPAN:
            buckets["span"] += 1
            continue
        if any((times[k + 1] - times[k]) <= GAP_MIN for k in range(4)):
            buckets["close"] += 1
            continue
        row_a, row_b = rows4[0], rows4[1]
        if row_a in used or row_b in used:
            buckets["reuse"] += 1
            continue
        buckets["keep"] += 1
        used.add(row_a)
        used.add(row_b)
        target_row = window[4][1]
        if target_row == row_a:
            target = "A"
        elif target_row == row_b:
            target = "B"
        else:
            target = "X"
        kept.append({
            "marks": window,
            "kind": kind,
            "row_a": row_a,
            "row_b": row_b,
            "target": target,
            "mark_rows": tuple(item[1] for item in window),
            "gaps": tuple(times[k + 1] - times[k] for k in range(4)),
        })
    return buckets, kept


def slice_at(audio, center, before, after):
    start = center - before
    end = center + after
    if start < 0 or end >= len(audio):
        return None
    return np.asarray(audio[start:end + 1], dtype=np.float64)


def locate(audio, t):
    origin = snap_index(t, "away")
    search = slice_at(audio, origin, SEARCH, SEARCH)
    if search is None:
        return None
    deviation = np.abs(search - np.mean(search))
    offset = int(np.argmax(deviation))
    return {
        "origin": origin,
        "center": origin - SEARCH + offset,
        "deviation": float(deviation[offset]),
        "deadline": snap_index(t + 0.003, "floor"),
    }


def gaps_match(left, right):
    return len(left) == len(right) and all(abs(a - b) < GAP_MATCH for a, b in zip(left, right))


def row_gaps(rows):
    found = []
    for excel_row, times in rows:
        if len(times) < 2:
            found.append((excel_row, None))
        else:
            found.append((excel_row, tuple(times[k + 1] - times[k] for k in range(len(times) - 1))))
    return found


def max_abs_dot(left, left_mask, right, right_mask):
    best = 0.0
    width = int(left.shape[0])
    for shift in range(-SHIFT, SHIFT + 1):
        if shift >= 0:
            start_i, start_j, count = shift, 0, width - shift
        else:
            start_i, start_j, count = 0, -shift, width + shift
        if count <= 0:
            continue
        use = left_mask[start_i:start_i + count] & right_mask[start_j:start_j + count]
        if not np.any(use):
            continue
        block_l = left[start_i:start_i + count][use]
        block_r = right[start_j:start_j + count][use]
        best = max(best, abs(float(np.dot(block_l, block_r))))
    return best


def python_max_abs(left, right):
    best = 0.0
    width = len(left)
    for shift in range(-SHIFT, SHIFT + 1):
        acc = 0.0
        for i in range(width):
            j = i - shift
            if 0 <= j < width:
                acc += float(left[i] * right[j])
        best = max(best, abs(acc))
    return best


def scipy_max_abs(left, right):
    corr = signal.correlate(left, right, mode="full", method="direct")
    mid = left.shape[0] - 1
    return float(np.max(np.abs(corr[mid - SHIFT:mid + SHIFT + 1])))


def unit_block(block):
    values = np.asarray(block, dtype=np.float64)
    values = values - np.mean(values)
    norm = float(np.linalg.norm(values))
    if norm == 0.0:
        return None
    packed = values / norm
    return packed, np.ones(packed.shape[0], dtype=bool)


def rms(values):
    if values is None or len(values) == 0:
        return None
    value = float(np.sqrt(np.mean(np.square(values))))
    if value == 0.0:
        return None
    return value


def choose(score_a, score_b, higher):
    if score_a is None or score_b is None:
        return None
    delta = score_a - score_b
    if abs(delta) <= TIE:
        return None
    if higher:
        return "A" if delta > 0.0 else "B"
    return "A" if delta < 0.0 else "B"


def assert_symmetry(score_a, score_b, higher):
    first = choose(score_a, score_b, higher)
    second = choose(score_b, score_a, higher)
    if first is None or second is None:
        if first is not None or second is not None:
            raise SystemExit("assignment symmetry failed")
        return
    if {"A": "B", "B": "A"}[first] != second:
        raise SystemExit("assignment symmetry failed")


def combined(level, rhythm, breaker):
    if level is not None and level == rhythm:
        return level
    return breaker


def hit(choice, target):
    return choice is not None and choice == target


def mean_abs_log(new, olds):
    if new is None or any(item is None or item <= 0.0 for item in olds):
        return None
    return 0.5 * sum(abs(math.log(new) - math.log(item)) for item in olds)


def history_indexes(kind):
    # Last history index, then earlier index, for row A and row B.
    if kind == "ABAB":
        return (2, 0), (3, 1)
    if kind == "ABBA":
        return (3, 0), (2, 1)
    raise ValueError(kind)


def prepare_pulse(audio, t):
    found = locate(audio, t)
    if found is None or found["deviation"] <= 0.0:
        return None
    center = found["center"]
    raw = slice_at(audio, center, PULSE, PULSE)
    pre = slice_at(audio, center - (2 * PULSE + 1), PULSE, PULSE)
    if raw is None or pre is None or rms(raw) is None or rms(pre) is None:
        return None
    indexes = np.arange(center - PULSE, center + PULSE + 1)
    causal_mask = indexes <= found["deadline"]
    past = int(np.sum(~causal_mask))
    if int(np.sum(causal_mask)) < 30 or rms(raw[causal_mask]) is None:
        return None
    shaped = unit_block(raw)
    causal_values = raw[causal_mask]
    causal_values = causal_values - np.mean(causal_values)
    causal_norm = float(np.linalg.norm(causal_values))
    if shaped is None or causal_norm == 0.0:
        return None
    causal_packed = np.zeros(raw.shape[0], dtype=np.float64)
    causal_packed[causal_mask] = causal_values / causal_norm
    pre_unit = unit_block(pre)
    if pre_unit is None:
        return None
    return {
        "deviation": found["deviation"],
        "raw": raw,
        "causal_raw": raw[causal_mask],
        "shape": shaped,
        "causal": (causal_packed, causal_mask),
        "pre": pre_unit,
        "past": past,
        "center": center,
        "origin": found["origin"],
        "t": t,
    }


def similarity(left, right):
    return max_abs_dot(left[0], left[1], right[0], right[1])


def mean_similarity(specs, indexes, slot):
    parts = [specs[index][slot] for index in indexes]
    if any(part is None for part in parts):
        return None
    return 0.5 * (similarity(parts[0], parts[1]) + similarity(parts[0], parts[2]))


def optional_unit_window(audio, center):
    block = slice_at(audio, center, PULSE, PULSE)
    if block is None or rms(block) is None:
        return None
    return unit_block(block)


def score_window(item, audio, check):
    specs = []
    for t, _row in item["marks"]:
        prepared = prepare_pulse(audio, t)
        if prepared is None:
            return None
        specs.append(prepared)
    a_idx, b_idx = history_indexes(item["kind"])
    dev = [spec["deviation"] for spec in specs]
    level = (
        mean_abs_log(dev[4], [dev[a_idx[0]], dev[a_idx[1]]]),
        mean_abs_log(dev[4], [dev[b_idx[0]], dev[b_idx[1]]]),
    )
    times = [mark[0] for mark in item["marks"]]

    def gap_cost(last_index, prev_index):
        previous = times[last_index] - times[prev_index]
        current = times[4] - times[last_index]
        if previous <= 0.0 or current <= 0.0:
            return None
        return abs(math.log(current / previous))

    rhythm = (gap_cost(*a_idx), gap_cost(*b_idx))

    def volume(causal):
        vals = []
        for spec in specs:
            block = spec["causal_raw"] if causal else spec["raw"]
            vals.append(rms(block))
        return (
            mean_abs_log(vals[4], [vals[a_idx[0]], vals[a_idx[1]]]),
            mean_abs_log(vals[4], [vals[b_idx[0]], vals[b_idx[1]]]),
        )

    shape = (
        mean_similarity(specs, [4, a_idx[0], a_idx[1]], "shape"),
        mean_similarity(specs, [4, b_idx[0], b_idx[1]], "shape"),
    )
    causal = (
        mean_similarity(specs, [4, a_idx[0], a_idx[1]], "causal"),
        mean_similarity(specs, [4, b_idx[0], b_idx[1]], "causal"),
    )
    pre = (
        mean_similarity(specs, [4, a_idx[0], a_idx[1]], "pre"),
        mean_similarity(specs, [4, b_idx[0], b_idx[1]], "pre"),
    )
    early_shift_units = []
    early_research_units = []
    for spec in specs:
        early_shift_units.append(optional_unit_window(audio, spec["center"] - EARLY))
        researched = locate(audio, spec["t"] - 0.030)
        if researched is None:
            early_research_units.append(None)
        else:
            early_research_units.append(optional_unit_window(audio, researched["center"]))

    def early_scores(units):
        if any(unit is None for unit in units):
            return None, None
        left = 0.5 * (similarity(units[4], units[a_idx[0]]) + similarity(units[4], units[a_idx[1]]))
        right = 0.5 * (similarity(units[4], units[b_idx[0]]) + similarity(units[4], units[b_idx[1]]))
        return left, right

    early_shift = early_scores(early_shift_units)
    early = early_scores(early_research_units)
    checker = 0
    if check:
        for index in (a_idx[0], a_idx[1], b_idx[0], b_idx[1]):
            left = specs[4]["shape"][0]
            right = specs[index]["shape"][0]
            primary = max_abs_dot(left, specs[4]["shape"][1], right, specs[index]["shape"][1])
            if abs(primary - python_max_abs(left, right)) > 1e-9:
                checker += 1
            if abs(primary - scipy_max_abs(left, right)) > 1e-8:
                checker += 1
    for pair, higher in (
        (level, False), (rhythm, False), (volume(False), False), (volume(True), False),
        (shape, True), (causal, True), (pre, True), (early_shift, True), (early, True),
    ):
        assert_symmetry(pair[0], pair[1], higher)
    level_choice = choose(*level, False)
    rhythm_choice = choose(*rhythm, False)
    choices = {
        "level": level_choice,
        "rhythm": rhythm_choice,
        "shape": choose(*shape, True),
        "causal": choose(*causal, True),
        "volume": choose(*volume(False), False),
        "volume_causal": choose(*volume(True), False),
        "pre": choose(*pre, True),
        "early_shift": choose(*early_shift, True),
        "early": choose(*early, True),
        "timing": "A" if item["kind"] == "ABAB" else "B",
    }
    for key in ("shape", "causal", "volume", "volume_causal", "pre", "timing", "early", "early_shift"):
        choices["combined_" + key] = combined(level_choice, rhythm_choice, choices[key])
    choices["disagree"] = (
        level_choice is not None and rhythm_choice is not None and level_choice != rhythm_choice
    )
    choices["target"] = item["target"]
    choices["past"] = sum(spec["past"] for spec in specs)
    choices["checker"] = checker
    choices["kind"] = item["kind"]
    choices["gaps"] = item["gaps"]
    choices["name"] = item["name"]
    choices["recorder"] = item["recorder"]
    choices["date"] = item["date"]
    choices["mark_rows"] = item["mark_rows"]
    return choices


def hits_of(rows, key, disagreements):
    chosen = [row for row in rows if row["disagree"]] if disagreements else rows
    return sum(hit(row[key], row["target"]) for row in chosen), len(chosen)


def letter_line(rows, key):
    totals = {"A": 0, "B": 0, "X": 0}
    hits = {"A": 0, "B": 0}
    for row in rows:
        totals[row["target"]] += 1
        if row["target"] in hits and hit(row[key], row["target"]):
            hits[row["target"]] += 1
    return totals, hits


def load_audio(path):
    audio, rate = sf.read(path, dtype="float64", always_2d=False)
    if rate != SR or getattr(audio, "ndim", 1) != 1:
        raise SystemExit("audio must be mono 60 kHz")
    return audio


def score_file(path_flac, kept, name, date, recorder, check):
    audio = load_audio(path_flac)
    results = []
    for item in kept:
        current = dict(item)
        current["name"] = name
        current["date"] = date
        current["recorder"] = recorder
        results.append(score_window(current, audio, check))
    del audio
    return results


def self_test():
    left = np.linspace(-0.2, 0.5, 121)
    right = np.cos(np.linspace(0, 3, 121))
    left = (left - np.mean(left)) / np.linalg.norm(left - np.mean(left))
    right = (right - np.mean(right)) / np.linalg.norm(right - np.mean(right))
    mask = np.ones(121, dtype=bool)
    primary = max_abs_dot(left, mask, right, mask)
    if abs(primary - python_max_abs(left, right)) > 1e-9:
        raise SystemExit("python correlation mismatch")
    if abs(primary - scipy_max_abs(left, right)) > 1e-8:
        raise SystemExit("scipy correlation mismatch")
    if snap_index(0.5 / SR, "away") != 1 or snap_index(1.0 / SR, "away") != 1:
        raise SystemExit("rounding mismatch")
    if choose(1.0, 2.0, False) != "A" or choose(2.0, 1.0, False) != "B":
        raise SystemExit("choice mismatch")
    center = 1000
    pre_end = (center - (2 * PULSE + 1)) + PULSE
    on_start = center - PULSE
    if pre_end + 1 != on_start:
        raise SystemExit("pre-click window shares or skips a sample")
    if not gaps_match((0.1, 0.2), (0.101, 0.199)) or gaps_match((0.1,), (0.1, 0.1)):
        raise SystemExit("gap match mismatch")
    if gaps_match((0.1,), (0.103,)):
        raise SystemExit("gap threshold mismatch")


def verify_hashes(directory, names, suffix, expected):
    lines = []
    for name in names:
        path = os.path.join(directory, name + suffix)
        if not os.path.isfile(path):
            raise SystemExit("missing " + name + suffix)
        digest = sha256(path)
        lines.append(digest + "  " + name + suffix)
        wanted = expected.get(name + suffix)
        if wanted is None or digest != wanted:
            raise SystemExit("hash mismatch " + name + suffix)
    return lines


def require(condition, message):
    if not condition:
        raise SystemExit("launch reproduction failed: " + message)


def main():
    self_test()
    parser = argparse.ArgumentParser()
    parser.add_argument("launch")
    parser.add_argument("held_xls")
    parser.add_argument("held_audio")
    parser.add_argument("--out", required=True)
    parser.add_argument("--freeze", required=True)
    args = parser.parse_args()
    if not __debug__ or os.path.exists(os.path.join(args.out, "report.txt")):
        raise SystemExit("Enable checks and supply a new output path")
    freeze_hash = sha256(args.freeze)
    if freeze_hash != "4d88c8825b7a0512848c948871e2fb4b53f1fc0eddb6e8e22c1694718ce243b7":
        raise SystemExit("Expected the frozen comparison")
    held_pins = {
        "sw140b_Coda_19.xls": "899236241eaf8ebbba5df1648f170f94a2526aa5f1d841ba1b4874f18fd08aa6",
        "sw140b_Coda_21.xls": "c46ecc57ed14c8db3d431ca5daae0f24ffbe02e5961b6ce598ac75f64a693905",
        "sw140b_Coda_26.xls": "a72d80f5bac98c06c2448113b9089054c76db4dd2186da975b06e4679fd272ea",
        "sw140b_Coda_19.flac": "9066371a27f38d9aceedba0a9815ae30a6c04ac57f4dcf89d163ae49fe1817c1",
        "sw140b_Coda_21.flac": "8ce8a330d56a47679daf59c1a81f8d82de29700bc5ab2c5b61084bb8bf7d4802",
        "sw140b_Coda_26.flac": "15b556994bd3897f26ce6b4d24bd95298dfac96f4f4fb9383d985355b461bfa7",
    }
    lines = ["freeze_sha256=" + freeze_hash]
    xls_expected = parse_manifest(XLS_MANIFEST)
    flac_expected = parse_manifest(FLAC_MANIFEST)
    lines.extend(verify_hashes(args.launch, LAUNCH, ".xls", xls_expected))
    lines.extend(verify_hashes(args.launch, LAUNCH, ".flac", flac_expected))
    held_hash_lines = verify_hashes(args.held_xls, HELD, ".xls", held_pins)
    held_hash_lines += verify_hashes(args.held_audio, HELD, ".flac", held_pins)
    funnel = {key: 0 for key in ("rows", "marks", "windows", "other", "span", "close", "reuse", "keep")}
    scored = []
    launch_row_pool = []
    for name in LAUNCH:
        rows = sheet_rows(os.path.join(args.launch, name + ".xls"))
        marks = marks_of(rows)
        buckets, kept = select_windows(marks)
        funnel["rows"] += len(rows)
        funnel["marks"] += len(marks)
        funnel["windows"] += max(0, len(marks) - 4)
        for key in ("other", "span", "close", "reuse", "keep"):
            funnel[key] += buckets[key]
        date = "2018-05-23" if name.startswith("sw143") else "2018-05-20"
        recorder = name.split("_")[0]
        if date == "2018-05-20":
            for excel_row, gaps in row_gaps(rows):
                if gaps is not None:
                    launch_row_pool.append((recorder, gaps))
        file_scored = score_file(
            os.path.join(args.launch, name + ".flac"), kept, name, date, recorder, True
        )
        if any(result is None for result in file_scored):
            raise SystemExit("launch coverage loss " + name)
        scored.extend(file_scored)
        print("launch " + name, file=sys.stderr)
    lines.append(
        "launch_funnel rows={rows} marks={marks} windows={windows} other={other} "
        "span={span} close={close} reuse={reuse} keep={keep}".format(**funnel)
    )
    require(funnel == {
        "rows": 758, "marks": 4421, "windows": 4313, "other": 3910,
        "span": 69, "close": 8, "reuse": 199, "keep": 127,
    }, "funnel")
    require(len(scored) == 127, "kept")
    require(sum(row["checker"] for row in scored) == 0, "checker")
    require(sum(1 for row in scored if row["past"] > 0) == 1, "deadline sample")

    def expect(key, disagreements, wanted_hits, wanted_n=None):
        got, n = hits_of(scored, key, disagreements)
        require(got == wanted_hits and (wanted_n is None or n == wanted_n), key)

    expect("level", False, 112, 127)
    expect("rhythm", False, 102, 127)
    expect("shape", False, 114, 127)
    expect("combined_shape", False, 120, 127)
    expect("volume", False, 117, 127)
    expect("combined_volume", False, 117, 127)
    expect("combined_pre", False, 117, 127)
    expect("combined_causal", False, 120, 127)
    expect("combined_early", False, 110, 127)
    expect("combined_early_shift", False, 107, 127)
    expect("level", True, 22, 36)
    expect("rhythm", True, 12, 36)
    expect("shape", True, 30, 36)
    expect("volume", True, 27, 36)
    expect("pre", True, 27, 36)
    expect("early", True, 20, 36)
    expect("early_shift", True, 17, 36)
    may20 = [row for row in scored if row["date"] == "2018-05-20"]
    may23 = [row for row in scored if row["date"] == "2018-05-23"]
    no_b = [row for row in scored if row["recorder"] != "sw140b"]
    only_b = [row for row in scored if row["recorder"] == "sw140b"]
    require(hits_of(may20, "combined_shape", False) == (100, 107), "may20")
    require(hits_of(may20, "level", False) == (93, 107), "may20 level")
    require(hits_of(may23, "combined_shape", False) == (20, 20), "may23")
    require(hits_of(may23, "level", False) == (19, 20), "may23 level")
    require(hits_of(no_b, "combined_shape", False) == (37, 38), "without sw140b shape")
    require(hits_of(no_b, "combined_volume", False) == (37, 38), "without sw140b volume")
    require(hits_of(no_b, "combined_pre", False) == (35, 38), "without sw140b pre")
    require(hits_of(no_b, "level", False) == (36, 38), "without sw140b level")
    require(hits_of(only_b, "combined_shape", False) == (83, 89), "sw140b shape")
    require(hits_of(only_b, "combined_volume", False) == (80, 89), "sw140b volume")
    require(hits_of(only_b, "level", False) == (76, 89), "sw140b level")
    require(hits_of(only_b, "combined_pre", False) == (82, 89), "sw140b pre")
    by_file = Counter(row["name"] for row in scored)
    largest = max(by_file, key=lambda name: (by_file[name], name))
    require(largest == "sw140b_Coda_25" and by_file[largest] == 15, "largest file")
    dup = 0
    for i in range(len(scored)):
        for j in range(i + 1, len(scored)):
            if scored[i]["date"] == scored[j]["date"] and scored[i]["name"] != scored[j]["name"]:
                if gaps_match(scored[i]["gaps"], scored[j]["gaps"]):
                    dup += 1
    require(dup == 0, "cross-file duplicates")
    mistakes = Counter()
    for row in scored:
        if row["combined_shape"] != row["target"]:
            mistakes[(
                row["name"], row["target"], row["level"], row["rhythm"], row["shape"], row["combined_shape"]
            )] += 1
    if mistakes != EXPECTED_MISTAKES:
        raise SystemExit("launch reproduction failed: mistake patterns " + repr(mistakes))
    lines.append("launch_reproduction=yes checker_mismatches=0 past_deadline_windows=1 cross_file_gap_pairs=0")
    lines.append("launch_same_window_volume=117 launch_preclick=117 launch_shape=120 launch_level=112")
    lines.append("launch_early_research=110 launch_early_shifted_window=107")
    lines.append("LAUNCH_OK")

    launch_windows = [row for row in scored if row["date"] == "2018-05-20"]
    earlier_rows = []
    earlier_windows = []
    admissible = []
    replay = []
    pair_count = 0
    pair_sw140a = 0
    pair_same_pattern = 0
    pair_same_letter = 0
    windows_matched = 0
    max_pairs = 0
    row_sw140a = 0
    row_sw140b = 0
    row_earlier = 0
    for name in HELD:
        rows = sheet_rows(os.path.join(args.held_xls, name + ".xls"))
        gaps = row_gaps(rows)
        pool = launch_row_pool + earlier_rows
        reused = set()
        comparable = 0
        ambiguous = 0
        match_a = match_b = match_earlier = 0
        for excel_row, pattern in gaps:
            if pattern is None:
                continue
            comparable += 1
            sources = [source for source, other in pool if gaps_match(pattern, other)]
            if not sources:
                continue
            reused.add(excel_row)
            if len(sources) > 1:
                ambiguous += 1
            if "sw140a" in sources:
                match_a += 1
            if "sw140b" in sources:
                match_b += 1
            if "earlier_held" in sources:
                match_earlier += 1
        row_sw140a += match_a
        row_sw140b += match_b
        row_earlier += match_earlier
        _buckets, kept = select_windows(marks_of(rows))
        file_scored = score_file(
            os.path.join(args.held_audio, name + ".flac"), kept, name, "2018-05-20", "sw140b", False
        )
        file_replay = file_adm = file_dis = coverage = 0
        for item, result in zip(kept, file_scored):
            n_pairs = 0
            for launch in launch_windows:
                if gaps_match(item["gaps"], launch["gaps"]):
                    n_pairs += 1
                    pair_count += 1
                    if launch["recorder"] == "sw140a":
                        pair_sw140a += 1
                    if launch["kind"] == item["kind"]:
                        pair_same_pattern += 1
                    if launch["target"] == item["target"]:
                        pair_same_letter += 1
            earlier_hit = any(gaps_match(item["gaps"], old) for old in earlier_windows)
            row_hit = any(excel_row in reused for excel_row in item["mark_rows"])
            inadmissible = n_pairs > 0 or earlier_hit or row_hit
            if n_pairs:
                windows_matched += 1
                max_pairs = max(max_pairs, n_pairs)
            if result is None:
                coverage += 1
            elif inadmissible:
                replay.append(result)
                file_replay += 1
            else:
                admissible.append(result)
                file_adm += 1
                if result["disagree"]:
                    file_dis += 1
        earlier_windows.extend(item["gaps"] for item in kept)
        earlier_rows.extend(
            ("earlier_held", pattern) for _excel_row, pattern in gaps if pattern is not None
        )
        lines.append(
            f"held_file {name} rows={len(rows)} comparable={comparable} reused_rows={len(reused)} "
            f"ambiguous_rows={ambiguous} match_sw140a={match_a} match_launch_sw140b={match_b} "
            f"match_earlier_held={match_earlier} selection_kept={len(kept)} coverage_abstain={coverage} "
            f"replay={file_replay} admissible={file_adm} admissible_disagree={file_dis}"
        )
    lines.append(
        f"reuse_rows sw140a={row_sw140a} launch_sw140b={row_sw140b} earlier_held={row_earlier}"
    )
    lines.append(
        f"reuse_windows pairs={pair_count} pairs_with_sw140a={pair_sw140a} "
        f"same_pattern={pair_same_pattern} same_target_letter={pair_same_letter} "
        f"windows_matched={windows_matched} max_pairs_for_one_window={max_pairs}"
    )

    def block(label, rows):
        dis = [row for row in rows if row["disagree"]]
        parts = [f"{label} n={len(rows)} disagree={len(dis)} past={sum(1 for row in rows if row['past']>0)}"]
        for key in (
            "level", "rhythm", "combined_causal", "combined_shape", "combined_volume_causal",
            "combined_volume", "combined_pre", "combined_timing", "causal", "volume_causal", "pre", "timing",
        ):
            got, n = hits_of(rows, key, False)
            parts.append(f"{key}={got}/{n}")
        for key in ("causal", "level", "volume_causal", "pre", "timing", "rhythm"):
            got, n = hits_of(rows, key, True)
            parts.append(f"disagree_{key}={got}/{n}")
        totals, letter_hits = letter_line(dis, "causal")
        parts.append(
            f"letters A={letter_hits['A']}/{totals['A']} B={letter_hits['B']}/{totals['B']} X={totals['X']}"
        )
        if totals["A"] and totals["B"]:
            mean = 0.5 * (
                letter_hits["A"] / totals["A"] + letter_hits["B"] / totals["B"]
            )
            parts.append(f"balanced_mean={mean:.4f}")
        else:
            parts.append("balanced_mean=abstain")
        lines.append(" ".join(parts))

    block("admissible", admissible)
    block("replay", replay)
    dis = [row for row in admissible if row["disagree"]]
    if not dis:
        verdict = "abstain_no_independent_shape_test"
    else:
        def ahead(left_key, right_key, disagreements):
            pool = dis if disagreements else admissible
            return hits_of(pool, left_key, False)[0] > hits_of(pool, right_key, False)[0]
        ok = (
            ahead("causal", "level", True) and ahead("causal", "volume_causal", True)
            and ahead("causal", "pre", True) and ahead("causal", "timing", True)
            and ahead("combined_causal", "level", False)
            and ahead("combined_causal", "combined_volume_causal", False)
            and ahead("combined_causal", "combined_pre", False)
            and ahead("combined_causal", "combined_timing", False)
        )
        verdict = "apparent_success_not_replication" if ok else "no_shape_advantage_on_held_views"
    lines.append("verdict=" + verdict)
    rss_kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    lines.append(f"max_rss_kb={rss_kb}")
    lines.append("held_hashes")
    lines.extend(held_hash_lines)
    os.makedirs(args.out, exist_ok=True)
    report = os.path.join(args.out, "report.txt")
    with open(report, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
