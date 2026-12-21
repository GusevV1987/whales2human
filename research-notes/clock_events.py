"""A conditional count for the planned exclusion around Table S1 events."""

import sys
import argparse
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree
from hashlib import sha256

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clock_windows import load, offset, candidates, isolated, SECOND
from clock_clips import page_windows, envelope

DOC_HASH = "eab22ab5bf8dbe7fee8eb9cc8638710ea30918c4d04330cde029bc56c23d290d"
# Two alternate coarse readouts in the text of #118. They are not timestamps.
EARLY = [277, 278, 279, 280, 281, 282, 283, 285]
X_ALT = dict(zip(EARLY, [232, 371, 520, 601, 637, 675, 719, 794], strict=True))
SHADE = dict(zip(EARLY, [-3070, -1758, -320, 485, 818, 1185, 1618, 2332], strict=True))


def event_times(doc):
    if sha256(doc.read_bytes()).hexdigest() != DOC_HASH:
        raise ValueError("Wrong Table S1 version")
    with ZipFile(doc) as z:
        tree = ElementTree.fromstring(z.read("word/document.xml"))
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    rows = tree.find(".//w:tbl", ns).findall("w:tr", ns)[1:]
    if len(rows) != 68:
        raise ValueError("Unexpected observation count")
    complete = set()
    rounded = set()
    for row in rows:
        field = "".join(row.find("w:tc", ns).itertext()).strip()
        v = list(map(int, field.split(":")))
        hour, minute, second = (v + [0])[:3]
        t = (hour - 11) * 3600 + (minute - 45) * 60 + second - 45
        (rounded if len(v) == 2 else complete).add(t)
    return complete, rounded


def available(clips, margin, events):
    segments = [(a + margin, b - margin) for a, b in clips if a + margin <= b - margin]
    for t in sorted(events):
        after = []
        for a, b in segments:
            if b <= t - 60 or a >= t + 60:
                after.append((a, b))
            else:
                if a <= t - 60:
                    after.append((a, t - 60))
                if b >= t + 60:
                    after.append((t + 60, b))
        segments = after
    return segments


def place(files, mode):
    out = {}
    for k, x in files.items():
        base = offset(k, x[0])
        if k in EARLY:
            if mode == "edge":
                base = round(((X_ALT[k] - 552) / 6.22 - 0.5) * 60 * SECOND)
            if mode == "shade":
                base = SHADE[k] * SECOND
        out[k] = [t + base for t in isolated(candidates(x))]
    return out


def check(files, clips, doc):
    full, coarse = event_times(doc)
    print("Unique events with seconds", len(full), "minute only", len(coarse))
    print(
        "Assumption | widen by s | exclude | shift s | independent range | common range | max without 279"
    )
    for name in ("primary", "edge", "shade"):
        marks = place(files, name)
        for widen in (0, 12):
            for which, times in [
                ("none", set()),
                ("precise", full),
                ("all", full | coarse),
            ]:
                allowed = available(clips, 20 - widen, times)
                for r in (120, 300):
                    lo, hi, common, other, _ = envelope(marks, allowed, 0, r)
                    print(name, widen, which, r, (lo, hi), common, other)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("csv", "html", "docx"):
        p.add_argument(key, type=Path)
    a = p.parse_args()
    assert available([(-80, 80)], 20, [0]) == [(-60, -60), (60, 60)]
    assert available([(-100, 100)], 20, [0, -40, 40]) == []
    check(load(a.csv), page_windows(a.html)[0], a.docx)
