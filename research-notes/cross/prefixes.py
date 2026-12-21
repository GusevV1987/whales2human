"""Rebuild paired questions. Do not use either future pulse to select a pair."""

from argparse import ArgumentParser
from base64 import b64encode
from collections import Counter
from hashlib import md5, sha256
from pathlib import Path
import json
import sys

import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
for section in ("beam", "series"):
    sys.path.insert(0, str(ROOT / section))
from measure_adapter import datasets, load_entry  # noqa:E402
from measure import prefix  # noqa:E402
from phase import locked, MS  # noqa:E402


def reason(a, b):
    ta, tb = a[-1], b[-1]
    prev = tb - ta
    x, y = 2 * ta - a[-2], 2 * tb - b[-2]
    if not 20 * MS <= prev <= 120 * MS:
        return "lead"
    if min(x, y) <= tb + 20 * MS:
        return "elapsed"
    if abs(y - x) > 25 * MS:
        return "apart"
    if abs(y - x - prev) < 10 * MS:
        return "similar"
    return "eligible"


def pack(query):
    key, b, source, a = query

    def collect(marks):
        return [[z.t, z.lag, z.sign] for z in marks]

    return dict(A=source, B=key, a=collect(a), b=collect(b), issue=b[-1].t + 20 * MS)


def select(det, entry):
    year, d, path, pin, old = entry
    raw = path.read_bytes()
    digest = sha256(raw).hexdigest()
    if pin not in (digest, b64encode(md5(raw).digest()).decode()):
        raise ValueError(path.name)
    del raw
    info = sf.info(path)
    assert info.channels == 2 and info.subtype == "PCM_16"
    out = dict(
        name=path.name,
        sha256=digest,
        hz=info.samplerate,
        frames=info.frames,
        drift=d,
        date=old["date"],
        ok=old["alignment"]["ok"],
        counts=Counter(),
        issued=[],
    )
    assert old["date"] != "2018-08-10"
    if not out["ok"]:
        return out
    spacing = det.SPACING[10 if d == 18 else d] if year == "cces" else 10.0
    known = old.get("original", {}).get("rows")
    if known is not None:
        for row in known:
            if row["A"]:
                out["counts"][reason(row["A_marks"], row["B_marks"])] += 1
        if not out["counts"]["eligible"]:
            return out
    audio = load_entry(det, path)
    n = audio.shape[1]
    hits = det.detect(audio, spacing)[0]
    del audio
    qs = [q for q in det.build(hits, spacing, n)[0] if q[2]]
    counts = Counter()
    for q in qs:
        a, b = [[v.t for v in ms] for ms in (q[3], q[1])]
        why = reason(a, b)
        counts[why] += 1
        if why != "eligible":
            continue
        rec = pack(q)
        if known is not None:
            assert any(
                z["A"] == q[2]
                and z["B"] == q[0]
                and z["A_marks"] == a
                and z["B_marks"] == b
                for z in known
            )
        assert len(set(a + b)) == 9
        cut = prefix(path, rec["issue"])
        assert cut.shape[1] == rec["issue"]
        earlier = det.detect(cut, spacing)[0]
        del cut
        same = [
            pack(v) for v in det.build(earlier, spacing, n)[0] if v[1][-1].t == b[-1]
        ]
        assert same == [rec], (path.name, b[-1])
        out["issued"].append(rec)
    if known is not None:
        assert counts == out["counts"]
    out["counts"] = counts
    return out


def screen(root, code, destination):
    det, _ = locked(code)
    cases = datasets(root, code)
    for cohort, entries in cases.items():
        folder = destination / cohort
        folder.mkdir(exist_ok=True, parents=True)
        lines = []
        for i, entry in enumerate(entries, 1):
            where = folder / (entry[2].name + ".json")
            if not where.exists():
                partial = where.with_suffix(".tmp")
                partial.write_text(
                    json.dumps(select(det, entry), sort_keys=True) + "\n"
                )
                partial.replace(where)
            row = json.loads(where.read_text())
            assert row["name"] == entry[2].name
            lines.append(where.read_bytes())
            if i % 10 == 0:
                print(cohort, i, len(entries), flush=True)
        packed = b"".join(lines)
        manifest = folder.with_suffix(".jsonl")
        if manifest.exists():
            assert packed == manifest.read_bytes()
        else:
            manifest.write_bytes(packed)
        counts = sum((Counter(json.loads(line)["counts"]) for line in lines), Counter())
        print(cohort, counts, sha256(packed).hexdigest(), flush=True)
    print("PREFIXES_VERIFIED", flush=True)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for arg in ("audio", "detector", "out"):
        p.add_argument(arg, type=Path)
    a = p.parse_args()
    screen(a.audio, a.detector, a.out)
