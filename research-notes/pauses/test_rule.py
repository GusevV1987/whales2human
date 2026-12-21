"""Small checks for the pause note. Hashes required inputs and refuses extras."""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import run_calibration

LAUNCH = (
    "sw140a_Coda_15.xls",
    "sw140a_Coda_16.xls",
    "sw140a_Coda_2.xls",
    "sw140a_Coda_3.xls",
    "sw140b_Coda_11.xls",
    "sw140b_Coda_12.xls",
    "sw140b_Coda_13.xls",
    "sw140b_Coda_14.xls",
    "sw140b_Coda_25.xls",
    "sw140b_Coda_27.xls",
    "sw140b_Coda_28.xls",
    "sw140b_Coda_30.xls",
    "sw140b_Coda_31.xls",
    "sw140b_Coda_33.xls",
    "sw140b_Coda_36.xls",
    "sw140b_Coda_38.xls",
    "sw140b_Coda_7.xls",
    "sw140b_Coda_8.xls",
    "sw143a_Coda_1.xls",
    "sw143a_Coda_2.xls",
    "sw143a_Coda_3.xls",
    "sw143a_Coda_4.xls",
    "sw143a_Coda_5.xls",
    "sw143a_Coda_6.xls",
    "sw143a_Coda_7.xls",
    "sw143a_Coda_8.xls",
    "sw143a_Coda_9.xls",
)
SCREEN = (
    "sw140b_Coda_19.xls",
    "sw140b_Coda_21.xls",
    "sw140b_Coda_26.xls",
)
S01_NAME = "DominicaCodas.csv"
S88A_NAME = "dswp-2014-2016-retagged-maor-2025.csv"
EXPECTED = {
    "s01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "s88a": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "s04": "80bfa42d536342f252523dec03470d736e6ac9a76d6f4f31a718e9a52b020ff0",
    "screen": "ac91980f4039c62d7a1f55e0e74cfa6f43461455016d78d4e117fd2202c6499d",
}


def fail(message):
    print(message, file=sys.stderr)
    raise SystemExit(1)


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def combined_hash(paths):
    digest = hashlib.sha256()
    for path in paths:
        digest.update(path.name.encode("utf-8"))
        digest.update(sha256_file(path).encode("ascii"))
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
    body = re.sub(r"https?://\S+", "", body)
    return body


def check_note():
    body = prose_of(Path(__file__).with_name("README.md"))
    if ";" in body:
        fail("readme prose contains a semicolon")
    if ":" in body:
        fail("readme prose contains a colon outside a URL")


def check_calibration():
    result = run_calibration()
    if not result["pass"] or result["seed"] != 20261221:
        fail("calibration did not pass")
    names = [item["name"] for item in result["checks"]]
    if names != [
        "unit_arrows",
        "planted_shortage",
        "clock_null",
        "age_split",
        "decision_labels",
    ]:
        fail("calibration order changed")
    labels = result["checks"][-1]["labels"]
    if labels != {
        "arrow": "falsifies_immediate_holdback",
        "competitor": "prior_competitor_holds",
    }:
        fail("decision labels changed")


def exact_xls(directory, expected):
    found = sorted(path.name for path in Path(directory).glob("*.xls"))
    wanted = sorted(expected)
    if found != wanted:
        extra = sorted(set(found) - set(wanted))
        missing = sorted(set(wanted) - set(found))
        fail(f"worksheet set mismatch extra={extra} missing={missing}")
    return [Path(directory) / name for name in wanted]


def check_inputs(args):
    s01 = Path(args.s01)
    s88a = Path(args.s88a)
    if s01.name != S01_NAME or s88a.name != S88A_NAME:
        fail("required table names differ")
    if sha256_file(s01) != EXPECTED["s01"] or sha256_file(s88a) != EXPECTED["s88a"]:
        fail("table digest mismatch")
    launch = exact_xls(args.s04, LAUNCH)
    screen = exact_xls(args.screen, SCREEN)
    if combined_hash(launch) != EXPECTED["s04"] or combined_hash(screen) != EXPECTED["screen"]:
        fail("worksheet roll mismatch")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--s01")
    parser.add_argument("--s88a")
    parser.add_argument("--s04")
    parser.add_argument("--screen")
    args = parser.parse_args()
    check_note()
    check_calibration()
    supplied = [args.s01, args.s88a, args.s04, args.screen]
    if any(supplied) and not all(supplied):
        fail("pass all four input paths or none")
    if all(supplied):
        check_inputs(args)
        print("inputs match")
    print("pauses ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
