"""Read only the ten selected waveforms from NOAA. Keep downloaded material outside Git."""

from argparse import ArgumentParser
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from sensors import FS, cc, line, measure  # noqa:E402
from separation import trial  # noqa:E402

sys.path.insert(0, str(here.parent / "series"))
from acquire import obtain, signature  # noqa:E402

HEADER = "a757ff40a36f9fd737b5e5819bc8f1c0558aec4be9b69991c7a2cb401cff360f"


def analyze(root):
    chosen = []
    overview = trial(root, chosen)
    if len(chosen) != 5:
        raise ValueError("Recheck selection")
    with (root / "series/pascal.tsv").open() as f:
        index = {r["filename"]: r for r in csv.DictReader(f, delimiter="\t")}
    folder = root / "overlap/audio"
    folder.mkdir(exist_ok=True, parents=True)
    headers = {}
    for a, b, *_ in chosen:
        for start, serial, station, name in [a, b]:
            if name in headers or int(index[name]["station"]) != station:
                raise ValueError("Unexpected inventory")
            path, digest = obtain(index[name], folder)
            headers[name] = dict(sha256=digest, **signature(path))
    if sha256(json.dumps(headers, indent=2).encode()).hexdigest() != HEADER:
        raise ValueError("Unexpected files")
    results = []
    for a, b, left, right in chosen:
        offset = int((b[0] - a[0]).total_seconds())
        delays = (offset, 0)
        rate = 288000
        end = min(
            headers[obj[3]]["frames"] - delay * rate
            for obj, delay in zip((a, b), delays)
        )
        h = (end - 4 * rate) // (2 * rate)
        stats = []
        trains = []
        for r, d in zip((a, b), delays):
            assert headers[r[3]]["rate"] == rate
            data = cc.load(folder / r[3])
            train, counts = measure(data, (2 + h + d) * FS, h)
            trains.append(train)
            stats.append(counts)
            del data
        score = line.check(*trains, h)
        results.append(
            dict(files=[a[3], b[3]], selection=[left, right], h=h, flow=stats, **score)
        )
        print(a[3], score["status"], score["forward"]["hits"], flush=True)
    return dict(survey=overview, pairs=results)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    p = ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    report = analyze(args.data)
    with args.output.open("x") as out:
        json.dump(report, out, indent=2, allow_nan=False)
