"""Check held-out channels 2 and 5 conditional on the four fixed detection channels."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import outer as o  # noqa:E402

PINS = (
    "d93a5c67c6bb199ad480b1c306f206abc5c8756acbc47551b47de2feaeb6d907",
    "afba50de5cacd693f38b1f07fe8bfc3315647569e23192da8fd7affdfde61c70",
)


def direct(x, y, t, expected, offset):
    # An offset of +m compares with the segment m ticks later in y.
    q = t + offset
    if q < o.F + 34 * o.MS or q + 34 * o.MS >= len(y.samples):
        return None
    if offset:
        # Shift the template inside a short local view. Keep the original
        # destination and the physical search centered at q.
        a = x.samples[t - 25 : t + 55].astype(float)
        z = y.samples[q - 3225 : q + 3255].astype(float)
        assert len(z) == 6480
        en = np.cumsum(np.r_[0.0, z * z])
        corr = np.correlate(z, a, "valid") / np.sqrt(np.maximum(1e-20, (en[80:] - en[:-80]) * (a @ a)))
        k = int(abs(corr).argmax())
        u = q + k - 3200
        floor = y.floor[u // o.F - 1]
        lead = float(abs(corr[k]) - abs(corr[abs(np.arange(len(corr)) - k) > 10]).max())
        ret = (k - 3200, float(corr[k]), lead, float(y.env[u - 15 : u + 16].max() / floor))
    else:
        ret = o.match(x, y, t, 3200)
    return dict(match=ret, passed=o.accept(ret) and abs(ret[0] - expected) <= 8)


def predictions(a, b, d):
    return dict(
        printed=a * d[1] / d[2],
        swap23=a * d[2] / d[1],
        swap12=-a * d[1] / (d[2] - d[1]),
        first=0,
        third=a,
        second=b * (d[4] - d[3]) / (d[5] - d[3]),
    )


def observe(w, d, row):
    t = row["t"]
    a, l4, l6 = row["lag"]
    b = l6 - l4
    r = dict(
        t=t,
        quarter=t // (15 * o.F),
        a=a,
        b=b,
        w=l4,
        projected=predictions(a, b, d),
        eligible=min(abs(a), abs(b)) >= 40 and a * b > 0,
    )
    p = o.match(w[0], w[1], t, 180)
    q = o.match(w[3], w[4], t + l4, 180)
    left = o.match(w[2], w[1], t + a, 180)
    right = o.match(w[5], w[4], t + l6, 180)
    r.update(measure=[p, q, left, right], first=o.accept(p) and o.accept(q), m2=p[0], m5=q[0])
    r["agree"] = (
        r["first"]
        and o.accept(left)
        and o.accept(right)
        and abs(a + left[0] - p[0]) <= 5
        and abs(b + right[0] - q[0]) <= 5
    )
    if r["agree"]:
        r["test"] = [direct(w[1], w[4], t + p[0], l4 + q[0] - p[0], j * o.MS) for j in (0, 100, -100)]
    r["passed"] = bool(r["agree"] and r["test"][0] and r["test"][0]["passed"])
    return r


def describe(rows):
    if not rows:
        return {"n": 0}
    score = Counter()
    for r in rows:
        e = r["projected"]
        score["phone5"] += int(abs(e["second"] - r["m5"]) <= 8)
        for name in ("printed", "swap23", "swap12", "first", "third"):
            correct = abs(e[name] - r["m2"]) <= 8
            score[name] += int(correct)
            score["both_" + name] += int(correct and abs(e["second"] - r["m5"]) <= 8)
    return dict(
        n=len(rows),
        scores=dict(score),
        median=[median(r[k] for r in rows) for k in ("a", "b", "w", "m2", "m5")],
        signs=Counter("".join("+" if x[1] >= 0 else "-" for x in r["measure"]) for r in rows),
    )


def summarize(rows, h):
    elig = [r for r in rows if r["eligible"]]
    ans = dict(total=len(rows), eligible=len(elig), all_pass=describe([r for r in rows if r["passed"]]))
    for k in ("first", "agree", "passed"):
        ans[k] = describe([r for r in elig if r[k]])
    keep = [r for r in elig if r["passed"]]
    ans["quarters"] = [describe([r for r in keep if r["quarter"] == b]) for b in range(4)]
    displaced = []
    for j in (1, 2):
        sub = [r["test"][j] for r in elig if r["agree"] and r["test"][j]]
        displaced.append([sum(q["passed"] for q in sub), len(sub)])
    ans["shifted"] = displaced
    if len(keep) < 30 or min(g["n"] for g in ans["quarters"]) < 3:
        return dict(ans, verdict="inconclusive")
    rest = [x for x in ("printed", "swap23", "swap12", "first", "third") if x != h]
    tests = ans["passed"]["scores"]
    wins = all(block["scores"][h] > max(block["scores"][v] for v in rest) for block in ans["quarters"])
    strong = tests["both_" + h] >= 0.8 * len(keep) and tests[h] - max(
        tests[v] for v in rest
    ) >= 0.5 * len(keep)
    controls = all(n and k < 0.05 * n for k, n in displaced)
    return dict(ans, verdict="pilot support" if wins and strong and controls else "failed")


def run(root):
    for i, (name, (key, d)) in enumerate(o.PILOTS.items()):
        path = root / "audio" / name
        o.check_file(path, key)
        original = (root / "pilot" / (name + ".json")).read_bytes()
        assert sha256(original).hexdigest() == PINS[i]
        x = o.audio(path, list(range(6)))
        w = [o.wave(v) for v in x]
        del x
        rows = [observe(w, d, z) for z in json.loads(original)["pulses"]]
        del w
        result = summarize(rows, ("printed", "swap23")[i])
        out = root / "middle"
        out.mkdir(exist_ok=True)
        for ending, data in (("summary", result), ("rows", rows)):
            target = out / (name + "." + ending + ".json")
            payload = json.dumps(data, sort_keys=True) + "\n"
            if target.exists():
                assert target.read_text() == payload
            else:
                target.write_text(payload)
        print(
            name,
            result["verdict"],
            result["total"],
            result["eligible"],
            result["passed"],
            result["shifted"],
            flush=True,
        )
    print("MIDDLE_PHONE_CHECK_FINISHED")


def tests():
    expected = predictions(63, 126, [0, 0.98, 1.98, 38.30, 39.26, 40.26])
    assert abs(expected["swap23"] - 127) < 1 and abs(expected["second"] - 62) < 1
    rng = np.random.default_rng(171)
    a = o.wave(rng.normal(size=2 * o.F).astype(np.float32))
    for lag in (-1400, 2800, 0):
        s = np.roll(a.samples, lag)
        b = o.Wave(s, np.ones_like(a.env) * 8, np.ones_like(a.floor))
        for offset in (0, 10000, -10000):
            z = direct(a, b, 150000, lag, offset)
            assert z is not None and z["passed"] == (offset == 0)
        assert not direct(a, b, 150000, lag + 9, 0)["passed"]
        assert direct(a, b, 150000, lag + 8, 0)["passed"]
    print("Synthetic matches pass")


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Enable assertions")
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", nargs="?", type=Path)
    a = p.parse_args()
    tests()
    if a.root:
        run(a.root)
