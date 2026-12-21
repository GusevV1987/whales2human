"""Independent recount, retrospective challenges and the seven proposed D2 links."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal as D
from functools import lru_cache
from itertools import combinations, accumulate
from pathlib import Path
from statistics import mean, median

from scipy.io import loadmat


class Clock(tuple):
    """Three forecast helpers, plus the separate #539 ceiling speed."""



def read_sources(root):
    pins = Path(__file__).with_name("inputs.sha256").read_bytes()
    assert hashlib.sha256(pins).hexdigest()=="1384bb4d09bb7976503eef8d183111ecad2e44d9f5d0e34c764572303d8ecc9e"
    paths={}
    with (root/"tagclock/tag-list.tsv").open() as f:
        approved={tuple(r) for r in csv.reader(f,delimiter="\t")}
    for record in pins.decode().splitlines():
        h,s=record.split()
        if s.startswith("S06/"):
            path=root/"tagclock/tags"/s[4:]
            assert (path.name,str(path.stat().st_size),h) in approved and path.name.endswith("prh10.mat")
            paths["sw"+path.name[5:9]]=path
        else:
            path=root/"data"/s
        with path.open("rb") as f:
            assert hashlib.file_digest(f,"sha256").hexdigest()==h
    return paths


def csv_rows(name):
    with name.open(encoding="utf-8-sig",newline="") as f:
        yield from csv.DictReader(f)


def tag(r):
    return r["REC"][:6]


def onset(r):
    return D(r["TsTo"])


def number(r):
    return int(r["nClicks"])


def gaps(r):
    return tuple(D(r["ICI"+str(i)]) for i in range(1,number(r)))


def regular(r):
    g=gaps(r)[:4]
    return len(g)==4 and min(g)*5>=sum(g) and max(g)*10<=sum(g)*3


def own(r):
    return r["Whale"]=="1"


def calendar(path):
    return datetime.strptime(path.name[2:8],"%y_%j").date()


def d2(rows,paths,root,detail):
    # Relax all movement restrictions and carrier vetoes, comparing every mark.
    ws=[j for j,r in rows.items() if own(r) and tag(r) in paths]
    links=[]
    for i,a in rows.items():
        if own(a) or number(a)<5 or tag(a) not in paths:
            continue
        if not any(rows[j]["REC"]==a["REC"] and number(rows[j])>=5 and
                   abs(onset(rows[j])-onset(a))<=60 for j in ws):
            continue
        for j in ws:
            b=rows[j]
            if tag(a)!=tag(b) and tag(a)[:4]==tag(b)[:4] and abs(onset(a)-onset(b))<D(".2"):
                links.append((i,j))
    def day(i):
        return calendar(paths[tag(rows[i])])
    print("D2 timing coincidences, unique incoming, same day, different year",
          len(links),len(set(i for i,j in links)),sum(day(i)==day(j) for i,j in links),
          sum(day(i).year!=day(j).year for i,j in links))
    assert len(links)==7 and all(day(i)!=day(j) for i,j in links)
    dates=defaultdict(set)
    for r in csv_rows(root/"data/S01/DominicaCodas.csv"):
        dates[r["codaNUM2018"]].add(r["Date"].replace("/","-"))
    extra=list(csv_rows(root/"data/S88A/dswp-2014-2016-retagged-maor-2025.csv"))
    counts=Counter()
    for i in {k for pair in links for k in pair}:
        r=rows[i]
        opts=[x for x in extra if x["REC"]==r["REC"] and
              round(float(onset(x)),3)==round(float(onset(r)),3) and number(x)==number(r)]
        if len(opts)==1:
            counts["strict"]+=1
        else:
            counts["gaps"]+=1
            opts=[x for x in extra if tag(x)==tag(r) and number(x)==number(r) and
                  onset(x)==onset(r) and gaps(x)==gaps(r)]
        assert len(opts)==1 and dates[opts[0]["codaNUM2018"]]=={day(i).strftime("%d-%m-%Y")}
    print("D2 date paths",dict(counts))
    if detail:
        print("private D2 closest elapsed seconds, day separation and counts",
          min((abs(onset(rows[i])-onset(rows[j])), abs((day(i)-day(j)).days),
               number(rows[i]),number(rows[j])) for i,j in links))
    return links


def scalar(p,offset):
    @lru_cache(maxsize=100000)
    def z(k):
        if k<4 or k>=len(p):
            return None
        s=p[k-4:k+1].tolist()
        return median(s) if all(-float("inf")<v<float("inf") for v in s) else None

    def speed(k,d=50):
        """Five-second rate at sample k when d=50. Level motion and the delayed forecast."""
        x,y=z(k),z(k-d)
        if x is not None and y is not None:
            return (x-y)*10/d
        return None

    def speed539(k):
        """#539 descent speed from k-60 to k-10. Ceiling wearer gate only."""
        x,y=z(k-10),z(k-60)
        if x is not None and y is not None:
            return (x-y)/5
        return None

    def idx(t):
        return int(((t-offset)*10).to_integral_value(rounding="ROUND_FLOOR"))

    def original(t):
        return round(float(t-offset)*10)
    clock=Clock((speed,idx,original))
    clock.speed539=speed539
    return clock


def measurement(calls,clock):
    v,idx,original=clock
    gate=clock.speed539
    near=defaultdict(list)
    for w,r in calls.items():
        if not own(r) or number(r)<5:
            continue
        k=original(onset(r))
        if k<64 or gate(k) is None or gate(k)<.5:
            continue
        for i,s in calls.items():
            if (s["REC"]==r["REC"] and not own(s) and regular(s)
                and abs(onset(s)-onset(r))<=60):
                near[i].append((w,k))
    flags=defaultdict(set)
    for i,candidates in near.items():
        start=onset(calls[i])
        fifth=start+sum(gaps(calls[i])[:4])
        # First eligible sample after the fifth is floor(t5 * fs) + 1.
        a,b=v(idx(start)),v(idx(fifth))
        level=all(m is None or abs(m)<.3 for m in (a,b))
        relaxed=b is None or b<.5
        for w,k in candidates:
            flags["near"].add(i)
            if start<onset(calls[w]):
                flags["later"].add(i)
            for key,lead in (("onset",fifth<onset(calls[w])),("full",k>idx(fifth)+64)):
                if lead:
                    flags[key].add(i)
                    if level:
                        flags[key+"_level"].add(i)
                    if relaxed:
                        flags[key+"_loose"].add(i)
    return flags


def recount(calls,clock,p,early_stop,strict=False):
    v,idx,_=clock
    streams={i:tuple(accumulate((onset(r),)+gaps(r))) for i,r in calls.items()}
    valid={i:s[:5] for i,s in streams.items() if len(s)>=5 and all(a<b for a,b in zip(s,s[1:5]))}
    own_ids=[i for i in streams if own(calls[i])]
    opportunities={}
    rejects={}
    def classify(i):
        a,_,_,_,b=valid[i]
        owner=[j for j in own_ids if j in valid and calls[j]["REC"]==calls[i]["REC"]
               and valid[j][-1]<a and valid[j][0]>=a-60]
        if not owner:
            return "no_prior"
        close=any(a-3<=streams[j][0]<=b for j in own_ids)
        if close and strict:
            return "close"
        for j,s in streams.items():
            if j==i or s[0]>b or s[-1]<a-D(".002"):
                continue
            if any(abs(m-n)<=D(".002") for n in s if n<=b for m in valid[i]):
                return "conflict"
        for j,s in valid.items():
            if j!=i and abs(a-s[0])<=1 and s[4]<=b and all(abs(u-t)<D(".002")
                   for u,t in zip(gaps(calls[i])[:4],gaps(calls[j])[:4])):
                return "duplicate"
        ka,kb=idx(a),idx(b)
        if ka<104 or kb>=early_stop or not all(map(finite,p[ka-104:kb+1])):
            return "history"
        if (max(map(abs,[v(ka),v(kb),v(ka-50)]))>=.3 or
                v(ka,20)>=.3 or v(kb,20)>=.3):
            return "moving"
        j=max(owner,key=lambda j:(valid[j][0],-j))
        y=None
        if kb+200<early_stop and all(map(finite,p[kb+1:kb+201])):
            y=any(v(kb+h)>=.5 for h in (100,150,200))
        depth=median(p[kb-4:kb+1].tolist())
        lag=[j for j in valid if not own(calls[j]) and calls[j]["REC"]==calls[i]["REC"] and
             a-60<=valid[j][4]<=a-3]
        old=regular(calls[max(lag,key=lambda j:(valid[j][4],-j))]) if lag else None
        opportunities[i]=(b,y,regular(calls[i]),depth,v(kb),a-onset(calls[j]),b-a,old)
        return "eligible"
    def finite(x):
        return -float("inf")<x<float("inf")
    for i in valid:
        if not own(calls[i]):
            rejects[i]=classify(i)
    pool=sorted(opportunities,key=lambda i:(opportunities[i][0],i))
    pairs=[]
    for i,j in combinations(pool,2):
        a,b=opportunities[i],opportunities[j]
        if (a[1] is None or b[1] is None or a[2]==b[2] or
            any(calls[i][k]!=calls[j][k] for k in ("REC","Whale"))):
            continue
        if (20<b[0]-a[0]<=60 and abs(b[3]-a[3])<=3 and abs(b[4]-a[4])<=.15
            and abs(a[5]-b[5])<=10 and abs(a[6]-b[6])<=D(".25")):
            pairs.append((i,j))
    picked=[]
    while pool:
        i=pool[0]
        if opportunities[i][1] is not None:
            picked.append(i)
        cutoff=opportunities[i][0]+20
        pool=[j for j in pool if opportunities[j][0]>cutoff]
    return opportunities,picked,pairs,rejects


def main(root,detail,anchors):
    paths=read_sources(root)
    rows=dict(enumerate(csv_rows(root/"data/S01/sperm-whale-dialogues.csv"),2))
    links=d2(rows,paths,root,detail)
    d2speeds=defaultdict(dict)
    global_veto=defaultdict(set)
    for r in rows.values():
        if own(r):
            global_veto[round(float(onset(r)),1)].add(tag(r))
    flags=defaultdict(lambda:defaultdict(set))
    panels=defaultdict(list)
    release={"061b":26830,"078a":35600,"085a":34260,"090b":32485,"106a":30655,
             "106b":32175,"114b":23390,"119a":33470,"119b":31620}
    for t,path in sorted(paths.items()):
        group={i:r for i,r in rows.items() if tag(r)==t}
        p=loadmat(path,variable_names=["p"],squeeze_me=True)["p"].astype(float)
        p[0]=p[1]
        normal=D("7446.3355") if t=="sw133a" else D(0)
        for name,offset in [("raw",0),("corrected",normal),
                            ("091a+11.27",normal-D("11.27") if t=="sw091a" else normal),
                            ("091b-11.27",normal+D("11.27") if t=="sw091b" else normal)]:
            if offset==0 and name!="raw":
                cases=base
            else:
                cases=measurement(group,scalar(p,offset))
            if name=="raw":
                base=cases
            for k,ids in cases.items():
                flags[name][k].update(ids)
        clock0=scalar(p,0)
        speed,index,orig=clock0
        for i,j in links:
            if i in group:
                for r in group.values():
                    if (r["REC"]==group[i]["REC"] and own(r) and number(r)>=5 and
                        len(global_veto[round(float(onset(r)),1)])==1 and
                        abs(onset(r)-onset(group[i]))<=60):
                        v=speed(orig(onset(r)))
                        if v is not None and (v>=.5 or abs(v)<.3):
                            d2speeds[i]["A"]=v>=.5
                            break
            if j in group:
                d2speeds[i]["B"]=speed(orig(onset(rows[i])))>=.5
        day=calendar(path)
        same=sorted(x for x in paths if calendar(paths[x])==day)
        stop=min((release.get(t[2:],10**8)-30)*10,len(p))
        clock=scalar(p,normal)
        if t in (same[0],same[-1]):
            for strict in (False,True):
                if strict and (t!=same[-1] or t.startswith("sw091")):
                    continue
                opp,kept,pairs,rejected=recount(group,clock,p,stop,strict)
                for panel in ("primary","first","no_close","restore091"):
                    if (panel=="no_close")!=strict or t!=(same[0] if panel=="first" else same[-1]):
                        continue
                    if t.startswith("sw091") and panel!="restore091":
                        continue
                    panels[panel].append((day,opp,kept,pairs))
                chosen=flags["raw"]["full_level"].intersection(group)
                if chosen and not strict:
                    times=[]
                    ctr=Counter()
                    for i in chosen:
                        r=rows[i]
                        a,b=onset(r),onset(r)+sum(gaps(r)[:4])
                        times.append(b)
                        j=clock[1](b)
                        response=max(clock[0](j+k) for k in (100,150,200))>=.5
                        ctr["future_threshold"]+=int(response)
                        ctr[rejected[i]]+=1
                        ctr["kept"]+=int(i in kept)
                        ctr["lag_available"]+=int(i in opp and opp[i][-1] is not None)
                        ctr["lag_regular"]+=int(i in opp and opp[i][-1] is True)
                        ctr["prior_wearer_3s"]+=int(any(own(s) and a-3<=onset(s)<=b for s in group.values()))
                        ctr["collision"]+=int(any(abs(mark-other)<=D(".002") for mark in
                            list(accumulate((a,)+gaps(r)))[:5] for n,s in group.items() if n!=i
                            and onset(s)<=b for other in accumulate((onset(s),)+gaps(s)) if other<=b))
                        if anchors:
                            ctr["F02_near"]+=int(any(q in group and group[q]["REC"]==r["REC"] and
                                abs(onset(group[q])-a)<=60 for q in anchors))
                        if detail:
                            print("private possible",i,rejected[i],i in kept,response,opp.get(i),
                                  clock[0](clock[1](a)),clock[0](j),
                                  [clock[0](j+k) for k in (100,150,200)])
                    print("possible cluster",day,len(chosen),"excerpts",len({rows[i]["REC"] for i in chosen}),
                          "span under 20 s",max(times)-min(times)<20,dict(ctr))
        del p,clock,speed,index,orig
    assert all(set(s)=={"A","B"} and s["A"]!=s["B"] for s in d2speeds.values())
    print("D2 speed only, A descending and regular, count",dict(Counter(
        (s["A"],regular(rows[i])) for i,s in d2speeds.items())))
    for name,study in flags.items():
        print(name,"stage / count / dates")
        for key in ("near","later","full","full_level","onset","onset_level","full_loose","onset_loose"):
            print(key,len(study[key]),len({calendar(paths[tag(rows[i])]) for i in study[key]}))
        if detail:
            print("private bound",name,sorted(study["full_level"]))
    summary=flags["raw"]
    assert [len(summary[k]) for k in ("near","later","full","full_level")]==[146,101,84,4]
    assert len(summary["full_loose"])==6 and len(summary["onset_loose"])==6
    for panel,records in panels.items():
        full=[o[i] for _,o,k,_ in records for i in o if o[i][1] is not None]
        issued=[o[i] for _,o,k,_ in records for i in k]
        def stats(data):
            return (len(data),sum(x[2] for x in data),sum(x[1] for x in data),sum(x[1] and x[2] for x in data))
        print(panel,"n/reg/events/reg_events before and after",stats(full),stats(issued),
              "pairs",sum(len(p) for _,_,_,p in records),"lag",sum(x[-1] is not None for x in issued))
        if panel=="primary":
            assert stats(issued)==(84,7,0,0)
            assert sum(len(p) for _,_,_,p in records)==7
            # With no events, (0+0.5)/11=1/22 and double odds gives 2/23.
            print("independent Brier",1/484,mean(mean((2/23 if o[i][2] else 1/22)**2
                for i in k) for _,o,k,_ in records if k))
        if panel=="first":
            assert stats(issued)==(109,8,1,0)
        if detail:
            for d,o,k,pairs in records:
                print("private picked",panel,d,sorted(k),sorted(pairs))
                print("private events",panel,d,sorted(i for i in o if o[i][1]))
    print("Independent checks completed")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("root",type=Path)
    parser.add_argument("--details",action="store_true")
    parser.add_argument("--references",type=Path,help="Optional local S01 F02 row numbers")
    args=parser.parse_args()
    ids=set(map(int,args.references.read_text().split())) if args.references else set()
    main(args.root,args.details,ids)
