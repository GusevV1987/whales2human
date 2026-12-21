"""Read-only bounded fetch of public source ledgers for offline comparison."""

import re
import sys
import json
import subprocess
import concurrent.futures
from pathlib import Path
from collections import Counter
from tempfile import NamedTemporaryFile

cache = Path(sys.argv[1]).resolve().parent.parent / "ledgers"
cache.mkdir(exist_ok=True, parents=True)


def one(p):
    if (
        not re.fullmatch("[0-9a-f]{40}", p["head"])
        or not p["repo"]
        or any(piece in (".", "..") for piece in p["repo"].split("/"))
        or not re.fullmatch("[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+", p["repo"])
    ):
        return (p["number"], "unmapped")
    dst = cache / (p["head"] + ".md")
    if dst.exists() and dst.read_bytes().startswith(b"# Sources"):
        return (p["number"], "cached")
    url = f"https://raw.githubusercontent.com/{p['repo']}/{p['head']}/SOURCES.md"
    r = subprocess.run(
        [
            "curl",
            "-q",
            "--proto",
            "=https",
            "-fsS",
            "--max-time",
            "30",
            "--max-filesize",
            "250000",
            "--retry",
            "2",
            url,
        ],
        capture_output=True,
    )
    if r.returncode:
        return (p["number"], f"failed {r.returncode}")
    if not r.stdout.startswith(b"# Sources"):
        return (p["number"], "unknown format")
    with NamedTemporaryFile(dir=cache, suffix=".part", delete=False) as dest:
        dest.write(r.stdout)
    Path(dest.name).replace(dst)
    return (p["number"], "retrieved")


paths = Path(sys.argv[1])
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as workers:
    results = list(workers.map(one, map(json.loads, paths.read_text().splitlines())))

print(Counter(v for k, v in results))
print([r for r in results if r[1] not in ("cached", "retrieved")])
