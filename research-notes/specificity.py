"""Private, post-score comparison. See specificity-plan.md and PR #159."""

import argparse
import csv
import sys
import hashlib
from pathlib import Path
from collections import Counter, defaultdict
from statistics import mean

import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
from birth_labels import ns, reconstruct

PRIMARY = {"sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"}
TAG_DAYS = {
    "106": "2014-04-16",
    "114": "2014-04-24",
    "119": "2014-04-29",
    "061": "2015-03-02",
    "078": "2015-03-19",
    "085": "2015-03-26",
    "090": "2015-03-31",
    "103": "2016-04-12",
    "140": "2018-05-20",
    "143": "2018-05-23",
}
ALLOWED = PRIMARY | {"sw106b", "sw114a", "sw119b", "sw078b", "sw078c", "sw090b"}
BASE = Path(__file__).resolve().parents[1] / "experiments"


def checked(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(path.name)
    return path


def get(root, include_points=False):
    manifest = {
        f: h
        for h, f in (
            s.split() for s in (BASE / "inputs.sha256").read_text().splitlines()
        )
    }
    groups = defaultdict(list)
    labels = {}
    drops = Counter()

    def save(marker, line, start, end, role):
        if not role or end < start:
            drops[marker[0], "invalid interval or missing label"] += 1
            return
        if end == start and not include_points:
            drops[marker[0], "zero duration"] += 1
            return
        groups[marker].append((start, line, (start, end)))
        labels[marker, line] = role

    csv_files = {
        "S01": "S01/sperm-whale-dialogues.csv",
        "S19A": "S88A/dswp-2014-2016-retagged-maor-2025.csv",
        "S05": "S05/Haifa_annotations.csv",
    }
    manifest[csv_files["S19A"]] = (
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    )
    for family, path in csv_files.items():
        with checked(root / path, manifest[path]).open(
            encoding="utf-8-sig", newline=""
        ) as handle:
            for i, r in enumerate(csv.DictReader(handle), 2):
                if family == "S05":
                    rec, role, first, n = (
                        r["Recording"],
                        r["SegmentWhale"],
                        r["TfS"],
                        39,
                    )
                    date, view = "2023-07-08", "primary"
                else:
                    rec, role, first, n = (
                        r["REC"],
                        r["Whale"],
                        r["TsTo"],
                        int(float(r["nClicks"])) - 1,
                    )
                    if (family == "S01" and rec[:6] not in ALLOWED) or (
                        family == "S19A" and r["Tag"] != "sw103a"
                    ):
                        drops[family, "other dates or deployments"] += 1
                        continue
                    date = TAG_DAYS[rec[2:5]]
                    view = (
                        "primary" if rec[:6] in PRIMARY | {"sw103a"} else "additional"
                    )
                gaps = [r[f"ICI{k}"] for k in range(1, n + 1)]
                if not first or (family != "S05" and any(g == "" for g in gaps)):
                    drops[family, "missing times"] += 1
                    continue
                t = ns(first)
                save(
                    (family, view, date, rec), i, t, t + sum(ns(g) for g in gaps), role
                )
    for name in sorted(n for n in manifest if n.startswith("S04/")):
        p = checked(root / name, manifest[name])
        sh = xlrd.open_workbook(str(p)).sheet_by_index(0)
        if p.stem in ("sw140b_Coda_27", "sw143a_Coda_8") or not set(
            sh.col_values(1, 1)
        ) <= {0, 1}:
            drops["S04", "unusable sheets"] += sh.nrows - 1
            continue
        view = "primary" if p.name[:6] != "sw140a" else "additional"
        for i in range(1, sh.nrows):
            times = [ns(str(v)) for v in sh.row_values(i)[4:] if v != ""]
            if len(times) < 2:
                drops["S04", "missing times"] += 1
                continue
            save(
                ("S04", view, TAG_DAYS[p.name[2:5]], p.name),
                i + 1,
                times[0],
                times[-1],
                str(int(sh.cell_value(i, 1))),
            )
    print("Exclusions", dict(drops))
    return groups, labels


def evaluate(files, labels):
    output = []
    for marker, events in sorted(files.items()):
        mix = defaultdict(Counter)
        loc = {}
        ties = 0
        identical = 0
        starts = Counter(t[0] for t in events)
        ordered = sorted(events)
        ranks = list(reconstruct(ordered))
        for i, (row, rank) in enumerate(ranks):
            role = labels[marker, row]
            identical += str(rank) == role
            mix[rank][role] += 1
            if not i or ordered[i][0] != ordered[i - 1][0]:
                loc.setdefault((rank, role), row)
            else:
                ties += 1
        example = None
        for rk in mix:
            pairs = [(loc[rk, k], k) for k in mix[rk] if (rk, k) in loc]
            if len(pairs) >= 2:
                example = f"rank {rk}, rows {pairs[0][0]} and {pairs[1][0]}, labels {pairs[0][1]} and {pairs[1][1]}"
                break
        baseline = Counter(labels[marker, r] for r, _ in ranks)
        output.append(
            (
                *marker,
                len(events),
                len(baseline),
                max(baseline.values()),
                sum(max(c.values()) for c in mix.values()),
                ties,
                example,
                identical,
                sum(n for n in starts.values() if n > 1),
            )
        )
    return output


def report(records):
    subsets = {
        "S01 primary": ("S01", "primary"),
        "S01 all views": ("S01", None),
        "S19A": ("S19A", "primary"),
        "S04 primary": ("S04", "primary"),
        "S04 alternate": ("S04", "additional"),
        "S05": ("S05", "primary"),
    }
    for label, (source, view) in subsets.items():
        for subset in (False, True):
            rows = [
                x
                for x in records
                if x[0] == source
                and (not view or x[1] == view)
                and (not subset or x[5] > 1)
            ]
            n = sum(i[4] for i in rows)
            days = sorted(set(i[2] for i in rows))
            day_acc = mean(
                sum(i[7] for i in rows if i[2] == d)
                / sum(i[4] for i in rows if i[2] == d)
                for d in days
            )
            print(
                label,
                "multi" if subset else "all",
                len(rows),
                "files",
                n,
                "rows",
                sum(i[6] for i in rows),
                "common",
                sum(i[7] for i in rows),
                "oracle",
                sum(i[7] < i[4] for i in rows),
                "inexact",
                sum(i[8] for i in rows),
                "extra ties",
                sum(i[11] for i in rows),
                "total rows in ties",
                sum(i[10] for i in rows),
                "direct matches",
                f"macro accuracy {day_acc:.5f}",
            )
            if subset:
                print("  witness", next(((i[3], i[9]) for i in rows if i[9]), "none"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path)
    ap.add_argument("--details", action="store_true")
    ap.add_argument(
        "--include-points",
        action="store_true",
        help="Sensitivity only. Include zero-duration rows as instantaneous events.",
    )
    args = ap.parse_args()
    data = evaluate(*get(args.root, args.include_points))
    report(data)
    if args.details:
        w = csv.writer(sys.stdout, lineterminator="\n")
        w.writerow(
            "family view date rec rows labels baseline upper ties witness direct tied_rows".split()
        )
        w.writerows(data)
