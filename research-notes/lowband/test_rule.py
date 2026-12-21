"""Small checks for the low-band note. Hashes required inputs and no other files."""

from __future__ import annotations

import argparse
import hashlib
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from spectrum import (
    EXTRA,
    FS,
    HASHES,
    HANN,
    LAUNCH,
    N,
    SEVEN,
    band_powers,
    ratio_of,
    self_test,
)


def fail(message):
    print(message, file=sys.stderr)
    raise SystemExit(1)


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def prose_of(path):
    fence = False
    lines = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("```"):
            fence = not fence
            continue
        if not fence:
            lines.append(line)
    body = "\n".join(lines)
    return re.sub(r"https?://\S+", "", body)


def check_note():
    body = prose_of(Path(__file__).with_name("README.md"))
    if ";" in body:
        fail("readme prose contains a semicolon")
    if ":" in body:
        fail("readme prose contains a colon outside a URL")


def check_manifest():
    sheets = {name + ".xls" for name in LAUNCH + EXTRA}
    audio = {name + ".flac" for name in SEVEN}
    if set(HASHES) != sheets | audio:
        fail("hash manifest is not exactly the required 28 files")
    if len(HASHES) != 28 or len(sheets) != 21 or len(audio) != 7:
        fail("required count changed")


def synthetic_plant():
    if 4 * FS / N != 1000 or 32 * FS / N != 8000:
        fail("band centers moved")
    low = band_powers([math.sin(2.0 * math.pi * 1000.0 * i / FS) for i in range(N)], verify=True)
    high = band_powers([math.sin(2.0 * math.pi * 8000.0 * i / FS) for i in range(N)], verify=True)
    if not (low["match"] and high["match"]):
        fail("direct sums disagreed")
    if not (ratio_of(low["low"], low["high"]) > ratio_of(high["low"], high["high"])):
        fail("1000 Hz did not outrank 8000 Hz")
    import numpy as np

    noise = np.random.default_rng(20261221).uniform(-0.05, 0.05, N)

    def burst(freq):
        samples = [
            float(noise[i]) + 0.2 * HANN[i] * math.sin(2.0 * math.pi * freq * i / FS)
            for i in range(N)
        ]
        return band_powers(samples, verify=True)

    base = band_powers([HANN[i] * float(noise[i]) for i in range(N)], verify=True)
    planted = burst(1000.0)
    other = burst(8000.0)
    if not (
        planted["match"]
        and other["match"]
        and base["match"]
        and ratio_of(planted["low"], planted["high"]) > ratio_of(base["low"], base["high"])
        and ratio_of(planted["low"], planted["high"]) > ratio_of(other["low"], other["high"])
    ):
        fail("synthetic plant did not raise the low band")


def check_inputs(args):
    folders = {
        "launch": Path(args.launch),
        "extra": Path(args.extra),
        "audio-a": Path(args.audio_a),
        "audio-b": Path(args.audio_b),
    }
    opened = []
    for name in LAUNCH:
        opened.append(folders["launch"] / f"{name}.xls")
    for name in EXTRA:
        opened.append(folders["extra"] / f"{name}.xls")
    for name in SEVEN:
        folder = folders["audio-a"] if name.startswith("sw140a_") else folders["audio-b"]
        opened.append(folder / f"{name}.flac")
    if len(opened) != 28 or len({path.name for path in opened}) != 28:
        fail("opener list is not the required set")
    for path in opened:
        expected = HASHES.get(path.name)
        if expected is None or not path.is_file() or sha256_file(path) != expected:
            fail(f"required digest failed for {path.name}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--launch")
    parser.add_argument("--extra")
    parser.add_argument("--audio-a")
    parser.add_argument("--audio-b")
    args = parser.parse_args()
    check_note()
    check_manifest()
    self_test()
    synthetic_plant()
    supplied = [args.launch, args.extra, args.audio_a, args.audio_b]
    if any(supplied) and not all(supplied):
        fail("pass all four directories or none")
    if all(supplied):
        check_inputs(args)
        print("inputs match")
    print("lowband ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
