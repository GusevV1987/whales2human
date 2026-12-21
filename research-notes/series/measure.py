"""Measure and audit closed prefixes in each archive. Keep case rows outside Git."""

from argparse import ArgumentParser
from collections import Counter
from base64 import b64encode
from hashlib import md5, sha256
from math import gcd, ceil
from pathlib import Path
import json
import sys

import soundfile as sf
import numpy as np
from scipy.signal import resample_poly

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "series"))
from series_checks import sources  # noqa:E402
from phase import locked, forecast, trace, proposal, FS  # noqa:E402
import survey  # noqa:E402
from alignment import clock  # noqa:E402

SETS = ("development", "other-date", "seen-date", "cces", "pascal")


def choose(root, code, part):
    if part in {"other-date", "seen-date"}:
        return [item for tag, item in sources(root) if tag == part]
    if part == "development":
        return [
            (
                "cces",
                4,
                root / "repeat/audio" / "SM3-3_0_1_20180810_043200.flac",
                "7ad315bc809ad00a52f41d2791dde518a2aedeca8b87e1d1e408b9336e2760a6",
            )
        ]
    return [r for r in survey.inputs(root, code) if r[0] == part]


def prefix(path, issue):
    """Read no native sample at or after issue, even inside filter padding."""
    pieces = []
    with sf.SoundFile(path) as f:
        hz = f.samplerate
        stop = ceil(issue * hz / FS)
        assert stop <= len(f) and (stop - 1) * FS < issue * hz <= stop * FS
        g = gcd(hz, FS)
        for i in range(0, stop, hz * 10):
            j = min(stop, i + hz * 10)
            first = max(0, i - hz // 20)
            last = min(stop, j + hz // 20)
            f.seek(first)
            x = f.read(last - first, dtype="float32").T
            assert x.shape == (2, last - first) and f.tell() <= stop
            y = resample_poly(x, FS // g, hz // g, axis=1)
            pieces.append(y[:, (i - first) * FS // hz : (j - first) * FS // hz].copy())
    return np.concatenate(pieces, axis=1)[:, : int(issue)]


def observe(det, x, spacing):
    hits, part, screen = det.detect(x, spacing)
    n = x.shape[1]
    counts, rows = forecast(det, hits, part, n, spacing)
    return dict(detection=screen, counts=counts, rows=rows)


def early_check(det, path, n, spacing, r):
    cut = prefix(path, r["issue"])
    assert cut.shape[1] <= r["issue"]
    hits, partial, _ = det.detect(cut, spacing)
    line = trace(det, hits, partial, n, spacing)
    again = proposal(det, line, r["t"], n, Counter())
    if again is None or any(r[k] != v for k, v in again.items()):
        raise ValueError(("Decision not reproduced", path.name, r["t"], again))


def run(det, item, all_times):
    cohort, d, p, checksum = item
    raw = p.read_bytes()
    digest = sha256(raw).hexdigest()
    if checksum not in (digest, b64encode(md5(raw).digest()).decode()):
        raise ValueError("File identity " + p.name)
    del raw
    spacing = 10.0 if cohort == "pascal" else det.SPACING[10 if d == 18 else d]
    info = sf.info(p)
    time = clock(p.name)
    recording = survey.replay.adapt(p, det)
    alignment = det.alignment(all_times[cohort, d], time, recording[0])
    result = dict(
        name=p.name,
        station=d,
        day=str(time.date()),
        device=p.name.split(".")[0].split("_")[0],
        spacing=spacing,
        hz=info.samplerate,
        frames=info.frames,
        checksum=digest,
        alignment=alignment,
    )
    if not alignment["ok"]:
        return result
    result["displaced"] = observe(
        det, np.stack([recording[0, :-FS], recording[1, FS:]]), spacing
    )
    observed = observe(det, recording, spacing)
    n = recording.shape[1]
    del recording
    count = 0
    for r in observed["rows"]:
        early_check(det, p, n, spacing, r)
        count += 1
    result.update(observed, prefix=count)
    return result


def gate(p):
    checks = list(map(json.loads, p.read_text().splitlines()))
    assert len(checks) == 7 and {e["spacing"] for e in checks} == {
        4.82,
        4.88,
        4.89,
        5.03,
        9.1,
        9.9,
        10.0,
    }
    for r in checks:
        entries = r["counts"]
        if not (
            r["passed"]
            and entries["pair"]["files"] >= 1
            and entries["pair-wide"]["files"] >= 12
            and all(
                entries[m]["issues"] == 0
                for m in ("solo", "echo", "ripple", "variable")
            )
        ):
            raise ValueError("Simulation support")


def main(root, code, selected):
    det, _ = locked(code)
    all_times = survey.times(root)
    out = root / "series/phase"
    out.mkdir(parents=True, exist_ok=True)
    gate(root / "series/simulations.jsonl")
    delivered = []
    for part in selected:
        records = choose(root, code, part)
        assert len(records) == dict(zip(SETS, (1, 17, 162, 137, 18)))[part]
        store = out / part
        store.mkdir(exist_ok=True)
        for i, item in enumerate(records, 1):
            path = store / (item[2].name + ".json")
            if not path.exists():
                result = run(det, item, all_times)
                temp = path.with_suffix(".partial")
                temp.write_text(json.dumps(result, sort_keys=True) + "\n")
                temp.replace(path)
            note = json.loads(path.read_bytes())
            assert note["name"] == item[2].name and note["station"] == item[1]
            assert note.get("prefix", 0) == len(note.get("rows", []))
            print(part, i, "of", len(records), path.stem, flush=True)
        content = b"".join(
            (store / (r[2].name + ".json")).read_bytes() for r in records
        )
        destination = out / (part + ".jsonl")
        if destination.exists():
            assert destination.read_bytes() == content
        else:
            destination.write_bytes(content)
        delivered.append([part, sha256(content).hexdigest()])
    print("MIDPOINT_PREFIXES_COMPLETE", delivered)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("code", type=Path)
    p.add_argument("parts", choices=SETS, nargs="+")
    a = p.parse_args()
    main(a.root, a.code, a.parts)
