"""Extract small referenced windows and UTC navigation checks from WhaleSonic.

Outputs contain no absolute positions. Keep even these derived arrays external.
"""

from pathlib import Path
import argparse
import sys
import json
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from archive import ITEMS, RATE, recording, check, signal, obj, digest, write_once


def seconds(value):
    t = np.asarray(value, dtype="datetime64[ns]").astype("i8")
    check((t % 1_000_000_000 == 0).all(), "Not an integral UTC second")
    return t // 1_000_000_000


def positions(g):
    utc = seconds(obj(g, "time")[:])
    xyz = np.stack([obj(g, k)[:] for k in "xyz"], axis=1)
    check(
        len(xyz) == len(utc) and len(utc) > 0 and np.isfinite(xyz).all(),
        "Track missing",
    )
    signature = g.attrs.get("local_coordinate_system_proj4_string")
    check(signature is not None, "No projection")
    return utc, xyz, signature


def summary(g, utc):
    return [
        int(utc[0] - seconds(g.attrs["start_time"])),
        int(np.sum(np.diff(utc) != 1)),
        len(utc),
    ]


def station_info(f):
    ship = obj(f, "excursion")
    times, xyz, system = positions(ship)
    check(len(set(times)) == len(times), "Duplicate ship time")
    buoys = {}
    for letter in "ABCD":
        device = obj(f, "recorders/Rec-" + letter)
        tr = obj(device, "track")
        t, x, signature = positions(tr)
        check(system == signature and np.all(np.diff(t) == 1), "Buoy UTC or projection")
        buoys[letter] = (int(t[0]), x, summary(tr, t))
    return {int(t): p for t, p in zip(times, xyz)}, system, buoys


def geometry(em, info):
    ship, system, buoys = info
    t0 = int(seconds(em.attrs["time"]))
    tr = obj(em, "track")
    t, x, signature = positions(tr)
    check(len(x) == 21 and system == signature, "Source projection")
    clock = summary(tr, t)
    attr = np.array([em.attrs[d] for d in "xyz"])
    alt = int(seconds(tr.attrs["start_time"])) + np.arange(len(t))
    refs = {"utc": t, "attribute": alt}
    errors = {}
    choices = {
        f"{k}{shift:+}": values + shift
        for k, values in refs.items()
        for shift in (-1, 0, 1)
    }
    use = [i for i in range(len(t)) if all(u[i] in ship for u in choices.values())]
    check(len(use) > 0, "No common ship coverage")
    for k, u in choices.items():
        errors[k] = np.linalg.norm(
            [ship[int(u[i])][:2] - x[i, :2] for i in use], axis=1
        )
    official = np.linalg.norm(ship[t0][:2] - attr[:2]) if t0 in ship else None
    compare = dict(
        time=clock,
        voltage_start_delta=int(
            seconds(obj(em, "channels/speaker").attrs["start_time"]) - t0
        ),
        rows=len(use),
        attribute_distance_m=official,
        by_clock_m={
            k: [int(np.sum(v == 0)), float(np.median(v)), float(v.max())]
            for k, v in errors.items()
        },
    )
    # Distances are relative to each source position. Each trial has 21 one-second labels.
    arrays = {}
    for name, u in refs.items():
        order = np.argsort(u)
        grid = t0 + np.arange(len(x))
        support = (grid >= u.min()) & (grid <= u.max())
        y = np.column_stack([np.interp(grid, u[order], v[order]) for v in x.T])
        loc = []
        for t1, bp, _ in buoys.values():
            check(grid[0] >= t1 and grid[-1] < t1 + len(bp), "No buoy coverage")
            loc.append(bp[grid - t1])
        arrays[name] = np.stack(loc) - y
        arrays[name + "_support"] = support
    return compare, arrays


def windows(f, r, em, info):
    ref = obj(em, "channels/speaker")
    t0 = int(seconds(ref.attrs["start_time"]))
    check(
        t0 == int(seconds(em.attrs["time"])) and len(ref) == 21 * RATE, "Source timing"
    )
    arrays = {"speaker": signal(r, ref, 0, len(ref))}
    for letter in info[2]:
        ds = obj(f, "recorders/Rec-" + letter + "/channels/Tetra-Top")
        offset = t0 - int(seconds(ds.attrs["start_time"]))
        arrays[letter] = signal(r, ds, (offset - 3) * RATE, (offset + 23) * RATE)
    return arrays


def extract(root, index, sound=False):
    out = root / "windows"
    out.mkdir(parents=True, exist_ok=True)
    with recording(root, index) as (f, r):
        nav = station_info(f)
        ems = obj(f, "emissions")
        names = sorted(ems.keys())
        check(len(names) == (4 if not index else 17), "Unexpected trial count")
        log = dict(
            file=ITEMS[index],
            station_clocks={k: v[2] for k, v in nav[2].items()},
            trials=[],
        )
        for k, key in enumerate(names):
            em = obj(ems, key)
            case = f"{index}-{k + 1:02d}"
            metadata, arr = geometry(em, nav)
            metadata.update(
                key=key,
                case=case,
                position_digests={k: digest(v) for k, v in arr.items()},
            )
            log["trials"].append(metadata)
            if sound:
                dst = out / (case + ".npz")
                if not dst.exists():
                    arr.update(windows(f, r, em, nav))
                    stage = dst.with_suffix(".work.npz")
                    np.savez(stage, **arr)
                    stage.replace(dst)
                with np.load(dst, allow_pickle=False) as saved:
                    for name, value in arr.items():
                        check(np.array_equal(value, saved[name]), "Readback mismatch")
                    meta = {name: digest(saved[name]) for name in ["speaker", *"ABCD"]}
                write_once(
                    dst.with_suffix(".json"), json.dumps(meta, sort_keys=True).encode()
                )
            print(case, metadata["time"], metadata["rows"], flush=True)
    write_once(
        out / (str(index) + "-clock.json"),
        (json.dumps(log, sort_keys=True, indent=2) + "\n").encode(),
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("outside", type=Path)
    ap.add_argument("file", type=int, choices=range(len(ITEMS)))
    ap.add_argument("--sound", action="store_true")
    a = ap.parse_args()
    extract(a.outside.resolve(), a.file, a.sound)
