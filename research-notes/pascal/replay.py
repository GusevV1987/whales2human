"""Private robustness check on a different survey. Reuse only our own locked scorer."""

import argparse
from collections import defaultdict
import csv
import hashlib
import io
import json
from datetime import datetime
from pathlib import Path
import sys
import re
import subprocess
from math import gcd
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

PINS = "https://raw.githubusercontent.com/vezmenov/whales2human/b04db12eb4105549e5428a9a5c4e97022ae4004b/experiments/pascal-files.sha256"
ORIGIN = "https://storage.googleapis.com/noaa-passive-bioacoustic/swfsc/audio/pascal/swfsc-pascal_"
TIMES = "https://raw.githubusercontent.com/SAEL-SWFSC/Adrift/b2a26508f8e19e3606fb503770e9b51c05ca07d9/data/AllDetections_wGPS.csv"
MANIFEST = "c5f44aff6779980050d871d84885efd80e299dadc8e90a98187ebf37853355fe"
ANNOTATION = "4722f87af5fb01470adfab5a3a988a8ac84a95f44df38029fee2d720b0698386"
SCRIPTS = {
    "cc_pace.py": "d8481ab5150b264f9651f12540c5bfb7e630708c513da0265f85c42ad30ea362",
    "cc_files.py": "e4c600c1082e6ca7f4f2b2a6215325e93044d70a214e787828911e7ef7a99c88",
}


def verify(val, message):
    if not val:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(url, cap, key, path=None):
    if path is not None and path.exists():
        content = path.read_bytes()
    else:
        content = subprocess.run(
            [
                "curl",
                "-qfsSL",
                "--proto",
                "=https",
                "--retry",
                "3",
                "--max-filesize",
                str(cap),
                "--connect-timeout",
                "12",
                "--max-time",
                "180",
                url,
            ],
            check=True,
            capture_output=True,
        ).stdout
    verify(len(content) <= cap and sha(content) == key, "Archive object changed")
    if path is not None and not path.exists():
        with path.open("xb") as f:
            f.write(content)
    return content


def stamp(name):
    if re.fullmatch(r"\d+\.\d{12}\.flac", name):
        return datetime.strptime(name.split(".")[1], "%y%m%d%H%M%S")
    if re.fullmatch(r"DASBR\d+_\d{8}_\d{6}\.flac", name):
        return datetime.strptime(name.split("_", 1)[1], "%Y%m%d_%H%M%S.flac")
    raise ValueError("Unknown clock")


def inventory(folder):
    text = read(PINS, 3000, MANIFEST, folder / "pascal-files.sha256").decode()
    seen = set()
    for line in text.splitlines():
        drift, name, rev, size, digest = line.split()
        dt = stamp(name)
        verify(
            dt.date() not in seen and rev.isdecimal() and drift.isdecimal(),
            "Invalid selection",
        )
        seen.add(dt.date())
        yield int(drift), name, rev, int(size), digest
    verify(len(seen) == 21, "Wrong number of dates")


def acquire(folder):
    raw = read(TIMES, 90_000_000, ANNOTATION)
    clean = ["drift,utc"]
    for r in csv.DictReader(io.TextIOWrapper(io.BytesIO(raw), encoding="utf-8-sig")):
        if r["DriftName"].startswith("PASCAL_") and r["species"] == "Pm":
            clean.append(str(int(r["DriftName"].split("_")[-1])) + "," + r["UTC"])
    verify(len(clean) == 121238, "Unexpected row count")
    dest = folder / "timing.csv"
    filtered = ("\n".join(clean) + "\n").encode()
    if not dest.exists():
        with dest.open("xb") as stream:
            stream.write(filtered)
    verify(dest.read_bytes() == filtered, "Different UTC table")
    print("Timestamp-only digest", sha(filtered))
    for d, n, version, size, key in inventory(folder):
        loc = folder / "data" / n
        url = f"{ORIGIN}{d}/audio/{n}?generation={version}"
        raw = read(url, size, key, loc)
        verify(len(raw) == size, "Size")
        inf = sf.info(loc)
        print(n, inf.samplerate, inf.frames, inf.channels, flush=True)
    print("PASCAL_READY")


def adapt(path, pace):
    info = sf.info(path)
    verify(info.channels == 2 and info.subtype == "PCM_16", "Channels or sample format")
    if info.samplerate in (256000, 288000, 576000):
        return pace.load(path)
    hz = info.samplerate
    verify(hz in (96000, 192000), "Unexpected rate")
    # Identical phase convention and block size as the frozen load(), accepting the SM2+ rate.
    with sf.SoundFile(path) as audio:
        step = gcd(hz, pace.FS)
        out = []
        for i in range(0, len(audio), 10 * hz):
            j = min(len(audio), i + 10 * hz)
            left = max(0, i - hz // 20)
            right = min(j + hz // 20, len(audio))
            audio.seek(left)
            samples = audio.read(right - left, dtype="float32")
            z = resample_poly(samples.T, pace.FS // step, hz // step, axis=1)
            out.append(
                z[:, (i - left) * pace.FS // hz : (j - left) * pace.FS // hz].copy()
            )
    return np.concatenate(out, axis=1)


def run(folder, code):
    for f, key in SCRIPTS.items():
        verify(sha((code / f).read_bytes()) == key, "Require the locked scorer")
    sys.path.insert(0, str(code.resolve()))
    import cc_pace as pace

    times = defaultdict(list)
    verify(
        sha((folder / "timing.csv").read_bytes())
        == "1d22d45044d95b3cf334e5584bfb607640ccf39e5ac19ab01bbbd565f11111b3",
        "Timestamp digest",
    )
    with (folder / "timing.csv").open() as f:
        for r in csv.DictReader(f):
            times[int(r["drift"])].append(datetime.fromisoformat(r["utc"]))
    for t in times.values():
        t.sort()
    files = list(inventory(folder))
    for split in ("pilot", "test"):
        out = folder / (split + ".jsonl")
        previous = (
            [json.loads(x) for x in out.read_text().splitlines()]
            if out.exists()
            else []
        )
        selected = [t for t in files if (t[0] in (18, 20, 27)) == (split == "pilot")]
        verify(len(selected) == (3 if split == "pilot" else 18), "Split")
        verify(
            [x["name"] for x in previous] == [t[1] for t in selected[: len(previous)]],
            "Unexpected completion state",
        )
        with out.open("a") as stream:
            for d, n, rev, size, key in selected[len(previous) :]:
                path = folder / "data" / n
                verify(
                    path.stat().st_size == size and sha(path.read_bytes()) == key,
                    "Recording",
                )
                x = adapt(path, pace)
                tf = stamp(n)
                meta = sf.info(path)
                result = dict(
                    name=n,
                    drift=d,
                    date=str(tf.date()),
                    hz=meta.samplerate,
                    frames=meta.frames,
                    alignment=pace.alignment(times[d], tf, x[0]),
                )
                verify(result["alignment"]["rows"] >= 50, "Marker selection differs")
                result["displaced"] = pace.analyze(
                    np.stack([x[0, : -pace.FS], x[1, pace.FS :]]), 10.0
                )
                result["original"] = pace.analyze(x, 10.0, True)
                print(json.dumps(result, sort_keys=True), file=stream, flush=True)
                del x, result
                print(split, n, "processed", flush=True)
    print("PASCAL_TIMING_COMPLETE")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--code", type=Path)
    a = p.parse_args()
    if a.code:
        run(a.folder, a.code)
    else:
        (a.folder / "data").mkdir(parents=True, exist_ok=True)
        acquire(a.folder)
