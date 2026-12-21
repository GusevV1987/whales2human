"""Select comparable new files without opening the second minute's marks or audio."""

from argparse import ArgumentParser
from base64 import b64encode
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from datetime import timedelta
from hashlib import md5, sha256
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "repeat"))
from extra import fingerprint, need, PINS  # noqa: E402

CATALOG = "0e77ea3245efe3627d3b6a0be9e60049d4fc587e2353f74ec10dfa4256ab8327"


def pick(root, files):
    ts = files.marks(root / "cces/data")
    tab = root / "cces/coverage/gcs.tsv"
    need(sha256(tab.read_bytes()).hexdigest() == CATALOG, "catalog")
    excluded = {files.origin(f["filename"]).date() for f in files.table()}
    possible = defaultdict(dict)
    totals = Counter()
    with tab.open() as handle:
        for r in csv.DictReader(handle, delimiter="\t"):
            drift = int(r["drift"])
            name = r["filename"]
            start = files.origin(name)
            end = start + timedelta(seconds=120)
            if drift in (10, 14, 19):
                totals["pilot-deployment"] += 1
                continue
            if {start.date(), end.date()} & excluded:
                totals["excluded-date"] += 1
                continue
            if start.date() != (end - timedelta(microseconds=1)).date():
                totals["crosses-midnight"] += 1
                continue
            t = ts.get(drift, [])
            items = t[
                bisect_left(t, start) : bisect_left(t, start + timedelta(seconds=60))
            ]
            u = {round((x - start).total_seconds() * 1000) for x in items}
            usable = sum(2000 <= v < 58000 for v in u)
            if items and usable < 20:
                totals["few"] += 1
                continue
            kind = "case" if items else "control"
            totals[kind] += 1
            choices = possible[drift, str(start.date())]
            need(
                start not in choices
                and r["object"] == files.ROOT + str(drift) + "/audio/" + name,
                "catalog row",
            )
            choices[start] = dict(
                filename=name,
                drift=drift,
                date=str(start.date()),
                set=kind,
                usable=usable,
                bytes=int(r["size"]),
                generation=str(int(r["generation"])),
                md5Hash=r["md5Hash"],
            )
    rows = []
    n = 0
    for key, avail in sorted(possible.items()):
        controls = {t for t, r in avail.items() if r["set"] == "control"}
        for a in sorted(t for t, r in avail.items() if r["set"] == "case"):
            n += 1
            near = [t for t in controls if 120 <= abs((t - a).total_seconds()) <= 3600]
            rows.append(dict(**avail[a], pair=n))
            if not near:
                totals["unmatched"] += 1
                continue
            b = min(near, key=lambda t: (abs(t - a), t))
            controls.remove(b)
            rows.append(dict(**avail[b], pair=n, offset=int((b - a).total_seconds())))
    need(len({r["filename"] for r in rows}) == len(rows), "duplicate name")
    by_drift = defaultdict(list)
    for r in rows:
        by_drift[r["drift"]].append(files.origin(r["filename"]))
    for times in by_drift.values():
        times.sort()
        need(
            all(b - a >= timedelta(seconds=120) for a, b in zip(times, times[1:])),
            "overlap",
        )
    need(
        n == 38 and sum(totals[k] for k in totals if k != "unmatched") == 56414,
        "selection",
    )
    print(
        dict(totals),
        "files",
        len(rows),
        "bytes",
        sum(r["bytes"] for r in rows),
        "dates",
        len({r["date"] for r in rows}),
        "drift",
        dict(Counter(r["drift"] for r in rows)),
    )
    return rows, ts


def store_json(files, path, data):
    files.stage(path, (json.dumps(data, sort_keys=True, indent=2) + "\n").encode())


def fetch(out, root, files, selection):
    seen = {}
    # Check against previous days without requiring the extended sample for replay.
    for p in (root / "cces/data", root / "cces/reserved"):
        for earlier in sorted(p.glob("*.flac")):
            seen[fingerprint(earlier)["pcm"]] = earlier.name
    prior = root / "repeat/versions.json"
    if prior.is_file():
        for x in json.loads(prior.read_text()):
            seen[x["pcm"]] = x["filename"]
    inputdir = out / "audio"
    inputdir.mkdir(exist_ok=True)
    table = []
    for n, r in enumerate(selection, 1):
        path = inputdir / r["filename"]
        url = (
            files.BASE
            + files.ROOT
            + str(r["drift"])
            + "/audio/"
            + path.name
            + "?generation="
            + r["generation"]
        )
        raw = path.read_bytes() if path.exists() else files.get(url, 180_000_000)
        need(
            len(raw) == r["bytes"]
            and raw.startswith(b"fLaC")
            and b64encode(md5(raw).digest()).decode() == r["md5Hash"],
            path.name,
        )
        files.stage(path, raw)
        meta = fingerprint(path)
        # Nominal 120 s is not an upper bound. Check actual follow-up
        # and any time overlap in sample units, retaining the whole file.
        need(meta["frames"] * 100 >= 11952 * meta["rate"], "follow-up coverage")
        original = seen.setdefault(meta["pcm"], path.name)
        table.append(
            dict(
                **r,
                **meta,
                checksum=sha256(raw).hexdigest(),
                duplicate=original if original != path.name else None,
            )
        )
        print(
            n,
            path.name,
            meta["rate"],
            meta["frames"],
            "copy",
            table[-1]["duplicate"],
            flush=True,
        )
    previous = {}
    for row in sorted(table, key=lambda r: files.origin(r["filename"])):
        t = files.origin(row["filename"])
        rate, frames = row["rate"], row["frames"]
        midnight = (t + timedelta(days=1)).replace(hour=0, minute=0, second=0)
        need(
            frames <= int((midnight - t).total_seconds()) * rate,
            "real midnight crossing",
        )
        if row["drift"] in previous:
            then, n, hz = previous[row["drift"]]
            need(n <= int((t - then).total_seconds()) * hz, "real overlap")
        previous[row["drift"]] = (t, frames, rate)
    store_json(files, out / "versions.json", table)
    print("MATCHED_INPUTS_COMPLETE")


def measure(out, files, selection, ts):
    import cc_pace

    cc_pace.SPACING[18] = cc_pace.SPACING[10]  # Same E hydrophones in the field report
    versions = json.loads((out / "versions.json").read_text())
    need(
        all(
            {k: r[k] for k in v} == v for r, v in zip(versions, selection, strict=True)
        ),
        "manifest",
    )
    seen = {r["pair"] for r in versions if r["duplicate"]}
    d = out / "results"
    d.mkdir(exist_ok=True)
    rows = []
    for n, r in enumerate(versions, 1):
        if r["pair"] in seen:
            print("duplicate pair", r["pair"])
            continue
        f = r["filename"]
        need(sha256((out / "audio" / f).read_bytes()).hexdigest() == r["checksum"], f)
        path = d / (f + ".json")
        if not path.is_file():
            result = cc_pace.measure(r, out / "audio", ts)
            atom = path.with_suffix(".writing")
            atom.write_text(json.dumps(result, sort_keys=True) + "\n")
            atom.replace(path)
        record = json.loads(path.read_text())
        need(
            record["name"] == f
            and record["alignment"]["usable"] == r["usable"]
            and record["date"] == r["date"]
            and record["drift"] == r["drift"],
            "record",
        )
        rows.append(dict(record, role=r["set"], pair=r["pair"]))
        print(n, "measured", f, flush=True)
    for part in ("all", "case", "control"):
        files.stage(
            out / (part + ".jsonl"),
            b"".join(
                (json.dumps(r, sort_keys=True) + "\n").encode()
                for r in rows
                if part == "all" or r["role"] == part
            ),
        )
    print("MATCHED_SCORES_COMPLETE")


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("code", type=Path)
    p.add_argument("step", choices=["select", "fetch", "measure"])
    a = p.parse_args()
    for name, key in PINS.items():
        need(
            sha256((a.code / name).read_bytes()).hexdigest() == key,
            "use exact locked code",
        )
    sys.path.insert(0, str(a.code.resolve()))
    import cc_files

    d = a.root / "background"
    d.mkdir(exist_ok=True)
    rows, t = pick(a.root, cc_files)
    store_json(cc_files, d / "input.json", rows)
    if a.step == "fetch":
        fetch(d, a.root, cc_files, rows)
    if a.step == "measure":
        measure(d, cc_files, rows, t)
