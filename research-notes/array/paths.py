"""S09 calibration. Can one known source yield two distinct three-station paths?"""

from argparse import ArgumentParser
from itertools import combinations
from pathlib import Path
import sys
import json

import numpy as np
from scipy.signal import correlate

sys.path.insert(0, str(Path(__file__).resolve().parent))
from archive import RATE as FS, check
from reference import Cases, clean, lag_bounds

MS = FS // 1000
NOISE = (6.25, 7.35, 8.45, 9.55)
PULSE = (0.48, 20.48)


def scan(u, y, n):
    a = np.cumsum(np.r_[0.0, y * y])
    rms = np.sqrt(np.maximum((a[n:] - a[:-n]) * np.dot(u, u), 0))
    r = np.abs(correlate(y, u, mode="valid", method="fft"))
    return np.divide(r, rms, out=np.zeros_like(r), where=rms > 0)


def locate(src, pressure, relative, kind="noise", null="real"):
    """Only the first high-level segment can nominate an alternative delay."""
    steps = NOISE if kind == "noise" else PULSE
    duration = 10000 if kind == "noise" else 3800
    margin = (4 if kind == "noise" else 8) * MS
    found = None
    records = []
    for j, t in enumerate(steps):
        lo, hi = lag_bounds(np.linalg.norm(relative[min(20, round(t))]))
        p = round(t * FS)
        u = src[p : p + duration]
        anchor = 3 * FS + p
        if null == "reverse":
            u = u[::-1]
        if null == "earlier":
            anchor -= 15_000
        if null == "ambient":
            anchor = round((0.20 + 0.45 * j) * FS)
        stop = anchor + hi + 300 * MS + duration
        check(0 <= anchor + lo and stop <= len(pressure), "Missing search range")
        if null == "ambient":
            check(stop < 3 * FS, "Ambient test reaches source")
        y = pressure[anchor + lo : stop]
        c = scan(u, y, duration)
        d = int(np.argmax(c[: hi - lo + 1]))
        floor = float(np.median(c))
        a, b = 5 * MS, 300 * MS
        if found is not None:
            a, b = max(a, found - margin), min(b, found + margin)
        shift = a + int(np.argmax(c[d + a : d + b + 1]))
        if found is None:
            found = shift
        # Correlating the source with its own later samples detects repeated-code artifacts.
        # The final pulse is followed by voltage samples to the 21 s boundary.
        auto = scan(u, src[p : p + duration + 300 * MS], duration)
        side = float(auto[max(1, shift - MS // 2) : shift + MS // 2 + 1].max())
        records.append(
            dict(
                t=t,
                direct=d + lo,
                change=shift,
                primary=float(c[d]),
                second=float(c[d + shift]),
                background=floor,
                sidelobe=side,
                direct_ok=bool(c[d] >= max(0.18, 7 * floor)),
                other_ok=bool(
                    c[d + shift] >= max(0.12 if kind == "noise" else 0.20, 6 * floor)
                    and side < 0.12
                ),
            )
        )
    return records


def check_case(voltage, channels, nav, null="real", details=False):
    rings = [locate(voltage, y, nav[i], null=null) for i, y in enumerate(channels)]
    pulses = [
        locate(voltage, y, nav[i], kind="pulse", null=null)
        for i, y in enumerate(channels)
    ]

    def accepted(r):
        return all(x["direct_ok"] for x in r)

    def second(r):
        return accepted(r) and all(x["other_ok"] for x in r)

    def possible(i, j, edge):
        t = round(NOISE[i])
        r = np.linalg.norm(nav[j, t] - nav[edge, t])
        delta = (r + 25) / 1400 * FS
        x, y = rings[j][i], rings[edge][i]
        diff = x["direct"] - y["direct"]
        return abs(diff) <= delta and abs(diff + x["change"] - y["change"]) <= delta

    # A is index 0. Primary comparison uses only B, C and D.
    a, b, c, d = rings
    direct = all(accepted(r) for r in rings[1:])
    alternatives = all(second(r) for r in rings[1:])
    diffs = np.array(
        [[r[j]["change"] - b[j]["change"] for j in range(len(NOISE))] for r in (c, d)]
    )
    separate = any(v.min() >= 12 * MS or v.max() <= -12 * MS for v in diffs)
    physical = all(
        possible(i, j, k) for i in range(4) for j, k in combinations((1, 2, 3), 2)
    )
    pulse_agree = all(
        second(x) and all(abs(t["change"] - r[0]["change"]) <= 8 * MS for t in x)
        for r, x in zip(rings[1:], pulses[1:])
    )
    candidate = bool(alternatives and separate and physical)
    a_direct = accepted(a)
    out = dict(
        direct=direct,
        extra=alternatives,
        separate=candidate,
        held=a_direct,
        held_extra=second(a),
        pulse_check=pulse_agree,
        confirmed=candidate and pulse_agree and a_direct,
        n_direct=sum(map(accepted, rings)),
        n_extra=sum(map(second, rings)),
    )
    if details:
        out.update(noise=rings, pulses=pulses)
    return out


def controls(src, pressure):
    # Synthetic apparatus with fixed candidate paths, no playback.
    # Work only on the initial pilot transmission and its recorded leading background.
    rng = np.random.default_rng(142)
    x = clean(src)
    nav = np.repeat(
        np.asarray(
            [
                [[147.0, 0.0, 0.0]],
                [[0, 147.0, 0.0]],
                [[-147.0, 0.0, 0.0]],
                [[0.0, -147.0, 0.0]],
            ]
        ),
        21,
        axis=1,
    )
    for name, delays in [
        ("direct", None),
        ("common", [20, 20, 20, 20]),
        ("split", [20, 20, 40, 40]),
    ]:
        ys = []
        for i, ambient in enumerate(pressure):
            n = np.resize(ambient[: 2 * FS], 26 * FS)
            y = n * (0.003 / np.std(n)) + rng.normal(0, 0.002, len(n))
            left = int(3.1 * FS)
            y[left : left + len(x)] += x
            if delays:
                left += MS * delays[i]
                y[left : left + len(x)] -= 0.55 * x
            ys.append(y)
        for mode in ("real", "ambient", "earlier", "reverse"):
            res = check_case(x, ys, nav, mode)
            print(name, mode, res)
            check(
                res["confirmed"] == (name == "split" and mode == "real"),
                "Wrong planted verdict",
            )
            if mode == "real":
                check(res["direct"], "No positive")
            if mode == "real" and name == "common":
                check(res["extra"], "Missing common path")


def run(cfg):
    c = Cases(cfg.root, cfg.file)
    f = cfg.root / f"{cfg.file}-references.json"
    ref = json.loads(f.read_text())
    check([r["case"] for r in ref] == [r["case"] for r in c.items], "Different order")
    res = []
    for i, item in enumerate(ref):
        ys, nav, alt, support = c.receivers(i)
        raw = c.get(i, ["speaker"])[0]
        if i == 0 and cfg.file == 0:
            controls(raw, ys)
        x = clean(raw)
        r = {
            m: check_case(x, ys, nav, m, m == "real")
            for m in ("real", "ambient", "earlier", "reverse")
        }
        r["case"] = item["case"]
        r["position_alternative"] = check_case(x, ys, alt)
        k = item["confirmed"]
        if k is not None and k != i:
            y = clean(c.get(k, ["speaker"])[0])
            r["diagnostic_key"] = k
            r["recovered"] = check_case(y, ys, nav, details=True)
        res.append(r)
        print(
            item["case"],
            {k: v for k, v in r["real"].items() if k not in ("noise", "pulses")},
            "recovered_direct",
            r.get("recovered", {}).get("direct"),
            flush=True,
        )
    (cfg.root / f"{cfg.file}-paths.json").write_text(json.dumps(res, indent=2) + "\n")


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path)
    ap.add_argument("--file", type=int, choices=range(4), default=0)
    run(ap.parse_args())
