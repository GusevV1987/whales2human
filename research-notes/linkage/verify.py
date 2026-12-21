"""Independent float-time check of the May alignment. See REPORT.md.
Only the publicly credited S04 worksheets and xlrd 2.0.2 are needed.
"""
import sys
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
import json
import xlrd

if not __debug__:
    raise SystemExit("assertions required")
eps = 1e-9
tol = .002 + eps
files = [p for d in sys.argv[1:] for p in Path(d).glob("sw140[ab]_Coda_*.xls")]
assert len(files) == 21 and all(not p.is_symlink() and p.stat().st_size < 100000 for p in files)
data = {p.name:p.read_bytes() for p in files}
manifest = sorted((name,hashlib.sha256(b).hexdigest()) for name,b in data.items())
digest = hashlib.sha256("".join(f"{v}  {k}\n" for k,v in manifest).encode()).hexdigest()
assert digest == "8ef810577a9b998ba916342ca82635869a59a00d8d946768c404ca60b3edd3ca"
T, F, series = {}, {}, {}
for name in sorted(data):
    sh = xlrd.open_workbook(file_contents=data[name]).sheet_by_index(0)
    sequence = []
    for row in range(1,sh.nrows):
        n = int(sh.cell_value(row,0))
        t = sh.row_values(row,4,4+n)
        T[name,row] = t
        F[name,row] = sh.cell_value(row,1)
        sequence.extend(t)
    series[name] = sorted(sequence)
assert sum(map(len,series.values()))==3986 and all(len(set(t))==len(t) for t in series.values())


def gap_ok(x,y):
    # Change in offset at each click position, calculated without timestamp rounding.
    lag = [b-a for a,b in zip(x,y)]
    return all(abs(m-n)<=tol for m,n in zip(lag,lag[1:]))


def seven(k):
    return k[0].startswith("sw140a") or k[0].split("_")[-1] in ("19.xls","21.xls","26.xls")


def retrospective():
    a = [k for k in T if k[0].startswith("sw140a")]
    b = [k for k in T if k[0].startswith("sw140b")]
    assert len(a)*len(b)<60000
    edges = [(i,j) for i in a for j in b if len(T[i])==len(T[j])>=4 and gap_ok(T[i],T[j])]
    def kept(es):
        degree = Counter(k for e in es for k in e)
        pairs = [(i,j) for i,j in es if degree[i]==1 and degree[j]==1]
        for i,j in pairs:
            shifts = [T[y][0]-T[x][0] for x,y in pairs if x[0]==i[0] and y[0]==j[0] and i!=x]
            assert len(shifts)>=3 and abs(median(shifts)-(T[j][0]-T[i][0]))<=.015+eps
        return dict(pairs)
    small = kept([(x,y) for x,y in edges if seven(y)])
    allfiles = kept(edges)
    assert (len(edges),len(small),len(allfiles))==(25,22,19)
    # A disputed focal switch must have a linked, immediately preceding opposite role.
    def prev(k):
        earlier = [i for i in T if i[0]==k[0] and T[i][0]<T[k][0]]
        return max(earlier,key=lambda i:T[i][0]) if earlier else None
    cases = {}
    for x in small.keys()-allfiles.keys():
        y = small[x]
        i,j = prev(x),prev(y)
        if i not in small or small[i]!=j or {F[x],F[y]}!={0,1}:
            continue
        if (F[i],F[j])!=(F[y],F[x]):
            continue
        if all(T[p][-1]<T[q][0]<=T[p][0]+8 for p,q in ((i,x),(j,y))):
            k,l = (x,y) if F[x] else (y,x)
            cases[k] = l
    assert len(cases)==2
    return cases


def build(grouped):
    local, remote = [], []
    for f,t in series.items():
        seq = ([a[:4] for k,a in T.items() if k[0]==f and len(a)>=4] if grouped else
               [t[i:i+4] for i in range(len(t)-3)])
        bucket = local if f.startswith("sw140a") else remote
        bucket.extend((a[1]-a[0],f,a) for a in seq)
    remote.sort()
    g = [a for a,_,_ in remote]
    raw = defaultdict(list)
    checks = 0
    for d,f,x in local:
        for _,h,y in remote[bisect_left(g,d-tol):bisect_right(g,d+tol)]:
            checks += 1
            assert checks<=500000
            if gap_ok(x,y):
                raw[f,h].append((x,y))
                raw[h,f].append((y,x))
    assert sum(map(len,raw.values()))==(60 if grouped else 176)
    return raw


def forecast(index,f,t,E,strict):
    windows = []
    for (i,j),aligned in index.items():
        if i!=f:
            continue
        history = [(p,q) for p,q in aligned if p[-1]<t]
        assert len(history)<100
        for early,other in history:
            for late,end in history:
                if late[0]<=early[-1] or end[0]<=other[-1]:
                    continue
                d1,d2 = other[0]-early[0],end[0]-late[0]
                low,high = max(d1,d2)-E,min(d1,d2)+E
                if low<=high+eps and end[-1]<t+low-(E if strict else 0)-eps:
                    windows.append((j,t+low-E,t+high+E,t+low))
    if not windows:
        return None
    j = windows[0][0]
    assert all(q==j for q,_,_,_ in windows)
    # Verify a connected union; never bridge a hole.
    first, right = min(w[1] for w in windows),min(w[1] for w in windows)
    for _,lo,hi,_ in sorted(windows):
        assert lo<=right+eps
        right = max(right,hi)
    return j,first,right,min(w[3] for w in windows)


def check(index,E,strict,cases):
    issued = late = single = any250 = later = decision = 0
    margin = []
    individual = defaultdict(list)
    for k,t in T.items():
        p = forecast(index,k[0],t[0],E,strict)
        if not p:
            continue
        issued+=1
        j,lo,hi,earliest = p
        remaining = earliest+(t[1]-t[0])+.002-hi
        if remaining<=eps:
            late+=1
            continue
        seq = series[j]
        def marks(d):
            return seq[bisect_left(seq,lo+d-eps):bisect_right(seq,hi+d+eps)]
        single += len(marks(0))==1
        any250 += bool(marks(.25))
        if k in cases:
            dest = cases[k]
            assert dest[0]==j and marks(0)==[T[dest][0]]
            margin.append(remaining*1000)
            decision+=1
            if len(marks(.25))==1 and marks(.25)[0] in T[dest][1:]:
                later+=1
            for d in (-1,0,.25,1):
                individual[str(d)].append(len(marks(d)))
    assert decision==2
    return dict(projected=issued,late=late,single=single,any_plus250=any250,
                cases=decision,min_margin_ms=round(min(margin),5),
                plus250_later_same_call=later,
                both_single_at_shift={d:int(sum(n==1 for n in counts)) for d,counts in individual.items()})


def run():
    cases = retrospective()
    results = {}
    for label in ("grouped","adjacent","strict"):
        idx = build(label=="grouped")
        results[label] = {ms:check(idx,ms/1000,label=="strict",cases) for ms in (2,15,30)}
    print(json.dumps(results,indent=2))


if __name__ == "__main__":
    run()
