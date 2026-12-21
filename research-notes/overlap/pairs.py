"""Select simultaneous windows on two different NOAA recorders, from catalogs only."""

from argparse import ArgumentParser
from bisect import bisect_left
from collections import defaultdict
import csv
from datetime import datetime, timedelta
from hashlib import sha256
import json
import re
from pathlib import Path
import sys

FILES = {
    "cces": (
        "cces/coverage/gcs.tsv",
        "0e77ea3245efe3627d3b6a0be9e60049d4fc587e2353f74ec10dfa4256ab8327",
    ),
    "pascal": (
        "series/pascal.tsv",
        "4da646b97155d30686360e3d883e21e318f635b4dc672af032478681013f7abc",
    ),
}
MARKS = {
    "cces": (
        "cces/data/pm-time.csv",
        "a31cbe6ca49e4c006ab5fb6c075011ed2837079dafc7eb487502c7db69dea305",
    ),
    "pascal": (
        "pascal/timing.csv",
        "1d22d45044d95b3cf334e5584bfb607640ccf39e5ac19ab01bbbd565f11111b3",
    ),
}
LAST = "8aa3ee7f5069f4f547793bde0439143e634271d619cd9b0ae1990a999018487b"
SECOND = timedelta(seconds=1)


def stamp(serial):
    match = re.fullmatch(r"(SM3-\d+_0[+_]1|DASBR\d+)_(\d{8}_\d{6})\.flac", serial)
    if match:
        return datetime.strptime(match[2], "%Y%m%d_%H%M%S"), match[1].split("_")[0]
    match = re.fullmatch(r"(\d+)\.(\d{12})(?:\.1)?\.flac", serial)
    if not match:
        raise ValueError("Unknown filename clock")
    return datetime.strptime(match[2], "%y%m%d%H%M%S"), match[1]


def read(root, pin, sep):
    name, digest = pin
    p = root / name
    if sha256(p.read_bytes()).hexdigest() != digest:
        raise ValueError(name)
    with p.open(newline="") as stream:
        yield from csv.reader(stream, delimiter=sep)


def more(root):
    # Station 29 has audio but no Pm entries in this version of the table.
    path = root / "overlap/29.json"
    if not path.exists():
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "series"))
        from inventory import catalog

        raw = json.dumps(sorted(catalog(29))).encode()
        if sha256(raw).hexdigest() != LAST:
            raise ValueError("Updated inventory")
        path.parent.mkdir(exist_ok=True)
        with path.open("xb") as f:
            f.write(raw)
    if sha256(path.read_bytes()).hexdigest() != LAST:
        raise ValueError("Station 29")
    return json.loads(path.read_bytes())


def hits(times, start, stop):
    return bisect_left(times, stop - 5 * SECOND) - bisect_left(
        times, start + 5 * SECOND
    )


def count(pairs):
    return dict(
        windows=len(pairs),
        instruments=len({tuple(sorted([a[1], b[1]])) for a, b, *_ in pairs}),
        deployments=len({tuple(sorted([a[2], b[2]])) for a, b, *_ in pairs}),
        dates=len({b[0].date() for a, b, *_ in pairs}),
    )


def measure(root, survey):
    listing = read(root, FILES[survey], "\t")
    next(listing)
    catalog = list(listing)
    if survey == "pascal":
        catalog.extend(more(root))
    records = sorted((*stamp(name), int(k), name) for k, name, *_ in catalog)
    stations = set(r[2] for r in records)
    signs = read(root, MARKS[survey], ",")
    assert next(signs) == ["drift", "utc"]
    sets = defaultdict(set)
    for k, z in signs:
        sets[int(k)].add(datetime.fromisoformat(z))
    times = {k: sorted(rows) for k, rows in sets.items()}
    candidates = []
    for i, b in enumerate(records):
        j = i - 1
        while j >= 0 and records[j][0] >= b[0] - 90 * SECOND:
            a = records[j]
            j -= 1
            if a[1] == b[1] or a[2] == b[2]:
                continue
            z = a[0] + 120 * SECOND
            na, nb = (hits(times.get(tag, ()), b[0], z) for tag in (a[2], b[2]))
            candidates.append((a, b, na, nb))
    known = [
        r
        for r in candidates
        if r[0][3] == "1677738025.160925063950.flac"
        and r[1][3] == "1678016538.160925063958.flac"
    ]
    assert len(known) == int(survey == "pascal")
    ready = [v for v in candidates if min(v[2:]) >= 12]
    result = dict(
        files=len(records),
        deployments=len(stations),
        instruments=len({a[1] for a in records}),
        no_audio=sorted(set(times) - stations),
        no_marks=sorted(stations - set(times)),
        thresholds={
            str(k): count([v for v in candidates if min(v[2:]) >= k])
            for k in (0, 1, 12, 30)
        },
        example=[v[2:] for v in known],
    )
    return result, ready, known


def test():
    t = datetime(2018, 1, 1)
    times = [t + SECOND * s for s in [4, 5, 24, 25]]
    assert hits(times, t, t + SECOND * 30) == 2
    assert (
        stamp("1678016538.160925063958.flac")[0]
        - stamp("1677738025.160925063950.flac")[0]
        == SECOND * 8
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    p = ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    args = p.parse_args()
    test()
    print(json.dumps({s: measure(args.data, s)[0] for s in FILES}, indent=2))
