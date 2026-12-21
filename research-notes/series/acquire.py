"""Fetch and validate the selected PASCAL FLACs, never the entire archive."""

from argparse import ArgumentParser
from base64 import b64encode
from collections import defaultdict, Counter
from datetime import timedelta
from hashlib import sha256, md5
from pathlib import Path
import json
from subprocess import check_output
import sys
import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inventory import prepare, pascal_time, inventory  # noqa:E402
from replay import ORIGIN  # noqa:E402

CATALOG = "4da646b97155d30686360e3d883e21e318f635b4dc672af032478681013f7abc"


def sample(root):
    if sha256((root / "series/pascal.tsv").read_bytes()).hexdigest() != CATALOG:
        raise ValueError("PASCAL catalog")
    pilot = {
        str(pascal_time(name).date())
        for d, name, *_ in inventory(root / "pascal")
        if d in (18, 20, 27)
    }
    rows = [
        v
        for v in prepare(root)
        if v["group"] in ("other-date", "seen-date")
        and v["day"] not in pilot
        and v["usable"] >= 20
    ]
    assert Counter(v["group"] for v in rows) == {"other-date": 17, "seen-date": 174}
    assert len(set(r["filename"] for r in rows)) == len(rows)
    for r in rows:
        assert int(r["station"]) not in (18, 20, 27) and int(r["generation"]) > 0
        assert 0 < int(r["bytes"]) < 180_000_000
        assert str(pascal_time(r["filename"]).date()) == r["day"]
    return sorted(
        rows, key=lambda r: (r["group"], r["day"], int(r["station"]), r["filename"])
    )


def obtain(row, folder):
    path = folder / row["filename"]
    if path.exists():
        content = path.read_bytes()
    else:
        url = (
            ORIGIN
            + str(int(row["station"]))
            + "/audio/"
            + path.name
            + "?generation="
            + str(int(row["generation"]))
        )
        content = check_output(
            [
                "curl",
                "-qfsSL",
                "--proto",
                "=https",
                "--max-time",
                "210",
                "--retry",
                "3",
                "--max-filesize",
                "180000000",
                url,
            ]
        )
    if (
        len(content) != int(row["bytes"])
        or not content.startswith(b"fLaC")
        or b64encode(md5(content).digest()).decode() != row["md5"]
    ):
        raise ValueError("Unexpected archive object " + path.name)
    if not path.exists():
        temp = path.with_suffix(".partial")
        temp.write_bytes(content)
        temp.replace(path)
    return path, sha256(content).hexdigest()


def signature(path):
    digest = sha256()
    with sf.SoundFile(path) as f:
        assert (
            f.channels == 2
            and f.subtype == "PCM_16"
            and f.samplerate in (96000, 192000, 256000, 288000, 576000)
        )
        for x in f.blocks(blocksize=120000, dtype="int16"):
            digest.update(np.ascontiguousarray(x[:, 0], dtype="<i2"))
        return dict(pcm=digest.hexdigest(), rate=f.samplerate, frames=f.frames)


def check(d, name, meta, seen, ranges, prior=False):
    start = pascal_time(name)
    # For overlap only, round outwards at the last microsecond.
    end = start + timedelta(
        microseconds=(10**6 * meta["frames"] + meta["rate"] - 1) // meta["rate"]
    )
    if not prior and start.date() != (end - timedelta(microseconds=1)).date():
        return "date"
    if meta["pcm"] in seen:
        return "duplicate"
    if any(a < end and start < b for a, b in ranges[d]):
        return "overlap"
    if meta["frames"] < meta["rate"] * 62:
        return "short"
    seen.add(meta["pcm"])
    ranges[d].append((start, end))
    return "keep"


def run(root):
    folder = root / "series/audio"
    folder.mkdir(parents=True, exist_ok=True)
    rows = sample(root)
    print(
        "Selected", len(rows), "bytes", sum(int(r["bytes"]) for r in rows), flush=True
    )
    seen = set()
    ranges = defaultdict(list)
    for d, n, rev, size, key in inventory(root / "pascal"):
        path = root / "pascal/data" / n
        assert sha256(path.read_bytes()).hexdigest() == key
        status = check(d, n, signature(path), seen, ranges, prior=True)
        assert status == "keep", (n, status)
    checked = []
    for i, r in enumerate(rows, 1):
        file, key = obtain(r, folder)
        meta = signature(file)
        status = check(int(r["station"]), file.name, meta, seen, ranges)
        checked.append(dict(r, **meta, status=status, sha256=key))
        print(i, file.name, meta["rate"], meta["frames"], status, flush=True)
    pin = root / "series/versions.json"
    saved = (json.dumps(checked, sort_keys=True, indent=2) + "\n").encode()
    if pin.exists():
        if pin.read_bytes() != saved:
            raise ValueError("Versions changed")
    else:
        pin.write_bytes(saved)
    print(
        "Input digest",
        sha256(saved).hexdigest(),
        dict(Counter(x["status"] for x in checked)),
    )
    print("SERIES_INPUTS_COMPLETE")


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path)
    a = ap.parse_args()
    run(a.root)
