#!/usr/bin/env python3
"""Independent reading and sweep for the May timing audit. No audio or third-party code.
All sheets are checked against the S04 manifest before xlrd parses them.
Only small aggregate counts go to stdout unless --private is explicitly set.
"""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import pairwise
import json
import sys
from pathlib import Path
import xlrd

M = 10**6
LIMIT = 2*M
DECOYS = [-1000,-250,-200,-150,-100,0,100,150,200,250,1000]
PIN = "8ef810577a9b998ba916342ca82635869a59a00d8d946768c404ca60b3edd3ca"


def read(dirs):
    paths = [x for d in dirs for x in d.glob("sw140[ab]_Coda_*.xls")]
    assert len(paths) == 21
    blobs = {p.name:p.read_bytes() for p in paths if p.stat().st_size < 100000 and not p.is_symlink()}
    check = sha256()
    for name in sorted(blobs):
        check.update((sha256(blobs[name]).hexdigest()+"  "+name+"\n").encode())
    assert check.hexdigest() == PIN
    streams = {}
    calls = {}
    for f, data in sorted(blobs.items()):
        sh = xlrd.open_workbook(file_contents=data).sheets()[0]
        all_marks = []
        for i in range(1,sh.nrows):
            clicks = tuple(round(sh.cell_value(i,j)*10**9)
                           for j in range(4,sh.ncols) if sh.cell_type(i,j)==xlrd.XL_CELL_NUMBER)
            assert len(clicks)==sh.cell_value(i,0)
            calls[f,i+1] = clicks
            all_marks.extend(clicks)
        streams[f] = sorted(set(all_marks))
    assert len(calls) == 675 and sum(map(len,calls.values())) == 3986
    return streams, calls


def windows(streams):
    return {f:[tuple(ts[k:k+4]) for k in range(len(ts)-3)] for f,ts in streams.items()}


def annotated(calls):
    source = defaultdict(list)
    for (f,_),t in calls.items():
        if len(t)>=4:
            source[f].append(t[:4])
    return source


def anchors(source):
    """Different matcher: floor bins on first gap and compare three differences."""
    table = defaultdict(list)
    for f, seq in source.items():
        if f.startswith("sw140b"):
            for t in seq:
                table[(t[1]-t[0])//LIMIT].append((f,t))
    groups = defaultdict(list)
    checked = 0
    for f, seq in source.items():
        if f.startswith("sw140a"):
            for t in seq:
                group = (t[1]-t[0])//LIMIT
                for j in range(group-1,group+2):
                    for g,u in table[j]:
                        checked += 1
                        assert checked <= 500_000
                        if all(abs((b-a)-(d-c))<=LIMIT for (a,b),(c,d) in zip(pairwise(t),pairwise(u))):
                            groups[f,g].append((t[0],t[3],u[0],u[3]))
    return groups, checked


def prepare(groups, E, strict):
    """Enumerate offsets once, indexed by the first instant they may be used.
    A pair cannot become available before both its last marks are in the past.
    The strict variant finishes before even the earliest projected remote start.
    """
    by_stream = defaultdict(list)
    n = 0
    for (f,g), group in groups.items():
        pairs = sorted(group)
        for j,(u, u4, v, v4) in enumerate(pairs):
            for x,x4,y,y4 in pairs[:j]:
                n += 1
                assert n <= 250_000
                if x4 >= u or y4 >= v:
                    continue
                a = y - x
                b = v - u
                if abs(a-b) > 2*E:
                    continue
                for p,q,end,other,d1,d2 in ((f,g,u4,v4,a,b),(g,f,v4,u4,-a,-b)):
                    left = max(d1,d2)-2*E
                    right = min(d1,d2)+2*E
                    # Earliest simultaneous B1 offset is left+E. Earliest projected
                    # B1 mark offset (including target uncertainty) is left.
                    threshold = max(end,other-left-(0 if strict else E))
                    by_stream[p].append((threshold,q,left,right))
    return {f:sorted(v) for f,v in by_stream.items()},n


def sweep(by_stream, streams):
    """Emit an interval at every local mark. No reference labels or target gaps."""
    result = {}
    for f, seq in streams.items():
        queue = by_stream.get(f,[])
        j = 0
        active = []
        for t in seq:
            while j < len(queue) and queue[j][0] < t:
                _,q,a,b = queue[j]
                active.append((q,a,b))
                j += 1
            result[f,t] = tuple(active)
    return result


def summarize(pred):
    if not pred:
        return "no_history", None
    if len({q for q,_,_ in pred})>1:
        return "multiple_sheets", None
    q,_,_ = pred[0]
    it = iter(sorted((lo,hi) for _,lo,hi in pred))
    a,b = next(it)
    for c,d in it:
        if c>b:
            return "multiple_intervals", None
        b = max(b,d)
    return "one_interval",(q,a,b)


def gated(pred,t,E):
    # Check deadline only after time windows are frozen.
    state, proj = summarize(pred)
    if state == "one_interval" and any(b-a-E >= t[1]-t[0]+LIMIT for _,a,b in pred):
        return "late",None
    return state,proj


def hits(proj, t, series, delta=0):
    if proj is None:
        return []
    f, left, right = proj
    seq = series[f]
    return seq[bisect_left(seq,t+left+delta):bisect_right(seq,t+right+delta)]


def mark_survey(pred, streams):
    """No nominal decision time is assumed when B2 is undefined."""
    count = Counter()
    for (f,t), p in pred.items():
        s, q = summarize(p)
        count["triggers"] += 1
        count[s] += 1
        if q:
            n = len(hits(q,t,streams))
            count["single_mark" if n == 1 else "multiple_marks" if n else "empty"] += 1
    return dict(count)


def call_survey(pred, calls, streams, E):
    count = defaultdict(Counter)
    controls = Counter()
    saved = {}
    for key,t in calls.items():
        f,i = key
        c = count[f[5]]
        c["views"] += 1
        s,q = gated(pred[f,t[0]],t,E)
        c[s] += 1
        if q:
            n = len(hits(q,t[0],streams))
            c["single_mark" if n == 1 else "multiple_marks" if n else "empty"] += 1
            for ms in DECOYS:
                controls[ms] += bool(hits(q,t[0],streams,ms*M))
        saved[key] = q
    return {"views":dict(count),
            "any_mark_at_shift_ms":{str(ms):controls[ms] for ms in DECOYS}}, saved


def verify_views(pred, calls, E, locators):
    start_index = defaultdict(list)
    for k,t in calls.items():
        start_index[k[0]].append((t[0],list(k)))
    assert len(locators)==len(calls)
    for key,state,verdict,matching,n in locators:
        t = calls[tuple(key)]
        candidates = pred[key[0],t[0]]
        s,q = gated(candidates,t,E)
        assert s == state
        if q:
            other,lo,hi = q
            observed = sorted(k for mark,k in start_index[other] if lo <= mark-t[0] <= hi)
            assert matching == observed
            assert verdict == ("one_start" if len(observed)==1 else "no_marked_start" if not observed else "multiple_starts")
            assert n==1
        else:
            assert s=="no_history" and n==0 and not matching and verdict=="abstain"


def erase_future(streams,calls,k,j):
    masked = dict(streams)
    for key in (k,j):
        ts = streams[key[0]]
        masked[key[0]] = ts[:bisect_left(ts,calls[key][0])]
    return masked


def erase_roles(streams,calls,trials):
    excluded = defaultdict(set)
    for trial in trials:
        for field in ("target","partner","cue","partner_cue"):
            k = tuple(trial[field])
            excluded[k[0]].update(calls[k])
    return {f:sorted(set(ts)-excluded[f]) for f,ts in streams.items()}


def predict_again(streams,k,t,E,strict):
    g,_ = anchors(windows(streams))
    ready,_ = prepare(g,E,strict)
    return sweep(ready,{k[0]:[t]})[k[0],t]


def outcomes(calls,streams,predictions,trial,E,strict,extra):
    k,j = tuple(trial["target"]),tuple(trial["partner"])
    t,u = calls[k],calls[j]
    pred = predictions[k[0],t[0]]
    s,q = gated(pred,t,E)
    observed = hits(q,t[0],streams)
    match = observed==[u[0]] and q[0]==j[0]
    out = {"state":s,"support_pairs":len(pred),"only_reference":match,
           "number_of_marks":len(observed),"width_ms":round((q[2]-q[1])/M,5) if q else None,
           "marks_by_shift_ms":[len(hits(q,t[0],streams,m*M)) for m in DECOYS],
           "plus_own_gap":len(hits(q,t[0],streams,t[1]-t[0])),
           "minus_own_gap":len(hits(q,t[0],streams,t[0]-t[1]))}
    if extra:
        masked = predict_again(erase_future(streams,calls,k,j),k,t[0],E,strict)
        out["same_all_support_when_truncated"] = sorted(masked)==sorted(pred)
        out["same_prediction_when_truncated"] = gated(masked,t,E)==(s,q)
        clear = predict_again(extra,k,t[0],E,strict)
        _,r = gated(clear,t,E)
        out["pairs_without_both_trials"] = len(clear)
        out["still_only_reference_without_both_trials"] = bool(r and r[0]==j[0] and hits(r,t[0],streams)==[u[0]])
        copy = dict(erase_future(streams,calls,k,j))
        copy[j[0]+"_decoy"] = [time+10**12 for time in copy[j[0]]]
        cloned = predict_again(copy,k,t[0],E,strict)
        out["copy_status"] = gated(cloned,t,E)[0]
    return out

def main():
    if not __debug__:
        raise SystemExit("assertions required")
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs",type=Path,nargs="+")
    ap.add_argument("--private",action="store_true")
    args = ap.parse_args()
    streams,calls = read(args.dirs)
    audit = json.load(sys.stdin)
    data = {"shifts_ms":DECOYS,"distinct_marks":sum(map(len,streams.values()))}
    ledger = {}
    for label, source, strict in (("original",annotated(calls),False),
                                  ("ungrouped",windows(streams),False),
                                  ("ungrouped_strict",windows(streams),True)):
        g,n = anchors(source)
        counts = {"compared":n,"matched":sum(map(len,g.values()))}
        for ms in (2,15,30):
            E = ms*M
            tables,m = prepare(g,E,strict)
            predictions = sweep(tables,streams)
            counts["pair_proposals"] = m
            by_call,log = call_survey(predictions,calls,streams,E)
            # Only here identify retrospective audit cases. No future supplied to sweep.
            records = audit[str(ms)]
            if label=="original":
                verify_views(predictions,calls,E,records["views"])
            trials = records["trials"]
            extra = None if label=="original" else erase_roles(streams,calls,trials)
            tests = [outcomes(calls,streams,predictions,r,E,strict,extra) for r in trials]
            part = {"trials":tests,"survey":by_call}
            if label!="original":
                part["all_local_marks"] = mark_survey(predictions,streams)
            counts[str(ms)] = part
            ledger[label+str(ms)] = [[k,q[0] if q else None,len(hits(q,calls[k][0],streams))]
                                      for k,q in log.items()]
        data[label] = counts
    data["rechecked_original_view_decisions"] = len(calls)*3
    print(json.dumps(ledger if args.private else data, indent=2))


if __name__=="__main__":
    main()
