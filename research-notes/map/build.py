"""Build the offline whales2human evidence index from a dated PR snapshot and ledgers."""

from collections import Counter
from pathlib import Path
from datetime import datetime
import argparse
import csv
import json
import hashlib
import html
import re
import base64

ROOT = Path(__file__).resolve().parent
UI = ROOT / "ui"
GH = "https://github.com/DenisSergeevitch/whales2human/pull/"
families = {
    "S01": (
        "Dominica codas",
        "Seven dialogue development days. Older table also shares this ID.",
    ),
    "S06": (
        "Depth & motion",
        "Several of the same tag deployments, plus separate sensor files.",
    ),
    "S19A": (
        "Retagged codas",
        "22 tag IDs in common with S01. Includes one extra deployment, sw103a.",
    ),
    "S04": ("May audio", "20 and 23 May 2018. Several recordings can hear one event."),
    "S05": (
        "Birth · July 2023",
        "One encounter across 17 files. A repeated number cannot verify one voice.",
    ),
    "S07": ("WhAM clips", "No dates per file. Exact sample overlaps link 793 files."),
    "S02": (
        "Pacific table",
        "Recordings from multiple decades. Some Galápagos material also appears here.",
    ),
    "S03": ("Galápagos", "A separate deposit need not contain independent encounters."),
    "S08": ("Hawaii array", "Multiple receivers observe the same sound."),
    "S09": (
        "Norway array",
        "WhaleSonic hydrophones, distinct from the Norway feeding tags.",
    ),
    "feeding": (
        "Norway tags through 2017",
        "Check the shared 2005 and 2017 animals and audit coverage. Includes the related minute and onset tables.",
    ),
    "norway19": (
        "Norway tags 2019",
        "Four main pairs on four experimental groups. Some pairs of IDs in this release refer to one wearer.",
    ),
    "gulf": (
        "Gulf tags 2002",
        "One Gulf of Mexico encounter with three tagged animals on 11 September 2002. Markers were read from a figure.",
    ),
    "remote": (
        "Remote codas",
        "CETI22 and CETI23 recordings. Check clocks before linking other sources with matching file names.",
    ),
    "pulse": (
        "Dominica pulses",
        "Different tabs support different uses. Twelve first-click recording names overlap the Remote archive.",
    ),
    "azores": (
        "Azores film",
        "Some studies of the same headbutting encounter use different credit IDs.",
    ),
    "mauritius": (
        "Mauritius sparring",
        "The same filmed event can recur as a figure extraction or a metadata check.",
    ),
    "spectra": (
        "Spectral labels",
        "Check retagged and original Dominica dates for overlap.",
    ),
    "med": (
        "Mediterranean codas",
        "Check the original deposits for caller identity and chronology.",
    ),
    "caribbean": (
        "Caribbean repertoires",
        "The combined Vachon table can include Watkins recordings. Verify the subset before treating it as a repeat.",
    ),
    "watkins": (
        "Watkins archive",
        "Archive, repertoire and recording references can point to the same events.",
    ),
    "drone": (
        "Birth video",
        "Same 8 July 2023 birth as the Haifa acoustic data. The public clip times cannot establish a one-second alignment.",
    ),
    "bahamas": (
        "Bahamas tracks",
        "One ONCET demonstration and estimated paths. The movie does not label individual arrivals.",
    ),
    "guadeloupe": (
        "Guadeloupe trial",
        "One 40 m receiver during ship trials, 9 March 2025. Separate pulse sequences can be echoes of one source.",
    ),
    "cces": (
        "California Current",
        "The 2018 survey used vertical hydrophone pairs. A time mark can inherit a two-minute event label. Count drifts, days and physical instruments separately.",
    ),
    "pascal": (
        "PASCAL audio",
        "2016 California Current recordings. Their markers occur in the same compendium as CCES, a 2018 survey.",
    ),
    "adrift": (
        "Adrift markers",
        "One combined table can point to different surveys. Use drift identifiers and times, then verify a match to the audio.",
    ),
    "bombyx": (
        "BOMBYX stereo",
        "Two short examples. The supplied stereo files have no confirmed encounter dates.",
    ),
    "martinique": (
        "Martinique clicks",
        "Five scored dates can still be repeated uses of one annotation workbook.",
    ),
    "drift21": (
        "ADRIFT 2021–23",
        "Encounter logs can join long gaps. A label does not establish a separate caller.",
    ),
    "gulfClicks": (
        "Gulf click classes",
        "2010–17 detections at three sites, separate from the 2002 tag comparison.",
    ),
    "mauritiusField": (
        "Mauritius field observations",
        "Check actual dates and recording access before comparing these studies with the sparring event.",
    ),
    "azoresAngles": (
        "Azores tag directions",
        "Printed arrival angles and tag timelines do not give synchronized raw arrivals.",
    ),
    "azoresEcho": (
        "Azores echo traces",
        "Foraging clicks and apparent prey echoes are a different measurement from social calls.",
    ),
    "young": (
        "Mauritius young whales",
        "Young callers’ pulse intervals, separate from the sparring figures and the social-interaction study.",
    ),
    "mariana": (
        "Mariana detections",
        "2018 data in a later archive. A Pm110 annotation does not identify an animal.",
    ),
    "other": (
        "Other / unclear",
        "No direct match to one of the selected families in that PR’s use record.",
    ),
}
official = {
    "88": "Third-click timing",
    "109": "Source ID audit",
    "133": "Clip boundaries",
    "159": "Birth-label correction",
    "279": "California Current test",
    "374": "Norway · weighting recent buzzes",
    "421": "Mediterranean · two-gap timing",
    "433": "Hawaii · checking sensor delays",
    "437": "Birth · hidden endings and selection",
    "447": "Guadeloupe · file boundaries",
    "455": "Stationary sources and receiver motion",
    "499": "Nonlinear third-click limits",
    "648": "Who started before the return?",
}
state_names = {
    "ready": "Open",
    "draft": "Draft",
    "merged": "Merged",
    "closed": "Closed",
}


def esc(x):
    return html.escape(str(x), quote=True)


def visible(text):
    """Exclude ordinary fenced examples from this Markdown heuristic."""
    fence = None
    for row in text.splitlines():
        if fence:
            if re.fullmatch(
                r" {0,3}" + fence[0] + "{" + str(len(fence)) + r",}\s*", row
            ):
                fence = None
            continue
        found = re.match(r" {0,3}(`{3,}|~{3,})", row)
        if found:
            fence = found[1]
        else:
            yield row


def sources(n, text):
    # Recognise only credit rows linked to this PR in the owner column.
    rows = []
    blocks = {}
    link = re.compile(r"/pull/" + str(n) + r"(?!\d)")
    current = ""
    for line in visible(text):
        if re.match(r"^#{1,2}(?:\s|$)", line):
            h = re.match(r"^##[ \t]+(S[\w-]+)(?:[ \t]|$)", line)
            current = h[1] if h else ""
            if current:
                blocks.setdefault(current, []).append(line)
            continue
        if current:
            blocks[current].append(line)
        # Some heads append the same dated credit outside the table.
        prose = re.match(r"^\s*20\d\d-\d\d-\d\d\s*·\s*@", line)
        if prose and (match := link.search(line)):
            rows.append(line[match.end() :])
            continue
        cells = line.strip().strip("|").split("|")
        if len(cells) < 4 or not re.fullmatch(r"\s*20\d\d-\d\d-\d\d\s*", cells[0]):
            continue
        if not link.search(cells[1]):
            continue
        rows.append(" ".join(cells[3:]))
    used = " ".join(rows)
    ids = sorted(
        set(
            re.findall(
                r"(?<!\w)S(?:P[0-9]+|[0-9][A-Z]+|[0-9]{2,}[A-Z]*|-[A-Za-z0-9-]+)(?!\w)",
                used,
            )
        )
    )
    selected = {k for k in ids if k in families and k != "S19A"}
    # A cited entry can discuss other source IDs in its notes. Never
    # recursively count those as use. A stable file digest can resolve
    # an older label even when two PRs assigned it different meanings.
    lead = []
    for k in ids:
        lines = blocks.get(k, [])
        if not lines:
            continue
        # Stop at the end of the first nonempty credit paragraph.
        header, *tail = lines
        details = "\n".join(tail).strip().split("\n\n", 1)[0]
        lead.append(header + "\n" + details)
        if k in {"S13", "S13A", "S14", "S22", "S-RETAG", "S60A", "S69A", "S96"}:
            if re.search(
                r"17b37605e56a21fb96|dswp-2014-2016-retagged|09524622\.2026\.2684665",
                "\n".join(lines),
                re.I,
            ):
                selected.add("S19A")
    cited = (
        used
        + "\n"
        + re.sub(
            r"(?<!\w)S(?:[0-9][A-Z0-9]*|-[A-Z0-9-]+)(?!\w)",
            "",
            "\n".join(lead),
            flags=re.I,
        )
    )
    # Distinctive references come from a PR's own use row and named source blocks.
    # A numeric key with several meanings (e.g. S23) never suffices by itself.
    signatures = {
        "S19A": r"17b37605e56a21fb96|dswp-2014-2016-retagged|09524622\.2026\.2684665|\bS19A\b",
        "feeding": r"5014421|dryad\.241m4|199a/b/c|\bS101[BTC]\b|\bS95T\b|spermwhale_sonar_state_series|73a5ddb2-78b0-4e99-a56b-6fc6c48e8a7b|966fe64865e55ed970cfd2",
        "norway19": r"sperm-whale-RL-v-Distance|aba021b76f73f759ac98|marpolbul\.2025\.117742|\bS160W\b",
        "gulf": r"\bS344[LJ]\b|Gulf trio|3041\.pdf|d63abe59950191c69c88|\bS174G\b",
        "remote": r"\bS62R\b|1NJU28rnhKiCd9mpvk9QwfXN3_TN_geH9|1RIA6S_0DYRkJsUUiu6bs8XOVEV4TL_Ha",
        "pulse": r"s41598-025-23733-1|8e54f3e28d422e004c0f9be8|IPI_dataset\.xlsx|\bS120\b",
        "azores": r"mms\.70153|osf\.io/gudbk",
        "mauritius": r"2609\.12593|Mauritius sparring|\bS130\b",
        "spectra": r"\bS58B\b|rspb\.2025\.2994",
        "med": r"rspb\.2026\.0165|osf\.io/w39rm|data_MedSpermWhales",
        "caribbean": r"\bS28V\b|Ocean nomads or island specialists|Eastern Caribbean codas",
        "watkins": r"\bS63W\b|wmmsdb|Watkins (?:database|and Balearic|Marine Mammal)|2\.0000358",
        "bahamas": r"(?i)\bS185B\b|glotin\.univ-tln\.fr/oncet|Whale_Cocktail_Party",
        "guadeloupe": r"(?i)\bS188G\b|10\.17882/107662|seanoe\.org/data/00965/107662",
        "cces": r"dyh7-sb91|swfsc-cces_|w5xx-jz73|\bS279[AR]\b",
        "pascal": r"nbme-wn64|swfsc-pascal_|\bS285P\b",
        "adrift": r"AllDetections_wGPS|4722f87af5fb01470adf|\bS285A\b",
        "bombyx": r"\bS2BM\b|s41598-022-05917-1|5917_MOESM[1-3]_ESM",
        "martinique": r"\bS424M\b|peerj\.19614|c9c05d45a5942838c531",
        "drift21": r"\bS441A\b|ADRIFT_pmLogs|mz70-vr90",
        "mariana": r"\bS462M\b|Pm_refSpec_MACS2018_DS3",
        "young": r"\bS249M\b",
        "gulfClicks": r"\bS397G\b",
        "mauritiusField": r"\bS147M\b",
        "azoresAngles": r"\bS365O\b",
        "azoresEcho": r"\bS-AZORES-ECHO\b",
        "drone": r"DVN/SWIHAN|science\.ady9280|\bS64D\b",
    }
    selected.update(k for k, v in signatures.items() if re.search(v, cited, re.I))
    return [f for f in families if f in selected] or ["other"], len(rows), ids


def parse(snapshot):
    prs = list(map(json.loads, snapshot.read_text().splitlines()))
    if not prs or len({r["number"] for r in prs}) != len(prs):
        raise ValueError("Duplicate PR in page collection")
    data = []
    for p in sorted(prs, key=lambda r: -r["number"]):
        n = p["number"]
        if not (
            type(n) is int
            and n > 0
            and re.fullmatch("[0-9a-f]{40}", p["head"])
            and p["html_url"] == GH + str(n)
            and p["state"] in ("open", "closed")
        ):
            raise ValueError("Invalid PR number, state, head or URL")
        f = snapshot.parent.parent / "ledgers" / (p["head"] + ".md")
        t = f.read_bytes() if f.is_file() else b""
        names, lines, ids = sources(n, t.decode("utf-8-sig"))
        state = (
            "merged"
            if p["merged_at"]
            else "closed"
            if p["state"] == "closed"
            else "draft"
            if p["draft"]
            else "ready"
        )
        title = " ".join(p["title"].split())
        data.append(
            dict(
                number=n,
                title=title,
                state=state,
                head=p["head"],
                families=names,
                lines=lines,
                ids=ids,
                hash=hashlib.sha256(t).hexdigest() if t else "",
                url=p["html_url"],
            )
        )
    return data


def a(n, txt):
    return f'<a href="{GH}{int(n)}" target="_blank" rel="noopener noreferrer">{esc(txt)}</a>'


def build(snapshot, out):
    out.mkdir(exist_ok=True, parents=True)
    data = parse(snapshot)
    counts = Counter(p["state"] for p in data)
    usage = Counter(f for r in data for f in r["families"])
    timestamp = datetime.strptime(snapshot.stem, "%Y-%m-%dT%H%M%SZ").strftime(
        "%d %b %Y · %H:%M UTC"
    )
    own = {str(r["number"]): r for r in data if str(r["number"]) in official}
    cards = "".join(
        f'<div class="prlink">{a(n, "#" + n + " · " + name)}<span class="state {own[n]["state"]}">{state_names[own[n]["state"]]}</span></div>'
        for n, name in official.items()
        if n in own
    )
    rows = []
    for p in data:
        n = p["number"]
        tag = (
            " · ".join(families[k][0] for k in p["families"])
            if p["lines"]
            else ("No use row" if p["hash"] else "Ledger unavailable")
        )
        rows.append(
            f'<li data-n="{n}" data-state="{p["state"]}" data-ids="{esc(" ".join(p["ids"]))}" data-fam="{" ".join(p["families"])}"><div>{a(n, "#" + str(n) + "  " + p["title"])}<small>{esc(tag)}</small></div><span class="state {p["state"]}">{state_names[p["state"]]}</span></li>'
        )
    opts = "".join(
        f'<option value="{k}">{esc(v[0])} ({usage[k]})</option>'
        for k, v in families.items()
    )
    st = "".join(
        f'<option value="{k}">{v} ({counts[k]})</option>'
        for k, v in state_names.items()
    )
    chart = "".join(
        f'<button type="button" class="family" data-key="{k}" aria-label="Show {usage[k]} entries for {esc(families[k][0])}"><span>{esc(families[k][0])}</span><i><b style="width:{usage[k] / len(data):.2%}"></b></i><strong>{usage[k]}</strong></button>'
        for k in ("S01", "S06", "S19A", "S04", "S05", "S07", "feeding", "norway19")
    )
    notes = "".join(
        f'<p hidden data-hint="{k}">{esc(note)}</p>'
        for k, (name, note) in families.items()
    )
    # The template contains no untrusted scripts. All public values are escaped before insertion.
    content = (UI / "map.html.in").read_text()
    pieces = dict(
        stamp=timestamp,
        count=len(data),
        source_sha=hashlib.sha256(snapshot.read_bytes()).hexdigest(),
        nfiles=sum(bool(r["hash"]) for r in data),
        nrows=sum(bool(r["lines"]) for r in data),
        open=counts["ready"],
        merged=counts["merged"],
        draft=counts["draft"],
        closed=counts["closed"],
        prs=cards,
        mine=len(own),
        accepted=sum(row["state"] == "merged" for row in own.values()),
        rows="".join(rows),
        choices=opts,
        states=st,
        chart=chart,
        notes=notes,
        font=base64.b64encode((UI / "font.woff2").read_bytes()).decode(),
        license=esc((UI / "font-license.txt").read_text()),
    )
    render = re.sub(r"@@([a-z_]+)@@", lambda m: str(pieces[m[1]]), content)
    (out / "evidence-map.html").write_text(render)
    with (out / "coverage.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "number",
                "status",
                "url",
                "head",
                "families",
                "own_use_rows",
                "source_ids",
                "source_ledger_sha256",
            ]
        )
        for p in data:
            w.writerow(
                [
                    p["number"],
                    p["state"],
                    p["url"],
                    p["head"],
                    " ".join(p["families"]),
                    p["lines"],
                    " ".join(p["ids"]),
                    p["hash"],
                ]
            )
    print(timestamp, len(data), counts, usage)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("snapshot", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    build(args.snapshot.resolve(), args.output.resolve())
