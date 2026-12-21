"""Rebuild the two earlier scored sets without changing path assignments."""

from argparse import ArgumentParser
from base64 import b64encode
from collections import Counter
from hashlib import md5, sha256
import json
from pathlib import Path
import sys

PINS = {
    "cc-pace-files.tsv": "53a06d327ff116c5f43c0882bc2940204d030df7713a74dcea4acf2c56602b40",
    "cc_files.py": "e4c600c1082e6ca7f4f2b2a6215325e93044d70a214e787828911e7ef7a99c88",
    "cc_pace.py": "d8481ab5150b264f9651f12540c5bfb7e630708c513da0265f85c42ad30ea362",
    "bombyx.py": "f6c84dbb5407c5fbbf375d1cf35320916d7b139715d93cba1d2d22f558723784",
}


def pack(a, b, y):
    assert len(b) == 4 and max(z.t for z in a) < b[-1].t < y.t
    obs = sorted(
        (int(z.t), side, int(z.lag)) for side, marks in enumerate((a, [*b, y])) for z in marks
    )
    assert len({q[0] for q in obs}) == len(obs) and obs[-1][1] == 1
    return dict(t=int(b[-1].t), events=obs)


def california(c, folder, meta):
    d = int(meta["drift"])
    p = folder / meta["filename"]
    if (
        p.stat().st_size != int(meta["bytes"])
        or b64encode(md5(p.read_bytes()).digest()).decode() != meta["md5Hash"]
    ):
        raise ValueError("Use the pinned audio")
    x = c.load(p)
    spacing = c.SPACING[d]
    hits, partial, _ = c.detect(x, spacing)
    by_time = {v.t: v for v in hits}
    queries, labels, _ = c.build(hits, spacing, len(x[0]))
    rows = []
    notes = Counter()
    for q in queries:
        _, b, source, a = q
        if not source:
            notes["no_second_path"] += 1
            continue
        row = c.verify(q, labels, hits, partial, spacing)
        notes[row["status"]] += 1
        if row["status"] == "scored":
            assert d in (4, 17) and len(a) == 5 and c.FS == 96000 and spacing == 9.1
            rows.append(pack(a, b, by_time[row["target"]]))
    return dict(
        site="California",
        name=p.name,
        date=str(c.files.origin(p.name).date()),
        drift=d,
        flow=dict(notes),
        rows=rows,
    )


def mediterranean(b, wav):
    assert b.FS == 50000
    x = b.read(wav, b.DIGEST[1], 61)
    floor = b.level(x)
    events = b.peaks(x, floor)
    _, cases = b.questions(x, floor, events)
    # Post-score comparison with all wide, non-clipped marks.
    for center, group in zip(b.PAIR, b.split(events, b.PAIR), strict=True):
        print("All clip marks", center, len(group), sorted(Counter(v.lag for v in group).items()))
    notes = Counter(z["status"] for z in cases)
    rows = []
    for z in cases:
        if z["status"] == "scored":
            assert len(z["a"]) == len(z["b"]) == 4
            q = pack(z["a"], z["b"], z["after"][0])
            q["order"] = int(z["j"])
            rows.append(q)
    return dict(site="Mediterranean", name="BOMBYX-2", date="undated", flow=dict(notes), rows=rows)


def run(code, folder, wav, out):
    if out.exists():
        raise FileExistsError(out)
    for name, pin in PINS.items():
        if sha256((code / name).read_bytes()).hexdigest() != pin:
            raise ValueError("Pinned input changed: " + name)
    sys.path.insert(0, str(code.resolve()))
    import cc_pace
    import bombyx

    items = [s for s in cc_pace.files.table() if s["set"] == "test"]
    assert len(items) == 21
    values = []
    for meta in items:
        f = california(cc_pace, folder, meta)
        values.append(f)
        print(f["date"], f["drift"], f["flow"], flush=True)
    assert sum(len(r["rows"]) for r in values) == 102
    assert len({f["date"] for f in values if f["rows"]}) == 4
    m = mediterranean(bombyx, wav)
    assert len(m["rows"]) == 45 and sum(m["flow"].values()) == 47
    print(m["name"], m["flow"])
    values.append(m)
    text = json.dumps(values, sort_keys=True, separators=(",", ":")) + "\n"
    with out.open("x") as stream:
        stream.write(text)
    print("Local ledger SHA-256", sha256(text.encode()).hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    p = ArgumentParser(description=__doc__)
    for k in ("code", "folder", "wav", "out"):
        p.add_argument(k, type=Path)
    run(**vars(p.parse_args()))
