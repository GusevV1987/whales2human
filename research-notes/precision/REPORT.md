# Midpoint timing on the reused May recordings

**Verdict: `coarse_not_fine`.** The loudest sample within 250 ms falls inside the predicted interval on 33 of 39 resolved rows. The coarse bar needs 32. It is within 3 ms of the midpoint on 25 of 39. The fine bar needs 32. Median absolute error 2.408 ms.

Coarse coverage is that neighborhood peak inside the issued interval. Fine timing is the same peak within 3 ms of the midpoint. The median is inside 3 ms and the 80 percent count is not. That is the dissociation. Counts at 2 ms and 15 ms do not change the verdict.

This is exploratory. The recordings were already used for the annotation linkage, the pulse-shape recount, the three held views, and the raw-pressure screen. Not a new encounter. A peak time is not a caller, a listener, or a second animal.

GusevV1987 with Grok and a Codex replay on 21 December 2026.
See [the earlier pressure check](../rawlink/REPORT.md) and
[the projection calculation](../linkage/REPORT.md). A broader
window can catch a pulse that misses a tight predicted instant.

## Gates

Synthetic seed 1380252, 200 draws: center impulse exact 200/200, off-center +15 ms exact 200/200, empty noise within 3 ms 25/200, empty median 16.75 ms.

Local symmetric ±30 ms control: 41 of 42 within 3 ms, median 0.033 ms, bar True. Unresolved {'split': 1, 'clipped': 7}.

Matched +1 s null: 1 of 40 within 3 ms, median 23.567 ms, bar False. Unresolved {'split': 7, 'clipped': 3}.

The earlier asymmetric issuing-recorder cut remains failed (2 of 44 above 2, median ratio 0.98). The earlier +0.25 s pressure shift remains failed (22 of 48 above 2, median ratio 1.47). This symmetric window does not repair that ladder. Remote marks were not used to keep or drop rows, including the six with no remote start.

## Remote timing

| Scale | Count |
| --- | ---: |
| Resolved neighborhood windows | 39 |
| Inside the issued interval | 33 |
| Within 15 ms | 33 |
| Within 3 ms | 25 |
| Within 2 ms | 14 |
| Median / lower quarter / upper quarter, ms | 2.408 / 1.242 / 4.5 |

Unresolved neighborhood windows: {'clipped': 8, 'split': 3}. Mean share of the neighborhood's samples inside the interval: 0.125. A uniform index would land inside about that often, and within 3 ms about 1 percent of the time.

Same-interval search: 33 of 42 within 3 ms (the bar needs 34), median 2.025 ms. Uniform benchmark, median of width/4: 16.012 ms. Beaten by at least 1 ms: True.

Leave-one-remote-file-out median range, ms: [2.392, 2.392]. Step flipped: False. Largest remote file's share of resolved rows: 0.282. Issuing side a: 20 of 22 inside, 15 within 3 ms. Side b: 13 of 17 inside, 10 within 3 ms. Side b alone does not clear 80 percent inside. The frozen suffix checks the 3 ms bar, which both sides miss.

## Competitors

The fine bar was not met, so these flags were not applied: ['unresolved:bias', 'unresolved:later'].

On the rows where five earlier pair-mates exist, the midpoint median is 2.367 ms and the pair-slot constant median is 2.208 ms (n 19). A bias correction of the midpoint moves 2.367 ms to 1.583 ms (n 19). A later residual moves 2.742 ms to 2.092 ms (n 19). None of these reaches the minimum of 20 rows, so none can pass or rescue the 3 ms claim. Within each of the four pairs the midpoint offset itself spans at most 3.1 ms, while the four pair offsets differ by seconds. The pair constant is almost the same prediction as the midpoint. It does not add a finer clock.

Point-shift medians, ms: {'+1000': 999.217, '+15': 15.033, '+250': 249.217, '+30': 30.033, '-1000': 1000.783, '-15': 16.242, '-250': 250.783, '-30': 31.242}. Narrow re-search medians, ms: {'+1000': 55.029, '+250': 16.617, '-1000': 68.012, '-250': 49.875}.

## Recomputed pressure ratio, not a ladder step

Issued interval against the equal-length moment before it: 47 of 49 ratios above 2, median 519.312. Unbounded ratios: 0. Unresolved: {'clipped_control': 1}. The tolerance was not chosen from this number.

## Limits

One day, two recorders, dependent intervals, unknown clock and travel time. Samples are uncalibrated 16-bit values, not pascals. 11 neighborhood windows were clipped or split and are in neither count. These rows are not independent trials. No species-level claim and no identity claim follows.

## Plan digests

This edited report interprets the numerical output. The program
reproduces the JSON. Use two empty external folders as below.
The historical plan references an empty working folder and its
example cannot be used where the report already exists.

Two digests name two files. This folder's `PLAN.md`, the file this run read, has SHA-256 `9eb5d37c106d5b2e01ac1326eefd7ab0da237dc16af069bcc072df6184e1ba44`.
The pre-portability freeze has SHA-256 `36687fe879043e591f16e0de5c387dc2969dbe2826fb2c47e38ea4f890913784`.
This `PLAN.md` is the portability edit. Its digest is not the pre-portability freeze.
The pre-portability bytes were recovered, match `36687fe879043e591f16e0de5c387dc2969dbe2826fb2c47e38ea4f890913784`, and are kept outside this public folder.
Token `FROZEN-PRECISION-1` and the thresholds, ladder, competitors, and rejection list were left as written.
The only change is the Replay section.

The original command assumed a particular directory layout.
The release now checks the digest of the portable plan.
Use two folders of regular files (no symlinks) for the original and additional workbooks
and the two corresponding audio folders from [the extra-view
check](../held/NOTE.md#repeat). Run the following from this
chapter's directory with two empty external folders. Keep the
per-record diagnostic folder outside the checkout.

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nice -n 18 \
  python3 -B -I measure.py \
  --audit ../linkage/audit.py --plan PLAN.md \
  --sheets LAUNCH_XLS --sheets HELD_XLS \
  --audio LAUNCH_FLAC --audio HELD_FLAC \
  --manifest ../pulse/HASHES.txt --manifest ../held/NOTE.md \
  --out OUTPUT_DIR --diag DIAG_DIR
```

The output summary reports runtime-dependent memory. The
comparison itself uses the same rows and thresholds.

## Credits

Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant, [Automatic detection and annotation of eastern Caribbean sperm whale codas](https://doi.org/10.1038/s41598-025-97009-z), *Scientific Reports* (2025). Field recordings by the Dominica Sperm Whale Project. Worksheets and audio from the authors' archive. No separate dataset license was identified for those folders. No audio and no individual interval is included. Pull-request code was not run.
