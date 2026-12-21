"""Check each conditional B5 response and keep every certificate outside Git."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rotation_gram import constraints, check, screen  # noqa:E402

PIN = "4037d235096909a31d7f8c98dd28a2b98f007e8efb81b5647b991b71c8c7f857"
TESTS = ("1.26", "0.63", "2.52", "5.04", "10.08", "100us")
OUTCOMES = ("joint", "own", "prior", "both", "fit", "unknown")


def classify(prior, own, full):
    if full == "fit":
        assert "exclude" not in (prior, own)
        return "fit"
    if prior == own == "exclude":
        return "both"
    if prior == "exclude":
        return "prior"
    if own == "exclude":
        return "own"
    if prior == own == "fit" and full == "exclude":
        return "joint"
    return "unknown"


def arguments(site, row, trial):
    california = site == "California"
    assert california or site == "Mediterranean"
    fs = 96000 if california else 50000
    relax = trial == "relaxed"
    rate = Q("2.52" if relax else "1.26" if trial == "100us" else trial)
    length = Q("10" if relax else "9.1") if california else Q("1.83")
    factor = (1400 if relax else 1500) / length
    tol = Q(100 if relax or trial == "100us" else 25, 10**6)
    obs = [(Q(t, fs), j, Q(lag, fs)) for t, j, lag in row["events"]]
    assert len(obs) == (10 if california else 9)
    assert obs[-1][1] == obs[-2][1] == 1 and obs[-2][0] == Q(row["t"], fs)
    return obs, rate, factor, tol, Q(100 if relax else 0, 10**6)


def answer(site, row, trial):
    obs, *args = arguments(site, row, trial)
    certs = {}
    tests = (
        dict(full=obs)
        if trial == "relaxed"
        else dict(prior=obs[:-1], own=[v for v in obs if v[1] == 1], full=obs)
    )
    for key, events in tests.items():
        cert = screen(events, *args)
        if cert["status"] != "unknown":
            assert check(*constraints(events, *args), cert)
        certs[key] = cert
    calls = {k: v["status"] for k, v in certs.items()}
    return dict(
        label=calls["full"] if trial == "relaxed" else classify(**calls), calls=calls, proofs=certs
    )


def independent(rows):
    # Greedy within-file disjoint sensitivity. No non-scoring mark can be shared.
    seen = set()
    for r in rows:
        marks = {(r["name"], z[0]) for z in r["events"]}
        if not (seen & marks):
            yield r
            seen.update(marks)


def summary(rows):
    counts = Counter(r["label"] for r in rows)
    unknown = counts["unknown"]
    assert set(counts) <= set(OUTCOMES)
    return dict(n=len(rows), **{k: counts[k] for k in OUTCOMES}, upper=counts["joint"] + unknown)


def report(rows):
    days = sorted({r["date"] for r in rows})
    return dict(
        all=summary(rows),
        by_date={d: summary([x for x in rows if x["date"] == d]) for d in days},
        omitted={d: summary([x for x in rows if x["date"] != d]) for d in days if len(days) > 1},
        forward=summary(list(independent(rows))),
        reverse=summary(list(independent(reversed(rows)))),
    )


def main(source, out):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    data = source.read_bytes()
    if sha256(data).hexdigest() != PIN:
        raise ValueError("Inspect the input mismatch. Do not substitute cases.")
    out.mkdir()
    files = json.loads(data)
    assert len(files) == 22
    for site in ("California", "Mediterranean"):
        cases = [(f, r) for f in files if f["site"] == site for r in f["rows"]]
        cases.sort(key=lambda pair: (pair[0]["name"], pair[1]["t"]))
        print(
            site,
            "files",
            sum(f["site"] == site for f in files),
            "counts",
            sum((Counter(f["flow"]) for f in files if f["site"] == site), Counter()),
            flush=True,
        )
        groups = {k: [] for k in TESTS}
        with (out / (site + ".jsonl")).open("x") as records:
            for f, r in cases:
                for trial in TESTS:
                    result = answer(site, r, trial)
                    row = dict(name=f["name"], date=f["date"], trial=trial, **r, **result)
                    if trial == "1.26" and result["label"] == "joint":
                        row["relaxed"] = answer(site, r, "relaxed")
                    records.write(json.dumps(row, allow_nan=False) + "\n")
                    groups[trial].append(row)
        result = {k: report(batch) for k, batch in groups.items()}
        main_rows = groups["1.26"]
        result["relaxation"] = Counter(x["relaxed"]["label"] for x in main_rows if "relaxed" in x)
        for k in TESTS:
            print(k, result[k]["all"], flush=True)
        print("Relaxation of primary joint contradictions", result["relaxation"])
        (out / (site + ".json")).write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("ledger", type=Path)
    p.add_argument("new_directory", type=Path)
    args = p.parse_args()
    main(args.ledger, args.new_directory)
