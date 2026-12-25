"""The test of #3136 (bent sound and shared depth) in a program of our own, on its tables and on ours. See plan.md.

    python3 bentown.py tables      1. the two tables of #3136, planned rows
    python3 bentown.py same        2. echo errors of whales that both programs have
    python3 bentown.py worlds      3. made-up worlds on our whales
    python3 bentown.py score       4. the score"""
import csv, gzip, sys
from pathlib import Path
import numpy as np
from scipy.interpolate import RegularGridInterpolator
from scipy.stats import t as student

DATA = Path(__file__).resolve().parent / 'data'
FLOOR = dict(ble=868., sav=790., wil=460.)
SHARP = np.array([0, 120, 300, 500, 700, 900.]), np.array([1540, 1538, 1525, 1508, 1494, 1490.])       # rays.py of the project
C, CELL, SMALL, DRAWS = 1500., 2., .25, 4000
col = lambda R, k: np.array([float(r[k]) for r in R])


# ---------- rays
def rays(H, bends, depths, ranges):
    """for each bend, depth of the whale and distance: angle of the direct sound and of the echo at the floor (degrees), delay of the echo (s)"""
    mid = np.arange(CELL / 2, H, CELL); e = np.radians(np.r_[np.linspace(.2, 12, 5000), np.linspace(12.01, 89.6, 5000)])[:, None]; out = np.full((len(bends), len(depths), len(ranges), 3), np.nan)
    for i, b in enumerate(bends):
        v = C + b * (np.interp(mid, *SHARP) - C); floor = C + b * (np.interp(H, *SHARP) - C); k = np.cos(e) / floor * v; k = np.where(k < 1, k, np.nan); s = np.sqrt(1 - k * k)
        # from the floor up to the top of every cell
        X, T = np.cumsum((CELL * k / s)[:, ::-1], 1)[:, ::-1], np.cumsum((CELL / v / s)[:, ::-1], 1)[:, ::-1]
        for j, d in enumerate(depths):
            c = int(round(d / CELL)); x1, t1, x2, t2 = X[:, c], T[:, c], 2 * X[:, 0] - X[:, c], 2 * T[:, 0] - T[:, c]; got = []
            for x, t in ((x1, t1), (x2, t2)):
                g = np.isfinite(x); x, t, a = x[g][::-1], t[g][::-1], np.degrees(e[g, 0])[::-1]; q = np.argsort(x, kind='stable'); got += [np.interp(ranges, x[q], a[q], left=np.nan, right=np.nan), np.interp(ranges, x[q], t[q], left=np.nan, right=np.nan)]
            out[i, j, :, 0], out[i, j, :, 1], out[i, j, :, 2] = got[0], got[2], got[3] - got[1]
    return RegularGridInterpolator((bends, depths, ranges), out, bounds_error=False, fill_value=np.nan)


def straight(low, delay, H):
    """where straight paths put the whale: distance, depth, and the angle at which its echo should come"""
    s, L = np.sin(np.radians(np.maximum(low, .5))), C * delay; R = (4 * H * H - L * L) / (2 * L + 4 * H * s); z = np.clip(H - R * s, 0, H - 1); r = R * np.cos(np.radians(np.maximum(low, .5))); return r, z, np.degrees(np.arctan2(H + z, r))


WAY = {}
def way(site):
    if site not in WAY: WAY[site] = rays(FLOOR[site], np.arange(0, 3.01, .25), np.arange(100., FLOOR[site] - 20, 20.), np.arange(100., 6001., 50.))
    return WAY[site]


def heard(site, bend, depth, far, low=0., high=0.):
    """distance, depth and echo error of a whale in bent water, as a program with straight paths would give them"""
    q = way(site)(np.column_stack([np.broadcast_to(bend, len(depth)), np.clip(depth, 101, FLOOR[site] - 61), np.clip(far, 101, 5000)])); r, z, e = straight(q[:, 0] + low, q[:, 2], FLOOR[site]); bad = ~np.isfinite(q[:, 0]); r[bad] = z[bad] = np.nan; return r, z, q[:, 1] + high - e


# ---------- whales
class Whales:
    def __init__(s, dep, file, depth, far, bearing, off, only=None, night=None):
        s.dep, s.file, s.z, s.r, s.a, s.m = np.array(dep), np.array(file), np.array(depth, float), np.array(far, float), np.array(bearing, float), np.array(off, float); s.site = np.array([d[:3] for d in s.dep]); s.night = night
        s.day = np.array([d + f[:8] for d, f in zip(s.dep, s.file)]) if night is None else np.array(night); rec = np.char.add(s.dep, s.file); I, J, W = [], [], []
        for f in dict.fromkeys(rec):
            k = np.flatnonzero(rec == f); p = [(x, y) for n, x in enumerate(k) for y in k[n + 1:] if abs((s.a[x] - s.a[y] + 180) % 360 - 180) >= 15 and (only is None or (min(x, y), max(x, y)) in only)]
            if p: I += [x for x, _ in p]; J += [y for _, y in p]; W += [len({v for q in p for v in q}) / len(p)] * len(p)
        s.i, s.j, s.w = np.array(I), np.array(J), np.array(W); s.only = only; s.ready()

    def terms(s, k):
        a, x = np.radians(s.a[k]), s.r[k] / 1e3; return np.column_stack([*[(s.dep[k] == d) * 1. for d in dict.fromkeys(s.dep[k])], x, x * x, np.cos(a), np.sin(a)])

    def ready(s):
        n = len(s.z); s.d, s.e, s.raw, s.own, s.f, s.h = np.zeros((6, n)); left = lambda y, A: y - A @ np.linalg.lstsq(A, y, rcond=None)[0]
        for site in dict.fromkeys(s.site):
            k = s.site == site; A = s.terms(k); z = left(s.z[k], A); sd = z.std(); q = np.zeros(k.sum()); _, z0, m0 = heard(site, q, s.z[k], np.clip(s.r[k], 101, 3999)); _, z1, m1 = heard(site, q + SMALL, s.z[k], np.clip(s.r[k], 101, 3999))
            h, f = np.nan_to_num(m1 - m0) / SMALL, np.nan_to_num(z1 - z0) / SMALL; s.d[k], s.f[k], s.h[k] = z / sd, f / sd, h; s.e[k] = left(s.m[k] - h * (s.m[k] @ h) / (h @ h), A); s.raw[k] = left(s.m[k], A); s.raw[k] /= s.raw[k].std()
            x, c = s.r[k] / 1e3, (s.z[k] - np.median(s.z[k])) / 100; s.own[k] = left(s.m[k], np.column_stack([A, c, c * x, c * x * x, c * c])); s.own[k] /= s.own[k].std()

    def pairs(s, keep):
        g = np.ones(len(s.i), bool) if keep is None else keep[s.i] & keep[s.j]; return s.i[g], s.j[g], s.w[g]


def days(day, parts):
    _, k = np.unique(day, return_inverse=True); return np.array([np.bincount(k, p) for p in parts]).T


def interval(S, fun, seed=0):
    """value, 95% interval by drawing days, and the same widened by the effective number of days. The last column of S is the weight"""
    q = np.random.default_rng(seed).integers(len(S), size=(DRAWS, len(S))); v = np.atleast_1d(fun(S.sum(0))); lo, hi = np.percentile(np.atleast_2d(fun(S[q].sum(1)).reshape(len(v), -1)), [2.5, 97.5], axis=1); w = S[:, -1]; n = w.sum() ** 2 / (w ** 2).sum(); g = student.ppf(.975, max(n - 1, 1)) / 1.96
    return v, lo, hi, v - (v - lo) * g, v + (hi - v) * g, n


def test(W, keep=None):
    i, j, w = W.pairs(keep); d, e, f, h = W.d, W.e, W.f, W.h
    S = days(W.day[i], [w * d[i] * d[j], w * (d[i] ** 2 + d[j] ** 2) / 2, w * h[i] * h[j] * e[i] * e[j], w * (h[i] * h[j]) ** 2, w * (f[i] * h[j] * d[i] * e[j] + f[j] * h[i] * d[j] * e[i]), w * ((f[i] * h[j]) ** 2 + (f[j] * h[i]) ** 2), w * f[i] * f[j], w])
    def fun(q):
        dd, vv, he, hh, fd, fh, ff, _ = np.moveaxis(q, -1, 0); V = np.maximum(he / hh, 1e-9); K = fd / fh; return np.array([dd / vv, (dd - ff * K * K / V) / vv, (dd - ff * V) / vv, np.sqrt(V), K / V])
    o = interval(S, fun); v, lo = o[0], o[1]; word = 'THE WATER CAN DO IT' if min(lo[1], lo[2]) <= 0 else 'WEAKENED' if min(v[1], v[2]) < v[0] / 2 else 'HOLDS'; wide = 'THE WATER CAN DO IT' if min(o[3][1], o[3][2]) <= 0 else 'WEAKENED' if min(v[1], v[2]) < v[0] / 2 else 'HOLDS'; return o, word, wide, len(i), len(S)


def alike(W, a, b, keep=None):
    """likeness of a of one whale and b of the other"""
    i, j, w = W.pairs(keep); one = a is b; S = days(W.day[i], [w * (a[i] * b[j] + a[j] * b[i]) / 2, w * (a[i] ** 2 + a[j] ** 2 + b[i] ** 2 + b[j] ** 2) / 4 if one else w, w]); return interval(S, lambda q: (q[..., 0] / q[..., 1])[None] if q.ndim > 1 else q[0] / q[1])


say = lambda o, k=0: f'{o[0][k]:+.3f} ({o[1][k]:+.3f} to {o[2][k]:+.3f}; widened {o[3][k]:+.3f} to {o[4][k]:+.3f})'
def tell(name, W, keep=None):
    o, word, wide, n, nd = test(W, keep); print(f'{name}: {n} pairs on {nd} days, effective {o[5]:.1f}'); [print(f'    {t:38s} {say(o, k)}') for k, t in enumerate(('likeness of the depths', 'less the water as the depths show it', 'less the water by the rays', 'spread of the bend', 'its trace in the depths, 1 by the rays'))]; print(f'    -> {word}; with widened intervals {wide}')
    print('    echo errors of two whales             ', say(alike(W, W.raw, W.raw, keep))); print("    one whale's depth, the other's error  ", say(alike(W, W.d, W.raw, keep))); print('    the same, own depth taken out of error', say(alike(W, W.d, W.own, keep))); print('    echo errors, own depth taken out      ', say(alike(W, W.own, W.own, keep)), flush=True)


# ---------- the tables
def theirs(name, only=None):
    R = [r for r in csv.DictReader(open(DATA / f't-{name}.csv')) if only is None or only(r)]; return Whales([r['deployment'] for r in R], [r['file'] for r in R], *(col(R, k) for k in ('depth', 'range', 'bearing', 'misfit')))


def hunting(T, Z):
    """windows after the way down"""
    for e in range(len(T), 2, -1):
        if T[e - 1] - T[0] >= 60 and Z[e - 1] - Z[0] >= 60 and Z[0] < 650:
            a, c = np.polyfit(T[:e], Z[:e], 1)
            if .6 <= a <= 2.2 and np.median(abs(Z[:e] - a * T[:e] - c)) < 20: Z = Z[e:]; break
    return np.median(Z) if len(Z) >= 3 else np.nan


def blake(night=False):
    w, X = list(csv.DictReader(open(DATA / 'b-whales.csv'))), {}
    for r in csv.DictReader(gzip.open(DATA / 'b-windows.csv.gz', 'rt')): X.setdefault((r['recording'], r['whale']), []).append([float(r[k]) if r[k] else np.nan for k in ('window', 'bearing', 'range', 'depth')])
    rows, at = [], {}
    for r in w:
        q = np.array(X[r['recording'], r['whale']]); g = np.isfinite(q[:, 3]); z = hunting(q[g, 0] * 30, q[g, 3]); far = np.median(q[g, 2]) if g.any() else np.nan; b = q[np.isfinite(q[:, 1]), 1]
        if z > 150 and far < 4000: at[r['recording'], r['whale']] = len(rows); rows.append((r['recording'][:15], z, far, np.degrees(np.arctan2(np.sin(b).mean(), np.cos(b).mean())), float(r['echo_misfit']), r['night']))
    only = {tuple(sorted((at[p['recording'], p['whale_a']], at[p['recording'], p['whale_b']]))) for p in csv.DictReader(open(DATA / 'b-pairs.csv')) if (p['recording'], p['whale_a']) in at and (p['recording'], p['whale_b']) in at}
    f, z, far, b, m, n = zip(*rows); return Whales(['ble705'] * len(f), f, z, far, b, m, only, n if night else None)


def elsewhere(without=()):
    R = [r for r in csv.DictReader(gzip.open(DATA / 'e-whales.csv.gz', 'rt')) if r['deployment'] != 'wil532'] + list(csv.DictReader(gzip.open(DATA / 'e-wil532.csv.gz', 'rt'))); R = [r for r in R if float(r['turn']) == 0 and r['enter'] == r['sure'] == 'True' and float(r['depth']) > 150 and float(r['range']) < 4000 and r['deployment'] not in without]
    return Whales([r['deployment'] for r in R], [r['file'] for r in R], *(col(R, k) for k in ('depth', 'range', 'bearing', 'misfit')))


def match(A, B):
    """whales of the same recording in both, after one turn or mirror for all. Bearing and distance only"""
    ia, ib = [], []
    for f in sorted(set(A.file) & set(B.file)):
        x, y = np.flatnonzero(A.file == f), np.flatnonzero(B.file == f); p = np.array([(u, v) for u in x for v in y]); ia += list(p[:, 0]); ib += list(p[:, 1])
    ia, ib = np.array(ia), np.array(ib); g = abs(np.log(A.r[ia] / B.r[ib])) < np.log(1.25); ia, ib = ia[g], ib[g]; best = (0,)
    for m in (1, -1):
        for turn in range(360):
            n = (abs((m * A.a[ia] + turn - B.a[ib] + 180) % 360 - 180) <= 5).sum()
            if n > best[0]: best = n, m, turn
    d = abs((best[1] * A.a[ia] + best[2] - B.a[ib] + 180) % 360 - 180); out, ua, ub = [], set(), set()
    for q in np.argsort(d, kind='stable'):
        if d[q] <= 5 and ia[q] not in ua and ib[q] not in ub: out.append((ia[q], ib[q])); ua.add(ia[q]); ub.add(ib[q])
    return np.array(out), best


def same_errors(name, A, B):
    P, best = match(A, B); i, j = P.T; day = A.day[i]; print(f'{name}: {len(A.z)} and {len(B.z)} whales, {len(P)} in both (turn {best[2]}, mirror {best[1]}), {len(set(day))} days')
    for t, x, y in (('echo error as it stands', A.m[i], B.m[j]), ('less recorder, distance, bearing', A.raw[i], B.raw[j]), ('own depth taken out too', A.own[i], B.own[j]), ('depth less recorder, distance, bearing', A.d[i], B.d[j])):
        x, y = x - x.mean(), y - y.mean(); S = days(day, [x * y, x * x, y * y, np.ones(len(x))]); print(f'    {t:40s}', say(interval(S, lambda q: (q[..., 0] / np.sqrt(q[..., 1] * q[..., 2]))[None] if q.ndim > 1 else q[0] / np.sqrt(q[1] * q[2]))))


def worlds(name, W, n=200):
    bend = test(W)[0][0][3]; rng = np.random.default_rng(1); print(f'{name}: spread of the bend by our echoes {bend:.2f}')
    for real in (False, True):
        got = []
        for _ in range(n):
            z = W.z.copy()
            if not real:
                for d in dict.fromkeys(W.dep): k = np.flatnonzero(W.dep == d); z[k] = rng.permutation(z[k])
            b = np.full(len(z), .75)
            for key, part in ((W.day, .45), (np.char.add(W.dep, W.file), .55)): u, k = np.unique(key, return_inverse=True); b = b + rng.normal(0, bend * part ** .5, len(u))[k]
            b = np.clip(b, 0, 3); low, high = rng.normal(0, .7, (2, len(z))); r, d, m = np.full((3, len(z)), np.nan)
            for s in dict.fromkeys(W.site): k = W.site == s; r[k], d[k], m[k] = heard(s, b[k], z[k], W.r[k], low[k], high[k])
            g = np.isfinite(d) & np.isfinite(m) & (abs(m) < 5) & (r < 4000) & (d > 150); new = np.cumsum(g) - 1; only = None if W.only is None else {(new[x], new[y]) for x, y in W.only if g[x] and g[y]}
            V = Whales(W.dep[g], W.file[g], d[g], r[g], W.a[g], m[g], only); o = test(V); got.append((*o[0][0], o[1], o[2]))
        v = np.median([q[:5] for q in got], 0); print(f"  {'each whale at its own depth' if real else 'depths of whales of other days'}: plain {v[0]:+.2f}, less the water {v[1]:+.2f} and {v[2]:+.2f}, bend {v[3]:.2f}, trace {v[4]:+.2f} | " + ', '.join(f'{t} {np.mean([q[5] == t for q in got]):.0%} (widened {np.mean([q[6] == t for q in got]):.0%})' for t in ('HOLDS', 'WEAKENED', 'THE WATER CAN DO IT')), flush=True)


if __name__ == '__main__':
    DO = sys.argv[1]
    if DO == 'tables':
        for n in ('escarpment', 'elsewhere'): tell(f'#3136, {n}', theirs(n))
    else:
        B, E = blake(), elsewhere(); files = set(B.file); T = theirs('escarpment', lambda r: r['deployment'] == 'ble705' and r['file'] in files); print(f'whales: B {len(B.z)}, E {len(E.z)}, T {len(T.z)}')
        if DO == 'same': same_errors('Blake Escarpment', B, T); same_errors('Savannah Deep and Wilmington', *[None] * 0, E, theirs('elsewhere')) if len(sys.argv) > 2 else None
        if DO == 'worlds': worlds('Blake Escarpment', B); worlds('Savannah Deep and Wilmington', E)
        if DO == 'score':
            tell('B, ours at Blake Escarpment, planned', B); tell('E, ours at Savannah Deep and Wilmington, planned', E); print('--- no vote'); tell('T, #3136 in the recordings of B', T); tell('B, nights', blake(True)); tell('B, nearer than 2 km', B, B.r < 2000); tell('E, nearer than 2 km', E, E.r < 2000); tell('E without wil532', elsewhere(('wil532',)))
