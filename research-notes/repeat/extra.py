"""Pre-specified additional California files, kept separate from the public study.

Arguments are the parent of cces/ and repeat/, and our own locked code folder.
"""

import argparse
from collections import defaultdict, Counter
from datetime import timedelta
from bisect import bisect_left
from pathlib import Path
from hashlib import sha256, md5
from base64 import b64encode
import csv
import sys
import json

import numpy as np
import soundfile as sf

PINS = {
    "cc_files.py": "e4c600c1082e6ca7f4f2b2a6215325e93044d70a214e787828911e7ef7a99c88",
    "cc_pace.py": "d8481ab5150b264f9651f12540c5bfb7e630708c513da0265f85c42ad30ea362",
    "cc-pace-files.tsv": "53a06d327ff116c5f43c0882bc2940204d030df7713a74dcea4acf2c56602b40",
}


def need(value, message):
    if not value:
        raise ValueError(message)


def fingerprint(path):
    digest = sha256()
    with sf.SoundFile(path) as f:
        need(
            f.channels == 2
            and f.subtype == "PCM_16"
            and f.samplerate in (256000, 288000, 576000),
            "File format",
        )
        for a in f.blocks(blocksize=200000, dtype="int16"):
            digest.update(np.ascontiguousarray(a[:, 0], dtype="<i2"))
        return dict(rate=f.samplerate, frames=f.frames, pcm=digest.hexdigest())


def manifest(root, files):
    p = root / "cces" / "coverage" / "gcs.tsv"
    need(
        sha256(p.read_bytes()).hexdigest()
        == "0e77ea3245efe3627d3b6a0be9e60049d4fc587e2353f74ec10dfa4256ab8327",
        "Catalog",
    )
    times = files.marks(root / "cces" / "data")
    chosen = []
    seen = defaultdict(list)
    with p.open() as f:
        for row in csv.DictReader(f, delimiter="\t"):
            name = row["filename"]
            i = int(row["drift"])
            begin = files.origin(name)
            end = begin + timedelta(seconds=120)
            day = begin.date().isoformat()
            if i in (10, 14, 19) or {day, end.date().isoformat()} & files.PILOT_DAYS:
                continue
            t = times.get(i, [])
            n = bisect_left(t, begin + timedelta(seconds=60)) - bisect_left(t, begin)
            if n < 50:
                continue
            need(
                begin.date() == (end - timedelta(microseconds=1)).date(),
                "Date crossing",
            )
            need(row["object"] == files.ROOT + str(i) + "/audio/" + name, "Origin")
            seen[i].append((begin, end))
            chosen.append(
                dict(
                    drift=i,
                    filename=name,
                    generation=str(int(row["generation"])),
                    bytes=int(row["size"]),
                    md5Hash=row["md5Hash"],
                    date=day,
                    marks=n,
                    set="test",
                )
            )
    for s in seen.values():
        s.sort()
        need(all(a[1] <= b[0] for a, b in zip(s, s[1:])), "Overlapping windows")
    recorded = {r["filename"] for r in files.table() if r["set"] == "test"}
    other = sorted(
        [r for r in chosen if r["filename"] not in recorded],
        key=lambda r: (r["date"], r["filename"]),
    )
    need(len(chosen) == 112 and len(recorded) == 21 and len(other) == 91, "Wrong count")
    used = {
        (int(r["drift"]), files.origin(r["filename"]).date().isoformat())
        for r in files.table()
    }
    need(all((r["drift"], r["date"]) in used for r in other), "New day or drift")
    return times, other


def download(root, files, rows):
    base = root / "repeat"
    (base / "audio").mkdir(parents=True, exist_ok=True)
    print(
        "Candidates",
        len(rows),
        sum(r["bytes"] for r in rows),
        Counter(r["date"] for r in rows),
        flush=True,
    )
    source_files = {}
    for r in files.table():
        path = (
            root
            / "cces"
            / ("data" if r["set"] == "pilot" else "reserved")
            / r["filename"]
        )
        source_files[fingerprint(path)["pcm"]] = path.name
    table = []
    for r in rows:
        name = r["filename"]
        path = base / "audio" / name
        url = (
            files.BASE
            + files.ROOT
            + str(r["drift"])
            + "/audio/"
            + name
            + "?generation="
            + r["generation"]
        )
        content = path.read_bytes() if path.exists() else files.get(url, 180_000_000)
        need(
            len(content) == r["bytes"]
            and content[:4] == b"fLaC"
            and b64encode(md5(content).digest()).decode() == r["md5Hash"],
            name,
        )
        files.stage(path, content)
        d = fingerprint(path)
        duplicate = source_files.setdefault(d["pcm"], name)
        table.append(
            dict(
                r,
                **d,
                duplicate=None if name == duplicate else duplicate,
                checksum=sha256(content).hexdigest(),
            )
        )
        print(
            len(table), name, d["rate"], d["frames"], table[-1]["duplicate"], flush=True
        )
    files.stage(
        base / "versions.json",
        (json.dumps(table, indent=2, sort_keys=True) + "\n").encode(),
    )
    print("OTHER_INPUTS_COMPLETE", flush=True)


def run(root, files, times, records):
    import cc_pace

    base = root / "repeat"
    table = json.loads((base / "versions.json").read_text())
    need(
        len(table) == len(records)
        and all(all(r[k] == e[k] for k in e) for r, e in zip(table, records)),
        "Manifest",
    )
    out = base / "results"
    out.mkdir(exist_ok=True)
    for i, r in enumerate(table):
        name = r["filename"]
        path = out / (name + ".json")
        if r["duplicate"]:
            continue
        if path.exists():
            need(json.loads(path.read_text())["name"] == name, "Prior partial")
            continue
        need(
            sha256((base / "audio" / name).read_bytes()).hexdigest() == r["checksum"],
            "Audio digest",
        )
        score = cc_pace.measure(r, base / "audio", times)
        temp = path.with_suffix(".in-progress")
        temp.write_text(json.dumps(score, sort_keys=True) + "\n")
        temp.replace(path)
        print(i + 1, "processed", name, flush=True)
    files.stage(
        base / "cases.jsonl",
        b"".join(
            (out / (r["filename"] + ".json")).read_bytes()
            for r in table
            if not r["duplicate"]
        ),
    )
    print("OTHER_FORECASTS_COMPLETE")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("code", type=Path)
    p.add_argument("part", choices=["screen", "fetch", "score"])
    a = p.parse_args()
    for name, key in PINS.items():
        need(sha256((a.code / name).read_bytes()).hexdigest() == key, "Use pinned code")
    sys.path.insert(0, str(a.code.resolve()))
    import cc_files

    t, r = manifest(a.root, cc_files)
    if a.part == "screen":
        print(len(r), sum(i["bytes"] for i in r), Counter(i["date"] for i in r))
    if a.part == "fetch":
        download(a.root, cc_files, r)
    if a.part == "score":
        run(a.root, cc_files, t, r)
