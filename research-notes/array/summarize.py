"""Check clock, association, and one-transmitter claims on their own denominators."""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import json
from statistics import mean, median


def label(i, row):
    assert row["nominal"] == i
    a = row["confirmed"]
    if a is None:
        return "unknown"
    if a == i:
        return "own"
    if a == i + 2:
        return "plus2"
    return "other"


def ref_counts(rows):
    c = Counter(label(i, r) for i, r in enumerate(rows))
    c["n"] = len(rows)
    c["control_accepts"] = sum(
        r[m]["confirmed"] is not None for m in ("early", "reversed") for r in rows
    )
    c["alternative_changed"] = sum(r["confirmed"] != r["alternate_clock"] for r in rows)
    c["distinct_pulse"] = sum(
        max(r["pulses"]["median"]) >= 0.20 and r["pulses"]["margin"] >= 0.08
        for r in rows
    )
    return c


def rates(group):
    return {
        d: round(mean(row[d] / row["n"] for row in group), 5)
        for d in ("direct", "extra", "separate", "held", "confirmed")
    }


def combined(group):
    return sum(group, Counter())


def site_effect(group):
    return mean((r["plus2"] - r["own"]) / r["n"] for r in group)


def pathways(rows):
    s = Counter()
    for v in rows:
        s.update(
            {k: int(x) for k, x in v["real"].items() if isinstance(x, (int, bool))}
        )
        s["control_confirms"] += sum(
            v[k]["confirmed"] for k in ("earlier", "reverse", "ambient")
        )
        s["substitutes"] += int("recovered" in v)
        s["substituted_direct"] += int(v.get("recovered", {}).get("direct", False))
        s["changed_position"] += (
            v["real"]["direct"] != v["position_alternative"]["direct"]
        )
        s["held_with_direct"] += v["real"]["direct"] and v["real"]["held"]
        s["all_four_pulse"] += all(
            all(t["direct_ok"] for t in a) for a in v["real"]["pulses"]
        )
        s["n"] += 1
    return s


def evaluate(root):
    def read(name):
        return json.loads((root / name).read_text())

    out = {}
    detections = []
    references = []
    all_refs = []
    other = []
    other_refs = []
    for i in range(4):
        nav = read(f"windows/{i}-clock.json")
        tr = nav["trials"]
        ref = read(f"{i}-references.json")
        loc = read(f"{i}-paths.json")
        assert len(tr) == len(ref) == len(loc) == (17 if i else 4)
        assert (
            [v["case"] for v in tr]
            == [v["case"] for v in ref]
            == [v["case"] for v in loc]
        )
        for r in ref:
            high = [
                r["scores"][j] >= 0.20 and r["scores"][j] - r["rivals"][j] >= 0.08
                for j in range(3)
            ]
            assert high == r["checks"]
            assert r["confirmed"] == (r["winner"] if all(high) else None)
        counts = Counter(x["time"][0] for x in tr)
        assert not any(x["time"][1] or x["voltage_start_delta"] for x in tr)
        assert all(v[0:2] == [0, 0] for v in nav["station_clocks"].values())
        clock = {k: sum(t["by_clock_m"][k][0] for t in tr) for k in tr[0]["by_clock_m"]}
        assert sum(t["rows"] for t in tr) == clock["utc+0"]
        row = dict(
            file=nav["file"],
            position_offset_s=counts,
            exact_horizontal_rows=clock,
            median_attr_distance=median(t["attribute_distance_m"] for t in tr),
            registered=ref_counts(ref[:15]),
            all=ref_counts(ref),
            physical=pathways(loc[:16]),
        )
        if i:
            last = pathways(loc[16:])
            row.update(last=last, last_two=[label(j, ref[j]) for j in (15, 16)])
            detections.append(row["physical"])
            references.append(row["registered"])
            all_refs.append(row["all"])
            other.append(last)
            other_refs.extend(row["last_two"])
        out[i] = row
    a = combined(references)
    b = combined(detections)
    if (
        any(r["n"] - r["unknown"] < 12 for r in references)
        or combined(all_refs)["control_accepts"]
    ):
        identity = "inconclusive"
    elif (
        all(r["plus2"] >= 9 for r in references)
        and a["plus2"] / 45 >= 0.7
        and site_effect(references) > 0.5
    ):
        identity = "supports the proposed two-slot shift"
    else:
        identity = "does not support a general two-slot shift"
    if b["control_confirms"] or b["confirmed"]:
        path = "inspect individual cases"
    elif min(d["direct"] for d in detections) >= 10:
        path = "no example with sufficient primary recovery"
    else:
        path = "insufficient primary recovery"
    out["reference"] = dict(
        primary=a,
        equal_difference=site_effect(references),
        leave_one_out=[
            site_effect(references[:j] + references[j + 1 :]) for j in range(3)
        ],
        all=combined(all_refs),
        other=Counter(other_refs),
        verdict=identity,
    )
    out["path"] = dict(
        primary=b,
        other=combined(other),
        equal=rates(detections),
        leave_one_out=[rates(detections[:j] + detections[j + 1 :]) for j in range(3)],
        verdict=path,
    )
    return out


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    print(json.dumps(evaluate(p.parse_args().root), indent=2))
