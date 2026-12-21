# Commands

Python 3.11 or newer. Standard library only. Run from this folder with the external data root D and a fresh output directory X. The source ledger calls the retagged table S19A. Place it under the earlier folder name S88A for this replay.

```sh
python3 -I check.py --synthetic-only
python3 -I check.py --s19a "$D/S88A/dswp-2014-2016-retagged-maor-2025.csv" --s01 "$D/S01/sperm-whale-dialogues.csv" --out "$X/results.json"
```

`--synthetic-only` must print `SYNTHETIC_OK` before any table score.
The second command checks the two SHA-256 values in METHOD.md, rebuilds
the both-return cascade, scores the prior-only issued set, and writes
the issued-set bounds. A reverse decimal scan is included and must agree.

Expected development rebuild: 2,462 starts, 256 issued, 77 paired
returns, recency 47, resemblance 37, issued-set difference −60 to +80.
Expected later rebuild: 609 starts, 27 issued, 4 paired returns.

Do not treat a missing mark as silence. Do not execute other downloaded
code as part of this check.
