"""Assign the next two *detected* marks on each path, with a native prefix replay."""

from argparse import ArgumentParser
from base64 import b64encode
from collections import Counter
from hashlib import md5, sha256
from itertools import pairwise
import json
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "cross"))
from prefixes import pack, prefix, datasets, load_entry, locked, MS  # noqa:E402

FS = MS * 1000
MEDITERRANEAN = "f6c84dbb5407c5fbbf375d1cf35320916d7b139715d93cba1d2d22f558723784"


def precondition(row, visible):
    a, b, cut = row["a"], row["b"], row["issue"]
    if any(a[-1][0] + i * a[-1][1] >= b[-1][0] + i * b[-1][1] for i in (0, 1)):
        return "order"
    if any(2 * g[-1][0] - g[-2][0] <= cut for g in (a, b)):
        return "past"
    if visible:
        return "buffer"
    return "issued"


def assign(cut, prior, future, label, tol, fs):
    # future: (time, lag, sign, track), every mark after B's decision anchor,
    # including the partial and competing ones. Stop on the first ambiguous mark.
    accepted = []
    old, lag, sign = prior[-1]
    for t, delay, s, k in future:
        if abs(delay - lag) > tol:
            continue
        if min(t, t + delay) <= cut:
            return accepted, "early"
        if not 15 * fs <= 100 * (t - old) <= 150 * fs:
            return accepted, "gap"
        if k != label or s != sign:
            return accepted, "partial" if k == -1 else "rival"
        accepted.append([t, delay, s])
        if len(accepted) == 2:
            return accepted, "ok"
        old, lag = t, delay
    return accepted, "end"


def pacific(det, entry, expected):
    study, drift, path, key, old = entry
    raw = path.read_bytes()
    digest = sha256(raw).hexdigest()
    if key not in (digest, b64encode(md5(raw).digest()).decode()):
        raise ValueError(path.name)
    del raw
    assert expected["sha256"] == digest and old["date"] == expected["date"]
    rec = dict(
        name=path.name,
        study=study,
        drift=drift,
        fs=FS,
        day=old["date"],
        sha256=digest,
        valid=old["alignment"]["ok"],
        seen=Counter(),
        rows=[],
    )
    if not rec["valid"] or not sum(expected["counts"].values()):
        return rec
    dist = det.SPACING[10 if drift == 18 else drift] if study == "cces" else 10
    tol = 0.04 * dist * FS / 1500
    x = load_entry(det, path)
    n = x.shape[1]
    hits, part, _ = det.detect(x, dist)
    del x
    queries, labels, _ = det.build(hits, dist, n)
    strict = det.build(hits, dist, n, moving="strict")[0]
    strong = {(k, b[-1].t, s) for k, b, s, a in strict if s}
    marks = sorted(
        [(h.t, h.lag, h.sign, labels.get(h.t, 0)) for h in hits]
        + [(t, delay, 0, -1) for t, delay in part]
    )
    rows = [q for q in queries if q[2]]
    assert len(rows) == sum(expected["counts"].values())
    for key, b, source, a in rows:
        row = pack((key, b, source, a))
        cut = row["issue"]
        assert len({v[0] for v in row["a"] + row["b"]}) == 9
        early = prefix(path, cut)
        assert early.shape[1] == cut
        past, partial, _ = det.detect(early, dist)
        del early
        built = det.build(past, dist, n)[0]
        again = [pack(h) for h in built if h[1][-1].t == b[-1].t]
        assert again == [row], (path.name, cut, again)
        assert ((key, b[-1].t, source) in strong) == (
            det.distinguish(a, b, dist * FS / 1500, "strict") == "separate"
            and not any(v[1][-1].t == b[-1].t and v[2] != source for v in strict)
        )
        # Qualifying A and B histories are identical before taking their future.
        window = [(h.t, h.lag) for h in past] + partial
        veto = any(
            t > b[-1].t and min(abs(d - lag) for d in (a[-1].lag, b[-1].lag)) <= tol for t, lag in window
        )
        why = precondition(row, veto)
        rec["seen"][why] += 1
        if why != "issued":
            continue
        row.update(strict=(key, b[-1].t, source) in strong)
        after = [v for v in marks if v[0] > b[-1].t]
        for k in ("a", "b"):
            got, flag = assign(cut, row[k], after, row[k.upper()], tol, FS)
            row[k + "f"], row[k + "stop"] = got, flag
        rec["rows"].append(row)
    return rec


def bombyx(code, original):
    if sha256((code / "bombyx.py").read_bytes()).hexdigest() != MEDITERRANEAN:
        raise ValueError("Use the specified release of bombyx.py")
    sys.path.insert(0, str(code))
    import bombyx as bm

    x = bm.read(original, bm.DIGEST[1], 61)
    floor = bm.level(x)
    groups = bm.split(bm.peaks(x, floor), bm.PAIR)
    out = dict(
        name="BOMBYX-2",
        study="bombyx",
        drift=0,
        fs=bm.FS,
        day="BOMBYX-2",
        sha256=bm.DIGEST[1],
        valid=True,
        seen=Counter(),
        rows=[],
    )

    def previous(g, t):
        return [r for r in g if r.t <= t]

    def regular(seq):
        gs = bm.gaps(seq)
        return (
            min(gs) >= 350 * bm.MS
            and max(gs) <= 1300 * bm.MS
            and all(5 * abs(z - median(gs)) <= median(gs) for z in gs)
        )

    def pack_bm(seq):
        return [[m.t, m.lag, 1] for m in seq]

    for j, items in enumerate(groups):
        for v in items:
            if not bm.CAL <= v.t < 57 * bm.FS:
                continue
            b = previous(items, v.t)[-4:]
            a = previous(groups[1 - j], v.t)[-5:]
            if len(b) != 4 or len(a) != 5 or not regular(b) or not regular(a[:4]):
                out["seen"]["pace"] += 1
                continue
            if not 350 * bm.MS <= a[-1].t - a[-2].t <= 1300 * bm.MS or not 20 * bm.MS <= v.t - a[
                -1
            ].t < median(bm.gaps(a[:4])):
                out["seen"]["lead"] += 1
                continue
            cut = v.t + 20 * bm.MS
            early = bm.split(bm.peaks(x[:, :cut], floor, prefix=True), bm.PAIR)
            assert previous(early[j], v.t)[-4:] == b and previous(early[1 - j], v.t)[-5:] == a
            row = dict(A=2 - j, B=j + 1, a=pack_bm(a), b=pack_bm(b), issue=cut, strict=None)
            why = precondition(row, any(r.t > v.t for g in early for r in g))
            out["seen"][why] += 1
            if why != "issued":
                continue
            for k in ("a", "b"):
                future = [
                    (z.t, z.lag, 1, row[k.upper()]) for z in groups[row[k.upper()] - 1] if z.t > v.t
                ]
                got, flag = assign(cut, row[k], future, row[k.upper()], 1e9, bm.FS)
                row[k + "f"], row[k + "stop"] = got, flag
            out["rows"].append(row)
    out["rows"].sort(key=lambda v: v["issue"])
    return out


def check():
    prior = [[100, 0, 1], [200, -4, 1]]
    inp = [(400, -4, 1, 2), (600, -3, 1, 2)]
    assert assign(250, prior, inp, 2, 5, 1000)[1] == "ok"
    for item, flag in [
        ((251, -4, 1, 2), "early"),
        ((360, -4, -1, 2), "rival"),
        ((361, -2, 0, -1), "partial"),
        ((388, -4, 1, 7), "rival"),
        ((320, -4, 1, 2), "gap"),
    ]:
        assert assign(250, prior, [item] + inp, 2, 5, 1000) == ([], flag)
    assert assign(250, prior, [(370, -14, 1, 7)] + inp, 2, 5, 1000)[1] == "ok"
    assert assign(250, prior, inp[:1], 2, 5, 1000)[1] == "end"


def collect(root, code, history, bm, wav, out):
    check()
    det, _ = locked(code)
    out.mkdir(parents=True, exist_ok=True)
    lines = []
    for group, entries in datasets(root, code).items():
        expected = list(map(json.loads, (history / (group + ".jsonl")).read_text().splitlines()))
        assert [t[2].name for t in entries] == [t["name"] for t in expected]
        for idx, (entry, meta) in enumerate(zip(entries, expected), 1):
            path = out / (entry[2].name + ".json")
            if not path.exists():
                data = pacific(det, entry, meta)
                path.with_suffix(".tmp").write_text(json.dumps(data, sort_keys=True) + "\n")
                path.with_suffix(".tmp").replace(path)
            row = json.loads(path.read_text())
            assert row["name"] == meta["name"] and row["sha256"] == meta["sha256"]
            assert all(u["issue"] < v["issue"] for u, v in pairwise(row["rows"]))
            assert [len(v[k]) for v in row["rows"] for k in ("a", "b")] == [5, 4] * len(row["rows"])
            row["group"] = group
            lines.append(json.dumps(row, sort_keys=True))
            if row["rows"] or idx % 20 == 0:
                print(group, idx, len(entries), row["name"], len(row["rows"]), flush=True)
    other = bombyx(bm, wav)
    other["group"] = "bombyx"
    lines.append(json.dumps(other, sort_keys=True))
    assert len(lines) == 334
    result = out / "windows.jsonl"
    packed = ("\n".join(lines) + "\n").encode()
    if result.exists():
        assert result.read_bytes() == packed
    else:
        result.write_bytes(packed)
    print("ALL_HISTORY_PREFIXES_VERIFIED", sha256(packed).hexdigest(), flush=True)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for k in ("root", "code", "history", "bm", "wav", "out"):
        p.add_argument(k, type=Path)
    collect(**vars(p.parse_args()))
