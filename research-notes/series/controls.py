"""Generate the previously frozen seven-geometry check from the locked original code."""

from argparse import ArgumentParser
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from phase import controls, locked, tests  # noqa:E402
from measure import gate  # noqa:E402


def run(code, output):
    if output.exists():
        gate(output)
        print("Existing control report validated. Use a fresh destination to rerun.")
        return
    tests()
    det, sim = locked(code)
    reports = []
    for d, data, passed in controls(det, sim):
        if not passed:
            raise ValueError((d, data))
        reports.append(
            json.dumps(dict(spacing=d, counts=data, passed=passed), sort_keys=True)
        )
        print("Passed at", d, "metres", flush=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x") as f:
        f.write("\n".join(reports) + "\n")
    gate(output)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("code", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    run(a.code, a.output)
