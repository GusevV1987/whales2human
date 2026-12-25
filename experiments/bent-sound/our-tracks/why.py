"""Why does the trace at the other two places differ from #3136 by 0.1? Far whales, near the edge where the model water has no direct sound."""
import numpy as np, bentown as b
W=b.theirs('elsewhere')
for site in ('sav','wil'):
    k=W.site==site; bad=W.h[k]==0; print(site,k.sum(),'whales, without a direct sound at a quarter unit of bend:',int(bad.sum()),'nearest of them',W.r[k][bad].min() if bad.any() else '-')
print('rows: plain, less the water as the depths show it, less the water by the rays, bend, trace')
print('#3136, nearer than 2 km, elsewhere: +0.47 +0.43 +0.45 +0.57 +1.40'); print('ours                             :',np.round(b.test(W,W.r<2000)[0][0],3))
X=b.theirs('escarpment'); print('#3136, nearer than 2 km, escarpment: +0.62 +0.62 +0.62 +0.36 -1.80'); print('ours                              :',np.round(b.test(X,X.r<2000)[0][0],3))
for d,r in (('sav509','+0.46 +0.45 +0.39 +0.62 -0.30'),('wil379','+0.86 +0.84 +0.77 +0.57 -0.47'),('wil504','+0.54 +0.50 +0.42 +0.89 -0.54'),('wil532','+0.08 +0.07 +0.05 +0.40 +0.54')): print(d,'#3136',r,'| ours',np.round(b.test(W,W.dep==d)[0][0],2))
for far in (3500,3000,2750): print('whales nearer than',far,'m, ours',np.round(b.test(W,W.r<far)[0][0],3))
