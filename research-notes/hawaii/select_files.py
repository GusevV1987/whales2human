"""Choose names from NOAA metadata alone. Do not open FLACs or expose positions."""

from argparse import ArgumentParser
from collections import Counter
from datetime import datetime, timedelta
import csv
import hashlib
from io import StringIO
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urlencode
from openpyxl import load_workbook

INPUT = "ab8d868a0ba0c9f9485bf46f5d6c12d98cfba4ef405680c3b5ecbb4c6e43895c"
WORKBOOK = "https://storage.googleapis.com/noaa-pifsc-bioacoustic/metadata/DCLDE2020%20DetectionData.xlsx"
BUCKET = "https://storage.googleapis.com/storage/v1/b/noaa-pifsc-bioacoustic/o?"
COLUMNS = [
    "group",
    "ship",
    "detection",
    "filename",
    "generation",
    "bytes",
    "md5_b64",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
]


def pull(url):
    return subprocess.check_output(
        ["curl", "--proto", "=https", "-fLsS", "--max-time", "90", "--max-filesize", "4000000", url]
    )


def day(name):
    assert re.fullmatch(r"170[56]_2017\d{4}_\d{6}_\d{3}\.flac", name)
    return datetime.strptime(name[5:24], "%Y%m%d_%H%M%S_%f")


def catalog(path, prefix):
    target = path / (prefix + ".json")
    if not target.exists():
        q = dict(
            prefix=prefix[:4] + "_FLAC/" + prefix,
            fields="nextPageToken,items(name,generation,size,md5Hash)",
            maxResults=1000,
        )
        data = []
        while True:
            raw = json.loads(pull(BUCKET + urlencode(q)))
            data += raw.get("items", [])
            if not raw.get("nextPageToken"):
                break
            q["pageToken"] = raw["nextPageToken"]
        target.write_text(json.dumps(data))
    return json.loads(target.read_text())


def gather(meta):
    p = meta / "meta.xlsx"
    if not p.exists():
        p.write_bytes(pull(WORKBOOK))
    if hashlib.sha256(p.read_bytes()).hexdigest() != INPUT:
        raise ValueError("Workbook version")
    wb = load_workbook(p, read_only=True, keep_links=False, data_only=True)
    specs = {}
    detections = {}
    for sheet in wb:
        vessel = sheet.title[:4]
        if sheet.title.endswith("_Array"):
            specs[vessel] = [
                (u[2], u[3], u[6:18:2])
                for u in sheet.iter_rows(min_row=2, max_col=18, values_only=True)
                if u[2] and u[3]
            ]
        elif "_Odonto" in sheet.title:
            for r in sheet.iter_rows(min_row=2, values_only=True):
                if r[12] == 46:
                    detections[vessel, int(r[3])] = (r[1], r[2])
    wb.close()
    assert len(detections) == 63
    objects = {}
    for prefix in ("1705_201710", "1706_201707", "1706_201708", "1706_201709"):
        for f in catalog(meta, prefix):
            n = f["name"].split("/")[-1]
            if not n.endswith(".flac"):
                continue
            assert n not in objects and n.startswith(prefix)
            objects[n] = f
    minute = timedelta(seconds=60)
    times = {n: day(n) for n in objects}
    chosen = []

    def use(n, group, det="-"):
        s = times[n]
        (d,) = [v for a, b, v in specs[n[:4]] if a <= s and s + minute <= b]
        assert all(isinstance(x, (int, float)) for x in d)
        if det != "-":
            a, b = detections[n[:4], det]
            assert a <= s and s + minute <= b
        inputs = objects[n]
        chosen.append(
            [group, n[:4], det, n, inputs["generation"], int(inputs["size"]), inputs["md5Hash"]]
            + [round(d[0] - v, 2) for v in d[1:]]
        )

    def center(vessel, det, group, fracs=(0.5,)):
        a, b = detections[vessel, det]
        possible = [n for n, t in times.items() if n.startswith(vessel) and a <= t and t + minute <= b]
        assert len(possible) >= len(fracs), (det, len(possible))
        for r in fracs:
            target = a + (b - a) * r
            n = min(possible, key=lambda k: (abs(times[k] + minute / 2 - target), k))
            use(n, group, det)

    use("1706_20170716_035021_568.flac", "pilot", 53)
    use("1705_20171028_204027_033.flac", "pilot", 266)
    for det in (35, 39):
        center("1706", det, "july", (0.25, 0.5, 0.75))
    for name in ("1706_20170716_035121_568.flac", "1706_20170716_035221_568.flac"):
        use(name, "july", 53)
    for det in (58, 60, 79):
        center("1706", det, "later")
    for det in (271, 291):
        center("1706", det, "september")
    for det in (246, 264):
        center("1705", det, "october")
    for date in ("0711", "0712", "0713", "0827", "0828"):
        possible = sorted(
            n
            for n, t in times.items()
            if n.startswith("1706_2017" + date)
            and any(
                a <= t and t + minute <= b and d[3] != "NA" and abs(d[0] - d[3] - 38.30) < 0.01
                for a, b, d in specs["1706"]
            )
        )
        use(possible[len(possible) // 2], "early" if date.startswith("07") else "return")
    assert len(set(z[3] for z in chosen)) == len(chosen) == 22
    out = StringIO()
    csv.writer(out, delimiter="\t", lineterminator="\n").writerows([COLUMNS, *chosen])
    return out.getvalue().encode()


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("meta", type=Path)
    p.add_argument("dest", type=Path)
    args = p.parse_args()
    args.meta.mkdir(exist_ok=True, parents=True)
    data = gather(args.meta)
    if args.dest.exists():
        assert args.dest.read_bytes() == data
    else:
        args.dest.write_bytes(data)
    cols = list(csv.DictReader(StringIO(data.decode()), delimiter="\t"))
    print(
        len(cols),
        sum(int(x["bytes"]) for x in cols),
        Counter(x["group"] for x in cols),
        hashlib.sha256(data).hexdigest(),
    )
