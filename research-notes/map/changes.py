"""What needs another look after refreshing coverage.csv? No network or PR execution."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import csv
import io
import json
import re

URL = "https://github.com/DenisSergeevitch/whales2human/pull/"
FIELDS = "number status url head families own_use_rows source_ids source_ledger_sha256".split()


def parse(raw):
    rows = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    if rows.fieldnames != FIELDS:
        raise ValueError("Use the coverage.csv header from this notebook")
    result = {}
    for r in rows:
        n = r["number"]
        if (
            None in r
            or None in r.values()
            or not re.fullmatch("[1-9][0-9]*", n)
            or int(n) in result
            or r["url"] != URL + n
            or r["status"] not in ("ready", "draft", "closed", "merged")
            or not re.fullmatch("[0-9a-f]{40}", r["head"])
            or not re.fullmatch("([0-9a-f]{64})?", r["source_ledger_sha256"])
            or not re.fullmatch("[0-9]+", r["own_use_rows"])
            or not re.fullmatch("[A-Za-z0-9 _-]*", r["families"] + r["source_ids"])
        ):
            raise ValueError(f"Invalid coverage row at line {rows.line_num}")
        result[int(n)] = r
    if not result:
        raise ValueError("Empty inventory")
    return result


def compare(before, after):
    if before.keys() - after.keys():
        raise ValueError("Earlier submissions missing. Check snapshot completeness.")

    def ids(row):
        return set(row["source_ids"].split())

    known = {key for r in before.values() for key in ids(r)}
    transitions = Counter()
    events = []
    for n, row in sorted(after.items()):
        prev = before.get(n)
        if prev == row:
            continue
        flags = []
        if not prev:
            flags.append("new")
        else:
            if row["status"] != prev["status"]:
                flags.append("status")
            if row["head"] != prev["head"]:
                flags.append("revision")
            a, b = prev["source_ledger_sha256"], row["source_ledger_sha256"]
            if prev["head"] == row["head"] and a and b and a != b:
                raise ValueError(f"Different ledger at fixed commit for PR {n}")
            if a != b:
                flags.append(
                    "ledger_unavailable"
                    if not b
                    else "ledger_recovered"
                    if not a
                    else "ledger_changed"
                )
            if any(
                prev[k] != row[k] for k in ("source_ids", "families", "own_use_rows")
            ):
                flags.append("mapping")
        transitions.update(flags)
        events.append(
            dict(
                number=n,
                status=row["status"],
                url=row["url"],
                flags=flags,
                earlier=prev["status"] if prev else None,
                new_keys=sorted(ids(row) - known),
                added=sorted(ids(row) - (ids(prev) if prev else set())),
                missing_from_row=sorted(ids(prev) - ids(row)) if prev else [],
            )
        )
    return dict(
        before=len(before),
        after=len(after),
        changed=len(events),
        changes=dict(transitions),
        unavailable=sorted(
            k for k, v in after.items() if not v["source_ledger_sha256"]
        ),
        unseen_keys=sorted({k for r in events for k in r["new_keys"]}),
        events=events,
    )


def tests():
    header = ",".join(FIELDS) + "\n"

    def row(n, state, commit, keys, digest):
        return f"{n},{state},{URL}{n},{commit * 40},other,1,{keys},{digest * 64}\n"

    def get(*rows):
        return parse((header + "".join(rows)).encode())

    a = row(4, "draft", "a", "S04", "1")
    b = row(5, "ready", "b", "", "")
    c = row(6, "ready", "c", "S04 S99", "3")
    old = get(a, b)
    new = get(a.replace("draft", "ready"), row(5, "merged", "b", "S04", "4"), c)
    delta = compare(old, new)
    assert delta["changes"] == dict(new=1, status=2, mapping=1, ledger_recovered=1)
    assert delta["unseen_keys"] == ["S99"] and not delta["unavailable"]
    assert compare(old, old)["changed"] == 0
    assert compare(old, get(row(4, "draft", "e", "S12", "5"), b))["changes"] == dict(
        revision=1, mapping=1, ledger_changed=1
    )
    for task in (
        lambda: get(a, a),
        lambda: compare(old, get(a)),
        lambda: get(a.replace("S04", "=1")),
        lambda: get(a.replace("https:", "http:")),
        lambda: compare(old, get(row(4, "draft", "a", "S04", "9"), b)),
    ):
        try:
            task()
        except ValueError:
            continue
        raise AssertionError("Expected invalid input")
    print("Coverage comparison checks passed")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    p = ArgumentParser(description=__doc__)
    p.add_argument("files", type=Path, nargs="*")
    opts = p.parse_args()
    if not opts.files:
        tests()
    elif len(opts.files) == 2:
        contents = [f.read_bytes() for f in opts.files]
        result = compare(*(parse(raw) for raw in contents))
        result["csv_sha256"] = [sha256(raw).hexdigest() for raw in contents]
        print(json.dumps(result, indent=2))
    else:
        p.error("Supply two coverage.csv files or none for the tests")
