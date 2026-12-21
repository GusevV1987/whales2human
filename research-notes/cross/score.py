#!/usr/bin/env python3
"""Score the two frozen cross-channel ordering tests from saved ledgers.

Python 3.12 standard library only. Does not read audio. Rebuilds eligibility
from history marks, then scores field and calibration ledgers. First-plan
files are the JSON printed by order.py.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median
import json
import sys

MS = 96  # samples per millisecond on the 96 kHz analysis grid
OLD = 96000
COHORTS = ("cces", "pascal", "other-date", "seen-date")
NONZERO = ("-5", "-1", "1", "5", "25")
SEP_KEYS = ("keep", "indep", "median", "zero", "half")
B_KEYS = ("keep", "last", "median", "a_median")


def load_jsonl(path):
    rows = []
    with Path(path).open() as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def times(marks, channel):
    if channel == 0:
        return [mark[0] for mark in marks]
    return [mark[0] + mark[1] for mark in marks]


def gaps(samples):
    return [samples[i] - samples[i - 1] for i in range(1, len(samples))]


def reason(a_times, b_times):
    """Eligibility on the 96 kHz grid. Same cuts as prefixes.py."""
    last_a, last_b = a_times[-1], b_times[-1]
    lead = last_b - last_a
    pred_a = 2 * last_a - a_times[-2]
    pred_b = 2 * last_b - b_times[-2]
    if not 20 * MS <= lead <= 120 * MS:
        return "lead"
    if min(pred_a, pred_b) <= last_b + 20 * MS:
        return "elapsed"
    if abs(pred_b - pred_a) > 25 * MS:
        return "apart"
    if abs(pred_b - pred_a - lead) < 10 * MS:
        return "similar"
    return "eligible"


def forecasts(marks_a, marks_b, channel):
    a = times(marks_a, channel)
    b = times(marks_b, channel)
    ga, gb = gaps(a), gaps(b)
    keep = b[-1] - a[-1]
    indep = keep + gb[-1] - ga[-1]
    med = keep + median(gb[-3:]) - median(ga[-3:])
    return dict(
        keep=keep / MS,
        indep=indep / MS,
        median=med / MS,
        zero=0.0,
        half=(keep + indep) / (2 * MS),
        a_last=ga[-1] / MS,
        b_last=gb[-1] / MS,
        a_median=median(ga[-3:]) / MS,
        b_median=median(gb[-3:]) / MS,
        b_anchor=b[-1],
        lead_ms=keep / MS,
    )


def observed_sep_ms(path_a, path_b, hz, channel):
    if channel == 0:
        delta = path_b["t"] - path_a["t"]
    elif channel == 1:
        delta = (path_b["t"] + path_b["lag"]) - (path_a["t"] + path_a["lag"])
    else:
        delta = (path_b["t"] + path_b["high"]) - (path_a["t"] + path_a["high"])
    return delta * 1000 / hz


def b_gap_ms(path_b, b_anchor, hz, channel):
    arrival = path_b["t"] if channel == 0 else path_b["t"] + path_b["lag"]
    anchor_native = b_anchor * hz / OLD
    return (arrival - anchor_native) * 1000 / hz


def order_flip(old_lead_ms, observed_ms):
    """True when the signed B-minus-A order reversed. Not an animal label."""
    if old_lead_ms == 0 or observed_ms == 0:
        return False
    return (old_lead_ms > 0) != (observed_ms > 0)


def abs_err(observed, predicted):
    return abs(observed - predicted)


def equal_date(rows, key):
    by_date = defaultdict(list)
    for row in rows:
        by_date[row["date"]].append(row[key])
    if not by_date:
        return None
    return mean(mean(vals) for vals in by_date.values())


def support_ok(rows):
    by_date = Counter(row["date"] for row in rows)
    return len(rows) >= 20 and len(by_date) >= 4 and all(count >= 3 for count in by_date.values())


def recall_ok(block):
    issued = block.get("issued", 0)
    hit = block.get("hit", 0)
    return issued > 0 and hit / issued >= 0.8


def calibration_gate(signal, shifted_status):
    fails = []
    for gap in NONZERO:
        if not recall_ok(signal.get(gap, {})):
            block = signal.get(gap, {})
            fails.append("recall %s ms %s/%s" % (gap, block.get("hit", 0), block.get("issued", 0)))
    copy_acc = signal.get("copy_a", {}).get("accepted", 0) + signal.get("copy_b", {}).get("accepted", 0)
    if copy_acc:
        fails.append("same-family accepted %s" % copy_acc)
    if shifted_status == "accepted":
        fails.append("displaced channel accepted")
    return fails


def load_history(folder):
    folder = Path(folder)
    history = {}
    summary = {}
    for cohort in COHORTS:
        path = folder / ("%s.jsonl" % cohort)
        if not path.exists():
            raise FileNotFoundError(path)
        rows = load_jsonl(path)
        counts = Counter()
        issued = []
        clock_fail = 0
        ok = 0
        dates = set()
        for row in rows:
            dates.add(row["date"])
            if row["date"] == "2018-08-10":
                raise ValueError("10 August file present in %s" % cohort)
            if row.get("ok"):
                ok += 1
            else:
                clock_fail += 1
            counts.update(row.get("counts") or {})
            for query in row.get("issued") or []:
                a = [mark[0] for mark in query["a"]]
                b = [mark[0] for mark in query["b"]]
                why = reason(a, b)
                if why != "eligible":
                    raise ValueError("issued query is not eligible: %s" % why)
                if query["issue"] != b[-1] + 20 * MS:
                    raise ValueError("issue is not B4 plus 20 ms")
                if len(query["a"]) != 5 or len(query["b"]) != 4:
                    raise ValueError("query mark counts")
                issued.append(
                    dict(
                        study=cohort,
                        name=row["name"],
                        date=row["date"],
                        hz=row["hz"],
                        q=query,
                    )
                )
        history[cohort] = dict(
            files=len(rows),
            ok=ok,
            clock_fail=clock_fail,
            dates=len(dates),
            counts=dict(counts),
            issued=issued,
        )
        summary[cohort] = history[cohort]
    return history, summary


def index_queries(history):
    index = {}
    for cohort, block in history.items():
        for item in block["issued"]:
            key = (item["study"], item["name"], item["q"]["issue"])
            if key in index:
                raise ValueError("duplicate issued query")
            index[key] = item
    return index


def match_ledger(rows, index, label):
    if len(rows) != len(index):
        raise ValueError("%s rows %s != issued %s" % (label, len(rows), len(index)))
    matched = []
    seen = set()
    for row in rows:
        key = (row["study"], row["name"], row["q"]["issue"])
        if key not in index:
            raise ValueError("%s query not in history" % label)
        if key in seen:
            raise ValueError("%s duplicate" % label)
        if row["q"] != index[key]["q"]:
            raise ValueError("%s query differs from history" % label)
        seen.add(key)
        matched.append(row)
    return matched


def score_pair(field_row, peak="best"):
    query = field_row["q"]
    hz = field_row["hz"]
    primary = field_row["signal"]["primary"]
    status = primary["status"]
    out = dict(
        study=field_row["study"],
        date=field_row["date"],
        name=field_row["name"],
        issue=query["issue"],
        status=status,
        shifted=field_row["signal"]["shifted"]["status"],
        hz=hz,
    )
    for channel in (0, 1):
        fc = forecasts(query["a"], query["b"], channel)
        for key, value in fc.items():
            out["ch%s_%s" % (channel, key)] = value
    if status != "accepted":
        out["resolved"] = False
        return out
    paths = primary["paths"]
    pick_a = paths["a"][peak]
    pick_b = paths["b"][peak]
    clip = bool(pick_a.get("clip") or pick_b.get("clip"))
    out["clip"] = clip
    out["first_diff"] = (
        paths["a"]["first"]["t"] != paths["a"]["best"]["t"]
        or paths["b"]["first"]["t"] != paths["b"]["best"]["t"]
    )
    out["earlier"] = (paths["a"].get("earlier", 0), paths["b"].get("earlier", 0))
    if clip:
        out["resolved"] = False
        out["status"] = "clipped"
        return out
    obs0 = observed_sep_ms(pick_a, pick_b, hz, 0)
    obs1 = observed_sep_ms(pick_a, pick_b, hz, 1)
    obs1h = observed_sep_ms(pick_a, pick_b, hz, "high")
    out["obs0"] = obs0
    out["obs1"] = obs1
    out["obs1h"] = obs1h
    out["flip0"] = order_flip(out["ch0_lead_ms"], obs0)
    out["flip1"] = order_flip(out["ch1_lead_ms"], obs1)
    out["resolved"] = True
    for key in SEP_KEYS:
        out["err0_%s" % key] = abs_err(obs0, out["ch0_%s" % key])
        out["err1_%s" % key] = abs_err(obs1, out["ch1_%s" % key])
    b0 = b_gap_ms(pick_b, out["ch0_b_anchor"], hz, 0)
    b1 = b_gap_ms(pick_b, out["ch1_b_anchor"], hz, 1)
    out["b_obs0"] = b0
    out["b_obs1"] = b1
    out["berr0_keep"] = abs_err(b0, out["ch0_a_last"])
    out["berr0_last"] = abs_err(b0, out["ch0_b_last"])
    out["berr0_median"] = abs_err(b0, out["ch0_b_median"])
    out["berr0_a_median"] = abs_err(b0, out["ch0_a_median"])
    out["berr1_keep"] = abs_err(b1, out["ch1_a_last"])
    out["berr1_last"] = abs_err(b1, out["ch1_b_last"])
    out["berr1_median"] = abs_err(b1, out["ch1_b_median"])
    out["berr1_a_median"] = abs_err(b1, out["ch1_a_median"])
    return out


def worst_unresolved(row):
    """Count an unresolved pair as strongly against preservation as the two guesses allow."""
    scored = dict(row)
    gap = abs(row["ch0_keep"] - row["ch0_indep"])
    scored["err0_keep"] = gap
    scored["err0_indep"] = 0.0
    scored["err0_median"] = abs(row["ch0_median"] - row["ch0_indep"])
    scored["err0_zero"] = abs(row["ch0_indep"])
    scored["err0_half"] = abs(row["ch0_half"] - row["ch0_indep"])
    scored["err1_keep"] = abs(row["ch1_keep"] - row["ch1_indep"])
    scored["err1_indep"] = 0.0
    scored["resolved"] = True
    scored["bound"] = True
    return scored


def preservation_beats(rows, channel, margin=1.0):
    keep = equal_date(rows, "err%s_keep" % channel)
    if keep is None:
        return False, {}
    rivals = {}
    ok = True
    for key in ("indep", "median", "zero", "half"):
        rival = equal_date(rows, "err%s_%s" % (channel, key))
        rivals[key] = rival
        if rival is None or keep + margin > rival:
            ok = False
    return ok, dict(keep=keep, **rivals)


def b_beats(rows, channel, margin=1.0):
    keep = equal_date(rows, "berr%s_keep" % channel)
    if keep is None:
        return False, {}
    rivals = {}
    ok = True
    for key in ("last", "median", "a_median"):
        rival = equal_date(rows, "berr%s_%s" % (channel, key))
        rivals[key] = rival
        if rival is None or keep + margin > rival:
            ok = False
    return ok, dict(keep=keep, **rivals)


def score_first(calibration, resolution):
    recovered = calibration["n"]
    latest = calibration["latest"]
    sims = calibration["simulations"]
    cross = sims["cross"]
    false_rev = {name: sims[name]["opposite"] for name in ("8ms", "same12", "same14")}
    gate = (
        recovered >= 13
        and latest
        and cross["opposite"] >= 58
        and all(value == 0 for value in false_rev.values())
    )
    first = resolution["first"]
    predicted = resolution["header"]
    both = first.get("both")
    order = first.get("order")
    time_ok = first.get("time_ok")
    errors = first.get("errors_ms") or {}
    hit = bool(
        both
        and order
        and first.get("consistent")
        and time_ok
        and first.get("upper_ms", 0) >= 0.5
        and first.get("lower_ms", 0) <= -0.5
    )
    reject = bool(both and (not order or time_ok is False))
    if hit:
        verdict = "hit"
    elif reject:
        verdict = "rejected"
    else:
        verdict = "inconclusive"
    return dict(
        recovered=recovered,
        n_prior=len(calibration["before"]),
        latest=latest,
        cross_opposite=cross["opposite"],
        cross_trials=cross["trials"],
        false_reversals=false_rev,
        gate=gate and calibration.get("pass_gate", gate),
        predicted=predicted,
        both=both,
        order=order,
        consistent=first.get("consistent"),
        time_ok=time_ok,
        errors_ms=errors,
        upper_ms=first.get("upper_ms"),
        lower_ms=first.get("lower_ms"),
        lower_high_ms=first.get("lower_high_ms"),
        selected=first.get("selected"),
        hit=hit,
        verdict=verdict,
    )


def fmt(value, digits=3):
    if value is None:
        return "—"
    return ("%." + str(digits) + "f") % value


def run_score(history_dir, field_path, calibration_path, first_cal, first_res):
    history, summary = load_history(history_dir)
    index = index_queries(history)
    field = match_ledger(load_jsonl(field_path), index, "field")
    calibration = match_ledger(load_jsonl(calibration_path), index, "calibration")
    scored = [score_pair(row, "best") for row in field]
    earliest = [score_pair(row, "first") for row in field]
    cal_rows = []
    for field_row, cal_row in zip(field, calibration):
        fails = calibration_gate(cal_row["signal"], field_row["signal"]["shifted"]["status"])
        cal_rows.append(
            dict(
                study=field_row["study"],
                date=field_row["date"],
                name=field_row["name"],
                issue=field_row["q"]["issue"],
                fails=fails,
                zero=cal_row["signal"].get("0", {}),
            )
        )
    report = dict(history=summary, cases=scored, earliest=earliest, calibration=cal_rows)
    if first_cal and first_res:
        report["first"] = score_first(
            json.loads(Path(first_cal).read_text()),
            json.loads(Path(first_res).read_text()),
        )
    return report


def print_report(report):
    print("HISTORY")
    for cohort in COHORTS:
        block = report["history"][cohort]
        print(
            cohort,
            "files",
            block["files"],
            "clock_ok",
            block["ok"],
            "clock_fail",
            block["clock_fail"],
            "dates",
            block["dates"],
            "counts",
            block["counts"],
            "issued",
            len(block["issued"]),
        )
    print("STATUS", dict(Counter((row["study"], row["status"]) for row in report["cases"])))
    print("SHIFTED", dict(Counter((row["study"], row["shifted"]) for row in report["cases"])))
    print(
        "CALIBRATION_FAILS",
        sum(1 for row in report["calibration"] if row["fails"]),
        "of",
        len(report["calibration"]),
    )
    for cohort in COHORTS:
        resolved = [row for row in report["cases"] if row["study"] == cohort and row.get("resolved")]
        print(
            "COHORT",
            cohort,
            "resolved",
            len(resolved),
            "dates",
            sorted(set(row["date"] for row in resolved)),
            "support",
            support_ok(resolved),
        )
        if not resolved:
            continue
        for channel in ("0", "1"):
            ok, rivals = preservation_beats(resolved, channel)
            print("  sep_ch%s" % channel, {k: fmt(v) for k, v in rivals.items()}, "keep_beats", ok)
            bok, brivals = b_beats(resolved, channel)
            print("  B_ch%s" % channel, {k: fmt(v) for k, v in brivals.items()}, "keep_beats", bok)
        print("  flips", sum(1 for row in resolved if row["flip0"] or row["flip1"]))
        print("  first_diff", sum(1 for row in resolved if row["first_diff"]))
        dates = sorted(set(row["date"] for row in resolved))
        for drop in dates:
            kept = [row for row in resolved if row["date"] != drop]
            print(
                "  drop",
                drop,
                "keep",
                fmt(equal_date(kept, "err0_keep")),
                "indep",
                fmt(equal_date(kept, "err0_indep")),
            )
        seen = set()
        chrono = []
        for row in resolved:
            if row["name"] in seen:
                continue
            seen.add(row["name"])
            chrono.append(row)
        print(
            "  chrono_first_file",
            len(chrono),
            "keep",
            fmt(equal_date(chrono, "err0_keep")),
            "indep",
            fmt(equal_date(chrono, "err0_indep")),
        )
        early = [row for row in report["earliest"] if row["study"] == cohort and row.get("resolved")]
        if early:
            print(
                "  earliest_peak keep",
                fmt(equal_date(early, "err0_keep")),
                "indep",
                fmt(equal_date(early, "err0_indep")),
            )
        unresolved = [
            worst_unresolved(row)
            for row in report["cases"]
            if row["study"] == cohort and not row.get("resolved")
        ]
        if unresolved:
            bound = resolved + unresolved
            print(
                "  unresolved_bound keep",
                fmt(equal_date(bound, "err0_keep")),
                "indep",
                fmt(equal_date(bound, "err0_indep")),
            )
    print("CASES")
    for row in report["cases"]:
        line = [
            row["study"],
            row["date"],
            row["name"],
            str(row["issue"]),
            row["status"],
        ]
        if row.get("resolved"):
            line += [
                "obs0",
                fmt(row["obs0"]),
                "keep",
                fmt(row["ch0_keep"]),
                "indep",
                fmt(row["ch0_indep"]),
                "err_keep",
                fmt(row["err0_keep"]),
                "err_indep",
                fmt(row["err0_indep"]),
                "flip",
                str(row["flip0"]),
            ]
        print(" ".join(line))
    if "first" in report:
        first = report["first"]
        print(
            "FIRST",
            first["verdict"],
            "gate",
            first["gate"],
            "recovered",
            "%s/%s" % (first["recovered"], first["n_prior"]),
            "cross",
            "%s/%s" % (first["cross_opposite"], first["cross_trials"]),
            "order",
            first["order"],
            "time_ok",
            first["time_ok"],
            "upper_ms",
            fmt(first["upper_ms"]),
            "lower_ms",
            fmt(first["lower_ms"]),
            "err12",
            fmt(first["errors_ms"].get("12")),
            "err14",
            fmt(first["errors_ms"].get("14")),
        )


def self_test():
    def tag(prev_gap, other_gap, lead):
        return reason([-prev_gap, 0], [lead - other_gap, lead])

    assert tag(600 * MS, 560 * MS, 20 * MS) == "eligible"
    assert tag(600 * MS, 560 * MS, 20 * MS - 1) == "lead"
    assert tag(600 * MS, 505 * MS, 120 * MS) == "eligible"
    assert tag(600 * MS, 505 * MS + 1, 120 * MS) == "apart"
    assert tag(600 * MS, 591 * MS, 20 * MS) == "similar"
    assert tag(600 * MS, 590 * MS, 20 * MS) == "eligible"
    assert tag(140 * MS, 50 * MS, 120 * MS) == "elapsed"

    # Eligible toy: A last at 1850 ms, B last at 1910 ms, lead 60 ms.
    marks_a = [
        [0, -200, -1],
        [50 * MS, -200, -1],
        [650 * MS, -200, -1],
        [1250 * MS, -200, -1],
        [1850 * MS, -200, -1],
    ]
    marks_b = [
        [190 * MS, -400, -1],
        [790 * MS, -400, -1],
        [1350 * MS, -400, -1],
        [1910 * MS, -400, -1],
    ]
    assert reason(times(marks_a, 0), times(marks_b, 0)) == "eligible"
    fc = forecasts(marks_a, marks_b, 0)
    assert abs(fc["keep"] - 60) < 1e-9
    assert abs(fc["indep"] - (60 + 560 - 600)) < 1e-9
    assert order_flip(60, 55) is False
    assert order_flip(60, -12) is True
    assert order_flip(60, 0) is False

    # Channel 1 uses each mark's own lag; a lag change is not an animal.
    fc1 = forecasts(marks_a, marks_b, 1)
    assert abs(fc1["keep"] - (60 + (-400 + 200) / MS)) < 1e-9

    rows = [
        dict(date="d1", err0_keep=2.0, err0_indep=5.0, err0_median=5.0, err0_zero=5.0, err0_half=5.0),
        dict(date="d1", err0_keep=4.0, err0_indep=5.0, err0_median=5.0, err0_zero=5.0, err0_half=5.0),
        dict(date="d2", err0_keep=3.0, err0_indep=6.0, err0_median=6.0, err0_zero=6.0, err0_half=6.0),
    ]
    ok, rivals = preservation_beats(rows, "0")
    assert ok and abs(rivals["keep"] - 3.0) < 1e-9
    rows[0]["err0_keep"] = 10
    ok, _ = preservation_beats(rows, "0")
    assert not ok
    assert support_ok([dict(date="a")] * 20) is False
    support_rows = []
    for date in ("a", "b", "c", "d"):
        support_rows.extend(dict(date=date) for _ in range(5))
    assert support_ok(support_rows)
    assert not support_ok(support_rows[:19])

    first = score_first(
        dict(
            n=15,
            latest=True,
            before=[None] * 17,
            pass_gate=True,
            simulations=dict(
                cross=dict(opposite=65, trials=72),
                **{"8ms": dict(opposite=0), "same12": dict(opposite=0), "same14": dict(opposite=0)},
            ),
        ),
        dict(
            header={"12": 1, "14": 2},
            first=dict(
                both=True,
                order=False,
                consistent=True,
                time_ok=False,
                upper_ms=25.6,
                lower_ms=22.7,
                lower_high_ms=22.7,
                errors_ms={"12": -20.8, "14": 3.6},
                selected={},
            ),
        ),
    )
    assert first["verdict"] == "rejected" and first["gate"]
    print("SELF_TEST_OK")


def main(argv=None):
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--history", type=Path)
    parser.add_argument("--field", type=Path)
    parser.add_argument("--calibration", type=Path)
    parser.add_argument("--first-calibration", type=Path)
    parser.add_argument("--first-resolution", type=Path)
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args(argv)
    if args.test:
        self_test()
        if not args.history:
            return 0
    if not (args.history and args.field and args.calibration):
        parser.error("scoring needs --history, --field and --calibration")
    report = run_score(
        args.history,
        args.field,
        args.calibration,
        args.first_calibration,
        args.first_resolution,
    )
    print_report(report)
    print("SCORE_COMPLETE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
