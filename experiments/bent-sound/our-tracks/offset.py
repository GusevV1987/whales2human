"""AFTER THE SCORE, not planned. Where does the wrong sign at Blake Escarpment come from? The planned program of #3136 takes the usual bend off the echo errors with one factor and no constant: error = b * h.
If the errors do not lie on such a line, b comes out wrong and part of the bend stays in, larger for deep whales. Here: error = constant of the recorder + b * h. The constant is where the line starts, not a measured error of the angles, see shape.py."""
import numpy as np, bentown as b
left = lambda y, A: y - A @ np.linalg.lstsq(A, y, rcond=None)[0]
def rest(W):
    """echo error less the usual bend, in the spread of its site, as `raw` in bentown.py and as in bent.py"""
    v = W.e.copy()
    for s in dict.fromkeys(W.site): v[W.site == s] /= v[W.site == s].std()
    return v
def usual(W, offset):
    """echo error less the usual bend; the factor b of every site"""
    out = {}
    for s in dict.fromkeys(W.site):
        k = W.site == s; h = W.h[k]; D = np.column_stack([(W.dep[k] == d) * 1. for d in dict.fromkeys(W.dep[k])])
        if offset: q = np.linalg.lstsq(np.column_stack([h, D]), W.m[k], rcond=None)[0]; f, c = q[0], q[1:]
        else: f, c = (W.m[k] @ h) / (h @ h), np.zeros(D.shape[1])
        W.e[k] = left(W.m[k] - f * h, W.terms(k)); out[s] = f, c
    return out
def show(name, W):
    print(name)
    for off in (False, True):
        u = usual(W, off); o, word, wide, n, nd = b.test(W); m = b.alike(W, W.d, rest(W))
        print(f"  usual bend {'with a constant' if off else 'as planned     '}: " + '; '.join(f'{s} {f:+.2f}' + (', constants ' + ' '.join(f'{x:+.1f}' for x in c) + ' deg' if off else '') for s, (f, c) in u.items()))
        print(f'     trace {b.say(o, 4)}\n     less the water: as the depths show it {b.say(o, 1)}\n                     by the rays           {b.say(o, 2)}\n     spread of the bend {b.say(o, 3)} -> {word}; widened {wide}\n     one depth, the other error {b.say(m)}')
def draws(W, reps=1000):
    """usual bend with a constant, 95% by days"""
    u, k = np.unique(W.day, return_inverse=True); rng = np.random.default_rng(0); D = np.column_stack([W.h, *[(W.dep == d) * 1. for d in dict.fromkeys(W.dep)]]); v = []
    P = [(D[k == q].T @ D[k == q], D[k == q].T @ W.m[k == q]) for q in range(len(u))]; A, B = np.array([p[0] for p in P]), np.array([p[1] for p in P])
    for _ in range(reps): q = rng.integers(len(u), size=len(u)); v.append(np.linalg.lstsq(A[q].sum(0), B[q].sum(0), rcond=None)[0][0])
    return np.percentile(v, [2.5, 97.5])
B, X, E, Y = b.blake(), b.theirs('escarpment'), b.elsewhere(), b.theirs('elsewhere'); f = set(B.file); T = b.theirs('escarpment', lambda r: r['deployment'] == 'ble705' and r['file'] in f)
for n, W in (('ours, Blake Escarpment', B), ('#3136, Blake Escarpment, all four recorders', X), ('#3136, the recordings of ours', T), ('#3136, elsewhere', Y), ('ours, elsewhere', E)):
    show(n, W)
    if len(set(W.site)) == 1: print('     usual bend with a constant, 95%:', np.round(draws(W), 2))
print('made-up worlds, each whale at its own depth, 100: one depth, the other error, as in the planned program')
for n, W in (('ours, Blake Escarpment', B), ('#3136, Blake Escarpment', X)):
    b.Whales.ready(W); seen = b.alike(W, W.d, rest(W))[0][0]; spread = b.test(W)[0][0][3]
    for const in (0., b.np.median(W.m) - np.median(W.h) * .75):
        rng = np.random.default_rng(2); v, tr = [], []
        for _ in range(100):
            z = W.z; q = np.full(len(z), .75)
            for key, part in ((W.day, .45), (np.char.add(W.dep, W.file), .55)): u, k = np.unique(key, return_inverse=True); q = q + rng.normal(0, spread * part ** .5, len(u))[k]
            low, high = rng.normal(0, .7, (2, len(z))); r, d, m = b.heard('ble', np.clip(q, 0, 3), z, W.r, low, high + const); g = np.isfinite(d) & np.isfinite(m) & (abs(m) < 5) & (r < 4000) & (d > 150); new = np.cumsum(g) - 1; only = None if W.only is None else {(new[x], new[y]) for x, y in W.only if g[x] and g[y]}
            V = b.Whales(W.dep[g], W.file[g], d[g], r[g], W.a[g], m[g], only); v.append(b.alike(V, V.d, rest(V))[0][0]); tr.append(b.test(V)[0][0][4])
        print(f'  {n}: constant error {const:+.2f} deg: likeness {np.median(v):+.2f} (95% of worlds {np.percentile(v, 2.5):+.2f} to {np.percentile(v, 97.5):+.2f}), trace {np.median(tr):+.2f}; seen {seen:+.2f}', flush=True)
