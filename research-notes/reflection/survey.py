"""Survey consecutive Pm marks using independent in-file clocks and two native bands."""

from argparse import ArgumentParser
from base64 import b64encode
from bisect import bisect_left, bisect_right
from collections import defaultdict, Counter
import csv
from datetime import datetime, timedelta
from hashlib import md5, sha256
from itertools import pairwise
from pathlib import Path
import json
import sys

import soundfile as sf

BASE = Path(__file__).resolve().parents[1]
for p in (BASE / "reflection", BASE / "pascal", BASE / "cc"):
    sys.path.insert(0, str(p))
import interval  # noqa: E402
import replay  # noqa: E402
from alignment import clock, SEC, SAMPLE, MS  # noqa: E402

PINS = {
    "repeat": "51f296a771f90f0d73433a61b6465396ffe12ab04167dd83926ec0ac66a2a737",
    "background": "04fd4adceda23147fbb6f020303699e7c41f623e6996ffbba804cc6584811a9d",
    "index": "53a06d327ff116c5f43c0882bc2940204d030df7713a74dcea4acf2c56602b40",
    "cces": "a31cbe6ca49e4c006ab5fb6c075011ed2837079dafc7eb487502c7db69dea305",
    "pascal": "1d22d45044d95b3cf334e5584bfb607640ccf39e5ac19ab01bbbd565f11111b3",
}


def inputs(root, code):
    """Rebuild availability from the frozen file objects, not the timing outcomes."""
    f = code / "cc-pace-files.tsv"
    assert sha256(f.read_bytes()).hexdigest() == PINS["index"]
    records = []
    with f.open() as handle:
        for v in csv.DictReader(handle, delimiter="\t"):
            if v["set"] == "test":
                records.append(
                    (
                        "cces",
                        int(v["drift"]),
                        root / "cces/reserved" / v["filename"],
                        v["md5Hash"],
                    )
                )
    for name in ("repeat", "background"):
        f = root / name / "versions.json"
        assert sha256(f.read_bytes()).hexdigest() == PINS[name]
        for r in json.loads(f.read_text()):
            if name == "background" and r["set"] != "case":
                continue
            records.append(
                (
                    "cces",
                    r["drift"],
                    root / name / "audio" / r["filename"],
                    r["checksum"],
                )
            )
    assert len(records) == 150
    for d, n, rev, size, key in replay.inventory(root / "pascal"):
        if d not in (18, 20, 27):
            records.append(("pascal", d, root / "pascal/data" / n, key))
    assert len(records) == len(set(r[2].name for r in records)) == 168
    files = [r for r in records if str(clock(r[2].name).date()) != "2018-08-10"]
    if len(files) != 155:
        raise ValueError("Expected 13 files on the excluded date")
    return files


def times(root):
    data = defaultdict(list)
    for prefix, f in (
        ("cces", root / "cces/data/pm-time.csv"),
        ("pascal", root / "pascal/timing.csv"),
    ):
        assert sha256(f.read_bytes()).hexdigest() == PINS[prefix]
        with f.open() as stream:
            for r in csv.DictReader(stream):
                data[prefix, int(r["drift"])].append(datetime.fromisoformat(r["utc"]))
    return {key: sorted(x) for key, x in data.items()}


def match(signals, moments, offset, cutoff):
    """One mark and one accepted candidate per endpoint, no borrowing across a missing row."""
    t = [m.t * SAMPLE for m in signals]
    assert t == sorted(set(t))
    cutoff = min(120 * SEC, cutoff)
    shift = offset * MS
    matches = []
    for start in moments:
        a, b = (
            bisect_left(t, start + shift - 2 * MS),
            bisect_right(t, start + shift + 2 * MS),
        )
        if b - a != 1:
            matches.append(None)
        else:
            matches.append(signals[a])
    out = []
    stages = Counter()
    for i, (p, q) in enumerate(pairwise(matches)):
        stages["all"] += 1
        if moments[i] < 60 * SEC + 600 * MS or moments[i + 1] > cutoff - 600 * MS:
            stages["edge"] += 1
        elif p is None or q is None or p.t == q.t:
            stages["assignment"] += 1
        elif not (20 * 96 <= q.t - p.t <= 100 * 96):
            stages["outside"] += 1
        elif q.t + q.lag <= p.t + p.lag:
            stages["order"] += 1
        else:
            stages["short"] += 1
            out.append((p, q))
    return out, stages


def native_gap(check, t, band):
    return next(r["lag"] for r in check[t] if not r["shift"] and r["low"] == band)


def measure(study, d, path, digest, all_times, det):
    raw = path.read_bytes()
    if len(digest) == 64:
        assert sha256(raw).hexdigest() == digest
    else:
        assert b64encode(md5(raw).digest()).decode() == digest
    del raw
    info = sf.info(path)
    # Files can overrun or undershoot two minutes. Respect both edges.
    cutoff = min(120 * SEC, info.frames * SEC // info.samplerate)
    start = clock(path.name)
    spacing = 10.0 if study == "pascal" else det.SPACING[d if d != 18 else 10]
    marks = all_times[study, d]
    x = replay.adapt(path, det)
    a = det.alignment(marks, start, x[0])
    unit = path.name.split(".")[0].split("_")[0]
    result = dict(
        study=study,
        drift=d,
        name=path.name,
        unit=unit,
        date=str(start.date()),
        spacing=spacing,
        alignment=a,
        hz=info.samplerate,
        rows=[],
    )
    if not a["ok"]:
        return result
    times = [
        (t - start) // timedelta(microseconds=1) * 12
        for t in marks[
            bisect_left(marks, start + timedelta(seconds=60)) : bisect_left(
                marks, start + timedelta(seconds=120.5)
            )
        ]
    ]
    m = sorted({t for t in times if t < cutoff})
    selected = det.detect(x, spacing)[0]
    del x
    pairs, flow = match(selected, m, a["offset"], cutoff)
    result.update(distinct=len(m), flow=flow)
    if not pairs:
        return result
    used = {z.t: z.lag for pair in pairs for z in pair}
    waveform = interval.measure(path, used)
    result["waveform"] = waveform
    for p, q in pairs:
        gap = (q.t - p.t) / 96
        following = gap + (q.lag - p.lag) / 96
        arr = (gap, following)
        tests = [
            interval.verified(waveform[p.t], s) and interval.verified(waveform[q.t], s)
            for s in interval.SHIFTS
        ]
        native = []
        for band, _ in interval.BANDS:
            z = gap + native_gap(waveform, q.t, band) - native_gap(waveform, p.t, band)
            native.append(interval.speed((gap, z)) if z > 0 else None)
        result["rows"].append(
            dict(
                t=p.t,
                u=q.t,
                p=p.lag,
                q=q.lag,
                upper=gap,
                lower=following,
                passed=tests,
                speed=interval.speed(arr),
                native=native,
                delay=interval.reply(arr),
                fixed_site=interval.reply(arr, listener=0),
                tolerance=interval.threshold(arr, 20),
            )
        )
    return result


def score(records):
    grouped = defaultdict(list)
    for f in records:
        grouped[f["study"]].append(f)
    answer = {}
    for study, files in grouped.items():
        flow = Counter()
        table = []
        coverage = defaultdict(Counter)
        for f in files:
            flow.update(f.get("flow", {}))
            c = coverage[f["date"]]
            c["files"] += 1
            c["aligned"] += int(f["alignment"]["ok"])
            for r in f["rows"]:
                table.append(
                    dict(r, **{k: f[k] for k in ("drift", "date", "name", "unit")})
                )
                c["short"] += 1
                c["verified"] += int(r["passed"][0])
                c["primary"] += int(r["passed"][0] and r["speed"] > 20)
        kept = [r for r in table if r["passed"][0]]
        primary = [r for r in kept if r["speed"] > 20]
        shifted = [
            sum(r["passed"][j] and r["speed"] > 20 for r in table) for j in range(5)
        ]
        unique = {(r["name"], t) for r in primary for t in (r["t"], r["u"])}
        distinct = {
            k: len({r[k] for r in primary}) for k in ("date", "drift", "name", "unit")
        }
        repeat = (
            distinct["date"] >= 2 and distinct["unit"] >= 2 and not any(shifted[1:])
        )
        answer[study] = dict(
            files=len(files),
            dates=len(coverage),
            clock=sum(v["aligned"] for v in coverage.values()),
            flow=flow,
            verified=len(kept),
            primary=len(primary),
            shifted=shifted,
            thresholds={v: sum(r["speed"] > v for r in kept) for v in (10, 20, 30)},
            epsilon={
                e: sum(interval.speed((r["upper"], r["lower"]), e) > 20 for r in kept)
                for e in (0, 0.1, 0.25, 0.5, 1)
            },
            native=[sum(r["native"][b] > 20 for r in kept) for b in (0, 1)],
            unique=len(unique),
            distinct=distinct,
            repeat=repeat,
            by_date=coverage,
            strongest=sorted(primary, key=lambda r: -r["speed"])[:6],
        )
    return answer


def run(root, code):
    records = inputs(root, code)
    obs = times(root)
    for name, key in replay.SCRIPTS.items():
        if sha256((code / name).read_bytes()).hexdigest() != key:
            raise ValueError(name)
    sys.path.insert(0, str(code.resolve()))
    import cc_pace

    out = root / "reflection/survey_v2"
    out.mkdir(exist_ok=True, parents=True)
    report = []
    for n, args in enumerate(records, 1):
        p = out / (args[2].name + ".json")
        if not p.exists():
            datum = measure(*args, obs, cc_pace)
            tmp = p.with_suffix(".partial")
            tmp.write_text(json.dumps(datum, sort_keys=True) + "\n")
            tmp.replace(p)
        r = json.loads(p.read_text())
        assert (r["study"], r["drift"], r["name"]) == (args[0], args[1], args[2].name)
        report.append(r)
        print(n, r["name"], "processed", flush=True)
    (out / "summary.json").write_text(
        json.dumps(score(report), indent=2, sort_keys=True) + "\n"
    )
    print("SURVEY_PASS_COMPLETE")


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path)
    ap.add_argument("code", type=Path)
    a = ap.parse_args()
    interval.test()
    run(a.root, a.code)
