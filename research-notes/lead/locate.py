"""Aggregate follow-up on existing cases. Private detail mode emits row locators."""
import argparse
import csv
import sys
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

# Only the two local scripts included in this package.
sys.path.insert(0,str(Path(__file__).resolve().parent))
import forecast as f
import check as q


def components(events):
    end=None
    n=0
    for b in sorted(events):
        if end is None or b>end:
            n+=1
        end=b+20*f.SEC
    return n


def main(root,anchors,detail):
    paths=f.checked(root)
    groups=f.calls(root)
    with (root/"data/S01/sperm-whale-dialogues.csv").open() as src:
        original=dict(enumerate(csv.DictReader(src),2))
    with (root/"data/S88A/dswp-2014-2016-retagged-maor-2025.csv").open() as src:
        extra=list(csv.DictReader(src))
    all_hits=[]
    all_kept=[]
    for tag,path in sorted(paths.items()):
        if tag.startswith("091") or tag!=max(t for t in paths if t[:3]==tag[:3]):
            continue
        raw=loadmat(path,variable_names=["p"],squeeze_me=True)["p"].astype(float)
        raw[0]=raw[1]
        dep=median_filter(raw,5,origin=2,mode="nearest")
        group=groups[tag]
        candidates=[c for key,c in f.ceiling(group,dep,0) if key=="possible"]
        tally=f.Counter()
        possible=list(f.opportunities(group,tag,path.name[2:8],raw,dep,False,tally))
        kept=f.select(possible,tally)
        all_kept.extend((e.c.line,e.y,e.c.regular,e.lag) for e in kept)
        hits=[e.c for e in possible if e.y]
        all_hits.extend(hits)
        if hits:
            print("positive before thinning",tag,len(hits),"excerpts",len({x.rec for x in hits}),
                  "20 s components",components([x.fifth for x in hits]),
                  "previously reported reference positives",sum(x.line in anchors for x in hits) if anchors else "references not supplied")
            print("pre-lockout positives on this tag",len(hits))
        for key,marks in [("hit",hits),("regular",candidates)]:
            if not marks:
                continue
            locks=set()
            for c in marks:
                issues=[e.c for e in kept if 0<c.fifth-e.c.fifth<=20*f.SEC]
                assert len(issues)==1
                locks.add(issues[0].line)
                if detail:
                    print("private displaced",key,c.line,issues[0].line)
            print(key,"earlier reservations",len(locks))
        if candidates:
            start={x.rec:x.start for x in group if x.line in anchors}
            fifths=[c.fifth for c in candidates]
            print("candidate fifth span s",(max(fifths)-min(fifths))/f.SEC,"local role count",
                  len({c.role for c in candidates}))
            contexts=[]
            labels=[]
            for c in candidates:
                supports=[]
                for w in group:
                    if not w.own or len(w.times)<5 or w.rec!=c.rec or abs(w.start-c.start)>60*f.SEC:
                        continue
                    k=round(w.start/f.SEC*10)
                    if not 64<=k<len(raw) or (k-64)*f.STEP<=c.fifth:
                        continue
                    # #539 speed from k-60 to k-10, matching the corrected ceiling gate.
                    v=(median(raw[k-14:k-9])-median(raw[k-64:k-59]))/5
                    if v>=.5:
                        supports.append((w.start,w.line,k))
                contexts.append(min(supports))
                r=original[c.line]
                matched=[z for z in extra if q.tag(z)==q.tag(r) and q.onset(z)==q.onset(r)
                         and q.number(z)==q.number(r) and q.gaps(z)==q.gaps(r)]
                if len(matched)==1:
                    z=matched[0]
                    labels.append((z["Whale"]==r["Whale"],z["Focal"]!="" and Decimal(z["Focal"])==0))
                if detail:
                    print("private context",c.line,c.role,len(matched),[v[1] for v in sorted(supports)])
            print("unique, same role, non-focal",len(labels),sum(a for a,b in labels),sum(b for a,b in labels))
            print("distinct first compatible contexts",len(set(contexts)))
            def report(key,spans):
                print(key,"seconds",min(spans)/f.SEC,max(spans)/f.SEC)
            report("lead to earliest compatible wearer start",[z[0]-b for z,b in zip(contexts,fifths)])
            report("lead to first raw pressure sample",[f.STEP*(z[2]-64)-b for z,b in zip(contexts,fifths)])
            if anchors:
                report("lead to same-excerpt F02 onset",[start[c.rec]-c.fifth for c in candidates])
                if detail:
                    print("private relative",[(e.c.line,(e.c.fifth-start[e.c.rec])/f.SEC,e.y)
                        for e in possible if e.c.rec in start and abs(e.c.fifth-start[e.c.rec])<=60*f.SEC])
        del raw,dep
    print("primary kept, delayed events",len(all_kept),sum(y for i,y,r,l in all_kept))
    print("pre-lockout positives",len(all_hits))
    assert len(all_kept)==84 and sum(y for i,y,r,l in all_kept)==0
    assert len(all_hits)==4


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("root",type=Path)
    p.add_argument("--references",type=Path)
    p.add_argument("--details",action="store_true")
    a=p.parse_args()
    anchors=set(map(int,a.references.read_text().split())) if a.references else set()
    main(a.root,anchors,a.details)
