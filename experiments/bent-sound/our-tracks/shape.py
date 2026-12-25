"""AFTER THE SCORE, not planned, after a reader's objection to offset.py: is the free start in the usual bend a real error of the angles? Table escarpment.csv of #3136."""
import numpy as np, bentown as b
left = lambda y, A: y - A @ np.linalg.lstsq(A, y, rcond=None)[0]
X = b.theirs('escarpment'); names = list(dict.fromkeys(X.dep)); D = np.column_stack([(X.dep == d) * 1. for d in names]); h = X.h
print('middle echo error of whales nearer than 1 km, degrees: ' + ', '.join(f'{d} {np.median(X.m[(X.dep == d) & (X.r < 1000)]):+.2f} ({((X.dep == d) & (X.r < 1000)).sum()} whales)' for d in names))
print('mean echo error by h, what one unit of bend does to the echo: ' + ', '.join(f'{lo} to {hi} deg {X.m[(h >= lo) & (h < hi)].mean():+.2f} ({((h >= lo) & (h < hi)).sum()})' for lo, hi in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 6))))
for name, A in (('line through zero, as planned', h[:, None]), ('line with a free start for each recorder', np.column_stack([h, D])), ('curve through zero, no free start', np.column_stack([h, h * h])), ('curve with a free start for each recorder', np.column_stack([h, h * h, D]))):
    c = np.linalg.lstsq(A, X.m, rcond=None)[0]; X.e = left(X.m - A @ c, X.terms(np.ones(len(h), bool))); o, word, wide, *_ = b.test(X)
    print(f'{name}: ' + ('starts ' + ' '.join(f'{x:+.1f}' for x in c[-4:]) + ' deg; ' if len(c) > 2 else '') + f'one depth, the other error {b.say(b.alike(X, X.d, X.e / X.e.std()))}; trace {b.say(o, 4)}; {word}, widened {wide}')
