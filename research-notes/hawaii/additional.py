"""Preserve the 2017 hardware while excluding earlier time windows. Metadata only."""

from argparse import ArgumentParser
from hashlib import sha256
import csv
from datetime import timedelta
from io import StringIO
from pathlib import Path
import sys
from subprocess import check_output

sys.path.insert(0, str(Path(__file__).resolve().parent))
from select_files import day, catalog, load_workbook, INPUT, COLUMNS  # noqa:E402

SOURCES = {
    "241": ("vezmenov", "70821d24eb8ea8087591ccc9d1d1dfe197da7821", ["pulse-risk"]),
    "311": ("yesetsissenov", "a2ab9a287182a5f539af13538f44243944164e48", ["hawaii-two-voices"]),
    "301": (
        "BlckLvls",
        "4ebb1b5a7a75a84ef32902708d534a148d539177",
        ["midpoint/" + k for k in ("dev", "test", "check-windows", "extension", "witness")],
    ),
}


def used(directory):
    import re

    earlier = set()
    for k, (owner, ref, artifacts) in SOURCES.items():
        pinned = directory / k
        if not pinned.exists():
            merged = set()
            for f in artifacts:
                url = f"https://raw.githubusercontent.com/{owner}/whales2human/{ref}/experiments/{f}.sha256"
                raw = check_output(
                    ["curl", "--proto", "=https", "--max-filesize", "2000000", "-fsSL", url]
                ).decode()
                merged.update(re.findall(r"1706_2017071[45]_\d{6}_\d{3}\.flac", raw))
            pinned.write_text("".join(x + "\n" for x in sorted(merged)))
        earlier.update(pinned.read_text().splitlines())
    return earlier


def choose(root):
    meta = root / "meta"
    prov = root / "expansion"
    prov.mkdir(exist_ok=True)
    earlier = used(prov)
    assert (
        sha256((root / "selection.tsv").read_bytes()).hexdigest()
        == "6bd28e0c4145907f6163c91b9d7feb9a19e911961266f91c201809d96b1e86ce"
    )
    with (root / "selection.tsv").open() as fin:
        earlier.update(r["filename"] for r in csv.DictReader(fin, delimiter="\t"))
    assert sha256((meta / "meta.xlsx").read_bytes()).hexdigest() == INPUT
    book = load_workbook(meta / "meta.xlsx", read_only=True, data_only=True, keep_links=False)
    spans = [
        (r[3], r[1], r[2])
        for r in book["1706_OdontocetesDetections"].iter_rows(min_row=2, values_only=True)
        if r[12] == 46 and r[3] in (35, 39, 41, 42, 45)
    ]
    book.close()
    assert len(spans) == 5
    records = catalog(meta, "1706_201707")
    ans = []
    for dt in ("14", "15"):
        candidates = []
        for obj in records:
            f = obj["name"].split("/")[-1]
            if not f.startswith("1706_201707" + dt + "_") or not f.endswith(".flac"):
                continue
            t = day(f)
            if any(abs((t - day(v)).total_seconds()) < 60 for v in earlier if v.startswith("1706_")):
                continue
            det = [n for n, s, e in spans if s <= t and t + timedelta(minutes=1) <= e]
            if len(det) == 1:
                candidates.append(
                    [
                        "extension",
                        1706,
                        det[0],
                        f,
                        obj["generation"],
                        obj["size"],
                        obj["md5Hash"],
                        0.98,
                        1.98,
                        38.30,
                        39.26,
                        40.26,
                    ]
                )
        candidates.sort(key=lambda r: r[3])
        print(dt, len(candidates))
        ans.extend(candidates[len(candidates) * (2 * i + 1) // 24] for i in range(12))
    assert len({x[3] for x in ans}) == 24
    assert all((day(q[3]) - day(p[3])).total_seconds() >= 60 for p, q in zip(ans, ans[1:]))
    out = StringIO()
    csv.writer(out, delimiter="\t", lineterminator="\n").writerows([COLUMNS, *ans])
    return out.getvalue().encode()


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Enable assertions")
    a = ArgumentParser(description=__doc__)
    a.add_argument("root", type=Path)
    a.add_argument("target", type=Path)
    o = a.parse_args()
    b = choose(o.root)
    if o.target.exists():
        assert o.target.read_bytes() == b
    else:
        o.target.write_bytes(b)
    print(sha256(b).hexdigest())
