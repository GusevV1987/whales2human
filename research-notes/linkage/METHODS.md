# Replaying the May linkage audit

## Original material and prior exposure

S04 uses the 20 May 2018 first worksheets from **Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant** (2025), [Scientific Reports, DOI 10.1038/s41598-025-97009-z](https://doi.org/10.1038/s41598-025-97009-z). Credit the recording work of the Dominica Sperm Whale Project and Project CETI and the authors’ annotation release. Obtain originals from the [researchers’ worksheet archive](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K) under its terms. The [S04 ledger](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s04-may-recordings) reports no separate dataset license. No raw recordings, worksheets, per-event inputs or geographic information are included here. No audio was examined.

Use the union of all 18 May 20 XLS files in [inputs.sha256](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/experiments/inputs.sha256) and the seven in [sensor-shape.sha256](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/experiments/sensor-shape.sha256), four in common. All 21 SHA-256 checks passed. Scripts pin the SHA-256 of sorted manifest lines, each file hash followed by two spaces, the base filename and LF. Full set `8ef810577a9b998ba916342ca82635869a59a00d8d946768c404ca60b3edd3ca`. Seven-sheet set `275ca71306066081dc5a966551f3874a1d3ffe4633e886433bdd9d1bbc86acbb`.

Codex wrote and checked independent calculations on the same material. The historical claims were known. [#202, @ildarshidullin-png](https://github.com/DenisSergeevitch/whales2human/pull/202) defined the whole-call rule. [#534, @weals-theater](https://github.com/DenisSergeevitch/whales2human/pull/534) found collisions and [#538, @SergeyRolich](https://github.com/DenisSergeevitch/whales2human/pull/538) reported both returns. [#81](https://github.com/DenisSergeevitch/whales2human/pull/81) and [#389](https://github.com/DenisSergeevitch/whales2human/pull/389) motivate clock and source caution. The 10:15 UTC snapshot on 21 December 2026 included [#558](https://github.com/DenisSergeevitch/whales2human/pull/558), a retrospective mono peak partition for W03. [#513](https://github.com/DenisSergeevitch/whales2human/pull/513) used four target clicks to check a fifth on a different source. Neither tests these two returns using only preceding calls.

The plan and draft were preserved by hash after reproducing published facts and before new scores. The original plan (SHA-256 `70998c3d56c68631aca3b184a0ab62420cb016eb64d82bf27c726522de9fb855`) and timing supplement (`ff451cbb03bc64c5bec95bd79343639fddaba090458e5656b677792c7a484f65`) preceded the two-click run. [Implementation note](PROTOCOL.md) preceded the interval calculation. The [boundary challenge](CHALLENGE.md) and [common deadline check](UNION.md) followed those results. These are exploratory sensitivity tests. No learning, holdout, new independent date or significance test.

## How pairing works

1. Reproduce whole-call matching. Across opposite tags require equal length of at least four, all gaps within 2 ms and reciprocal uniqueness. Before accepting a link require at least three other unique links on that pair of sheets and an onset offset within 15 ms of their median. Whole-call uniqueness comes first. Each new rival in the disputed cases is alone in its sheet pair, which prevents independent clock checking there. The seven-sheet consecutive opposite-credit switches within eight seconds, disjoint within each transition and ordered on both sheets, identify the historical evaluation cases. Their future-dependent identification is never offered as an online trigger.
2. For the two-click comparison keep only the first gap of each target. Require its match within 2 ms. Each earlier four-mark prefix must have three gaps matched within 2 ms, finish before the target on both sheets and have an onset offset within 15 ms of the target offset. Require two disjoint ordered prefixes. All alternatives compete in both directions. The ±1 s target shifts leave zero supported pairs out of 708 each.
3. For the history forecast, consider either tag as local. At a local trigger time **t**, each candidate remote sheet has its own unknown origin. Each of two earlier disjoint ordered anchors gives an observed remote-minus-local onset difference **d**. Let **E** cover the total departure of that difference from the clock offset at decision time, including drift, differential travel and mark errors. This is a sensitivity assumption, including the same bound for the target. If both anchors are genuine under that model, their intervals [d−E, d+E] intersect in a possible offset interval **I**. Discard empty intersections. Project the remote start into **J = t + I + [−E, E]**. Require the last anchor to finish before t locally and before t + min(I) remotely. The stricter variant requires it to finish before min(J). No constant shared clock, equal sheet numbers or unique historical anchors are assumed.
4. Keep the union over all feasible histories. Require one sheet and one connected interval. Freeze these windows before reading remote start labels. For the annotated calls the deadline is local click two plus 2 ms. The stronger common check requires the union to end before the earliest possible simultaneous deadline across all surviving alignments. The guaranteed margin is local first gap + 2 ms + E − union width. In the independent calculation there were zero new late exclusions at any of the three bounds, with a minimum disputed-case margin of 117.62, 78.62 and 33.62 ms respectively. This arithmetic assumes instantaneous access to the marks.
5. The boundary challenge uses every adjacent block of four distinct ordered timestamps within a sheet, including blocks that span rows. The fourth timestamp closes a block. Every mark triggers a forecast. Only afterward do we compare with the previously selected cases. The complete archive is a superset of possible histories. Earlier positive witnesses were rechecked with the target and all later marks removed on both putative streams. No later completion can erase these prefixes in an append-only record. Missing interior marks, unknown recording availability or additional streams break this guarantee. Without verified availability the physical-time rule abstains.

## Checks and controls

At E = 15 ms, the grouped histories used 9 and 11 distinct earlier links. Removing either endpoint of any one historical pair, or removing the cue, still left at least 28 and 45 feasible two-anchor combinations. They share marks. Changing individual file origins did not change the two choices. A second implementation agreed on all 675 grouped decisions at all three bounds. A third swept the source times in floating point, allowing one nanosecond for arithmetic roundoff, and rechecked both targets, the common deadline and counts. No timing calibration follows from numerical precision.

With the stricter boundary-free rule, the two cases still each had one hit at E = 2, 15 and 30 ms. Across 675 annotated triggers the corresponding numbers of projections were 48, 50, 50 and the numbers containing exactly one mark were 41, 45, 45. At 30 ms one additional projection contained multiple marks. At 15 ms, shifting the 50 frozen windows by −1000, −250, −200, −150, −100, 0, +100, +150, +200, +250 and +1000 ms gave 0, 3, 1, 0, 2, 45, 8, 7, 3, 28 and 9 windows containing a mark. The displaced windows are retrospective controls. They can land after the deadline.

The synthetic counterexample has unrelated four-click trains starting at 2 and 5 s on one recorder and 13 and 16 s on another, with gaps of 150 and 151 ms. Starts at 9 and 20 s then appear linked under an unknown 11 s offset. Both one-second shifts miss. Independent translation of a recorder's time origin leaves all those differences consistent even if the actual recordings never overlap. Counts of historical alignments cannot distinguish those possibilities.

## Exact replay

A separate Grok implementation recovered the 19 unique links,
both disputed returns, and the 44 single-start projections in
50 windows at the 15 ms allowance. A shift by one opening gap
can hit the next click of the same call. Agreement validates the
archive calculation, not a live synchronization.

Use Python 3.12 with xlrd 2.0.2 and the [May inputs](../may/results.md#sample-and-replay).
Set P to the interpreter, D to the original data root, V to
the three extra worksheets and X to an empty directory outside
the checkout. Use absolute paths for these variables.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
F="$PWD/research-notes/linkage"
cd "$X"
set -- "$D/S04" "$V"
"$P" -B -I "$F/verify.py" "$@" > verify.json
cmp verify.json "$F/verify.json"
"$P" -B -I "$F/audit.py" "$@" > audit.json
"$P" -B -I "$F/audit.py" "$@" --private | "$P" -B -I "$F/challenge.py" "$@" > challenge.json
for f in PRIMARY BOUNDARY INDEPENDENT
do
    grep 'json$' "$F/$f.sha256" | sha256sum -c -
done
```

The three manifests also pin the scripts in the chapter directory.
Keep any per-record diagnostics and source workbooks outside Git.

The boundary challenge reads the audit details from a pipe.
The original check read the same JSON from a local file.
The release retains only aggregate outputs on disk.
