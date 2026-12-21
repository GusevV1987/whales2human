# Commands

Python 3.11 or newer. Standard library only. Target placement is
`research-notes/completion`. The sibling input loader is
`../order/check.py`. Supply the pinned tables from an external data
root `D`. Do not copy those tables into this folder.

From this folder:

```
python3 -B -I test_toys.py
python3 -B -I reproduce.py --s19a "$D/S88A/dswp-2014-2016-retagged-maor-2025.csv" --s01 "$D/S01/sperm-whale-dialogues.csv"
```

`test_toys.py` must end with `TOYS 8 passed`.

`reproduce.py` checks both table hashes, rebuilds the development,
later and dialogue baselines, runs an empty-completion control, then
regenerates the 15-insertion certificate from the tables. It prints
aggregates only. Success ends with `CERTIFICATE_OK`.

Expected baseline: 256 issued, 77 paired, recency 47, resemblance 37.
Expected certificate: 15 added starts in 4 recordings, all 77 observed
paired orders unchanged, original forecasts 55 versus 56, completed
table 293 issued and 58 versus 59.

The regeneration is deterministic. It does not read a saved insertion
list. Prior exposure: the development tables and the 47/37 score were
already known when the completion rule was frozen.
