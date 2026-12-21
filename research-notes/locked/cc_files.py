"""Fetch only public CCES metadata or the named files. Keep outputs outside the repo."""

from argparse import ArgumentParser
from base64 import b64encode
from bisect import bisect_left
from collections import defaultdict
from datetime import datetime, timedelta
import csv
from hashlib import md5, sha256
from io import BytesIO, TextIOWrapper
import json
from pathlib import Path
import re
from subprocess import run, PIPE
from urllib.parse import urlencode

BASE = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
ROOT = "swfsc/audio/cces/swfsc-cces_"
CAT = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?"
LABELS = "https://raw.githubusercontent.com/SAEL-SWFSC/Adrift/b2a26508f8e19e3606fb503770e9b51c05ca07d9/data/AllDetections_wGPS.csv"
INDEX = Path(__file__).with_name("cc-pace-files.tsv")
PILOT_DAYS = {"2018-10-11", "2018-10-19", "2018-11-12"}


def ensure(test, why):
    if not test:
        raise ValueError(why)


def get(url, limit):
    return run(
        [
            "curl",
            "-qfsSL",
            "--retry",
            "3",
            "--max-time",
            "240",
            "--max-filesize",
            str(limit),
            "--proto",
            "=https",
            url,
        ],
        stdout=PIPE,
        check=True,
    ).stdout


def origin(key):
    if re.fullmatch(r"[0-9]+\.[0-9]{12}\.flac", key):
        return datetime.strptime(key.split(".")[1], "%y%m%d%H%M%S")
    return datetime.strptime(key, "SM3-3_0_1_%Y%m%d_%H%M%S.flac")


def table():
    with INDEX.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def stage(p, data):
    if p.is_file():
        ensure(p.read_bytes() == data, "Local file differs")
    else:
        with p.open("xb") as f:
            f.write(data)


def marks(d):
    p = d / "pm-time.csv"
    if not p.exists():
        raw = get(LABELS, 90_000_000)
        ensure(
            sha256(raw).hexdigest()
            == "4722f87af5fb01470adfab5a3a988a8ac84a95f44df38029fee2d720b0698386",
            "Source version",
        )
        out = ["drift,utc"]
        for r in csv.DictReader(TextIOWrapper(BytesIO(raw), encoding="utf-8-sig")):
            if r["species"] == "Pm" and r["DriftName"].startswith("CCES_"):
                out.append(str(int(r["DriftName"][5:])) + "," + r["UTC"])
        stage(p, ("\n".join(out) + "\n").encode())
    ensure(
        sha256(p.read_bytes()).hexdigest()
        == "a31cbe6ca49e4c006ab5fb6c075011ed2837079dafc7eb487502c7db69dea305",
        "Derived clock",
    )
    times = defaultdict(list)
    with p.open() as f:
        for r in csv.DictReader(f):
            times[int(r["drift"])].append(datetime.fromisoformat(r["utc"]))
    return {k: sorted(v) for k, v in times.items()}


def objects(drift):
    prefix = f"{ROOT}{drift}/audio/"
    params = dict(
        prefix=prefix, maxResults=1000, fields="nextPageToken,items(name,size,md5Hash,generation)"
    )
    while True:
        raw = get(CAT + urlencode(params), 2_000_000)
        page = json.loads(raw)
        for r in page.get("items", []):
            if r["name"].endswith(".flac"):
                yield [
                    str(drift),
                    r["name"][len(prefix) :],
                    r["size"],
                    r["md5Hash"],
                    r["generation"],
                    r["name"],
                ]
        if "nextPageToken" not in page:
            break
        params["pageToken"] = page["nextPageToken"]


def verify_list(d, times):
    # Recreate the candidate inventory, excluding ancillary and GPS files.
    p = d / "gcs.tsv"
    if not p.exists():
        records = ["drift\tfilename\tsize\tmd5Hash\tgeneration\tobject"]
        for drift in (4, 7, 8, 10, 12, 13, 14, 16, 17, 18, 19, 20, 21, 22, 23):
            records.extend("\t".join(r) for r in sorted(objects(drift)))
        stage(p, ("\n".join(records) + "\n").encode())
    ensure(
        sha256(p.read_bytes()).hexdigest()
        == "0e77ea3245efe3627d3b6a0be9e60049d4fc587e2353f74ec10dfa4256ab8327",
        "Catalog changed",
    )
    selected = {}
    n = 0
    with p.open() as f:
        for row in csv.DictReader(f, delimiter="\t"):
            drift = int(row["drift"])
            t = origin(row["filename"])
            day = t.date().isoformat()
            if (
                drift in (10, 14, 19)
                or day in PILOT_DAYS
                or (t + timedelta(seconds=120)).date().isoformat() in PILOT_DAYS
            ):
                continue
            a = times.get(drift, [])
            if bisect_left(a, t + timedelta(seconds=60)) - bisect_left(a, t) < 50:
                continue
            n += 1
            key = drift, day
            if key not in selected or t < selected[key][0]:
                selected[key] = (t, row["filename"])
    assert n == 112 and len(selected) == 21
    ensure(
        {v[1] for v in selected.values()} == {r["filename"] for r in table() if r["set"] == "test"},
        "File selection",
    )
    print(n, "qualified,", len(selected), "first files agree")


def audio(d, part):
    for r in table():
        if r["set"] != part:
            continue
        name = r["filename"]
        origin(name)
        p = d / name
        url = (
            BASE
            + ROOT
            + str(int(r["drift"]))
            + "/audio/"
            + name
            + "?generation="
            + str(int(r["generation"]))
        )
        b = p.read_bytes() if p.exists() else get(url, 180_000_000)
        ensure(
            len(b) == int(r["bytes"])
            and b[:4] == b"fLaC"
            and b64encode(md5(b).digest()).decode() == r["md5Hash"],
            name,
        )
        stage(p, b)
        print(sha256(b).hexdigest(), name, flush=True)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("outside", type=Path)
    parser.add_argument("part", choices=["inventory", "pilot", "test"])
    args = parser.parse_args()
    args.outside.mkdir(parents=True, exist_ok=True)
    t = marks(args.outside)
    if args.part == "inventory":
        verify_list(args.outside, t)
    else:
        audio(args.outside, args.part)
