"""Delayed pressure changes after regular prefixes. See PLAN.md. No fitting by score."""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import combinations, product
from math import dist
from pathlib import Path
from statistics import mean
import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

SEC = 10_000_000
STEP = SEC // 10
TOL = SEC // 500
PIN = "1384bb4d09bb7976503eef8d183111ecad2e44d9f5d0e34c764572303d8ecc9e"
# W02 stops as used by #2 (subtract 30 more seconds).
RELEASE = {"061b":26830, "078a":35600, "085a":34260, "090b":32485,
           "106a":30655, "106b":32175, "114b":23390, "119a":33470, "119b":31620}


def checked(root):
    pins = Path(__file__).with_name("inputs.sha256")
    assert hashlib.sha256(pins.read_bytes()).hexdigest() == PIN
    with (root/"tagclock/tag-list.tsv").open() as f:
        allow = {x["name"]:(int(x["size"]), x["sha256"]) for x in csv.DictReader(f, delimiter="\t")}
    sensors = {}
    for line in pins.read_text().splitlines():
        h, name = line.split()
        if name.startswith("S06/"):
            path = root/"tagclock/tags"/name[4:]
            assert path.name.endswith("prh10.mat") and allow[path.name] == (path.stat().st_size, h)
            sensors[path.name[5:9]] = path
        else:
            path = root/"data"/name
        with path.open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == h, name
    assert len(sensors) == 20
    return sensors


@dataclass(frozen=True)
class Call:
    line: int
    rec: str
    own: bool
    role: str
    times: tuple
    gaps: tuple
    h8_regular: bool

    @property
    def start(self):
        return self.times[0]

    @property
    def fifth(self):
        return self.times[4]

    @property
    def span(self):
        return self.fifth - self.start

    @property
    def regular(self):
        return all(2*self.span <= 10*g <= 3*self.span for g in self.gaps)

    @property
    def prefix(self):
        return len(self.gaps) == 4 and min(self.gaps) > 0


def calls(root):
    groups = defaultdict(list)
    with (root/"data/S01/sperm-whale-dialogues.csv").open(encoding="utf-8-sig") as f:
        for n, r in enumerate(csv.DictReader(f), 2):
            count = int(r["nClicks"])
            fields = ["TsTo"] + [f"ICI{i}" for i in range(1, count)]
            tick = [Decimal(r[k])*SEC for k in fields]
            assert all(t == int(t) for t in tick)
            times = [int(tick[0])]
            for g in tick[1:]:
                times.append(times[-1]+int(g))
            g = [float(r[k]) for k in fields[1:5]]
            regular = len(g) == 4 and sum(g)>0 and all(.2 <= x/sum(g) <= .3 for x in g)
            groups[r["REC"][2:6]].append(Call(n, r["REC"], r["Whale"]=="1",
                r["Whale"], tuple(times), tuple(map(int, tick[1:5])), regular))
    return groups


def shift(tag):
    return 74463355000 if tag=="133a" else 0


def rate(depth, i, seconds=5):
    """Five-second rate at sample i. Used for level motion and the delayed forecast."""
    return float(depth[i]-depth[i-10*seconds])/seconds


def speed539(depth, i):
    """#539 descent speed from i-60 to i-10. Used only for the ceiling wearer gate."""
    if i < 60 or i >= len(depth):
        return None
    a, b = depth[i-60], depth[i-10]
    if not (np.isfinite(a) and np.isfinite(b)):
        return None
    return float((b-a)/5.0)


def ceiling(group, depth, offset):
    """Superset only. Any compatible wearer regardless of pitch or nearness rank."""
    contexts = defaultdict(list)
    for w in group:
        if not w.own or len(w.times) < 5:
            continue
        i = round((w.start-offset)/SEC*10)
        speed = speed539(depth, i)
        if 64 <= i < len(depth) and speed is not None and speed >= .5:
            contexts[w.rec].append((w.start, i))
    for c in group:
        if c.own or not c.h8_regular:
            continue
        yield "regular", c
        near = [(start,i) for start,i in contexts[c.rec] if abs(start/SEC-c.start/SEC) <= 60]
        if near:
            yield "near", c
        if any(a > c.start for a,_ in near):
            yield "later_start", c
        if not any(c.fifth-offset < (i-64)*STEP for _,i in near):
            continue
        yield "full_lead", c
        ix = [(t-offset)//STEP for t in (c.start,c.fifth)]
        rates = [rate(depth,j) for j in ix if 54 <= j < len(depth)]
        # Unknown histories cannot disqualify a candidate from an upper bound.
        if not any(np.isfinite(v) and abs(v)>=.3 for v in rates):
            yield "possible", c
            if len(rates) == 2 and all(np.isfinite(rates)):
                yield "observed_level", c


def show_ceiling(rows, label, details):
    stages = {}
    for stage in ["regular","near","later_start","full_lead","possible","observed_level"]:
        sub = [(day,tag,c) for day,tag,k,c in rows if k==stage]
        byday = Counter(d for d,_,_ in sub)
        last = {}
        capacity = 0
        for day,tag,c in sorted(sub, key=lambda x:(x[2].fifth,x[2].line)):
            if tag not in last or c.fifth-last[tag] >= 20*SEC:
                last[tag] = c.fifth
                capacity += 1
        omit = [len(sub)-byday[day] for day in {d for d,_,_,_ in rows}]
        stages[stage] = len(sub)
        print("bound",label,stage,len(sub),len(byday),len(set(t for _,t,_ in sub)),
              capacity, (min(omit),max(omit)),sorted(byday.items()))
        if details and stage in {"full_lead", "possible"}:
            print("private bound",label,stage,sorted(c.line for d,t,c in sub))
    return stages


@dataclass
class Event:
    tag: str
    day: str
    c: Call
    lag: object
    close: bool
    depth: float
    v: float
    wait: float
    x: tuple
    y: object
    tail: bool


def opportunities(group, tag, day, raw, dep, strict, tally):
    by_file = defaultdict(list)
    marks = []
    for c in group:
        by_file[c.rec].append(c)
        marks.extend((t,c.line) for t in c.times)
    marks.sort()
    ticks = [t for t,_ in marks]
    starts = sorted(c.start for c in group if c.own)
    prefixes = [c for c in group if c.prefix]
    last = np.flatnonzero(dep>10)
    terminal = int(last[-1]) if len(last) else -1
    stop = (RELEASE[tag]-30)*10 if tag in RELEASE else len(dep)
    stop = min(len(dep),stop)
    offset = shift(tag)
    for c in sorted(group,key=lambda c:(c.times[min(4,len(c.times)-1)],c.line)):
        tally["rows"] += 1
        if c.own:
            tally["own"] += 1
            continue
        if not c.prefix:
            tally["short_or_invalid"] += 1
            continue
        tally["regular_prefix" if c.regular else "other_prefix"] += 1
        local = by_file[c.rec]
        priors = [w for w in local if w.own and w.prefix and
                  c.start-60*SEC <= w.start < c.start and w.fifth<c.start]
        if not priors:
            tally["no_prior"] += 1
            continue
        w = max(priors,key=lambda z:(z.start,-z.line))
        close = bisect_right(starts,c.fifth)>bisect_left(starts,c.start-3*SEC)
        if strict and close:
            tally["close_excluded"] += 1
            continue
        if any(other != c.line for t in c.times[:5] for _,other in
               marks[bisect_left(ticks,t-TOL):bisect_right(ticks,min(c.fifth,t+TOL))]):
            tally["collision"] += 1
            continue
        if any(z.line != c.line and abs(z.start-c.start)<=SEC and z.fifth<=c.fifth
               and max(abs(x-y) for x,y in zip(c.gaps,z.gaps))<TOL for z in prefixes):
            tally["ambiguous"] += 1
            continue
        a,b = (c.start-offset)//STEP, (c.fifth-offset)//STEP
        if a < 104 or b >= stop or not np.isfinite(raw[a-104:b+1]).all():
            tally["missing_history"] += 1
            continue
        prev,u,v = rate(dep,a-50),rate(dep,a),rate(dep,b)
        if max(abs(prev),abs(u),abs(v)) >= .3 or max(rate(dep,a,2),rate(dep,b,2))>=.3:
            tally["moving"] += 1
            continue
        prior = [z for z in local if c.start-30*SEC<=z.start<c.start]
        others = [z for z in local if not z.own and z.prefix and
                  c.start-60*SEC<=z.fifth<=c.start-3*SEC]
        lag = max(others,key=lambda z:(z.fifth,-z.line)).regular if others else None
        wait = (c.start-w.start)/SEC
        depth = float(dep[b])
        age = min(60,(c.start-min(z.start for z in local))/SEC)
        flat = float(np.ptp(dep[b-100:b+1]))<=.25
        features = (depth/5,prev/.3,u/.3,v/.3,rate(dep,b,2)/.3,wait/15,
                    w.span/(SEC*.25),c.span/(SEC*.25),sum(z.own for z in prior)/3,
                    sum(not z.own for z in prior)/3,age/30,w.regular,flat,close)
        y = None
        if b+200 < stop and np.isfinite(raw[b+1:b+201]).all():
            y = int(max(rate(dep,b+j) for j in (100,150,200))>=.5)
        yield Event(tag,day,c,lag,close,depth,v,wait,features,y,b+200>terminal)


def select(events, tally):
    """Reserve the interval before follow-up exclusions."""
    kept = []
    last = None
    for e in events:
        if last is not None and e.c.fifth<=last+20*SEC:
            tally["locked"]+=1
            continue
        last = e.c.fifth
        if e.y is None:
            tally["censored"]+=1
            continue
        tally["kept"] += 1
        kept.append(e)
    return kept


def local_pairs(events):
    return [(a,b) for a,b in combinations(events,2)
        if a.y is not None and b.y is not None
        and (a.c.rec,a.c.role)==(b.c.rec,b.c.role) and a.c.regular!=b.c.regular
        and 20*SEC < b.c.fifth-a.c.fifth <= 60*SEC and abs(a.depth-b.depth)<=3
        and abs(a.v-b.v)<=.15 and abs(a.wait-b.wait)<=10
        and abs(a.c.span-b.c.span)<=SEC//4]


def score(kept, label, detail=False, quiet=False):
    days = sorted({e.day for e in kept})
    if len(days)<2:
        if not quiet:
            print(label,"insufficient dates",len(days),"kept",len(kept))
        return None
    losses, placebo = [], []
    counts = Counter()
    for day in days:
        test = [e for e in kept if e.day==day]
        train = [e for e in kept if e.day!=day]
        rows = []
        controls = []
        for e in test:
            neighbors = sorted(train,key=lambda z:(dist(e.x,z.x),z.c.line))[:10]
            p = (sum(z.y for z in neighbors)+.5)/(len(neighbors)+1)
            update = 2*p/(1+p)
            q = update if e.c.regular else p
            raw,aug = (p-e.y)**2,(q-e.y)**2
            rows.append((raw,aug,e.y))
            if e.lag is not None:
                stale = update if e.lag else p
                controls.append((raw,aug,(stale-e.y)**2,int(e.lag!=e.c.regular)))
            if detail:
                print("private issue",label,day,e.c.line,int(e.c.regular),e.y,
                      e.lag,round(p,9),round(q,9),int(e.close),int(e.tail))
        vals = tuple(map(mean,zip(*rows)))
        losses.append(vals)
        n = sum(e.c.regular for e in test)
        hits = sum(e.y for e in test if e.c.regular)
        yes = sum(e.y for e in test)
        counts.update({"regular":n,"reg_hit":hits,"other":len(test)-n,
            "other_hit":yes-hits,"both_dates":int(0<n<len(test)),"hit_dates":int(yes>0),
            "lag_n":len(controls),"lag_diff":sum(r[3] for r in controls),
            "lag_diff_dates":int(any(r[3] for r in controls)),
            "near":sum(e.close for e in test),"flat":sum(e.x[-2] for e in test),
            "past_last_deep":sum(e.tail for e in test)})
        if controls:
            placebo.append(tuple(map(mean,zip(*controls))))
        if not quiet:
            print("date",label,day,n,hits,len(test)-n,yes-hits,*(round(x,9) for x in vals),
                  "gain",round(vals[0]-vals[1],9),"lag",len(controls),sum(x[3] for x in controls))
    base,aug,no = map(mean,zip(*losses))
    gain = base-aug
    if quiet:
        return gain
    print(label,"N",len(kept),len(days),dict(counts))
    print(label,"brier history/update/always-no/gain",base,aug,no,gain)
    lagwin=False
    if placebo:
        a,b,c,_=map(mean,zip(*placebo))
        print(label,"lag subset history/update/lag",len(placebo),a,b,c,"lag minus update",c-b)
        lagwin=b<c
    g=[b-u for b,u,_ in losses]
    tail=sum(sum(s*v for s,v in zip(signs,g))>=sum(g)-1e-14
             for signs in product((-1,1),repeat=len(g)))
    loo=[score([e for e in kept if e.day!=d],label,quiet=True) for d in days] if len(days)>2 else []
    print(label,"one-sided reference",tail,2**len(g),"refit omissions",min(loo,default=None),max(loo,default=None))
    return dict(gain=gain, history=base, update=aug, always_no=no, lagwin=lagwin,counts=counts,
                tail=tail/2**len(g),worst=min(loo,default=-1))


def main(root, detail):
    sensors = checked(root)
    groups = calls(root)
    by_day = defaultdict(list)
    for tag,f in sensors.items():
        by_day[f.name[2:8]].append(tag)
    print("all dialogue rows",sum(map(len,groups.values())),"outside H8",
          sum(len(g) for t,g in groups.items() if t not in sensors))
    print("coverage",len(by_day),len(sensors),"regularity float vs exact mismatches",
          sum(c.regular!=c.h8_regular for t in sensors for c in groups[t] if not c.own and c.prefix))
    bounds = defaultdict(list)
    all_events = {}
    for day,tags in sorted(by_day.items()):
        for tag in sorted(tags):
            raw = np.asarray(loadmat(sensors[tag],variable_names=["p"],squeeze_me=True)["p"],float)
            assert raw.ndim==1
            raw[0] = raw[1]
            dep = median_filter(raw,5,mode="nearest",origin=2)
            for key,offset in [("published",0),("corrected",shift(tag))]:
                bounds[key].extend((day,tag,s,c) for s,c in ceiling(groups[tag],dep,offset))
            for strict in (False,True):
                counts=Counter()
                events=list(opportunities(groups[tag],tag,day,raw,dep,strict,counts))
                kept=select(events,counts)
                pairs=local_pairs(events)
                all_events[tag,strict]=(counts,kept,events,pairs)
            del raw,dep
    for label,data in bounds.items():
        stages=show_ceiling(data,label,detail)
        if label=="published":
            assert stages["near"]>=142
            assert [stages[k] for k in ("near","later_start","full_lead","possible")]==[146,101,84,4]
            print("most of 142 possible?",stages["possible"]>=72)
        if label=="corrected":
            assert [stages[k] for k in ("near","later_start","full_lead","possible")]==[146,101,84,4]
    scores={}
    for label in ["primary","first","restore091","no_close"]:
        tally,eligible,kept,pairs=Counter(),[],[],[]
        for day,tags in sorted(by_day.items()):
            if day=="15_091" and label!="restore091":
                continue
            tag = min(tags) if label=="first" else max(tags)
            ctr,k,ev,ps=all_events[tag,label=="no_close"]
            tally.update(ctr)
            eligible.extend(ev)
            kept.extend(k)
            pairs.extend(ps)
            if label=="primary":
                print("screen",day,tag,len(ev),sum(x.c.regular for x in ev),len(k),len(ps),
                      sum(x.y is None for x in ev))
            if detail:
                print("private selected",label,tag,[e.c.line for e in k])
                print("private pairs",label,tag,[(a.c.line,b.c.line) for a,b in ps])
        assert tally["rows"]==sum(x for k,x in tally.items() if k not in {"rows","regular_prefix","other_prefix"})
        print(label,"flow",dict(tally))
        print(label,"eligible before lockout",len(eligible),"incomplete",sum(e.y is None for e in eligible),
              "dates with either cue in separate windows (before lockout)",
              sorted({a.day for a,b in combinations(eligible,2) if a.day==b.day and
                      a.c.regular!=b.c.regular and abs(a.c.fifth-b.c.fifth)>20*SEC
                      and a.y is not None and b.y is not None}))
        pair_days=Counter(a.day for a,b in pairs)
        print(label,"local pairs",len(pairs),dict(pair_days))
        if label=="primary":
            support=len(pair_days)>=3
        scores[label]=score(kept,label,detail)
    s=scores["primary"]
    if s:
        c=s["counts"]
        support &= c["both_dates"]>=4 and c["hit_dates"]>=3 and c["lag_diff_dates"]>=3
        strong=(s["gain"]>=.005 and s["update"]<s["always_no"] and s["lagwin"] and
                s["tail"]<=.05 and s["worst"]>0 and
                all(scores[k] and scores[k]["gain"]>0 for k in ("first","no_close")))
    if not s or not support:
        verdict="inconclusive, insufficient support"
    elif s["gain"]<=0 or not s["lagwin"]:
        verdict="retire this update"
    else:
        verdict="candidate" if strong else "inconclusive, robustness or magnitude"
    print("verdict",verdict)


if __name__ == "__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("root",type=Path)
    ap.add_argument("--details",action="store_true",help="Print local-only source row numbers and predictions")
    args=ap.parse_args()
    main(args.root,args.details)
