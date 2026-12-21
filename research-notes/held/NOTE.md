# The three omitted May views do not support pulse-shape attribution

The pulse shape, energy and earlier audio all matched six
of six remaining disagreements. All six came from the same
recording. The extra views cannot support a unique advantage
for pulse shape.

21 December 2026. GusevV1987 with Grok and Codex. Compare
[the original 27 files](../pulse/CHAPTER.md). The release
enforces the six reported additional file hashes and the plan
digest. The first run recorded those checksums and the parent
verified them before the release replay.

The launch recount matches the published rule: shape breaks level/rhythm disagreements on **120 of 127**, same-window volume and the pre-click window on **117 of 127**. On the three 20 May 2018 files left out of that 27-file list, the same rule does not pull ahead of either rival once overlapping codas are set aside. Where shape is actually asked to choose, it ties same-window energy and the pre-click blank, 6 of 6.

These files are `sw140b` 19, 21 and 26. The public launch list omits them as overlapping views of the same date. They cannot stand in for the comparison with recorder sw140b removed.

## What was frozen

`FREEZE.md` was hashed before these scores (`4d88c8825b7a0512848c948871e2fb4b53f1fc0eddb6e8e22c1694718ce243b7`). The official five-mark rule and the 3 ms deadline stay as published. A window is inadmissible when its coda rows match a 20 May launch coda, or an earlier held file, under the project rule (equal click count, every gap under 2 ms), or when its four mark-to-mark gaps match a kept launch window the same way. Coverage failures would have been abstentions. None occurred. Ties within 1e-9 would count wrong. Letters are local to the file. Swapping the two history scores swaps the chosen letter; that check passed on every window.

A pass would have required at least one admissible disagreement, with causal shape strictly ahead of level, causal same-window volume, the pre-click blank and the timing-only alternation (ABAB continues as A, ABBA as B), and the same strict lead for the combined rules on the whole admissible set. Meeting that bar would still not be a new encounter.

## Launch recount

| Check | Count |
| --- | ---: |
| Rows, marks, five-mark windows | 758, 4,421, 4,313 |
| Other pattern, long span, close gap, reused row, kept | 3,910, 69, 8, 199, 127 |
| Shape when level and rhythm disagree | 120 |
| Level, rhythm, shape alone | 112, 102, 114 |
| Same-window volume, pre-click window | 117, 117 |
| Disagreements: shape, volume, pre-click, level, rhythm | 30, 27, 27, 22, 12 of 36 |
| Without sw140b: shape, volume, pre-click, level | 37, 37, 35, 36 of 38 |
| Samples after the 3 ms deadline | 1 window; dropping them leaves 120 |

NumPy, a plain Python dot product and SciPy's direct correlation agreed on every launch shape decision. The seven published mistake patterns match by file and choices. No kept pair from different launch files on one date repeats all four gaps within 2 ms.

The 30 ms control matches the published 110, and 20 of 36, when the peak search is repeated at the timestamp minus 30 ms. Shifting the already chosen pulse window back 30 ms without a new search scores 107 and 17. That reading was settled on the launch files. It is not used on the held files.

## Held views

| File | Coda rows matched | Kept windows | Admissible | Disagreements |
| --- | ---: | ---: | ---: | ---: |
| sw140b 19 | 9 of 13, all to sw140a, each unique | 1 | 0 | 0 |
| sw140b 21 | 13 of 19 to sw140a; 3 of those also match another row, including launch sw140b | 2 | 2 | 0 |
| sw140b 26 | 0 | 14 | 14 | 6 |

The four-gap screen used inside the original 127 finds **no** pair between a kept held window and a kept launch window. The coda-row screen is what shows the overlap. After these counts were fixed, the public launch README's spectral-change replay was checked as text. It expects 9 + 13 links on these overlapping views. This screen's matched rows total 22, split 9, 13 and 0. That agreement was not used to choose the 2 ms rule. File 19's only kept window is in the replay pile: level, shape, volume, the pre-click blank and the timing rule all match its worksheet letter. That is what an apparent success looks like on a coda already present on sw140a. It is not counted as confirmation.

File 21's two admissible windows are agreements of level and rhythm, so shape is not consulted. File 26 holds all six admissible disagreements.

On the 16 admissible windows, causal shape, published-window shape, causal volume, published volume and the pre-click blank, each combined with level and rhythm, score 16. Level scores 15 and the timing-only rule scores 15. On the six disagreements the split is shape 6, volume 6, pre-click 6, level 5, timing 5, rhythm 1. One letter is A and five are B, all matched by shape, volume and the pre-click blank. That unweighted mean is a description of these six windows, not a rate.

No admissible window reads a sample after the 3 ms deadline, so the causal trim changes nothing here. The strict-lead rule fails because shape ties volume and the blank.

## What a perfect-looking score would mean

A 16 of 16, or the perfect replay window, can be the same codas already scored on sw140a, a cue the annotators also used, energy in the analysis window, or sound from the 2 ms just before the pulse. The one level mistake that shape corrects on file 26 is also corrected by same-window volume and by the pre-click blank. The alternation rule does not make that correction. The audio evidence is not specific to the pulse.

All 16 admissible windows are still recorder sw140b on 20 May 2018. They do not replace the launch result in which, with sw140b removed, shape and same-window volume make the same assignments, 37 of 38.

## Limits

The 2 ms coda rule is the project's duplicate rule, not a localization. A larger path delay can hide a shared coda, which is why an unmatched file is not a new encounter. Three file-21 rows match more than one launch row, so those links are not unique. Sixteen windows and six disagreements share a recorder and a date. Worksheet letters are not caller identities across hydrophones. Nothing here shows who called, who heard the sound, or what either animal did next.

The program does not run the pull request's code. No click time, sample index or audio is included.

## Repeat

From this directory, with Python 3.12.3, NumPy 2.4.6, SciPy 1.15.3, soundfile 0.13.1 and xlrd 2.0.2:

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nice -n 18 \
  python3 -I -B held_stream.py LAUNCH_DIR HELD_XLS_DIR HELD_AUDIO_DIR \
  --out OUT_DIR --freeze FREEZE.md
```

`LAUNCH_DIR` holds the 27 first-sheet worksheets and mono 60 kHz FLACs named in the manifests below. `HELD_XLS_DIR` and `HELD_AUDIO_DIR` hold the three omitted files. The run prints `LAUNCH_OK` before any held tally and exits first if the launch counts move. This run's peak resident set was 354 MB.

`held_stream.py` SHA-256 `e174701225f3afb01d76c1db58f4f1a45470db4b9f1a3fcc7e5c05577a616903`.

Held files, SHA-256:

```
899236241eaf8ebbba5df1648f170f94a2526aa5f1d841ba1b4874f18fd08aa6  sw140b_Coda_19.xls
c46ecc57ed14c8db3d431ca5daae0f24ffbe02e5961b6ce598ac75f64a693905  sw140b_Coda_21.xls
a72d80f5bac98c06c2448113b9089054c76db4dd2186da975b06e4679fd272ea  sw140b_Coda_26.xls
9066371a27f38d9aceedba0a9815ae30a6c04ac57f4dcf89d163ae49fe1817c1  sw140b_Coda_19.flac
8ce8a330d56a47679daf59c1a81f8d82de29700bc5ab2c5b61084bb8bf7d4802  sw140b_Coda_21.flac
15b556994bd3897f26ce6b4d24bd95298dfac96f4f4fb9383d985355b461bfa7  sw140b_Coda_26.flac
```

Launch worksheet and audio SHA-256 values are the public S04 manifests compiled into `held_stream.py`. The run checks them before scoring.

## Sources

Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant, [Automatic detection and annotation of eastern Caribbean sperm whale codas](https://doi.org/10.1038/s41598-025-97009-z), *Scientific Reports* (2025). Field recordings by the Dominica Sperm Whale Project. The 27 launch files are the public S04 set. The project README omits `sw140b` 19, 21 and 26 as overlapping views, and a later replay on that page expects 9 + 13 links when those views are put back: [experiments/README.md](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/experiments/README.md) at the other-recordings list and the spectral-change replay.

The claim under test is [pull request 636](https://github.com/DenisSergeevitch/whales2human/pull/636) by @weals-theater. Plan: `913a69635b9066cefd71972ed390624728253ee7`. Result text: `cd9069a5c84a955c1d4dd586d0dfb06f1da2152f`. No separate dataset license was identified for the S04 folders. No audio is redistributed.
