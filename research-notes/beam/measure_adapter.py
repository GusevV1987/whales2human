"""Join archived #279 trial rows to verified inputs without listening to selected outputs."""

from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
for f in ("series", "pascal", "reflection"):
    sys.path.insert(0, str(ROOT / f))
from series_checks import sources  # noqa:E402
from survey import inputs  # noqa:E402
from replay import adapt  # noqa:E402


def load_entry(det, path):
    return adapt(path, det)


def datasets(root, code):
    output = {g: [] for g in ("cces", "pascal", "other-date", "seen-date")}
    prior = {}
    for filename in (
        "cces/official/test.jsonl",
        "repeat/cases.jsonl",
        "background/case.jsonl",
        "pascal/test.jsonl",
    ):
        for line in (root / filename).read_text().splitlines():
            v = json.loads(line)
            assert v["name"] not in prior
            prior[v["name"]] = v
    for args in inputs(root, code):
        study, d, p, key = args
        prev = prior[p.name]
        assert (prev["drift"], prev["name"]) == (d, p.name)
        if study == "pascal" and p.name == "1544044581.160924235833.flac":
            continue
        output[study].append((*args, prev))
    for name, args in sources(root):
        cohort, d, p, key = args
        data = json.loads(
            (root / "series/measurement" / (p.name + ".json")).read_text()
        )
        assert (data["name"], data["drift"]) == (p.name, d)
        output[name].append(
            (*args, dict(date=data["date"], alignment=data["alignment"]))
        )
    assert [len(g) for g in output.values()] == [137, 17, 17, 162]
    assert len({r[2].name for g in output.values() for r in g}) == 333
    return output
