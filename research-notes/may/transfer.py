"""Transfer the reviewed lagged-ending models to May 2018 with no 2018 fit."""

from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from math import log1p
from pathlib import Path
import json
import sys

import numpy as np
import xlrd

HERE = Path(__file__).resolve().parent
COMPARE_SHA = "2cadd42aa7918e6e330716fa3439a3e9dec3e79f7baba0449526b1798f797004"
PLAN_SHA = "ed9a055f418fd2437682c59122c55196cd38a9dfe1e3c52114d02576d0210819"
S04_HASHES = {
    "sw140a_Coda_15.xls": "15784ddca7b91745fc18204481eb48410d364f66e43b768788277e747941fc4d",
    "sw140a_Coda_16.xls": "2706d776de13d96da97ee740bcd3835fe5beb38d862cb53ce70e3f7814e99c09",
    "sw140a_Coda_2.xls": "6f1d46f0f1c9fdb0e351cfe2397b695cb4eef59f841145fb0ec354fbd24a9ae0",
    "sw140a_Coda_3.xls": "33da37776372256681f604c07197713effae2187f12f1e7aa7e27669531f08c0",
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
    "sw143a_Coda_1.xls": "b33de8a882c1676fdfd52422abcb0bf4dee08293e42806aa3c205ee3e6043ae3",
    "sw143a_Coda_2.xls": "40c31b7ea8861c0380782aff18b457d0c8d36804085c73bc64be97ddd9f31ec6",
    "sw143a_Coda_3.xls": "77c141dbb3587a5c688997f8d80420a5bec83d62d8b91107b55234b635c8badb",
    "sw143a_Coda_4.xls": "718bc0f670728dedad385c03e156b3ee665deb4596c8f8dcb494ce5d26bd328e",
    "sw143a_Coda_5.xls": "c0f11e38cabe3a80a0cc4d79b4f3b251201a2190f2d0f14026781e87b70087d6",
    "sw143a_Coda_6.xls": "b53b65ebefc59aa2aef8a3d751fe143090e1ce641b611dc8266601303eda35b8",
    "sw143a_Coda_7.xls": "5adf065b6c90102085e2688296f3b35149ba02d08aed77c92e11885da012e4f2",
    "sw143a_Coda_8.xls": "db693ab7ae36c3b1f634ae1a51ef20765f83a66f473e227c8de7f9bd56a7b7ff",
    "sw143a_Coda_9.xls": "8cc3a8962a9965972e1c660634d9cee756c696486c0295804a030c5923f5e85e",
}
VIEW_HASHES = {
    "sw140b_Coda_19.xls": "899236241eaf8ebbba5df1648f170f94a2526aa5f1d841ba1b4874f18fd08aa6",
    "sw140b_Coda_21.xls": "c46ecc57ed14c8db3d431ca5daae0f24ffbe02e5961b6ce598ac75f64a693905",
    "sw140b_Coda_26.xls": "a72d80f5bac98c06c2448113b9089054c76db4dd2186da975b06e4679fd272ea",
}
LAUNCH = {
    "sw140a": (2, 3, 15, 16),
    "sw140b": (7, 8, 11, 12, 13, 14, 25, 27, 28, 30, 31, 33, 36, 38),
    "sw143a": tuple(range(1, 10)),
}
VIEWS = (19, 21, 26)
DISPUTED = {"sw140b_Coda_27", "sw143a_Coda_8"}
DATES = {"sw140a": "2018-05-20", "sw140b": "2018-05-20", "sw143a": "2018-05-23"}
MS2 = Fraction(2, 1000)
MS1 = Fraction(1, 1000)
EDGES = [
    Fraction(1, 4),
    Fraction(1, 2),
    Fraction(1),
    Fraction(3, 2),
    Fraction(2),
    Fraction(3),
    Fraction(4),
    Fraction(6),
    Fraction(10),
]
EXPECTED_FULL = dict(retained=244, starts=234, wearer=274, blank_rows=243, views=89)
EXPECTED_PRIMARY_STARTS = 191


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def frac(value):
    return Fraction(value)


def role_of(value):
    if value in (0, 0.0, "0", "0.0"):
        return 0
    if value in (1, 1.0, "1", "1.0"):
        return 1
    return None


class Row:
    def __init__(self, sheet, line, tag, date, size, role, times, screen_only):
        self.sheet = sheet
        self.line = line
        self.tag = tag
        self.date = date
        self.size = size
        self.role = role
        self.times = tuple(times)
        self.screen_only = screen_only
        self.taken = False
        self.screened = False
        self.cluster = 0

    @property
    def start(self):
        return self.times[0] if self.times else None

    @property
    def last(self):
        return self.times[-1] if self.times else None

    @property
    def gaps(self):
        return tuple(b - a for a, b in zip(self.times, self.times[1:]))

    @property
    def unknown_end(self):
        return (not self.times) or len(self.times) < 2 or int(self.size) != len(self.times)

    @property
    def known_end(self):
        return not self.unknown_end


def read_sheet(path, tag, date, screen_only):
    book = xlrd.open_workbook(str(path))
    sheet = book.sheet_by_index(0)
    rows = []
    roles = []
    for i in range(1, sheet.nrows):
        size = sheet.cell_value(i, 0)
        role = role_of(sheet.cell_value(i, 1) if sheet.ncols > 1 else "")
        times = []
        for value in sheet.row_values(i)[4:]:
            if value == "" or value is None:
                continue
            times.append(frac(value))
        rows.append(Row(path.stem, i + 1, tag, date, size, role, times, screen_only))
        roles.append(role)
    unknown_sheet = any(r is None for r in roles)
    return rows, unknown_sheet


def load_may(s04, views):
    sheets = []
    for tag, parts in LAUNCH.items():
        for part in parts:
            name = f"{tag}_Coda_{part}.xls"
            path = s04 / name
            if digest(path) != S04_HASHES[name]:
                raise ValueError("launch worksheet hash mismatch")
            rows, unknown = read_sheet(path, tag, DATES[tag], False)
            sheets.append((name, tag, DATES[tag], rows, unknown, False))
    for part in VIEWS:
        name = f"sw140b_Coda_{part}.xls"
        path = views / name
        if digest(path) != VIEW_HASHES[name]:
            raise ValueError("screen-only worksheet hash mismatch")
        rows, unknown = read_sheet(path, "sw140b", DATES["sw140b"], True)
        sheets.append((name, "sw140b", DATES["sw140b"], rows, unknown, True))
    return sheets


def flag_duplicates(sheets, drop_disputed):
    pool = []
    for name, tag, date, rows, unknown, screen_only in sheets:
        stem = name[:-4]
        if drop_disputed and stem in DISPUTED:
            continue
        pool.extend(rows)
    by_day = defaultdict(list)
    for row in pool:
        if row.start is None:
            continue
        by_day[row.date, len(row.times)].append(row)
    flagged = 0
    for batch in by_day.values():
        for i, p in enumerate(batch):
            for q in batch[i + 1 :]:
                if p.tag == q.tag:
                    continue
                if p.role != 1 and q.role != 1:
                    continue
                if len(p.gaps) == len(q.gaps) and all(
                    abs(a - b) <= MS2 for a, b in zip(p.gaps, q.gaps)
                ):
                    if not p.taken:
                        flagged += 1
                    if not q.taken:
                        flagged += 1
                    p.taken = q.taken = True
    return flagged


def screen_sheet(rows):
    wearers = [r for r in rows if r.role == 1 and r.times]
    others = [r for r in rows if r.role == 0 and r.times]
    wearer_clicks = [t for r in wearers for t in r.times]
    for other in others:
        other.screened = False
        if other.start is not None and any(abs(other.start - t) <= MS1 for t in wearer_clicks):
            other.screened = True
            continue
        for wearer in wearers:
            hits = 0
            for click in other.times:
                if any(abs(click - t) <= MS1 for t in wearer.times):
                    hits += 1
                    if hits >= 2:
                        other.screened = True
                        break
            if other.screened:
                break
            if (
                len(other.times) == len(wearer.times)
                and all(abs(a - b) <= MS2 for a, b in zip(other.gaps, wearer.gaps))
                and wearer.start < other.start <= wearer.start + 1
            ):
                other.screened = True
                break


def cluster_sheet(rows):
    ordered = sorted((r for r in rows if r.start is not None), key=lambda r: (r.start, r.line))
    end = {}
    reach = None
    current = 0
    for row in ordered:
        if current == 0 or row.start > reach + 30:
            current += 1
            reach = row.last
        else:
            reach = max(reach, row.last)
        row.cluster = current
        end[current] = max(row.last, end.get(current, row.last))
    return ordered, end


def sheet_cases(name, tag, date, rows, unknown_sheet, drop_disputed):
    stem = name[:-4]
    flow = Counter()
    if drop_disputed and stem in DISPUTED:
        flow["disputed_sheet"] += sum(1 for r in rows if r.role == 1)
        return [], flow
    if unknown_sheet:
        flow["focal_unknown"] += sum(1 for r in rows if r.role == 1)
        return [], flow
    screen_sheet(rows)
    ordered, ends = cluster_sheet(rows)
    wearers = [r for r in ordered if r.role == 1]
    blocked = [r for r in rows if r.unknown_end and r.times]
    flagged = [r for r in rows if r.taken]
    keep = []
    for i, wearer in enumerate(wearers):
        if wearer.unknown_end:
            flow["unknown_end"] += 1
            continue
        origin = wearer.last
        nxt = wearers[i + 1] if i + 1 < len(wearers) else None
        event = (
            nxt is not None
            and nxt.cluster == wearer.cluster
            and nxt.start <= origin + 60
        )
        stop = nxt.start if event else min(origin + 60, ends[wearer.cluster])
        for row in flagged:
            if origin < row.start <= stop:
                stop, event = row.start, False
        for row in blocked:
            span0 = row.start
            if origin < span0 <= stop:
                stop, event = span0, False
        history = any(
            row.last >= origin - 60 and row.start <= origin for row in flagged
        )
        if wearer.taken or history:
            flow["duplicate"] += 1
        elif nxt is not None and nxt.start <= origin:
            flow["overlap"] += 1
        elif any(row.start <= origin <= row.last + 7 for row in blocked):
            flow["blocked"] += 1
        elif stop <= origin:
            flow["no_follow"] += 1
        else:
            keep.append(
                dict(
                    tag=tag,
                    date=date,
                    sheet=stem,
                    origin=origin,
                    length=stop - origin,
                    event=event,
                    cluster=wearer.cluster,
                )
            )
            flow["kept"] += 1
            if event:
                flow["starts"] += 1
    return keep, flow


def covariates(rows):
    usable = [r for r in rows if r.role == 0 and not r.screened and r.times]
    ends = sorted(r.last for r in usable if r.known_end)
    starts = sorted(r.start for r in usable)
    clicks = sorted(t for r in usable for t in r.times)
    own = sorted(r.last for r in rows if r.role == 1 and r.known_end)

    def columns(t):
        cut = t - Fraction(1, 4)
        a = bisect_right(ends, t - 60)
        b = bisect_right(ends, t - 2)
        c = bisect_right(ends, cut)
        w = bisect_right(own, t) - bisect_right(own, t - 60)
        shown = [bisect_right(starts, t - p) for p in EDGES]
        ages = [left > right for left, right in zip(shown, shown[1:])]
        recent = clicks[bisect_right(clicks, t - 2) : bisect_right(clicks, cut)]
        pause = any(v <= t - Fraction(1, 2) for v in recent)
        after = False
        if recent:
            last_click = recent[-1]
            after = any(r.last > t for r in usable if last_click in r.times)
        return (
            log1p(b - a),
            log1p(w),
            bisect_right(ends, t) > b,
            c > b,
            *ages,
            bool(recent),
            bisect_right(ends, t - Fraction(1, 2)) > b,
            pause,
            after,
        )

    return columns


def build_sample(sheets, drop_disputed):
    for _, _, _, rows, _, _ in sheets:
        for row in rows:
            row.taken = False
            row.screened = False
            row.cluster = 0
    flagged = flag_duplicates(sheets, drop_disputed)
    cases = []
    flow = Counter()
    sheet_rows = {}
    blank_rows = 0
    wearer_rows = 0
    view_rows = 0
    for name, tag, date, rows, unknown, screen_only in sheets:
        if screen_only:
            view_rows += len(rows)
            continue
        if unknown:
            blank_rows += len(rows)
        wearer_rows += sum(1 for r in rows if r.role == 1)
        kept, status = sheet_cases(name, tag, date, rows, unknown, drop_disputed)
        cases.extend(kept)
        flow.update(status)
        sheet_rows[name[:-4]] = rows
    return dict(
        cases=cases,
        flow=flow,
        flagged=flagged,
        sheet_rows=sheet_rows,
        wearer_rows=wearer_rows,
        blank_rows=blank_rows,
        view_rows=view_rows,
        starts=sum(1 for c in cases if c["event"]),
        retained=len(cases),
    )


def panels(sample):
    by_tag = defaultdict(list)
    for case in sample["cases"]:
        by_tag[case["tag"]].append(case)
    records = defaultdict(list)
    exposure = defaultdict(lambda: Counter())
    for tag, track in sorted(by_tag.items()):
        track = sorted(track, key=lambda c: (c["sheet"], c["origin"]))
        for i, case in enumerate(track):
            if not case["event"]:
                continue
            dt = case["length"]
            choices = [i] + [
                j for j, other in enumerate(track) if i != j and other["length"] >= dt
            ]
            table = []
            for j in choices:
                other = track[j]
                cols = covariates(sample["sheet_rows"][other["sheet"]])(other["origin"] + dt)
                table.append(cols)
            records[case["date"]].append(table)
            event_cols = table[0]
            exposure[case["date"]]["starts"] += 1
            exposure[case["date"]]["z"] += int(event_cols[3])
            exposure[case["date"]]["c_not_z"] += int(event_cols[12] and not event_cols[3])
            exposure[case["date"]]["e2"] += int(event_cols[2])
    data = {}
    for date, tables in sorted(records.items()):
        x = np.vstack([np.asarray(z, float) for z in tables])
        first = np.cumsum([0] + list(map(len, tables[:-1])))
        data[date] = (x, first)
    return data, {k: dict(v) for k, v in exposure.items()}


def load_compare(path):
    if digest(path) != COMPARE_SHA:
        raise ValueError("compare.py bytes differ from the reviewed release")
    sys.path.insert(0, str(path.parent))
    import compare as reviewed

    return reviewed


def train(reviewed, folder):
    reviewed.test()
    day, groups = reviewed.load(folder)
    data = reviewed.panels(day, groups)
    fitted = {}
    for name, (base, extra) in reviewed.MODELS.items():
        fitted[name] = dict(
            base=reviewed.fit(reviewed.subset(data, base)).tolist(),
            full=reviewed.fit(reviewed.subset(data, base + (extra,))).tolist(),
            base_cols=list(base),
            extra=extra,
        )
    flags_base = reviewed.fit(reviewed.subset(data, reviewed.BASE)).tolist()
    flags_full = reviewed.fit(reviewed.subset(data, reviewed.AGE)).tolist()
    activity = reviewed.fit(reviewed.subset(data, reviewed.BASE)).tolist()
    fitted["flags"] = dict(
        base=flags_base, full=flags_full, base_cols=list(reviewed.BASE), extra_cols=list(reviewed.AGE)
    )
    fitted["activity"] = dict(base=activity, base_cols=list(reviewed.BASE))
    return data, fitted


def score_pair(reviewed, data, base_cols, extra_cols, base_beta, full_beta):
    gains = {}
    for date, (x, starts) in data.items():
        xb = np.ascontiguousarray(x[:, base_cols])
        xf = np.ascontiguousarray(x[:, extra_cols])
        gains[date] = reviewed.loss(np.asarray(full_beta), xf, starts) - reviewed.loss(
            np.asarray(base_beta), xb, starts
        )
    values = list(gains.values())
    return dict(
        per_start=float(np.concatenate(values).mean()) if values else None,
        equal_date=float(np.mean([v.mean() for v in values])) if values else None,
        per_date={k: (int(len(v)), float(v.mean())) for k, v in gains.items()},
        starts=int(sum(len(v) for v in values)),
    )


def score_all(reviewed, data, fitted):
    out = {}
    for name in ("original", "quarter", "age", "main", "narrow", "observed_pause"):
        spec = fitted[name]
        base = spec["base_cols"]
        full = base + [spec["extra"]]
        out[name] = score_pair(reviewed, data, base, full, spec["base"], spec["full"])
        out[name]["beta_2014_16"] = spec["full"][-1]
        out[name]["ratio_2014_16"] = float(np.exp(spec["full"][-1]))
    flags = fitted["flags"]
    out["flags"] = score_pair(
        reviewed, data, flags["base_cols"], flags["extra_cols"], flags["base"], flags["full"]
    )
    activity = fitted["activity"]
    # Activity-only model has no extra coefficient; report held-out log score only.
    scores = {}
    for date, (x, starts) in data.items():
        xb = np.ascontiguousarray(x[:, activity["base_cols"]])
        scores[date] = reviewed.loss(np.asarray(activity["base"]), xb, starts)
    out["activity"] = dict(
        per_start=float(np.concatenate(list(scores.values())).mean()),
        equal_date=float(np.mean([v.mean() for v in scores.values()])),
        per_date={k: (int(len(v)), float(v.mean())) for k, v in scores.items()},
        starts=int(sum(len(v) for v in scores.values())),
    )
    return out


def summarize_exposure(exposure):
    total = Counter()
    for row in exposure.values():
        total.update(row)
    return dict(total=dict(total), per_date=exposure)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("s04", type=Path)
    parser.add_argument("views", type=Path)
    parser.add_argument("train", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--counts-only", action="store_true")
    args = parser.parse_args()
    if not __debug__ or args.output.exists():
        raise ValueError("Enable checks and choose a new output")
    if digest(HERE / "FREEZE.md") != PLAN_SHA:
        raise ValueError("freeze text changed after lock")
    sheets = load_may(args.s04, args.views)
    full = build_sample(sheets, drop_disputed=False)
    # Keep separate row flags even when the current aggregate would not change.
    primary = build_sample(load_may(args.s04, args.views), drop_disputed=True)
    counts = dict(
        full=dict(
            retained=full["retained"],
            starts=full["starts"],
            wearer=full["wearer_rows"],
            blank_rows=full["blank_rows"],
            views=full["view_rows"],
            flagged=full["flagged"],
            flow=dict(full["flow"]),
        ),
        primary=dict(
            retained=primary["retained"],
            starts=primary["starts"],
            wearer=primary["wearer_rows"],
            blank_rows=primary["blank_rows"],
            flagged=primary["flagged"],
            flow=dict(primary["flow"]),
        ),
    )
    print("COUNTS", json.dumps(counts, sort_keys=True), flush=True)
    mismatch = []
    if full["retained"] != EXPECTED_FULL["retained"] or full["starts"] != EXPECTED_FULL["starts"]:
        mismatch.append("full sample counts differ from PR 516")
    if full["wearer_rows"] != EXPECTED_FULL["wearer"] or full["blank_rows"] != EXPECTED_FULL["blank_rows"]:
        mismatch.append("wearer or blank-role accounting differs from PR 516")
    if full["view_rows"] != EXPECTED_FULL["views"]:
        mismatch.append("screen-only view rows differ from PR 516")
    if primary["starts"] != EXPECTED_PRIMARY_STARTS:
        mismatch.append("primary startup count differs from PR 516 sensitivity")
    if mismatch:
        payload = dict(status="stopped", mismatch=mismatch, counts=counts)
        args.output.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n")
        print("STOP", mismatch, flush=True)
        return 2
    if args.counts_only:
        args.output.write_text(json.dumps(dict(status="counts_ok", counts=counts), indent=2) + "\n")
        return 0
    reviewed = load_compare(HERE.parent / "onset" / "compare.py")
    train_data, fitted = train(reviewed, args.train)
    full_data, full_exp = panels(full)
    primary_data, primary_exp = panels(primary)
    result = dict(
        status="scored",
        freeze=PLAN_SHA,
        compare=COMPARE_SHA,
        counts=counts,
        train_events=int(sum(len(v[1]) for v in train_data.values())),
        primary=dict(
            exposure=summarize_exposure(primary_exp),
            scores=score_all(reviewed, primary_data, fitted),
        ),
        sensitivity_full_516=dict(
            exposure=summarize_exposure(full_exp),
            scores=score_all(reviewed, full_data, fitted),
        ),
        fitted={
            k: {kk: vv for kk, vv in spec.items() if kk != "extra_cols"}
            for k, spec in fitted.items()
        },
        reading="inconclusive_two_dates",
    )
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print("SCORED", result["primary"]["scores"]["main"], flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
