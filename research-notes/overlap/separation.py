"""Screen bracketed recorder separations in memory. Never write a navigation record."""

from argparse import ArgumentParser
import csv
from collections import Counter
from datetime import datetime, timedelta
from hashlib import sha256
from io import StringIO
import json
from math import atan2, cos, radians, sin, sqrt
from pathlib import Path
from subprocess import check_output
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pairs import measure  # noqa: E402

PINS = {
    22: (
        "1744966236259704",
        "f25e19a4eff90a6345f1fd0d558af75207b91c57c2c3f85ee075baffff532a4c",
    ),
    23: (
        "1744971139383691",
        "e4db3b94ed43ea393b5113aeed02e78621d800cc06853f9aea87285dae3e7545",
    ),
    24: (
        "1744976039800598",
        "156eaab6133e4a1a1508f9e318b1b41443ef4d8a87b89602f9e2ec08897bafe8",
    ),
    25: (
        "1744980745085348",
        "43ea9cb8ecaed8a580a86c15cc97c91402c5c4cedde2b3761ce4e2922d068d84",
    ),
    26: (
        "1744982971992178",
        "ae45b723ce77e1b7cbe10b27f7278310f8b54a2df8b5088604297639c59049bd",
    ),
    27: (
        "1744985189014504",
        "b79a86c3f5c59db387a413ea9731f4dab753023a87570bbb85c93fe0dad8c718",
    ),
    28: (
        "1744990486712825",
        "b21adf1b451dbf247576a5e5dfdc5fb72001d260d50d08ef2a37166c312aff37",
    ),
}


def fetch(i):
    version, key = PINS[i]
    url = (
        "https://storage.googleapis.com/noaa-passive-bioacoustic/swfsc/audio/"
        f"pascal/swfsc-pascal_{i}/ancillary/nav_files/nav_depth.csv?generation={version}"
    )
    raw = check_output(
        [
            "curl",
            "-qfsSL",
            "--proto",
            "=https",
            "--max-time",
            "90",
            "--retry",
            "2",
            "--max-filesize",
            "9000000",
            url,
        ]
    )
    if sha256(raw).hexdigest() != key:
        raise ValueError("Navigation digest changed")
    rows = {}
    for x in csv.DictReader(StringIO(raw.decode("utf-8-sig"))):
        try:
            t = datetime.fromisoformat(x["Timestamp"])
            y, z = float(x["Latitude"]), float(x["Longitude"])
        except (TypeError, ValueError):
            continue
        if not (-90 <= y <= 90 and -180 <= z <= 180 and y != 0 and z != 0):
            continue
        point = radians(y), radians(z)
        if t in rows and rows[t] != point:
            raise ValueError("Inconsistent fixes")
        rows[t] = point
    return rows


def distance(a, b):
    y, x = a
    w, z = b
    h = sin((w - y) / 2) ** 2 + cos(y) * cos(w) * sin((z - x) / 2) ** 2
    return 12742 * atan2(sqrt(h), sqrt(max(0, 1 - h)))


def support(track, t):
    hour = timedelta(hours=1)
    before = max((v for v in track if t - hour <= v < t), default=None)
    after = min((v for v in track if t < v <= t + hour), default=None)
    if before is None or after is None:
        return []
    return [track[v] for v in (before, t, after) if v in track]


def trial(root, selected=None):
    _, cc, _ = measure(root, "cces")
    if cc:
        raise ValueError("Unexpected CCES result, fix recorder set before evaluation")
    _, ready, example = measure(root, "pascal")
    trials = ready + [x for x in example if x not in ready]
    assert {x[i][2] for x in trials for i in (0, 1)} == set(PINS)
    fixes = {k: fetch(k) for k in PINS}
    bands = Counter()
    allowed = Counter({d: 0 for d in (5, 20, 50)})
    known = None
    for row in trials:
        a, b, na, nb = row
        t = b[0] + (a[0] + timedelta(seconds=120) - b[0]) / 2
        aa, bb = [support(fixes[i], t) for i in (a[2], b[2])]
        km = min((distance(u, v) for u in aa for v in bb), default=None)
        band = (
            "missing"
            if km is None
            else next(
                (f"up to {u} km" for u in (5, 20, 50, 100, 200, 500) if km <= u),
                "over 500 km",
            )
        )
        if row in example:
            known = band
        if min(na, nb) >= 12:
            bands[band] += 1
            if km is not None:
                if km <= 20 and selected is not None:
                    selected.append(row)
                for d in allowed:
                    allowed[d] += int(km <= d)
    return dict(
        filesets=len(ready),
        brackets=len(ready) - bands["missing"],
        cumulative=allowed,
        bands=bands,
        eight_second_example=known,
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    p = ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    args = p.parse_args()
    assert 111 < distance((0, 0), (radians(1), 0)) < 112
    print(json.dumps(trial(args.data), indent=2))
