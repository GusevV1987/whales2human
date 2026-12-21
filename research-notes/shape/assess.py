"""Rebuild #88, withholding the outer date from every training step."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from contextlib import redirect_stdout
import csv
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from io import StringIO
from itertools import pairwise
import json
from pathlib import Path
import sys
import xlrd

here = Path(__file__).resolve().parent
exp = here.parents[1] / "experiments"
if (
    sha256((exp / "third_click.py").read_bytes()).hexdigest()
    != "5c79b0ff88474fdea353650484e468c001230f153dc04029af4e3641ea5256cd"
):
    raise ValueError("Use the pinned third-click study")
sys.path[:0] = [str(here), str(exp)]
import third_click as c  # noqa:E402
from bounds import Row, monotone, mean_loss, smooth  # noqa:E402


def gap_prefix(values):
    for q in values:
        if not q or not Decimal(q).is_finite() or Decimal(q) <= 0:
            break
        yield c.micros(q)


def later(folder):
    # Only S19A and S04. Follow the original transfer exclusions.
    grouped = defaultdict(list)
    april = folder / "S88A/dswp-2014-2016-retagged-maor-2025.csv"
    if (
        sha256(april.read_bytes()).hexdigest()
        != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    ):
        raise ValueError("Use S19A")
    with april.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if r["Tag"] == "sw103a":
                gaps = tuple(
                    gap_prefix(
                        r[f"ICI{k}"] for k in range(1, int(Decimal(r["nClicks"])))
                    )
                )
                grouped[r["REC"]].append(
                    c.Call(
                        i, r["REC"], r["Whale"], c.micros(r["TsTo"]), gaps, "2016-04-12"
                    )
                )
    items = [
        s
        for s in (exp / "inputs.sha256").read_text().splitlines(True)
        if s.split()[1].startswith("S04/")
    ]
    if (
        sha256("".join(items).encode()).hexdigest()
        != "95773d4471f83667d20babb1b9ce86c4fd0092492261ef60872dd8bbdd0ee47c"
    ):
        raise ValueError("Use the pinned S04 manifest")
    for item in items:
        key, file = item.split()
        p = folder / file
        rec = p.stem
        if rec.startswith("sw140a") or rec in ("sw140b_Coda_27", "sw143a_Coda_8"):
            continue
        if sha256(p.read_bytes()).hexdigest() != key:
            raise ValueError(file)
        sh = xlrd.open_workbook(str(p)).sheet_by_index(0)
        if not set(sh.col_values(1, 1)) <= {0, 1}:
            continue
        date = {"sw140b": "2018-05-20", "sw143a": "2018-05-23"}[rec[:6]]
        for i in range(1, sh.nrows):
            col = sh.row_values(i)
            ts = [Decimal(str(v)) for v in col[4:] if v != ""]
            gaps = tuple(gap_prefix(y - x for x, y in pairwise(ts)))
            grouped[rec].append(
                c.Call(i + 1, rec, str(int(col[1])), c.micros(ts[0]), gaps, date)
            )
    return c.opportunities(grouped)


def to_rows(fc):
    return [Row(f.case.day, f.surprise, f.base, f.case.b.gaps[1]) for f in fc]


def score(fc, steps):
    assert len(fc) == len(steps)
    groups = defaultdict(list)
    for f, k in zip(fc, steps):
        y = f.case.b.gaps[1]
        z = max(15000, min(600000, f.base + k))
        groups[f.case.day].append(
            (
                abs(y - f.base),
                abs(y - f.case.b.gaps[0]),
                abs(4 * (y - f.base) - f.surprise) / 4,
                abs(y - z),
            )
        )

    def row(a):
        return [sum(w) / len(a) / 1000 for w in zip(*a)]

    daily = {k: [len(v), *row(v)] for k, v in groups.items()}
    gains = [r[1] - r[-1] for r in daily.values()]
    overall = [sum(q) / len(q) for q in list(zip(*daily.values()))[1:]]
    omit = [(sum(gains) - x) / (len(gains) - 1) for x in gains]
    return dict(
        dates=daily,
        means=overall,
        gain=overall[0] - overall[-1],
        omit=[min(omit), max(omit)],
    )


def oracle(fc):
    rows = to_rows(fc)
    base = mean_loss(rows, lambda x: 0)

    def pack(opt):
        diff = (base - opt) / 1000
        return dict(gain=float(diff), exact_ms=str(diff), meets_two=diff >= 2)

    out = {}
    for sign in [1, -1]:
        for clip in [True, False]:
            name = ("up" if sign == 1 else "down") + ("_clip" if clip else "_raw")
            out[name] = pack(monotone(rows, sign, clip)[0])
    for d in [4, 2, 1]:
        out[f"slope_1_{d}"] = pack(smooth(rows, d))
    assert out["up_clip"]["gain"] >= out["up_raw"]["gain"]
    assert out["down_clip"]["gain"] >= out["down_raw"]["gain"]
    assert all(Fraction(q["exact_ms"]) >= 0 for q in out.values())
    print(len(fc), {k: round(v["gain"], 6) for k, v in out.items()}, flush=True)
    return out


def nested(train, fc):
    out = {}
    for day in sorted({q.day for q in train}):
        keep = [q for q in train if q.day != day]
        assert len({q.day for q in keep}) == 6
        # The original routine excludes each query's date, leaving five inner dates.
        inside = c.predict(keep)
        assert len(inside) == len(keep) and all(f.case.day != day for f in inside)
        _, rule = monotone(to_rows(inside))
        test = [f for f in fc if f.case.day == day]
        assert c.predict([f.case for f in test], keep) == test
        for f in test:
            out[f.case.b.row] = rule(f.surprise)
    assert len(out) == len(fc)
    return [out[f.case.b.row] for f in fc]


def run(root):
    with redirect_stdout(StringIO()):
        training = c.opportunities(c.read(root / "S01/sperm-whale-dialogues.csv"))
        development = c.predict(training)
        transfer = c.predict(later(root), training)
    assert len(development) == 509 and sum(f.case.clear() for f in development) == 426
    assert Counter(f.case.day for f in transfer) == {
        "2016-04-12": 22,
        "2018-05-20": 51,
        "2018-05-23": 33,
    }
    check = score(development, [0] * 509)["means"]
    print("Startup", len(development), check[:3], len(transfer), flush=True)
    assert [round(v, 3) for v in check[:3]] == [22.951, 23.911, 25.502]
    with redirect_stdout(StringIO()):
        pred = nested(training, development)
    flag = [f.case.clear() for f in development]
    clear = [q for q, v in zip(development, flag) if v]
    _, rule = monotone(to_rows(development))
    tables = {
        "seven": score(development, pred),
        "clear": score(clear, [p for p, v in zip(pred, flag) if v]),
        "later": score(transfer, [rule(f.surprise) for f in transfer]),
    }
    for k, v in tables.items():
        print(k, v["means"], v["gain"], v["omit"], flush=True)
    return dict(
        scores=tables,
        ceilings={
            k: oracle(fs)
            for k, fs in [("seven", development), ("later", transfer), ("clear", clear)]
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    p = ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    report = run(args.data)
    with args.output.open("x") as f:
        json.dump(report, f, indent=2, allow_nan=False)
