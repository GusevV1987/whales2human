"""Inventory only published PASCAL FLAC names, versions, sizes and digests.

No audio, sensor positions or detections are requested by catalog(). The
summary reads only first-minute marker counts by public filename clock.
"""

from argparse import ArgumentParser
from bisect import bisect_left
from collections import defaultdict, Counter
import csv
from datetime import datetime, timedelta
from hashlib import sha256
from io import StringIO
import json
import re
from pathlib import Path
from subprocess import check_output
import sys
from urllib.parse import urlencode

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pascal"))
from replay import inventory, stamp  # noqa: E402

URL = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?"
KEY = "1d22d45044d95b3cf334e5584bfb607640ccf39e5ac19ab01bbbd565f11111b3"


def catalog(station):
    prefix = f"swfsc/audio/pascal/swfsc-pascal_{station}/audio/"
    params = dict(
        prefix=prefix,
        fields="nextPageToken,items(name,size,md5Hash,generation)",
        maxResults=1000,
    )
    pages = set()
    while True:
        data = check_output(
            [
                "curl",
                "-qfsSL",
                "--retry",
                "3",
                "--max-time",
                "90",
                "--max-filesize",
                "2000000",
                "--proto",
                "=https",
                URL + urlencode(params),
            ]
        )
        page = json.loads(data)
        for r in page.get("items", []):
            key = r["name"]
            if key.lower().endswith(".flac"):
                assert key.startswith(prefix)
                yield (
                    station,
                    key[len(prefix) :],
                    int(r["size"]),
                    r["md5Hash"],
                    int(r["generation"]),
                )
        token = page.get("nextPageToken")
        if not token:
            break
        if token in pages:
            raise ValueError("Repeated page")
        pages.add(token)
        params["pageToken"] = token


def collect(folder):
    cache = folder / "catalog"
    cache.mkdir(exist_ok=True, parents=True)
    header = "station filename bytes md5 generation".split()
    combined = StringIO()
    writer = csv.writer(combined, delimiter="\t", lineterminator="\n")
    writer.writerow(header)
    for i in range(1, 29):
        part = cache / f"{i:02}.json"
        if not part.exists():
            records = sorted(catalog(i))
            tmp = part.with_suffix(".partial")
            tmp.write_text(json.dumps(records))
            tmp.replace(part)
        records = json.loads(part.read_text())
        assert all(row[0] == i for row in records)
        writer.writerows(records)
        print(i, len(records), flush=True)
    raw = combined.getvalue().encode()
    target = folder / "pascal.tsv"
    if target.exists():
        assert target.read_bytes() == raw
    else:
        target.write_bytes(raw)
    print("Inventory", sha256(raw).hexdigest())


def pascal_time(name):
    m = re.fullmatch(r"SM3-\d+_0\+1_(\d{8}_\d{6})\.flac", name)
    if m:
        return datetime.strptime(m[1], "%Y%m%d_%H%M%S")
    return stamp(name)


def prepare(root):
    prior = list(inventory(root / "pascal"))
    used = {name for d, name, *_ in prior}
    dates = {stamp(k).date() for k in used}
    markers = defaultdict(set)
    table = root / "pascal/timing.csv"
    assert sha256(table.read_bytes()).hexdigest() == KEY
    with table.open() as stream:
        for r in csv.DictReader(stream):
            markers[int(r["drift"])].add(datetime.fromisoformat(r["utc"]))
    times = {d: sorted(v) for d, v in markers.items()}
    skipped = []
    output = []
    ids = set()
    with (root / "series/pascal.tsv").open() as stream:
        for item in csv.DictReader(stream, delimiter="\t"):
            name = item["filename"]
            d = int(item["station"])
            if d not in times:
                continue
            assert (d, name) not in ids
            ids.add((d, name))
            # One nominal start has a suffixed object. The discontinuity
            # and which Pm times belong to which file are undocumented.
            if name.startswith("1677758505.160905061434."):
                skipped.append(name)
                continue
            t = pascal_time(name)
            obs = times[d]

            def n(a, b):
                return bisect_left(obs, t + timedelta(seconds=b)) - bisect_left(
                    obs, t + timedelta(seconds=a)
                )

            if not n(0, 60):
                continue
            stage = (
                "pinned"
                if name in used
                else "pilot-station"
                if d in (18, 20, 27)
                else "seen-date"
                if t.date() in dates
                else "other-date"
            )
            output.append(
                dict(item, group=stage, n=n(0, 60), usable=n(2, 58), day=str(t.date()))
            )
    assert len(set(r["filename"] for r in output if r["group"] == "pinned")) == len(
        used
    )
    print("Ambiguous file exclusions", skipped)
    return output


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--catalog", action="store_true")
    args = p.parse_args()
    if args.catalog:
        collect(args.root / "series")
    rows = prepare(args.root)
    for key in ("pinned", "pilot-station", "seen-date", "other-date"):
        view = [r for r in rows if r["group"] == key]
        for size in (1, 20, 50):
            s = [r for r in view if r["usable"] >= size]
            print(
                key,
                size,
                len(s),
                len(set(r["day"] for r in s)),
                sum(int(r["bytes"]) for r in s),
                dict(Counter(r["station"] for r in s)),
            )
    print("PASCAL_INVENTORY_COMPLETE")
