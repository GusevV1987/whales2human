"""Explore the catalog of all 180 recorded voltages after the file-level tests.

Each comparison is a search through all available codes, not a further holdout.
Use the external directory containing whole/emissions.hdf5 and windows/.
"""

from argparse import ArgumentParser
from pathlib import Path
import sys
import hashlib
import json
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from archive import check, digest, h5py, obj
from reference import Cases, codes, decide, evaluate

FULL = "e494c872caf0f81612133dc42bb0b6d49b63213b241e4a104836ea5582bb756e"


def catalog(root):
    p = root / "whole/emissions.hdf5"
    with p.open("rb") as f:
        check(hashlib.file_digest(f, "sha256").hexdigest() == FULL, "Wrong archive")
    keys = []
    refs = []
    hashes = []
    with h5py.File(p, "r") as f:
        es = obj(f, "emissions")
        for k in sorted(es.keys()):
            ds = obj(es, k + "/channels/speaker")
            check(
                ds.shape == (2100000,) and ds.dtype == np.dtype("<f4"),
                "Unexpected reference",
            )
            x = ds[:]
            keys.append(k)
            hashes.append(digest(x))
            refs.append(codes(x)[0])
    check(len(keys) == 180, "Source count")
    return keys, hashes, np.stack(refs)


def compare(root):
    for i in range(4):
        check((root / f"{i}-paths.json").exists(), "Run the locked checks first")
    keys, hashes, bank = catalog(root)
    print(len(keys), "keys", len(set(hashes)), "different voltage arrays", flush=True)
    # Reproduce the specific November extension separately.
    cases = Cases(root, 0)
    start = keys.index(cases.items[0]["key"])
    results = []
    for ix in range(4):
        c = cases if ix == 0 else Cases(root, ix)
        for i, meta in enumerate(c.items):
            ys, nav, _, _ = c.receivers(i)
            k = keys.index(meta["key"])
            vals = evaluate(ys, nav, bank)
            choice = decide(vals)
            best = choice["confirmed"]
            row = dict(
                case=meta["case"],
                key=keys[k],
                same_voltage=hashes[k] == c.digests[i]["speaker"],
                matched=keys[best] if best is not None else None,
                distance=best - k if best is not None else None,
                scores=choice["scores"],
                rivals=choice["rivals"],
                nominal=choice["ranking"][k],
            )
            if ix == 0:
                row["first_six"] = decide(vals[start : start + 6])["confirmed"]
            results.append(row)
            print(row["case"], row["same_voltage"], row["distance"], flush=True)
    (root / "global-reference.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path)
    compare(ap.parse_args().root)
