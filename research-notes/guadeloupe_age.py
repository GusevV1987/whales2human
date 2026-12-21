"""Post-score demonstration of the distinction between last and next projected lag."""

from dataclasses import replace
from pathlib import Path
import argparse
import json
import math
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guadeloupe as g
from guadeloupe_paths import Model, arrivals, cases, trial


def fourth_height(model):
    z = model.depth + model.speed * (2 + 0.7 * 3 - 5.15)
    direct = math.hypot(model.radius, z - model.receiver)
    vertical = math.sqrt((direct + model.c * 0.10075) ** 2 - model.radius**2)
    return (vertical + z + model.receiver) / 2


def report(name, model, bg):
    result = trial(model, bg)
    records = list(arrivals(model))
    proof = []
    for row in result["proofs"]:
        t = row["emissions"][-1]
        stamp = records[t]
        geom = (stamp[1, False, False][0] - stamp[0, False, False][0]) / g.MS
        proof.append(
            dict(
                event=t,
                analytic_age_ms=geom,
                measured_age_ms=row["age_ms"],
                delta=row["difference_ms"],
                older=row["age_ms"] > 100,
                not_started=row["not_started"],
                cross_matches=row["cross_matches"],
                errors=row["errors_ms"],
            )
        )
    print(
        json.dumps(
            dict(
                name=name,
                depth=model.height,
                n=len(proof),
                older=sum(r["older"] for r in proof),
                both=sum(r["older"] and r["not_started"] for r in proof),
                proof=proof,
            )
        ),
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("path", type=Path)
    p.add_argument("--manifest", type=Path)
    args = p.parse_args()
    for name, m, bg in cases(args.path, args.manifest):
        report(name, m, bg)
    m = Model()
    h = fourth_height(m)
    for perturb in (0, -2, -1, -0.5, 0.5, 1, 2):
        report(f"constructed {perturb:+g}", replace(m, height=h + perturb), None)
    raw = g.decode(g.Audio(args.path, args.manifest).raw(0)[0])
    report("constructed in calibration", replace(m, height=h), raw)
