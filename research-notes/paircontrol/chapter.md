# Same-wearer calibration of the exact recency cue

Exploratory reanalysis, 21 December 2026. GusevV1987 with Grok and Codex. The plan was frozen before buzz, depth or stroke values were read for this check. A same-animal control tests information or leakage. It does not test social interaction, reception or a second whale.

## Verdict

The delayed recency cue improved the forecast on **one of two deployments** after a full minute of separation. Mean log loss versus the recipient-only history model fell on deployment 250 by 0.000192 and rose on deployment 248 by 0.001057. The frozen rule required a saving on **both** deployments. All four ordered pairs met the support rule.

A win would still not have been a companion effect. The split result leaves other delays and other measures of activity open.

## Why this check

A companion-start forecast treats a mark on tag A as information about tag B. Two tags on one whale ask a different question: after the same separation used for distinct wearers, how often does that cue still predict the other instrument's next marked start, once B's own history is held fixed?

Prior work already covered parts of the same records:

- Cruise report Table 3.1 footnote 1 marks `Sw19_248ab`, `Sw19_250ab`, `Sw19_253ab` and `Sw19_255ab` as two tags on the same animal.
- Paper Table 1 keeps one analysed tag per animal: `sw19_248b` and `sw19_250a`. The archive still contains `248a` and `250b`.
- #164 copied buzz flags across those two deployments at several lags, including a window ending at least 60 s earlier. Those counts were treated as untrusted until this table was rebuilt.
- #339 kept the same two deployments out of its pooled score and used them only as a same-minute ceiling.
- #374 applied the exact ten-minute recency cue to four distinct-wearer pairs and excluded these double deployments. Distinct-wearer scores are cited, not rescored: equal-group log loss 0.373167 to 0.373233.
- #554 compared depth records on the same two deployments.
- #645 retired a one-start-per-positive-minute reading on `250a/b`.

The nearest new discrimination is the exact #374 contrast: `z1 = x1 − mean(x1…x10)`, newest first, added as `log(1.25) · z1` to B's log odds, with A's last included minute ending in `(t−120 s, t−60 s]`.

The #374 baseline mask is empty on `248a` and `250b`. That mask rule alone cannot calibrate the cue. The primary table therefore uses measurement eligibility, as frozen in the plan. A sensitivity that requires B's baseline mask keeps only recipients `248b` and `250a`.

## Sources and credits

Wensveen, Isojunno, Kvadsheim, Lam, Curé, von Benda-Beckmann and Miller (2025), *Distance matters to sperm whales*, Marine Pollution Bulletin 214:117742, doi:10.1016/j.marpolbul.2025.117742, CC BY 4.0. The 3S-2019-OPS crews tagged and identified the animals. The study team marked terminal-buzz starts. Supplement `Supplementary_data.Rdata` at archive commit `0a36e4c7cccc514bf19796b3ae5f087bda9d4904`, SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`. No separate file license located. Link only. No rows, positions or author code are included. The authors' R was not run.

Kvadsheim et al., FFI-rapport 20/01749, Table 3.1 footnote 1, for same-animal assignment independent of tag signals. Report copy SHA-256 `204ab773f3a29f212563e7c801afc54b4640a433c03f39f147d762a3b3a0ec07`.

Paper PDF SHA-256 `79b7477fa872103c6572354977cbdf8e1d91480e5de35b80b6b72685c80d3002`. Plan SHA-256 `daf4199b55a75bd00069d73f1781147fcb327499ba3c1e3dc4d297bb0070f9bf`.

Untrusted prior-art bodies, cited as claims: [#164](https://github.com/DenisSergeevitch/whales2human/pull/164), [#339](https://github.com/DenisSergeevitch/whales2human/pull/339), [#374](https://github.com/DenisSergeevitch/whales2human/pull/374), [#554](https://github.com/DenisSergeevitch/whales2human/pull/554), [#645](https://github.com/DenisSergeevitch/whales2human/pull/645). Snapshot of 645 pull-request records, SHA-256 `d3ec0e1834f36aac4e484dc8e30b7d59e743ada895d8df485ee881dc6a578058`.

## Sample, clocks and exposure

Published GMT clocks were used in integer deciseconds. Offsets were not refit.

| Tag | Minutes | Baseline mask | Phase |
|---|---:|---:|---:|
| 248a | 612 | 0 | 0.0 s |
| 248b | 1,466 | 1,200 | 0.0 s |
| 250a | 1,154 | 1,000 | 0.0 s |
| 250b | 1,155 | 0 | 35.2 s |

`DW_2h` is identically unmarked on `248a` and `250b` while the paired tag is not. Exposure flags on the two instruments are not interchangeable. Recency training tags `248b` and `250a` are themselves one instrument of a same-wearer pair, so they did not train this calibration.

B-only training used `241a/b`, `243a`, `244a`, `245a`, `254a`, `255b/c` and `259a/b` with the baseline mask: 8,950 minutes, 2,468 marked starts. Shared-state training used the distinct-wearer pairs `241a/b`, `244a/245a`, `255b/c` and `259a/b`: 3,838 minutes, 1,142 starts. That shared-state count matches the distinct-wearer recency table.

A zero is an unmarked start. Silence is unproven. No positions were read.

## Primary scores

Minutes equal within an ordered pair, ordered pairs equal within a deployment. Saving is B-only log loss minus recency log loss. Positive is better.

| Ordered pair | Minutes | Starts | Varying A | B-only log loss | Recency saving | Reverse-order saving |
|---|---:|---:|---:|---:|---:|---:|
| 248a → 248b | 551 | 229 | 383 | 0.372074 | −0.001007 | −0.000277 |
| 248b → 248a | 549 | 229 | 383 | 0.373774 | −0.001108 | −0.000215 |
| 250a → 250b | 1,138 | 363 | 733 | 0.384478 | −0.000107 | +0.000331 |
| 250b → 250a | 1,134 | 368 | 724 | 0.386503 | +0.000492 | +0.000966 |
| Deployment 248, equal directions |  |  |  |  | −0.001057 |  |
| Deployment 250, equal directions |  |  |  |  | +0.000192 |  |
| Two deployments equally |  |  |  |  | −0.000433 |  |

The reverse sign of the same cue also failed to help deployment 248. On deployment 250, reversing A's ten-minute order, which keeps the mark count, saved more than the true order. Count, not recency order, is the stronger remaining description of the small 250 change.

The shared-state model without `z1` raised log loss against B-only on every ordered pair. Adding the recency update to that shared-state baseline did not repair deployment 248.

On this eligibility table, copying B's previous flag missed 153 of 551 on 248a → 248b and 250 of 1,138 on 250a → 250b. Copying A's latest completed flag from the lagged window missed 141 and 269. Those diagnostics are not a recount of #164's 558 and 1,144 cases.

## Controls that preserve activity

Circular shifts rotated A's buzz flags inside the overlapping clock span and kept B fixed. Rank fraction counts shifts whose saving was at least as large as the observed saving, including the observed alignment in the denominator.

| Ordered pair | Usable shifts | Shifts beating or tying | Rank fraction |
|---|---:|---:|---:|
| 248a → 248b | 562 | 368 | 0.655 |
| 248b → 248a | 562 | 383 | 0.682 |
| 250a → 250b | 1,145 | 420 | 0.367 |
| 250b → 250a | 1,145 | 180 | 0.158 |

These ranks are a specificity check on two animals, not a population p-value. The only direction with a positive primary saving, 250b → 250a, was not extreme among its shifts.

Mask sensitivity: requiring B's baseline mask left 393 minutes on 248a → 248b, saving −0.001336, and 970 minutes on 250b → 250a, saving +0.000765. Recipients `248a` and `250b` had no eligible minutes. The both-deployment rule still fails.

## Limits

Two animals, already released records, minute marks, no hearing test, no independent encounter. Shared dive stage, annotation practice and instrument differences remain possible. A same-animal loss does not prove that two whales ignore one another. Distinct-wearer #374 scores stay as previously reported.

## Replay

Place the pinned supplement at a path `DATA`. Use a new external directory X for output. Run from this folder.

```sh
python3 -B -I synth.py
python3 -B -I score.py "$DATA" --plan plan.md --out "$X/results.json"
python3 -B -I check.py "$DATA" --plan plan.md --score "$X/results.json"
python3 -B -I check_shifts.py "$DATA" --plan plan.md --score "$X/results.json"
```

`synth.py` checks the lag, a 35.2 s phase join, idle `z1` on constant histories, order reversal and count-preserving shifts. `check.py` rebuilds clocks, windows, probabilities and primary log loss without importing the scorer. `check_shifts.py` rebuilds the circular-shift ranks. Both replays matched the frozen scores.
