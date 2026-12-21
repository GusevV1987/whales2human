# Reproduce a measurement

Use the project root as the working directory. Pick one question.
Only the Pacific studies have a long chain of shared inputs. **Do
not download a survey just to inspect the logic.** The offline
[map](evidence-map.html) and [echo example](echo-model.html) run
without Python, a network or a login. Download the HTML file and
open it in a browser. The repository's file viewer shows source.

## Quick checks without any recordings

Use Python 3.12.3. The first two commands use the standard library.
For the next checks use the Pacific environment below with Clarabel 0.11.1. Run with that environment’s Python 3.12.3.

```sh
python3 -I research-notes/map/test_map.py
python3 -I research-notes/alternation/strength.py
python3 -I research-notes/rotation/method/rotation_test.py
python3 -I research-notes/angles/fixtures.py
python3 -I research-notes/cross/score.py --test
```

The alternation check counts 3,320 small train pairs. The rotation
check uses five pulses that fit each path separately at 30°/s but
fail together at 36°/s. It also checks 1,440 simple rotating
receivers and 500 reductions to three dimensions. These are tests
of the measurement methods.

| Question | Recommended starting point | Additional input |
| --- | --- | --- |
| Could assignment alone explain the overlap? | [Birth selection](https://github.com/GusevV1987/whales2human/blob/13a838264b3534b71a8abe1c25c9763e740a330b/experiments/README.md#masked-overlap-check) | One annotated birth table. The optional model comparison also needs two dialogue tables. |
| Does the timing rule transfer? | [Martinique](martinique/results.md) | One 286,508-byte supplement. Use openpyxl 3.1.5. |
| Is a high alternation rate surprising? | [Mediterranean](alternation/results.md#reproduce) | The [BOMBYX examples](https://github.com/GusevV1987/whales2human/blob/74a816a5ab58989705cf8c7de4f4c90315479b3a/experiments/README.md#bombyx-two-gaps) |
| Could two paths come from fixed directions? | [Rotation](rotation/results.md#replay) | BOMBYX WAV 2 and the 21 California files below, plus Clarabel 0.11.1 |
| Can a buzz predict a change in movement? | [Movement](movement/results.md#replay) | Pinned S160W supplement. The chapter gives its own environment. |
| What would the birth clock have to show? | [Timing](clock.md#replay-without-restricted-data) | S05 and the published clip listing. The optional MOV check is separate. |

For older tests with the name S88A, use a copy of the public
S19A CSV in `$D/S88A/dswp-2014-2016-retagged-maor-2025.csv`.
The [later birth replay](https://github.com/DenisSergeevitch/whales2human/pull/437)
uses the same bytes under `$D/Assayag/roles.csv`.

## Pacific studies in order

P is an absolute path to a Python 3.12.3 interpreter with NumPy
2.4.6, SciPy 1.15.3 and SoundFile 0.13.1. Install only the packages
required by the chosen study in an isolated environment outside
the project. Check data terms and available space first. For the
complete Pacific chain allow at least 25 GB for files, plus working
space and several hours of computation. The 46-file Hawaii study
and 7.87 GB Guadeloupe ZIP are separate.

Use an empty external directory D. Set X to another fresh output
directory. Never mix cached case ledgers from different versions.
Run Bash with assertions enabled. The exact detector pins are
[included here](locked/README.md). Use a directory containing
only the reviewed methods and their manifest.

```sh
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
K="$PWD/research-notes/locked"
M="$K"
(cd "$K" && sha256sum -c versions.sha256)
D=$(mktemp -d)
X=$(mktemp -d)
mkdir -p "$D/pascal" "$D/cces/coverage" "$D/cces/data" \
  "$D/cces/reserved" "$D/cces/official" "$D/repeat" \
  "$D/background" "$D/series" "$D/reflection"
```

1. **2016 PASCAL.** Follow the [first replay](pascal/record.md#replay).
   In that chapter only, its local D is the `pascal` subdirectory.
   Run those commands in a subshell with `D="$D/pascal"` so the
   later stages can find `timing.csv`, `test.jsonl` and the files
   under `pascal/data`. Leave K as above.
2. **2018 California.** The [91-file extension](repeat/results.md#reproduce)
   starts with the inventory, pilot audio, test audio and fresh
   simulations. After those four commands, create the two official
   result files as below, then finish that chapter's commands.
   Its early `ten.py` step prints JSON. To reuse it, redirect
   stdout to `"$D/repeat/ten.json"` as in the pilot chapter.
3. **Controls and transfer.** Follow the [matched control](background/results.md)
   and [additional PASCAL files](series/results.md#checks-and-replay).
   Preserve the raw frame counts even when a file slightly exceeds
   120 seconds. The interval check separately protects the
   edges of the first two minutes.
4. **Analysis.** For a single-pulse example run the
   [development check](reflection/pilot.md) and then
   [the interval analysis](reflection/results.md#replay). For
   the independent failure modes, follow [level](beam/results.md),
   [ordering](cross/results.md#replay) and [instability](angles/results.md#replay).
   The latter two can share identical `history` files. Use the
   original 50 kHz second WAV as WAV for the separate Mediterranean
   check. It never becomes a Pacific date.

The two commands within step 2 are

```sh
"$P" -I "$K/cc_pace.py" "$D/cces/data" pilot "$D/cces/official/pilot.jsonl"
"$P" -I "$K/cc_pace.py" "$D/cces/reserved" test "$D/cces/official/test.jsonl" \
  --checks "$D/cces/official/fresh.json"
```

Expect the 21 test files to yield 125 paired opportunities and
102 scored returns on four dates. Do not discard the 23 unresolved
opportunities. If any input hash differs, stop that replay and
identify the changed input. A new version is a new measurement.

## Credits and limits

For the California recordings and spacing see [NOAA NCEI](https://doi.org/10.25921/dyh7-sb91)
and [Simonis et al.](https://doi.org/10.25923/w5xx-jz73).
For 2016 use the [PASCAL release](https://doi.org/10.25921/nbme-wn64).
Credit [Rankin et al.](https://github.com/SAEL-SWFSC/Adrift/tree/b2a26508f8e19e3606fb503770e9b51c05ca07d9)
for the CC0 companion data and scripts. The audio remains subject
to the individual archives' terms. These notes do not confer a
recording license. Use the public files at their original sources
and do not redistribute sensitive locations.

D, K, M, P, WAV and X in the text are shell variables. Each
independent chapter can use its own D. Do not run untrusted code
or supplied notebooks. A match of two calculations on the same
files verifies repeatability. It does not create another encounter.
