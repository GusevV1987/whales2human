"""Whole-record source lookup and rig comparison on public S09 test transmissions.

Use only local, digest-checked original files. No waveform or position output.
"""

from argparse import ArgumentParser
from itertools import combinations
from pathlib import Path
from collections import Counter
import json
import sys
import hashlib

import numpy as np
from scipy import fft, signal

sys.path.insert(0, str(Path(__file__).resolve().parent))
from archive import ETH, ITEMS, RATE as FS, h5py, obj, check
from global_codes import FULL
from reference import FILTER, clean, Cases, peak
from paths import scan

MS = FS // 1000
START = (150000, 650000, 900000)
N = 10000


def verified(path, digest):
    with path.open("rb") as f:
        check(
            hashlib.file_digest(f, "sha256").hexdigest() == digest,
            "Archive input digest",
        )
    return h5py.File(path, "r")


def complete_snippets(x):
    return [x[t : t + N] for t in START]


def rig_support(t, adc, reverse):
    out = []
    for u, start in zip(t, START):
        sample = u[::-1] if reverse else u
        s, index = peak(adc[start - 5 * MS : start + N + 10 * MS], sample[None, :])[0]
        out.append((float(s), int(index) - 5 * MS))
    accepted = any(
        a[0] >= 0.20 and b[0] >= 0.20 and abs(a[1] - b[1]) <= 20
        for a, b in combinations(out, 2)
    )
    return dict(matches=out, accepted=accepted)


def rig(path):
    results = []
    with verified(path, FULL) as f:
        e = obj(f, "emissions")
        for i, key in enumerate(sorted(e.keys())):
            g = obj(e, key + "/channels")
            u = complete_snippets(clean(obj(g, "speaker")[:]))
            state = {}
            for k in [f"hyd{j}" for j in range(1, 5)]:
                if k not in g:
                    continue
                raw = obj(g, k)[:]
                check(raw.shape == (21 * FS,) and np.isfinite(raw).all(), "rig channel")
                a = clean(raw)
                state[k] = dict(
                    sha=hashlib.sha256(raw).hexdigest(),
                    level=float(np.std(raw)),
                    real=rig_support(u, a, False),
                    reverse=rig_support(u, a, True),
                )
            ns = [
                sum(s[mode]["accepted"] for s in state.values())
                for mode in ["real", "reverse"]
            ]
            results.append(
                dict(
                    key=key, n=len(state), supported=ns[0], control=ns[1], sensors=state
                )
            )
            if i % 20 == 19:
                print("tested", i + 1, flush=True)
    check(len(results) == 180, "catalog size")
    for day in sorted({x["key"][:10] for x in results}):
        a = [r for r in results if r["key"].startswith(day)]
        print(
            day,
            len(a),
            sum(r["supported"] >= 3 for r in a),
            sum(r["control"] >= 3 for r in a),
        )
    return results


def peak_envelope(y, code, offset=0):
    s = scan(code, y, len(code))
    k = int(np.argmax(s))
    return float(s[k]), int(offset + k)


def exhaustive(ds, templates):
    """One causal filter pass. Windows crossing a block boundary use the preceding N−1 samples."""
    size = 10 * FS
    L = fft.next_fast_len(size + 2 * N - 2, real=True)
    kernels = fft.rfft(templates[:, ::-1], n=L)
    scales = np.linalg.norm(templates, axis=1)
    previous = np.empty(0)
    state = np.zeros((len(FILTER), 2))
    maxima = [(-1, -1)] * len(scales)
    found = [[] for _ in scales]
    total = 0
    for left in range(0, len(ds), size):
        piece, state = signal.sosfilt(
            FILTER, ds[left : left + size].astype(float), zi=state
        )
        xx = np.concatenate((previous, piece))
        first = left - len(previous)
        previous = xx[1 - N :].copy()
        n = len(xx) - N + 1
        check(n > 0 and first == total, "Noncontiguous search")
        total += n
        freq = fft.rfft(xx, L)
        en = np.cumsum(np.r_[0.0, xx * xx])
        d = np.sqrt(np.maximum(en[N:] - en[:-N], 0))
        for j, kernel in enumerate(kernels):
            z = np.abs(fft.irfft(kernel * freq, L)[N - 1 : len(xx)])
            denom = scales[j] * d
            score = np.divide(z, denom, out=np.zeros_like(z), where=denom > 1e-14)
            pos = int(score.argmax())
            if score[pos] > maxima[j][0]:
                maxima[j] = float(score[pos]), pos + first
            # Preserve every threshold crossing before exact strongest-first suppression.
            found[j].extend(
                (float(score[k]), int(k) + first) for k in np.flatnonzero(score >= 0.2)
            )
        if left % (200 * FS) == 0:
            print("processed seconds", left // FS, flush=True)
    check(total == len(ds) - N + 1, "Missing windows")
    return [dict(top=m, regions=suppress(r)) for m, r in zip(maxima, found)]


def suppress(hits):
    out = []
    for score, t in sorted(hits, key=lambda r: (-r[0], r[1])):
        if all(abs(t - u) > N for _, u in out):
            out.append((score, t))
    return out


def bounded(ds, code, t, radius):
    start = t - radius
    end = t + radius + N
    if start < 0 or end > len(ds):
        return None
    warm = max(0, start - FS // 2)
    x = clean(ds[warm:end])[start - warm :]
    return peak_envelope(x, code, start)


def confirm(stations, t, pieces):
    evidence = {}
    for k in "BACD":
        radius = 0 if k == "B" else FS
        a = bounded(stations[k], pieces[1], t, radius)
        if a is None:
            return dict(verdict="incomplete", evidence=evidence)
        b = bounded(stations[k], pieces[2], a[1] + 250000, 20 * MS)
        c = (
            bounded(stations[k], pieces[0], a[1] - 500000, 20 * MS)
            if k == "B"
            else None
        )
        if b is None or (k == "B" and c is None):
            return dict(verdict="incomplete", evidence=evidence)
        evidence[k] = [a, b, c] if k == "B" else [a, b]
    ok = all(r[0] >= 0.2 for q in evidence.values() for r in q)
    return dict(verdict="confirmed" if ok else "rejected", evidence=evidence)


def rig_to_top(embeds, cases):
    out = []
    for i in range(4):
        ys, nav, _, _ = cases.receivers(i)
        for j, w in enumerate(embeds):
            for k, code in enumerate(w):
                observations = []
                for ix, y in enumerate(ys):
                    scores = []
                    for start in START[1:]:
                        dt = round(
                            FS * np.linalg.norm(nav[ix, int(start / FS + 0.5)]) / 1470
                        )
                        p = 3 * FS + start + dt
                        scores.append(
                            peak_envelope(
                                y[p - 5 * MS : p + 20 * MS + N],
                                code[start : start + N],
                                -5 * MS,
                            )
                        )
                    observations.append(scores)
                accepted = sum(min(x[0] for x in z) >= 0.2 for z in observations) >= 3
                out.append(
                    dict(
                        case=i + 1,
                        trial=j + 1,
                        rig=k + 1,
                        accepted=accepted,
                        matches=observations,
                    )
                )
    return out


def recording(path, root):
    with verified(path, ETH[0]) as f:
        stations = {
            k: obj(f, "recorders/Rec-" + k + "/channels/Tetra-Top") for k in "ABCD"
        }
        emit = obj(f, "emissions")
        keys = sorted(emit)
        vs = [
            complete_snippets(clean(obj(emit, k + "/channels/speaker")[:]))
            for k in keys
        ]
        near = [
            [clean(obj(emit, k + f"/channels/hyd{j}")[:]) for j in range(1, 5)]
            for k in keys
        ]
        pieces = vs + [[q[::-1] for q in src] for src in vs]
        stats = exhaustive(stations["B"], np.stack([q[1] for q in pieces]))
        for i, row in enumerate(stats):
            row.update(key=keys[i % 4], reverse=i >= 4)
            row["regions"] = [
                dict(score=s, t=t, **confirm(stations, t, pieces[i]))
                for s, t in row["regions"]
            ]
            print(
                row["key"],
                row["reverse"],
                row["top"],
                Counter(z["verdict"] for z in row["regions"]),
            )
        return dict(buoy=stats, rig_to_buoy=rig_to_top(near, Cases(root, 0)))


def selfcheck():
    rng = np.random.default_rng(18)
    ds = rng.normal(size=11 * FS).astype("f4")
    known = 10 * FS - 5000
    ref = clean(ds)[known : known + N]
    y = exhaustive(ds, np.array([ref, ref[::-1]]))
    check(
        y[0]["top"][1] == known
        and y[0]["top"][0] > 0.999999
        and len(y[0]["regions"]) == 1,
        "Join",
    )
    check(not y[1]["regions"], "Reversal")
    print("PASS planted boundary and negative control")


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("test", choices=["rig", "whole"])
    c = p.parse_args()
    if c.test == "rig":
        result = rig(c.folder / "whole/emissions.hdf5")
    else:
        selfcheck()
        result = recording(c.folder / "whole/Recordings" / ITEMS[0], c.folder)
    (c.folder / (c.test + "-audit.json")).write_text(
        json.dumps(result, indent=2) + "\n"
    )
