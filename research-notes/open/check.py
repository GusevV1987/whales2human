#!/usr/bin/env python3
"""Standard-library checks for the open-theories navigation chapter."""
from __future__ import annotations

import csv
import pathlib
import sys
import re

HERE = pathlib.Path(__file__).resolve().parent
PIN = "9fd51e07215717dc339d3bd649c5a0ab28373ac2"
EXPECTED = [
    "alternating-voices.md",
    "annotation-coverage.md",
    "array-pace.md",
    "bahamas-echo.md",
    "bottom-pressure.md",
    "buzz-ends.md",
    "calf-stay.md",
    "close-lead.md",
    "coda-sonar.md",
    "convergence.md",
    "descent-reinforcement.md",
    "dive-intention.md",
    "dive-windows.md",
    "endings.md",
    "entry-motion.md",
    "fourth-turn.md",
    "gap-transfer.md",
    "guadeloupe.md",
    "hawaii-pace.md",
    "may-boundaries.md",
    "moved-boundary.md",
    "offset.md",
    "one-minute-departure.md",
    "pacific-arrival.md",
    "pair-range.md",
    "paired-descent.md",
    "paired-opening.md",
    "partner-switch.md",
    "recipient-sex.md",
    "reciprocity.md",
    "return-clock.md",
    "role-free.md",
    "shared-rhythm.md",
    "spectral-entry.md",
    "split-switch.md",
    "two-tag-order.md",
    "voice-marker.md",
]
NAMED = ["548", "552", "564", "648", "539", "541", "534", "538", "589", "636", "645"]
LOCAL = re.compile(r"(?:^|[ (])(?:/(?:home|Users|tmp)/|[A-Za-z]:[\\/]|file:[/]{2})",re.M)
def fail(msg: str) -> None:
    print("FAIL:", msg)
    sys.exit(1)


def main() -> None:
    files = sorted(p.name for p in HERE.iterdir() if p.is_file())
    if len(files) > 5:
        fail(f"public folder has {len(files)} files")
    total = sum(p.stat().st_size for p in HERE.iterdir() if p.is_file())
    if total >= 75 * 1024:
        fail(f"public folder is {total} bytes")

    tsv = HERE / "theories.tsv"
    readme = HERE / "README.md"
    if not tsv.is_file() or not readme.is_file():
        fail("README.md or theories.tsv missing")

    with tsv.open(newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    got = [r["file"] for r in rows]
    if sorted(got) != EXPECTED:
        missing = [f for f in EXPECTED if f not in got]
        extra = [f for f in got if f not in EXPECTED]
        fail(f"TSV mismatch missing={missing} extra={extra}")
    if len(rows) != 37:
        fail(f"expected 37 theory rows, got {len(rows)}")
    unlisted = [r["file"] for r in rows if r["in_readme_table"] == "no"]
    if unlisted != ["dive-windows.md"]:
        fail(f"README-absent pages should be only dive-windows.md, got {unlisted}")
    for r in rows:
        if r["main_url"] != f"https://github.com/DenisSergeevitch/whales2human/blob/{PIN}/theories/current/{r['file']}":
            fail(f"bad URL for {r['file']}")

    if any(v.lstrip().startswith(("=", "+", "-", "@")) for r in rows for v in r.values()):
        fail("Unsafe spreadsheet cell")
    text = readme.read_text()
    for name in EXPECTED:
        if name not in text:
            fail(f"README does not mention {name}")
    if "dive-windows.md" not in text:
        fail("README omits dive-windows.md")
    for n in NAMED:
        if f"#{n}" not in text and f"pull/{n}" not in text:
            fail(f"README omits named PR #{n}")
    if PIN not in text:
        fail("README missing main pin")

    blob = ""
    for p in HERE.iterdir():
        if p.is_file() and p.name != "check.py":
            blob += p.read_text(errors="replace")
    if LOCAL.search(blob):
        fail("unexpected local file path")
    classes = [r["index_role"] for r in rows]
    if [classes.count(k) for k in ("lead", "linked", "absent")] != [24, 12, 1]:
        fail("index roles do not match the pinned README")

    print(f"PASS files={len(files)} bytes={total} theories={len(rows)} named={len(NAMED)}")


if __name__ == "__main__":
    main()
