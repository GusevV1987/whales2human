"""Compare detection yield in neighboring files. No timing parameters are estimated."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
from statistics import mean

# Instrument and sensor IDs verified separately against the field report and file list.
DEVICE = {4: "SM3-3", 17: "SM3-3", 12: "1544081436", 18: "1208786975"}
NAMES = ("pair", "b", "offered", "alternate", "strict")


def features(record):
    result = record["original"]
    questions = result["rows"]
    pairs = [r for r in questions if r["A"]]
    counts = result["counts"]
    assert len(questions) == counts.get("B", 0)
    assert len(pairs) == counts.get("paired", 0)
    assert counts.get("prefix", 0) == max(int(bool(questions)), len(pairs))

    def scored(rows):
        return any(r["A"] and r["status"] == "scored" for r in rows)

    return dict(
        pair=scored(pairs),
        b=any(r["status"] == "scored" for r in questions),
        offered=bool(pairs),
        alternate=scored((record["alternate"] or result)["rows"]),
        strict=scored([r for r in pairs if r["strict"]]),
    )


def group(items, by):
    out = defaultdict(list)
    for r in items:
        out[r[by]].append(r)
    return out


def days(items, metric):
    return {
        d: mean(Fraction(int(r["case"][metric]) - int(r["control"][metric])) for r in g)
        for d, g in sorted(group(items, "date").items())
    }


def effect(items, metric="pair"):
    if not items:
        return None
    return mean(days(items, metric).values())


def reference(deltas):
    """Each date's whole difference gets one sign, including zero days."""
    z = list(deltas)
    assert 0 < len(z) <= 18
    at_least = sum(
        sum(sign * d for sign, d in zip(seq, z)) >= sum(z)
        for seq in product((-1, 1), repeat=len(z))
    )
    return Fraction(at_least, 2 ** len(z))


def fractions(items, metric):
    if not items:
        return {}
    table = Counter((int(r["case"][metric]), int(r["control"][metric])) for r in items)
    values = days(items, metric)
    return dict(
        n=len(items),
        dates=len(values),
        both=table[1, 1],
        case_only=table[1, 0],
        control_only=table[0, 1],
        neither=table[0, 0],
        case_rate=float(
            mean(
                mean(r["case"][metric] for r in g)
                for g in group(items, "date").values()
            )
        ),
        control_rate=float(
            mean(
                mean(r["control"][metric] for r in g)
                for g in group(items, "date").values()
            )
        ),
        delta=float(mean(values.values())),
        exact_swap=str(reference(values.values())),
        by_day={k: float(x) for k, x in values.items()},
    )


def omit(items, key):
    # A missing member invalidates the match, so either file removal drops one pair.
    return {
        str(k): effect([r for r in items if r[key] != k])
        for k in sorted(group(items, key))
    }


def report(records):
    joined = defaultdict(dict)
    scope = Counter()
    for r in records:
        device = DEVICE[r["drift"]]
        assert r["name"].startswith(device)
        assert r["role"] in ("case", "control") and r["role"] not in joined[r["pair"]]
        joined[r["pair"]][r["role"]] = r
        scope[r["role"] + "_files"] += 1
        scope[r["role"] + "_aligned"] += int(r["alignment"]["ok"])
        scope[r["role"] + "_peaks"] += r["original"]["screen"].get("peaks", 0)
        scope[r["role"] + "_tracks"] += r["original"]["counts"].get("tracks", 0)
        scope[r["role"] + "_prefix"] += r["original"]["counts"].get("prefix", 0)
        for e in r["original"]["rows"]:
            scope[r["role"] + "_B_" + e["status"]] += 1
            if e["A"]:
                scope[r["role"] + "_paired_" + e["status"]] += 1
    # Controls that had to be skipped cannot be replaced after looking.
    items = []
    for k, p in sorted(joined.items()):
        if len(p) != 2:
            continue
        a, b = p["case"], p["control"]
        assert a["date"] == b["date"] and a["drift"] == b["drift"]
        assert a["alignment"]["usable"] >= 20 and b["alignment"]["rows"] == 0
        items.append(
            dict(
                pair_id=k,
                date=a["date"],
                device=DEVICE[a["drift"]],
                drift=a["drift"],
                case=features(a),
                control=features(b),
                clock=a["alignment"]["ok"],
                displaced=sum(
                    x["displaced"]["counts"].get("paired", 0) for x in (a, b)
                ),
            )
        )
    if not items:
        return dict(verdict="inconclusive", n=0)
    delta = effect(items)
    tail = reference(days(items, "pair").values())
    loss = {key: omit(items, key) for key in ("date", "device", "drift", "pair_id")}
    enough = len(items) >= 20 and len(loss["date"]) >= 5 and len(loss["device"]) >= 2
    displaced = sum(r["displaced"] for r in items)
    positive = (
        enough
        and delta >= Fraction(1, 10)
        and tail <= Fraction(1, 20)
        and not displaced
        and min((*loss["date"].values(), *loss["device"].values())) > 0
    )
    verdict = (
        "passes"
        if positive
        else ("retire for paired sampling" if enough else "inconclusive")
    )
    return dict(
        verdict=verdict,
        scope=scope,
        displaced=displaced,
        support=enough,
        checks={k: fractions(items, k) for k in NAMES},
        clock=fractions([r for r in items if r["clock"]], "pair"),
        omitted={
            k: {j: float(v) if v is not None else None for j, v in t.items()}
            for k, t in loss.items()
        },
        by_date={
            d: dict(
                n=len(g),
                drifts=sorted(set(v["drift"] for v in g)),
                case=sum(v["case"]["pair"] for v in g),
                control=sum(v["control"]["pair"] for v in g),
                aligned=sum(v["clock"] for v in g),
            )
            for d, g in sorted(group(items, "date").items())
        },
    )


def test():
    assert reference([0] * 5) == 1
    assert reference([1, -1, 0]) == Fraction(3, 4)
    assert reference([1] * 5) == Fraction(1, 32)
    assert reference([1, 1, 0, 0, 0]) == Fraction(1, 4)
    assert reference([1, 1, 1, -1]) == Fraction(5, 16)
    small = [dict(date="A", case={"pair": True}, control={"pair": False})]
    small += [
        dict(date="B", case={"pair": False}, control={"pair": True}) for _ in range(5)
    ]
    assert effect(small) == 0 and fractions(small, "pair")["control_only"] == 5
    assert omit(small, "date") == {"A": -1, "B": 1}


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("all", type=Path, nargs="?")
    a = p.parse_args()
    test()
    if a.all:
        data = list(map(json.loads, a.all.read_text().splitlines()))
        assert len(data) == len(set(r["name"] for r in data)) == 76
        print(json.dumps(report(data), indent=2))
