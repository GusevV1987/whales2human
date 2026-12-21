"""Fetch pinned S06 motion files only. Never extract or execute the full archive."""

import csv
import hashlib
import io
import json
import re
import struct
import subprocess
import sys
from pathlib import Path
import zipfile
import zlib

ROOT = "https://data.mendeley.com/public-api/"
ZIP = ROOT + "zip/msvscjgtfp/download/2"
LIST = ROOT + "datasets/msvscjgtfp/files?folder_id=root&version=2"
WORKBOOK = "https://drive.usercontent.google.com/download?id=1inSyh4nKBb7OMDxmoIfLDGprkYoWH37f&export=download"
BOOK_HASH = "88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d"


def checked(b):
    return hashlib.sha256(b).hexdigest()


def read(url, cap, interval=None):
    flags = [
        "curl",
        "-qfsSL",
        "--proto",
        "=https",
        "--connect-timeout",
        "12",
        "--retry",
        "3",
        "--max-time",
        "180",
        "--max-filesize",
        str(cap),
    ]
    if interval:
        flags.extend(["--range", interval, "-D", "-"])
    raw = subprocess.run([*flags, url], check=True, stdout=subprocess.PIPE).stdout
    if not interval:
        return raw
    matches = re.findall(
        rb"(?im)^content-range: bytes (\d+)-(\d+)/(\d+)\s*$", raw[:-cap]
    )
    if len(matches) != 1:
        raise ValueError("No range response")
    lo, hi, total = map(int, matches[0])
    if hi - lo + 1 != cap:
        raise ValueError("Range size")
    return raw[-cap:], lo, total


def save(p, b):
    if p.exists():
        if p.read_bytes() != b:
            raise ValueError("Existing copy differs")
    else:
        with p.open("xb") as f:
            f.write(b)


def get(data):
    data.mkdir(parents=True, exist_ok=True)
    (data / "tags").mkdir(exist_ok=True)
    sheets = data / "Shane_Annotations.xlsx"
    b = sheets.read_bytes() if sheets.exists() else read(WORKBOOK, 18000000)
    if checked(b) != BOOK_HASH:
        raise ValueError("Workbook changed")
    save(sheets, b)
    info = {
        d["filename"]: d
        for d in json.loads(read(LIST, 2000000))
        if d["filename"].endswith(".mat")
    }
    tail, origin, length = read(ZIP, 131072, "-131072")
    with zipfile.ZipFile(io.BytesIO(tail)) as z:
        records = [
            (Path(e.filename).name, e)
            for e in z.infolist()
            if e.filename.endswith(".mat")
        ]
    if len(records) != 27 or len(info) != 27 or set(info) != {k for k, _ in records}:
        raise ValueError("Different tag list")
    pins = []
    for name, entry in sorted(
        records, key=lambda pair: ("16_13" not in pair[0], pair[0])
    ):
        q = info[name]
        path = data / "tags" / name
        if not re.fullmatch(r"sw\d{2}_\d{3}[abc]prh\d{2}\.mat", name):
            raise ValueError("Unexpected name")
        size = entry.file_size
        if not (
            size == q["size"] < 130000000
            and 0 < entry.compress_size < 130000000
            and entry.compress_type == 8
        ):
            raise ValueError("Unexpected member type or size")
        if path.exists():
            v = path.read_bytes()
        else:
            a = origin + entry.header_offset
            if not 0 <= a <= length - entry.compress_size - 30:
                raise ValueError("Member outside the declared archive")
            n = min(entry.compress_size + 4096, length - a)
            raw, at, span = read(ZIP, n, f"{a}-{a + n - 1}")
            if span != length or at != a or raw[:4] != b"PK\x03\x04":
                raise ValueError("Wrong segment")
            fn, extra = struct.unpack_from("<HH", raw, 26)
            k = 30 + fn + extra
            if raw[30 : 30 + fn].decode() != entry.filename:
                raise ValueError("Wrong path")
            unzip = zlib.decompressobj(-15)
            v = unzip.decompress(raw[k : k + entry.compress_size], size + 1)
            if not unzip.eof:
                raise ValueError("Truncated or oversized data")
        digest = checked(v)
        if (
            len(v) != size
            or zlib.crc32(v) != entry.CRC
            or digest != q["content_details"]["sha256_hash"]
        ):
            raise ValueError("Checksum mismatch")
        save(path, v)
        pins.append((name, size, digest))
        print(name, digest, flush=True)
    with (data / "tag-list.tsv").open("w", newline="") as f:
        csv.writer(f, delimiter="\t", lineterminator="\n").writerows(
            [("name", "size", "sha256"), *sorted(pins)]
        )
    print("S06_VERIFIED")


if __name__ == "__main__":
    get(Path(sys.argv[1]))
