"""Apply the separately specified two-sensor timing check to 2016 on other files."""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from collections import Counter
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "reflection"))
sys.path.insert(0, str(ROOT / "series"))
import survey  # noqa: E402
import phase  # noqa: E402

EXPECTED = "2e3b3e91c7712adc1c71c5f64cf847d6673711eeaa23d38596fbc879ce92ef8d"


def sources(root):
    f = root / "series/versions.json"
    if sha256(f.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError("Use the verified 191 file manifest")
    data = json.loads(f.read_bytes())
    assert len(data) == 191
    filtered = [r for r in data if r["status"] == "keep"]
    assert Counter(r["group"] for r in filtered) == {"other-date": 17, "seen-date": 162}
    for r in filtered:
        yield (
            r["group"],
            (
                "pascal",
                int(r["station"]),
                root / "series/audio" / r["filename"],
                r["sha256"],
            ),
        )


def run(root, code):
    det, _ = phase.locked(code)
    marks = survey.times(root)
    out = root / "series/measurement"
    out.mkdir(exist_ok=True)
    all_data = {"other-date": [], "seen-date": []}
    for i, (group, args) in enumerate(sources(root), 1):
        p = out / (args[2].name + ".json")
        if not p.exists():
            note = survey.measure(*args, marks, det)
            tmp = p.with_suffix(".part")
            tmp.write_text(json.dumps(note, sort_keys=True) + "\n")
            tmp.replace(p)
        item = json.loads(p.read_bytes())
        assert item["name"] == args[2].name and item["drift"] == args[1]
        all_data[group].append(item)
        print(i, group, item["name"], "processed", flush=True)
    result = {g: survey.score(v)["pascal"] for g, v in all_data.items()}
    (out / "summary.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n"
    )
    print("EXTENDED_SURVEY_COMPLETE")


if __name__ == "__main__":
    a = ArgumentParser(description=__doc__)
    a.add_argument("root", type=Path)
    a.add_argument("code", type=Path)
    args = a.parse_args()
    run(args.root, args.code)
