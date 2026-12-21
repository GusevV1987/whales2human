"""Held-out onset-versus-ending scores.

Reads the caller-supplied tables only after calibration passes.
Writes aggregates. Does not write case lists or coordinates.
Rules: FREEZE.md. Cue helpers: common.py.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import xlrd

from common import (
    activity_bit,
    cox_one,
    decide,
    knowable_end,
    knowable_onset,
    naive_ages,
    run_calibration,
    summarize,
)

DUP_TOL = 0.002
SHARE_TOL = 0.001
CLUSTER_GAP = 30.0
HORIZON = 60.0
BLOCK_PAD = 7.0
ROTATIONS = 99
UNCERTAIN = {"sw140b_Coda_27.xls", "sw143a_Coda_8.xls"}
SCREEN_NAMES = {"sw140b_Coda_19.xls", "sw140b_Coda_21.xls", "sw140b_Coda_26.xls"}


def rss_kb():
    try:
        for line in Path("/proc/self/status").read_text(encoding="utf-8").splitlines():
            if line.startswith("VmRSS:"):
                return int(line.split()[1])
    except OSError:
        return None
    return None


def guard_memory():
    used = rss_kb()
    if used is not None and used > 800 * 1024:
        raise SystemExit(f"memory guard {used} KiB")
    return used


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def norm_id(value):
    text = str(value).strip()
    try:
        return str(int(float(text)))
    except (TypeError, ValueError):
        return text


class Row:
    __slots__ = (
        "tag",
        "date",
        "sheet",
        "line",
        "focal",
        "clicks",
        "flagged",
        "cov_ok",
        "unknown",
        "cluster",
        "case_sheet",
        "prev_gap",
    )

    def __init__(self, tag, date, sheet, line, focal, clicks, unknown, case_sheet):
        self.tag = tag
        self.date = date
        self.sheet = sheet
        self.line = line
        self.focal = focal
        self.clicks = clicks
        self.flagged = False
        self.cov_ok = not unknown
        self.unknown = unknown
        self.cluster = -1
        self.case_sheet = case_sheet
        self.prev_gap = None


class Interval:
    __slots__ = (
        "tag",
        "date",
        "sheet",
        "line",
        "cluster",
        "origin_end",
        "length",
        "event",
        "event_elapsed",
        "cluster_start",
        "cluster_end",
        "prev_gap",
    )

    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)


def gaps_close(left, right):
    if len(left) < 2 or len(left) != len(right):
        return False
    difference = np.abs(np.diff(left) - np.diff(right))
    return float(difference.max()) <= DUP_TOL


def load_dates(path):
    mapping = defaultdict(set)
    with Path(path).open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        field = None
        for name in reader.fieldnames or []:
            if name.replace("\ufeff", "") == "codaNUM2018":
                field = name
                break
        if field is None or "Date" not in (reader.fieldnames or []):
            raise SystemExit("S01 date columns missing")
        for record in reader:
            mapping[norm_id(record[field])].add(record["Date"].strip())
    clean = {}
    conflicts = 0
    for key, dates in mapping.items():
        if len(dates) == 1:
            clean[key] = next(iter(dates))
        else:
            conflicts += 1
    return clean, conflicts


def may_date(tag):
    digits = ""
    for char in tag:
        if char.isdigit():
            digits += char
        elif digits:
            break
    day = int(digits or "0")
    if day == 140:
        return "2018-05-20"
    if day == 143:
        return "2018-05-23"
    raise SystemExit(f"unexpected May tag {tag}")


def row_from_xls(sheet_name, tag, date, table, index, case_sheet):
    size = table.cell_value(index, 0)
    focal_raw = table.cell_value(index, 1)
    if size == "" and focal_raw == "":
        return None
    try:
        count = int(float(size))
    except (TypeError, ValueError):
        count = -1
    times = []
    for column in range(4, table.ncols):
        value = table.cell_value(index, column)
        if value == "":
            break
        times.append(float(value))
    unknown = count < 2 or count > 40 or len(times) != count
    if not unknown:
        clicks = tuple(times[:count])
    elif times:
        clicks = (times[0], times[-1])
    else:
        return None
    if focal_raw == 1 or focal_raw == 1.0:
        focal = 1
    elif focal_raw == 0 or focal_raw == 0.0:
        focal = 0
    else:
        focal = -1
    return Row(tag, date, sheet_name, index, focal, clicks, unknown, case_sheet)


def load_xls_dir(directory, screen_only):
    rows = []
    files = sorted(Path(directory).glob("*.xls"))
    for path in files:
        tag = path.name.split("_Coda_")[0]
        date = may_date(tag)
        table = xlrd.open_workbook(path).sheet_by_index(0)
        header = [str(table.cell_value(0, j)).strip() for j in range(min(5, table.ncols))]
        if len(header) < 5 or "Focal" not in header[1] or "ToA" not in header[4]:
            raise SystemExit(f"unexpected worksheet header {path.name}")
        provisional = []
        for index in range(1, table.nrows):
            built = row_from_xls(path.name, tag, date, table, index, True)
            if built is not None:
                provisional.append(built)
        labelled = all(row.focal in (0, 1) for row in provisional)
        use_cases = labelled and path.name not in screen_only and not screen_only_dir_name(path.name, screen_only)
        for row in provisional:
            row.case_sheet = use_cases
            if not labelled:
                row.cov_ok = False
                row.case_sheet = False
            rows.append(row)
    return rows, [path.name for path in files]


def screen_only_dir_name(name, screen_only):
    return name in screen_only


def load_s19a(path, dates):
    rows = []
    missing = 0
    with Path(path).open(newline="", encoding="utf-8") as handle:
        for index, record in enumerate(csv.DictReader(handle), start=1):
            tag = record["Tag"].strip()
            ident = norm_id(record.get("codaNUM2018", ""))
            date = dates.get(ident)
            if date is None:
                missing += 1
                continue
            try:
                count = int(float(record["nClicks"]))
                start = float(record["TsTo"])
            except (TypeError, ValueError):
                continue
            focal_raw = record["Focal"].strip()
            if focal_raw in {"1", "1.0"}:
                focal = 1
            elif focal_raw in {"0", "0.0"}:
                focal = 0
            else:
                focal = -1
            unknown = count < 2 or count > 40
            clicks = None
            if not unknown:
                times = [start]
                for cursor in range(1, count):
                    raw = record.get(f"ICI{cursor}", "").strip()
                    if raw == "":
                        unknown = True
                        break
                    times.append(times[-1] + float(raw))
                if not unknown:
                    clicks = tuple(times)
            if clicks is None:
                try:
                    duration = float(record["Duration"]) if record["Duration"].strip() else 0.0
                except ValueError:
                    duration = 0.0
                clicks = (start, start + max(duration, 0.0))
                unknown = True
            rows.append(Row(tag, date, tag, index, focal, clicks, unknown, focal != -1))
    # A tag with no wearer label supplies no cases and no cues.
    by_tag = defaultdict(list)
    for row in rows:
        by_tag[row.tag].append(row)
    for tag, group in by_tag.items():
        if not any(row.focal == 1 for row in group):
            for row in group:
                row.case_sheet = False
                row.cov_ok = False
    return rows, missing


def assign_clusters(rows):
    by_sheet = defaultdict(list)
    for row in rows:
        by_sheet[row.sheet].append(row)
    bounds = {}
    for sheet, group in by_sheet.items():
        group.sort(key=lambda row: (row.clicks[0], row.line))
        cluster = -1
        latest = None
        start = None
        end = None
        for row in group:
            if latest is None or row.clicks[0] > latest + CLUSTER_GAP:
                if cluster >= 0:
                    bounds[(sheet, cluster)] = (start, end)
                cluster += 1
                start = row.clicks[0]
                end = row.clicks[-1]
                latest = end
            else:
                end = max(end, row.clicks[-1])
                latest = max(latest, row.clicks[-1])
                start = min(start, row.clicks[0])
            row.cluster = cluster
        if cluster >= 0:
            bounds[(sheet, cluster)] = (start, end)
    return by_sheet, bounds


def flag_duplicates(rows):
    by_date = defaultdict(lambda: defaultdict(list))
    for row in rows:
        by_date[row.date][row.tag].append(row)
    flagged = 0
    for groups in by_date.values():
        tags = sorted(groups)
        for left_i, left_tag in enumerate(tags):
            for right_tag in tags[left_i + 1 :]:
                for left in groups[left_tag]:
                    for right in groups[right_tag]:
                        if left.focal != 1 and right.focal != 1:
                            continue
                        if not gaps_close(left.clicks, right.clicks):
                            continue
                        if not left.flagged:
                            left.flagged = True
                            flagged += 1
                        if not right.flagged:
                            right.flagged = True
                            flagged += 1
    return flagged


def screen_covariates(by_sheet):
    removed = 0
    for group in by_sheet.values():
        if not any(row.case_sheet for row in group):
            continue
        wearers = [row for row in group if row.focal == 1 and not row.unknown]
        for other in group:
            if other.focal != 0 or other.unknown or not other.cov_ok:
                continue
            drop = False
            for wearer in wearers:
                if abs(other.clicks[0] - wearer.clicks[0]) <= SHARE_TOL or any(
                    abs(other.clicks[0] - click) <= SHARE_TOL for click in wearer.clicks
                ):
                    drop = True
                close_clicks = 0
                for click in other.clicks:
                    if any(abs(click - host) <= SHARE_TOL for host in wearer.clicks):
                        close_clicks += 1
                if close_clicks >= 2:
                    drop = True
                if gaps_close(other.clicks, wearer.clicks):
                    lag = other.clicks[0] - wearer.clicks[0]
                    if 0.0 < lag <= 1.0:
                        drop = True
            if drop:
                other.cov_ok = False
                removed += 1
    return removed


def assign_prior_gaps(by_sheet):
    for group in by_sheet.values():
        by_cluster = defaultdict(list)
        for row in group:
            by_cluster[row.cluster].append(row)
        for members in by_cluster.values():
            members.sort(key=lambda row: (row.clicks[0], row.line))
            previous = None
            for row in members:
                if row.focal != 1 or row.unknown:
                    continue
                if previous is not None:
                    gap = row.clicks[0] - previous
                    row.prev_gap = gap if gap >= -1e-9 else None
                previous = row.clicks[-1]


def blocked_spans(group):
    spans = []
    for row in group:
        if row.unknown and row.clicks:
            spans.append((row.clicks[0], row.clicks[-1] + BLOCK_PAD))
    return spans


def build_intervals(by_sheet, bounds):
    intervals = []
    reasons = Counter()
    for sheet, group in by_sheet.items():
        ordered = sorted(group, key=lambda row: (row.clicks[0], row.line))
        spans = blocked_spans(ordered)
        wearer_positions = [
            row for row in ordered if row.focal == 1 and not row.unknown and row.case_sheet
        ]
        for row in wearer_positions:
            reasons["wearer_rows"] += 1
            origin = row.clicks[-1]
            if row.flagged or any(
                other.flagged and other.clicks[0] <= origin and other.clicks[-1] >= origin - HORIZON
                for other in ordered
            ):
                reasons["duplicate"] += 1
                continue
            later = [
                other
                for other in wearer_positions
                if (other.clicks[0], other.line) > (row.clicks[0], row.line)
            ]
            nxt = later[0] if later else None
            if nxt is not None and nxt.clicks[0] <= origin + 1e-9:
                reasons["own_overlap"] += 1
                continue
            if any(start <= origin <= stop for start, stop in spans):
                reasons["origin_blocked"] += 1
                continue
            start, end = bounds[(sheet, row.cluster)]
            stops = [origin + HORIZON, end]
            for other in ordered:
                if other.flagged and other.line != row.line and other.clicks[0] > origin:
                    stops.append(other.clicks[0])
            for span_start, _span_stop in spans:
                if span_start > origin:
                    stops.append(span_start)
            stop = min(stops)
            candidate = None
            if (
                nxt is not None
                and not nxt.flagged
                and nxt.cluster == row.cluster
                and nxt.clicks[0] > origin
            ):
                candidate = nxt.clicks[0]
            if candidate is not None and candidate <= stop + 1e-12:
                length = candidate - origin
                event = True
                elapsed = length
            else:
                length = stop - origin
                event = False
                elapsed = None
            if length <= 1e-9:
                reasons["no_followup"] += 1
                continue
            reasons["retained"] += 1
            if event:
                reasons["events"] += 1
            else:
                reasons["censored"] += 1
            intervals.append(
                Interval(
                    tag=row.tag,
                    date=row.date,
                    sheet=sheet,
                    line=row.line,
                    cluster=row.cluster,
                    origin_end=origin,
                    length=length,
                    event=event,
                    event_elapsed=elapsed,
                    cluster_start=start,
                    cluster_end=end,
                    prev_gap=row.prev_gap,
                )
            )
    return intervals, reasons


def prepare(rows):
    by_sheet, bounds = assign_clusters(rows)
    flagged = flag_duplicates(rows)
    screened = screen_covariates(by_sheet)
    assign_prior_gaps(by_sheet)
    intervals, reasons = build_intervals(by_sheet, bounds)
    return {
        "by_sheet": by_sheet,
        "bounds": bounds,
        "intervals": intervals,
        "reasons": reasons,
        "flagged_rows": flagged,
        "screened_rows": screened,
    }


def trains_for(interval, by_sheet, shifted):
    others = []
    foreign = []
    for row in by_sheet[interval.sheet]:
        if row.line == interval.line and row.focal == 1:
            continue
        clicks = shifted.get((interval.sheet, row.line), row.clicks) if shifted else row.clicks
        if row.unknown or not row.cov_ok:
            continue
        foreign.extend(clicks)
        if row.focal == 0:
            others.append(clicks)
    return others, foreign


def cue_value(interval, elapsed, name, by_sheet, shifted):
    moment = interval.origin_end + elapsed
    others, foreign = trains_for(interval, by_sheet, shifted)
    if name == "imm":
        return int(any((age := naive_ages(clicks[-1], moment)) is not None and age < 0.25 for clicks in others))
    if name == "delay":
        return int(any((age := naive_ages(clicks[-1], moment)) is not None and age >= 0.25 for clicks in others))
    if name == "pool":
        return int(any(naive_ages(clicks[-1], moment) is not None for clicks in others))
    if name == "mid":
        return int(
            any((age := naive_ages(clicks[-1], moment)) is not None and 0.25 <= age < 1.0 for clicks in others)
        )
    if name == "late":
        return int(any((age := naive_ages(clicks[-1], moment)) is not None and age >= 1.0 for clicks in others))
    if name == "onset":
        return int(any(knowable_onset(clicks, moment) for clicks in others))
    if name == "ending":
        return int(any(knowable_end(clicks, moment) for clicks in others))
    raise KeyError(name)


def prior_bin(interval, median):
    if interval.prev_gap is None:
        return None
    return 0 if interval.prev_gap <= median else 1


def activity_of(interval, elapsed, by_sheet, shifted):
    _others, foreign = trains_for(interval, by_sheet, shifted)
    return activity_bit(foreign, interval.origin_end + elapsed, interval.cluster_start)


def merge_spans(spans):
    if not spans:
        return np.zeros((0, 2), dtype=float)
    ordered = sorted(spans)
    merged = [list(ordered[0])]
    for start, stop in ordered[1:]:
        if start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], stop)
        else:
            merged.append([start, stop])
    return np.asarray(merged, dtype=float)


def span_hit(spans, moment):
    if spans.size == 0:
        return 0
    idx = int(np.searchsorted(spans[:, 0], moment, side="right")) - 1
    if idx < 0:
        return 0
    return int(moment < spans[idx, 1])


def build_cache(by_sheet, shifted=None):
    """Same rows as trains_for. Cue windows are merged half-open spans."""
    cache = {}
    for sheet, rows in by_sheet.items():
        times = []
        lines = []
        imm, delay, pool, mid, late = [], [], [], [], []
        onset_spans = []
        end_spans = []
        for row in rows:
            if row.unknown or not row.cov_ok:
                continue
            clicks = tuple(shifted.get((sheet, row.line), row.clicks) if shifted else row.clicks)
            for value in clicks:
                times.append(float(value))
                lines.append(row.line)
            if row.focal != 0 or not clicks:
                continue
            ordered = tuple(sorted(float(value) for value in clicks))
            end = ordered[-1]
            imm.append((end, end + 0.25))
            delay.append((end + 0.25, end + 2.0))
            pool.append((end, end + 2.0))
            mid.append((end + 0.25, end + 1.0))
            late.append((end + 1.0, end + 2.0))
            onset_spans.append((ordered[0] + 0.25, ordered[0] + 2.25))
            for index, click in enumerate(ordered):
                nxt = ordered[index + 1] if index + 1 < len(ordered) else click + 2.0
                start = click + 0.25
                stop = min(click + 2.0, nxt)
                # Information time c = t - 0.25 lies in [click+0.25, stop).
                # Convert to absolute t = c + 0.25.
                if start < stop:
                    end_spans.append((start + 0.25, stop + 0.25))
        if times:
            order = np.argsort(np.asarray(times), kind="mergesort")
            time_arr = np.asarray(times, dtype=float)[order]
            line_arr = np.asarray(lines, dtype=int)[order]
        else:
            time_arr = np.zeros(0, dtype=float)
            line_arr = np.zeros(0, dtype=int)
        cache[sheet] = {
            "times": time_arr,
            "lines": line_arr,
            "imm": merge_spans(imm),
            "delay": merge_spans(delay),
            "pool": merge_spans(pool),
            "mid": merge_spans(mid),
            "late": merge_spans(late),
            "onset": merge_spans(onset_spans),
            "ending": merge_spans(end_spans),
        }
    return cache


def fast_cue(interval, elapsed, name, cache):
    moment = interval.origin_end + elapsed
    return span_hit(cache[interval.sheet][name], moment)


def fast_activity(interval, elapsed, cache):
    info = interval.origin_end + elapsed - 0.25
    if info - 2.0 < interval.cluster_start - 1e-9:
        return None
    sheet = cache[interval.sheet]
    lo = int(np.searchsorted(sheet["times"], info - 2.0, side="right"))
    hi = int(np.searchsorted(sheet["times"], info, side="right"))
    if hi <= lo:
        return 0
    return int(np.any(sheet["lines"][lo:hi] != interval.line))


def audit_cache(pack):
    cache = build_cache(pack["by_sheet"])
    checked = 0
    for interval in pack["intervals"]:
        if not interval.event:
            continue
        elapsed = interval.event_elapsed
        for name in ("imm", "delay", "pool", "mid", "late", "onset", "ending"):
            slow = cue_value(interval, elapsed, name, pack["by_sheet"], None)
            fast = fast_cue(interval, elapsed, name, cache)
            if slow != fast:
                raise SystemExit(f"cue mismatch {name}")
        if activity_of(interval, elapsed, pack["by_sheet"], None) != fast_activity(interval, elapsed, cache):
            raise SystemExit("activity mismatch")
        checked += 1
    if checked < 10:
        raise SystemExit("cache audit saw too few events")
    return checked


def evaluate(pack, name, mode, median, cache, dates=None, drop_sheets=(), with_cox=False):
    by_tag = defaultdict(list)
    for interval in pack["intervals"]:
        if interval.sheet in drop_sheets:
            continue
        by_tag[interval.tag].append(interval)
    pairs = []
    risk_lists = []
    event_z = []
    abstain = Counter()
    for interval in pack["intervals"]:
        if not interval.event or interval.sheet in drop_sheets:
            continue
        if dates is not None and interval.date not in dates:
            continue
        elapsed = interval.event_elapsed
        observed = fast_cue(interval, elapsed, name, cache)
        event_bin = prior_bin(interval, median)
        event_activity = fast_activity(interval, elapsed, cache)
        if mode == "restricted":
            if event_bin is None:
                abstain["prior"] += 1
                continue
            if event_activity is None:
                abstain["coverage"] += 1
                continue
        values = []
        for other in by_tag[interval.tag]:
            if other.length + 1e-12 < elapsed:
                continue
            if mode == "cluster" and (other.sheet != interval.sheet or other.cluster != interval.cluster):
                continue
            if mode == "restricted":
                if prior_bin(other, median) != event_bin:
                    continue
                if fast_activity(other, elapsed, cache) != event_activity:
                    continue
            values.append(fast_cue(other, elapsed, name, cache))
        if mode == "restricted" and len(values) < 2:
            abstain["singleton"] += 1
            continue
        if not values:
            abstain["empty"] += 1
            continue
        pairs.append((float(observed), float(np.mean(values))))
        if with_cox:
            event_z.append(float(observed))
            risk_lists.append(values)
    result = summarize(pairs)
    result["abstain"] = dict(abstain)
    result["cox"] = cox_one(event_z, risk_lists) if with_cox and event_z else None
    return result


def dominant_share(pack, drop_sheets=()):
    counts = Counter()
    cue_sheet = Counter()
    for interval in pack["intervals"]:
        if not interval.event or interval.sheet in drop_sheets:
            continue
        counts[interval.tag] += 1
    if not counts:
        return {"events": 0, "dominant_fraction": None}
    tag, events = counts.most_common(1)[0]
    return {
        "events": int(sum(counts.values())),
        "tags": len(counts),
        "dominant_events": int(events),
        "dominant_fraction": events / sum(counts.values()),
    }


def rotate_ratios(pack, median, cache):
    """Descriptive null for the confirmation arrow. One seeded generator."""
    generator = random.Random(20261221)
    sheets = sorted(pack["by_sheet"])
    cluster_ids = sorted(pack["bounds"])
    observed_imm = evaluate(pack, "imm", "tag", median, cache)
    observed_delay = evaluate(pack, "delay", "tag", median, cache)
    imm_tail = 0
    delay_tail = 0
    defined = 0
    for _ in range(ROTATIONS):
        shifted = {}
        for sheet, cluster in cluster_ids:
            if sheet not in sheets:
                continue
            start, end = pack["bounds"][(sheet, cluster)]
            width = end - start
            if width <= 1e-12:
                continue
            offset = generator.randrange(1_000_000) / 1_000_000 * width
            for row in pack["by_sheet"][sheet]:
                if row.cluster != cluster or row.focal != 0 or row.unknown or not row.cov_ok:
                    continue
                moved = tuple(click + offset for click in row.clicks)
                if moved[0] >= end:
                    moved = tuple(click - width for click in moved)
                shifted[(sheet, row.line)] = moved
        rotated = build_cache(pack["by_sheet"], shifted)
        imm = evaluate(pack, "imm", "tag", median, rotated)
        delay = evaluate(pack, "delay", "tag", median, rotated)
        if imm["ratio"] is None or delay["ratio"] is None:
            continue
        defined += 1
        if observed_imm["ratio"] is not None and imm["ratio"] >= observed_imm["ratio"]:
            imm_tail += 1
        if observed_delay["ratio"] is not None and delay["ratio"] <= observed_delay["ratio"]:
            delay_tail += 1
        guard_memory()
    return {
        "defined": defined,
        "immediate_p_high": None if not defined else (1 + imm_tail) / (defined + 1),
        "delayed_p_low": None if not defined else (1 + delay_tail) / (defined + 1),
    }


def pack_summary(pack, median, drop_sheets=(), with_rotation=False, with_cox=False):
    cache = build_cache(pack["by_sheet"])
    names = ("imm", "delay", "pool", "mid", "late", "onset", "ending")
    out = {
        "sample": {key: int(pack["reasons"][key]) for key in pack["reasons"]},
        "flagged_rows": pack["flagged_rows"],
        "screened_rows": pack["screened_rows"],
        "dominant": dominant_share(pack, drop_sheets),
        "tag": {},
        "cluster": {},
        "restricted": {},
    }
    for name in names:
        cox = with_cox and name in {"imm", "delay", "pool"}
        out["tag"][name] = evaluate(
            pack, name, "tag", median, cache, drop_sheets=drop_sheets, with_cox=cox
        )
        out["cluster"][name] = evaluate(pack, name, "cluster", median, cache, drop_sheets=drop_sheets)
    for name in ("onset", "ending", "pool", "imm"):
        out["restricted"][name] = evaluate(
            pack, name, "restricted", median, cache, drop_sheets=drop_sheets
        )
    dates = sorted({interval.date for interval in pack["intervals"] if interval.sheet not in drop_sheets})
    out["by_date"] = {}
    for date in dates:
        out["by_date"][date] = {
            "imm": evaluate(pack, "imm", "tag", median, cache, dates={date}, drop_sheets=drop_sheets),
            "delay": evaluate(pack, "delay", "tag", median, cache, dates={date}, drop_sheets=drop_sheets),
            "ending": evaluate(
                pack, "ending", "restricted", median, cache, dates={date}, drop_sheets=drop_sheets
            ),
            "onset": evaluate(
                pack, "onset", "restricted", median, cache, dates={date}, drop_sheets=drop_sheets
            ),
        }
    if with_rotation:
        out["rotation"] = rotate_ratios(pack, median, cache)
    return out


def clean(value):
    if isinstance(value, dict):
        return {key: clean(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(item) for item in value]
    if isinstance(value, (np.floating, float)):
        number = float(value)
        return number if np.isfinite(number) else None
    if isinstance(value, (np.integer, int)) and not isinstance(value, bool):
        return int(value)
    return value


def median_prior(intervals):
    gaps = [interval.prev_gap for interval in intervals if interval.prev_gap is not None]
    if not gaps:
        raise SystemExit("no prior gaps on the exposed sample")
    return float(np.median(np.asarray(gaps, dtype=float))), len(gaps)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--s01", required=True)
    parser.add_argument("--s88a", required=True)
    parser.add_argument("--s04", required=True)
    parser.add_argument("--screen", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--freeze", default=str(Path(__file__).with_name("FREEZE.md")))
    parser.add_argument("--sample-only", action="store_true")
    args = parser.parse_args()
    if not __debug__ or Path(args.out).exists():
        raise ValueError("Enable assertions and choose a new output")
    if sha256_file(args.freeze) != "9125b0aa121272ef2194261eead7aa8cc3511c92529749598b79ee1e0c06eb94":
        raise ValueError("Plan digest mismatch")
    from test_rule import check_inputs
    check_inputs(args)

    calibration = run_calibration()
    if not calibration["pass"]:
        Path(args.out).write_text(json.dumps({"calibration": clean(calibration)}, indent=2) + "\n")
        print("calibration fail")
        return 2

    dates, conflicts = load_dates(args.s01)
    exposed_rows, missing_dates = load_s19a(args.s88a, dates)
    exposed = prepare(exposed_rows)
    median, prior_n = median_prior(exposed["intervals"])
    may_rows, may_files = load_xls_dir(args.s04, SCREEN_NAMES)
    screen_rows, screen_files = load_xls_dir(args.screen, set(screen_files_all(args.screen)))
    for row in screen_rows:
        row.case_sheet = False
    # Screen files are duplicate partners only.
    may = prepare(may_rows + screen_rows)
    guard_memory()

    payload = {
        "freeze_sha256": sha256_file(args.freeze),
        "calibration_pass": True,
        "prior_median_s": median,
        "prior_gaps": prior_n,
        "s01_date_conflicts": conflicts,
        "s88a_rows_without_date": missing_dates,
        "may_files": len(may_files),
        "screen_files": len(screen_files),
        "input_sha256": {
            "s01": sha256_file(args.s01),
            "s88a": sha256_file(args.s88a),
            "s04": combined_hash(sorted(Path(args.s04).glob("*.xls"))),
            "screen": combined_hash(sorted(Path(args.screen).glob("*.xls"))),
        },
        "exposed_sample": {key: int(exposed["reasons"][key]) for key in sorted(exposed["reasons"])},
        "may_sample": {key: int(may["reasons"][key]) for key in sorted(may["reasons"])},
        "may_flagged_rows": may["flagged_rows"],
        "may_screened_rows": may["screened_rows"],
        "rss_under_900mib": guard_memory() < 900 * 1024,
    }
    if args.sample_only:
        Path(args.out).write_text(json.dumps(clean(payload), indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print("sample", json.dumps(payload["may_sample"]), "flagged", may["flagged_rows"])
        print("exposed", json.dumps(payload["exposed_sample"]))
        return 0

    payload["cache_audit_events"] = {"may": audit_cache(may), "exposed": audit_cache(exposed)}
    payload["exposed"] = pack_summary(exposed, median, with_rotation=False)
    payload["may"] = pack_summary(may, median, with_rotation=True, with_cox=True)
    payload["may_without_uncertain"] = pack_summary(may, median, drop_sheets=UNCERTAIN, with_rotation=False)
    arrow = payload["may"]["tag"]
    restricted = payload["may"]["restricted"]
    payload["decision"] = decide(arrow["imm"], arrow["delay"], restricted["ending"], restricted["onset"])
    payload["rss_under_900mib"] = guard_memory() < 900 * 1024
    Path(args.out).write_text(json.dumps(clean(payload), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("decision", json.dumps(payload["decision"]))
    print(
        "may imm",
        round(arrow["imm"]["O"], 2),
        round(arrow["imm"]["E"], 2),
        arrow["imm"]["ratio"],
        "delay",
        round(arrow["delay"]["O"], 2),
        round(arrow["delay"]["E"], 2),
        arrow["delay"]["ratio"],
    )
    print(
        "restricted ending",
        restricted["ending"]["ratio"],
        "onset",
        restricted["onset"]["ratio"],
    )
    return 0


def screen_files_all(directory):
    return {path.name for path in Path(directory).glob("*.xls")}


def combined_hash(paths):
    digest = hashlib.sha256()
    for path in paths:
        digest.update(path.name.encode("utf-8"))
        digest.update(sha256_file(path).encode("ascii"))
    return digest.hexdigest()


if __name__ == "__main__":
    sys.exit(main())
