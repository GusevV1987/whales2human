#!/usr/bin/env python3
"""May timing audit. No audio, network, installation, or automatic writes.
Reproduce from S04 with xlrd 2.0.2. See REPORT.md for data terms, scope and commands.
The first stage locates two published cases retrospectively. The history rule uses
only two prior, nonoverlapping four-mark prefixes per side and a local start.
A hypothesis is a feasible local alignment, never an identified source.
"""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from statistics import median
from typing import NamedTuple
import xlrd

NS = 1_000_000_000
MS = 1_000_000
TOL = 2 * MS
E0 = 15 * MS
SHIFTS = (-NS, 0, NS)
ALL_HASH = "8ef810577a9b998ba916342ca82635869a59a00d8d946768c404ca60b3edd3ca"
SEVEN_HASH = "275ca71306066081dc5a966551f3874a1d3ffe4633e886433bdd9d1bbc86acbb"


def side(key):
    return key[0][5]


def inputs(directories):
    raw = {}
    for directory in directories:
        for f in directory.glob("sw140[ab]_Coda_*.xls"):
            assert not f.is_symlink() and f.name not in raw and f.stat().st_size < 100000
            raw[f.name] = f.read_bytes()
    seven = {f for f in raw if f.startswith("sw140a") or
             f.split("_")[-1] in ("19.xls", "21.xls", "26.xls")}
    for names, count, digest in ((raw, 21, ALL_HASH), (seven, 7, SEVEN_HASH)):
        assert len(names) == count
        manifest = "".join(sha256(raw[n]).hexdigest()+"  "+n+"\n" for n in sorted(names))
        assert sha256(manifest.encode()).hexdigest() == digest
    times, labels = {}, {}
    for name in sorted(raw):
        w = xlrd.open_workbook(file_contents=raw[name]).sheet_by_index(0)
        assert w.cell_value(0, 4).strip() == "ToA [sec]"
        for i in range(1, w.nrows):
            n, focal, _, _, *vals = w.row_values(i)
            t = tuple(round(v * NS) for v in vals if v != "")
            assert len(t) == n and all(x < y for x, y in zip(t, t[1:]))
            times[name, i + 1] = t
            labels[name, i + 1] = focal
    assert len(times) == 675 and sum(map(len, times.values())) == 3986
    return times, labels, seven


def links(times, count):
    """Only examine the indicated prefix. No final count or labels compared."""
    pools = {"a": [], "b": []}
    for k, t in times.items():
        if len(t) >= count:
            pools[side(k)].append((t[1]-t[0], k))
    b = sorted(pools["b"])
    gaps = [q for q, _ in b]
    for q, x in pools["a"]:
        for _, y in b[bisect_left(gaps, q-TOL):bisect_right(gaps, q+TOL)]:
            offsets = [times[y][i]-times[x][i] for i in range(count)]
            if all(abs(d-e) <= TOL for d, e in zip(offsets, offsets[1:])):
                yield x, y


def whole(times, labels):
    """Published #202 whole-call screen. Used solely as a retrospective comparator."""
    edges = set()
    for x, y in links(times, 4):
        if len(times[x]) == len(times[y]):
            offsets = [b-a for a, b in zip(times[x], times[y])]
            if all(abs(p-q) <= TOL for p, q in zip(offsets, offsets[1:])):
                edges.add((x, y))
    degree = Counter(i for edge in edges for i in edge)
    unique = {(x, y) for x, y in edges if degree[x] == degree[y] == 1}
    kept = set()
    for x, y in unique:
        other = [times[j][0]-times[i][0] for i, j in unique
                 if i[0] == x[0] and j[0] == y[0] and i != x]
        if len(other) >= 3 and abs(times[y][0]-times[x][0]-median(other)) <= E0:
            kept.add((x, y))
    successor = {}
    for f in {k[0] for k in times}:
        rows = sorted((k for k in times if k[0] == f), key=lambda k: times[k][0])
        successor.update(zip(rows, rows[1:]))
    switches = []
    for x, y in sorted(kept):
        f = (successor.get(x), successor.get(y))
        if f not in kept or any({labels[i] for i in e} != {0, 1} for e in ((x, y), f)):
            continue
        if labels[x] == labels[f[0]]:
            continue
        if all(times[i][-1] < times[j][0] <= times[i][0]+8*NS for i,j in zip((x,y), f)):
            k = 0 if labels[f[0]] == 1 else 1
            switches.append((f[k], f[1-k], (x,y)[k], (x,y)[1-k]))
    return edges, kept, switches


class Anchor(NamedTuple):
    local: tuple
    remote: tuple
    start: int
    end: int
    other: int
    finish: int

    @property
    def d(self):
        return self.other - self.start


def index(prefixes):
    """All potential four-mark anchors. Do not require a closed or unique call."""
    result = defaultdict(list)
    for x, y in links(prefixes, 4):
        for i, j in ((x,y), (y,x)):
            p, q = prefixes[i], prefixes[j]
            result[i[0], j[0]].append(Anchor(i, j, p[0], p[3], q[0], q[3]))
    return {key: sorted(rows, key=lambda a:a.start) for key, rows in result.items()}


class Hyp(NamedTuple):
    left: Anchor
    right: Anchor
    low: int
    high: int

    @property
    def file(self):
        return self.left.remote[0]

    def projection(self, start, bound):
        return (self.file, start + self.low - bound, start + self.high + bound)

    def complete(self, opening, bound):
        # Latest possible projected remote onset strictly before earliest remote cutoff.
        return self.high + bound < opening + TOL + self.low


def freeze(anchors, local_file, start, bound):
    """Set-valued prediction at B1. No target gap, remote-onset list or Focal flag.
    All possible remote origins are considered. Each hypothesis can only use
    prefixes ending before its own cutoff. Later origins may add false alternatives.
    """
    predictions = []
    for (file, _), choices in anchors.items():
        if file != local_file:
            continue
        prior = [a for a in choices if a.end < start]
        for x, y in combinations(prior, 2):
            if x.end >= y.start or x.finish >= y.other:
                continue
            low = max(x.d, y.d) - bound
            high = min(x.d, y.d) + bound
            if low <= high and y.finish < start + low:
                predictions.append(Hyp(x, y, low, high))
    return predictions


def components(hypotheses, start, bound):
    out = []
    for f, left, right in sorted(h.projection(start, bound) for h in hypotheses):
        if out and out[-1][0] == f and out[-1][2] >= left:
            out[-1] = f, out[-1][1], max(out[-1][2], right)
        else:
            out.append((f, left, right))
    return out


def starts_only(times):
    sheets = defaultdict(list)
    for k, t in times.items():
        sheets[k[0]].append((t[0], k))
    return sheets


def join(windows, starts, shift=0):
    """Retrospective validation only. The clipped data product contains starts alone."""
    return {k for f, lo, hi in windows for t, k in starts[f] if lo+shift <= t <= hi+shift}


def profile(pred, start, opening, bound, starts):
    windows = components(pred, start, bound)
    complete = bool(pred) and all(h.complete(opening, bound) for h in pred)
    marks = [join(windows, starts, shift) for shift in SHIFTS]
    status = ("no_history" if not pred else
              "multiple_sheets" if len({h.file for h in pred}) > 1 else
              "multiple_intervals" if len(windows) > 1 else
              "late" if not complete else "one_interval")
    return status, windows, marks


def coverage(times, anchors, kept, case_set, bound):
    """Descriptive denominators. Directions share calls. No independence assumed."""
    starts = starts_only(times)
    ref = {k:j for p,q in kept for k,j in ((p,q),(q,p))}
    summary = defaultdict(Counter)
    details = []
    for k, t in sorted(times.items()):
        a = summary[side(k)]
        a["rows"] += 1
        if len(t) < 2:
            a["short"] += 1
            continue
        pred = freeze(anchors, k[0], t[0], bound)
        status, win, marks = profile(pred, t[0], t[1]-t[0], bound, starts)
        verdict = "abstain"
        if status == "one_interval":
            verdict = ("one_start" if len(marks[1]) == 1 else
                       "multiple_starts" if marks[1] else "no_marked_start")
        details.append([k,status,verdict,sorted(marks[1]),len(win)])
        for group in [side(k)] + (["whole_"+side(k)] if k in ref else []):
            b = summary[group]
            b["opportunities"] += 1
            b[status] += 1
            b[verdict] += 1
            if status == "one_interval":
                for shift, hit in zip(("-1s", "center", "+1s"), marks):
                    if hit:
                        b["any_start_"+shift] += 1
                    if k in ref and ref[k] in hit:
                        b["ref_start_"+shift] += 1
                if k in ref and marks[1] == {ref[k]}:
                    b["ref_sole"] += 1
                if k in ref and len(marks[1]) == 1 and ref[k] not in marks[1]:
                    b["ref_other"] += 1
                if k in case_set and marks[1] == {case_set[k]}:
                    b["case_sole"] += 1
    return {g:dict(sorted(c.items())) for g,c in sorted(summary.items())}, details


def nearby(anchors, t, u, x, y, shift, band):
    target = u[0] - t[0] + shift
    a = [p for p in anchors.get((x[0], y[0]), ())
         if p.end < t[0] and p.finish < u[0] and abs(p.d - target) <= band]
    pairs = [(p,q) for p,q in combinations(a,2) if p.end < q.start and p.finish < q.other]
    return a, pairs


def two_click(times, anchors, contested):
    edges = list(links(times, 2))
    stats = {}
    for shift in SHIFTS:
        counts = Counter()
        kept = set()
        for x,y in edges:
            a,p = nearby(anchors,times[x],times[y],x,y,shift,E0)
            counts["pairs"] += 1
            counts["at_least_one"] += bool(a)
            counts["at_least_two"] += bool(p)
            if p:
                kept.add((x,y))
        degrees = Counter(k for edge in kept for k in edge)
        unique = {(x,y) for x,y in kept if degrees[x] == degrees[y] == 1}
        counts["mutual_singletons"] = len(unique)
        counts["disputed_recovered"] = len(unique & contested)
        stats[str(shift//NS)] = dict(counts)
    return stats

def case_check(times, anchors, case, targets, bound):
    local, remote, cue, other_cue = case
    start, second = times[local][:2]
    actual = times[remote][0]
    starts = starts_only(times)
    pred = freeze(anchors, local[0], start, bound)
    status, win, marks = profile(pred, start, second-start, bound, starts)
    # Physically strip both target rows and later observations from this file pair.
    truncated = {}
    for k, t in times.items():
        if k[0] == local[0]:
            cutoff = start
        elif k[0] == remote[0]:
            cutoff = actual
        else:
            truncated[k] = t[:4]
            continue
        truncated[k] = tuple(v for v in t[:4] if v < cutoff)
    masked = freeze(index(truncated), local[0], start, bound)
    assert set(masked) == {h for h in pred if h.file != remote[0] or h.right.finish < actual}
    # The archive can propose alignments using the target as an anchor. Only masked
    # hypotheses on the intended stream are valid witnesses for the published link.
    def witness(h):
        file, lo, hi = h.projection(start, bound)
        return file == remote[0] and lo <= actual <= hi and h.complete(second-start, bound)
    fits = [h for h in masked if witness(h)]
    def features(h):
        return {h.left.local, h.left.remote, h.right.local, h.right.remote}
    touched = set().union(*(features(h) for h in fits))
    drop = [sum(k not in features(h) for h in fits) for k in touched]
    def retain_without(rows):
        return sum(not(features(h) & rows) for h in fits)
    def unique(ps):
        windows = components(ps, start, bound)
        return (len(windows)==1 and all(h.complete(second-start,bound) for h in ps)
                and join(windows, starts) == {remote})
    before_earliest = [h for h in fits if h.right.finish < h.projection(start,bound)[1]]
    # Synthetic unseen competitor duplicates only the *past*, at an unrelated origin.
    copied = dict(truncated)
    for k, t in truncated.items():
        if k[0] == remote[0]:
            copied[("sw140"+side(remote)+"_copy", k[1])] = tuple(v+500*NS for v in t)
    copied_pred = freeze(index(copied), local[0], start, bound)
    assert not fits or len({h.file for h in copied_pred}) >= 2
    # A file-specific origin change cannot affect the underlying assignments.
    offsets = {name:(i-11)*17*NS for i,name in enumerate(sorted(starts))}
    translated = {k:tuple(v+offsets[k[0]] for v in t[:4]) for k,t in times.items()}
    alt = freeze(index(translated), local[0], start+offsets[local[0]], bound)
    alt_win = components(alt, start+offsets[local[0]], bound)
    assert [(f,lo-offsets[f],hi-offsets[f]) for f,lo,hi in alt_win] == win
    assert join(alt_win, starts_only(translated)) == marks[1]
    small = {
        "history_pairs":len(pred), "files":len({h.file for h in pred}),
        "components":len(win), "status":status, "complete_all":bool(pred) and
        all(h.complete(second-start,bound) for h in pred),
        "marked_counts_minus_center_plus":list(map(len,marks)),
        "sole_expected_mark":unique(pred), "sole_expected_after_truncation":unique(masked),
        "same_windows_truncated":components(masked,start,bound)==win,
        "same_alignment_after_clock_translation":True,
        "eligible_witnesses":len(fits), "end_before_earliest":len(before_earliest),
        "different_prior_links":len({p for h in fits for p in (h.left,h.right)}),
        "worst_single_removed":min(drop, default=0),
        "without_cue":retain_without({cue,other_cue}),
        "without_disputed":retain_without(targets),
        "files_with_decoy":len({h.file for h in copied_pred}),
        "late_safe_bound_ms_strict":round((second-start+TOL)/(3*MS),5),
        "minimum_headroom_ms":round(min((second-start+TOL+h.low-h.high-bound
                                         for h in pred), default=0)/MS,5),
        "window_widths_ms":sorted(round((hi-lo)/MS,5) for _,lo,hi in win)
    }
    # Retain private locators only. No geographic or absolute timestamps.
    private = {
        "target":local,"partner":remote,"cue":cue,"partner_cue":other_cue,
        "matched_starts":[sorted(m) for m in marks],
        "witnesses":[[h.left.local,h.left.remote,h.right.local,h.right.remote] for h in fits]
    }
    return small, private


def decoy():
    # Independent rhythms on disjoint physical timelines, no shared emissions.
    def train(s, delta):
        return tuple(s*NS + i*delta*MS for i in range(4))
    data = {("sw140a",i):train(t,150) for i,t in enumerate((2,5))}
    data.update({("sw140b",i):train(t,151) for i,t in enumerate((13,16))})
    p = freeze(index(data), "sw140a", 9*NS, E0)
    assert len(p) == 1
    # Third event on each recorder shares no physical cause.
    remote = {"sw140b":[(20*NS,("sw140b",2))]}
    s,_,m = profile(p, 9*NS, 120*MS, E0, remote)
    assert s == "one_interval" and list(map(len,m)) == [0,1,0]
    return "unrelated histories predict one start at center and none at either displacement"


def main():
    if not __debug__:
        raise SystemExit("assertions required")
    ap = argparse.ArgumentParser()
    ap.add_argument("directories", type=Path, nargs="+")
    ap.add_argument("--private", action="store_true", help="private local audit with row locators")
    args = ap.parse_args()
    times, labels, seven = inputs(args.directories)
    e7, l7, cases = whole({k:t for k,t in times.items() if k[0] in seven}, labels)
    e21, l21, switched = whole(times,labels)
    assert (len(e7),len(l7),len(e21),len(l21),len(cases),len(switched)) == (22,22,25,19,2,0)
    assert len({k for case in cases for k in case}) == 8
    contested = {tuple(sorted((x,y))) for x,y,_,_ in cases}
    cues = {tuple(sorted((x,y))) for _,_,x,y in cases}
    assert contested <= l7-l21 and cues <= l7 & l21
    targets = {k for pair in contested for k in pair}
    intended = {k:j for k,j,_,_ in cases}
    anchors = index({k:t[:4] for k,t in times.items()})
    results = {"control":decoy(), "through_two":two_click(times, anchors, contested),
               "views":len(times), "four_prefix_links":sum(map(len,anchors.values()))//2}
    details = {}
    for ms in (2,15,30):
        bound = ms*MS
        cover, records = coverage(times, anchors, l21, intended, bound)
        checks = [case_check(times, anchors, case, targets, bound) for case in cases]
        results[ms] = {"coverage":cover,"conditional":[q for q,_ in checks]}
        details[ms] = {"trials":[p for _,p in checks],"views":records}
    print(json.dumps(details if args.private else results, indent=2))


if __name__ == "__main__":
    main()
