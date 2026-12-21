# Replay and checks

S01 annotations from Sharma and colleagues and S06 pressure from Jacobs and colleagues supply the [main calculation](REPORT.md). Credit and terms below, with the root ledger at [../../SOURCES.md](../../SOURCES.md). No original rows, sensor values, audio or coordinates are distributed. The tests reuse known outcomes. The plans are local SHA-256 snapshots, without an external timestamp.

Two calculations are credited. The first public ceiling used the five-second rate at the wearer sample and scored 146/100/83/4. An independent recount used the frozen #539 speed and scored 146/101/84/4, with the same four lead-and-level marks and the same delayed forecast. This package keeps the frozen speed for the ceiling wearer gate and keeps the five-second rate for level motion and the forecast.

## Exposure and plan deviations

The frozen [plan](PLAN.md), [details](DETAILS.md), [challenges](CHALLENGE.md), [timing note](TIMING.md) and [role audit](LABELS.md) are unchanged. Prior exposure includes #539, #541, F02 and the first scores recorded in CHALLENGE.md. This correction was written after those first scores, the independent recount and the later speed-convention check. CHALLENGE.md remains the historical first-score record.

The plan requires #539 speed `(depth[i−10] − depth[i−60]) / 5` at wearer sample `i = round(10 × onset)`. The first ceiling scripts used `(depth[i] − depth[i−50]) / 5`. That was a deviation from the frozen wearer gate. The later test, the lead test, the trailing median, the round index and the forecast path were left as first implemented. The D2 speed-only grouping still uses the onset five-second rate; it is a separate check, not the ceiling gate.

## Run

Use Python 3.12.3, NumPy 2.4.6 and SciPy 1.15.3. From this package directory, set `DATA` to an external input root. The root contains `data/S01/`, `data/S88A/`, `tagclock/tags/` and `tagclock/tag-list.tsv` (columns name, size, sha256, tab-separated). The 20 S06 names in [inputs.sha256](inputs.sha256) map to the tags directory. The other names map under data. No network access is required. Commands use that external root. They contain no absolute paths.

```sh
sha256sum -c PUBLIC.sha256
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -I selftest.py
python3 -B -I forecast.py "$DATA"
python3 -B -I check.py "$DATA"
python3 -B -I locate.py "$DATA"
```

`selftest.py` needs no data. It checks that a finished step descent can make the #539 speed 1.2 m/s while the onset five-second rate is 0, and that lead uses the earliest raw sample `i−64`.

For the optional F02 comparison, supply a local text file of the two public S01 row numbers from [F02](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/theories/failed/descent-command.md), whitespace separated, header counted as 1. Append `--references` and that private file to the last two commands. Keep all command logs local. Only `--details` adds full row locators.

## What to verify

- The first 21 input pins match [@AnvarBakiyev’s manifest](https://github.com/AnvarBakiyev/whales2human/blob/f298f3959ff75671011f234d63d9197052c7bce9/experiments/w02-companions.sha256). All are 10 Hz for pressure. The 12.5 Hz files are outside this claim. Read only MAT variable `p`, one tag at a time. Tag-local clocks are never UTC.
- In [the original code](https://github.com/AnvarBakiyev/whales2human/blob/f298f3959ff75671011f234d63d9197052c7bce9/experiments/w02_companions.py#L23-L88), the trailing five-sample median at i−60 needs raw samples i−64 to i−60. Thus click five must occur strictly before (i−64)/10 with i the wearer onset rounded to the nearest sample. Dividing each opening gap by the first four gaps’ sum must give 0.20–0.30 inclusive. Decimal and floating rules agreed throughout. The ceiling counts each regular annotation once. It is a conditional upper bound on recorded labels and nominal clock, without claiming the onset of a physical dive.
- Original timing and the [documented 133a correction](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/theories/failed/recipient-pace.md) give 146 → 101 → 84 → 4. The first three stages allow at most 59, 42 and 36 non-overlapping 20 s windows summing over tags, the last just one. [#488](https://github.com/DenisSergeevitch/whales2human/pull/488)'s two 091 offsets also leave all four counts unchanged. The fifth-only speed guard leaves six, whether requiring full lead or just an earlier fifth. The four main candidates share one excerpt. Two have an earlier regular comparison cue. The first onset-rate gate gave 100 later marks, 83 fully leading marks, capacities 41 and 35, and five fifth-only marks.
- In 3,840 source rows, 200 are outside the 20 deployments. The primary panel uses one tag per date, last suffix, and omits uncertain 091. Of 2,602 rows, 904 were wearer marks and 273 too short or invalid. Of 1,425 non-wearer prefixes, 698 lacked a qualifying prior, 84 had competing clicks and 340 failed the motion guard. Of 303 remaining, 219 were displaced by the 20 s reservation. None lacked follow-up. Eight retained windows had flat recent pressure. No retained window ended past the last depth >10 m. The latter is a retrospective flag only.
- Grouped by recording date, every training set excludes all views of the scored day. The primary update used 1/22 → 2/23 on seven regular cases on three dates. Date sign reference 128/128 at least as favorable. Leaving out each scored date and refitting gave gains −.000593 to −.000364. Earlier and current regularity differed on seven of 70 lag comparisons across four dates. They had no events. Only seven possible local pairs across two dates met the matching limits even before spacing. They reuse marks. The planned minimum was three dates. Both-cue support was 3/4 required dates and event support 0/3. No confidence claim from dependent windows.
- Before lockout the primary panel has four delayed positives, all nonregular. One is F02 row 932. Without a reference list, `locate.py` prints `references not supplied`. With rows 932 and 1784 it counts one previously reported reference positive.

| Panel | Regular events | Other events | Dates | History → updated Brier |
|---|---:|---:|---:|---:|
| Primary | 0/7 | 0/77 | 7 | .002066 → .002574 |
| First suffix | 0/8 | 1/101 | 5 | .033428 → .034937 |
| Restore 091 at nominal time | 0/7 | 0/77 | 7 | .002066 → .002574 |
| Exclude recent wearer starts | 0/5 | 0/44 | 7 | .002066 → .002502 |

`check.py` independently rebuilds the time join, the two speeds, primary and sensitivity selections and pair sets. `locate.py` uses the original scorer for post hoc context. The timing-only D2 superset contained seven candidates, all different dates. Eight source rows linked directly to the calendar, six by exact tag, onset, count and active gaps. The speed-only grouping is compatible with 2/3 and 0/4. Pitch was never read. Nearest qualifying context, using a future marker or trimming at last deep pressure, would all compromise a prospective forecast. No such criterion selects new forecasts.

Expected public stdout includes `bound published near 146`, `later_start 101`, `full_lead 84`, `possible 4`, `primary N 84`, gain about −0.000508, `verdict inconclusive, insufficient support`, checker stages 146/101/84/4 with fifth-only loose 6, and locator `primary kept, delayed events 84 0` with `pre-lockout positives 4`.

Necessary file pins, SHA-256:

- `inputs.sha256` `1384bb4d09bb7976503eef8d183111ecad2e44d9f5d0e34c764572303d8ecc9e`
- S01 dialogues `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`
- S88A retagged table `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
- Frozen PLAN `574426b27499d7bbb5bbb437be7aa0a34eaff014590c6bc59e6152f425a74c37`
- The remaining package hashes are in [PUBLIC.sha256](PUBLIC.sha256).

## Credits and terms

- **S01** — Pratyusha Sharma, Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba and Jacob Andreas with Project CETI and DSWP, [Contextual and combinatorial structure in sperm whale vocalisations](https://doi.org/10.1038/s41467-024-47221-8), 2024. [Revision 7228c8e](https://github.com/Project-CETI/sw-combinatoriality/tree/7228c8eed2cc27ddd23b74c51aeccec9d762389e). Dialogue starts, gaps, local roles and catalogue calendar. The [project ledger](../../SOURCES.md#s01-dominica-dialogues) lists the matching [Zenodo dialogue copy](https://doi.org/10.5281/zenodo.10817697) as CC BY 4.0. Separate repository terms unclear. Link only.
- **S06** — Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, [The active space of sperm whale codas](https://doi.org/10.1242/jeb.246442), 2024. [Mendeley Data v2](https://data.mendeley.com/datasets/msvscjgtfp/2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Pressure transformed into trailing medians, changes and aggregate eligibility counts. Release limits and the probability update follow [#2](https://github.com/DenisSergeevitch/whales2human/pull/2). Ledger: [S06](../../SOURCES.md#s06-depth-and-posture).
- **S19A** (local folder S88A) — Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, [Exploring statistical relations between coda sequences of Dominica sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665), 2026. DSWP recordings, [retagging at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/tree/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93). Calendar and role cross-checks on overlapping data. Repository Apache 2.0, separate data terms unclear. Link only. Ledger: [S19A](../../SOURCES.md#s19a-retagged-deployment).
