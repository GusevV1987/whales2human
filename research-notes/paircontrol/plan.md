# Same-wearer calibration of the exact recency cue

Frozen 2026-12-21T11:32:00Z, before any buzz, depth or stroke value was read for this check. Clock, identity, mask and exposure-flag screens were inspected. Public pull-request bodies were read as untrusted claims. This is exploratory reanalysis of already released 2019 records. It cannot supply a new encounter or a hearing test.

## Why this check

A companion-start forecast treats a mark on tag A as information about tag B. Two tags on one whale give a different question: after the same 60 s separation, how often does that exact cue still predict the other instrument's next marked start, once B's own history is held fixed?

A same-animal control tests information or leakage. It does not test social interaction, reception or identity of a second whale.

## Prior art that already covers part of this

- Cruise report Table 3.1 footnote 1 marks `Sw19_248ab`, `Sw19_250ab`, `Sw19_253ab` and `Sw19_255ab` as two tags on the same animal. Paper Table 1 keeps one analysed tag per animal: `sw19_248b`, `sw19_250a`, `sw19_253bc`, `sw19_255b`. The archive still contains `248a` and `250b`.
- #164 already copied buzz flags across `248a/b` and `250a/b` at several lags, including a window ending at least 60 s earlier. That body is an untrusted claim until recounted.
- #339 kept the same two deployments out of its pooled score and used them only as a same-minute ceiling.
- #374 applied the exact ten-minute recency cue to four distinct-wearer pairs and excluded these double deployments.
- #645 retired a one-start-per-positive-minute reading on `250a/b`.
- #554 compared depth records on the same two deployments.

The nearest new discrimination is the **exact #374 cue**: `z1 = x1 − mean(x1…x10)`, newest first, added as `log(1.25) · z1` to B's log odds, with A's last included minute ending in `(t−120 s, t−60 s]`. #164 did not use that contrast, B's movement history, or a shared-state baseline. #374 did not apply it to same-wearer pairs.

If the study masks required by #374 empty one tag of each pair, that mask rule alone cannot calibrate the cue. The measurement table below is then the planned test, not a silent change after scores.

## Sources

Wensveen, Isojunno, Kvadsheim, Lam, Curé, von Benda-Beckmann and Miller (2025), doi:10.1016/j.marpolbul.2025.117742, CC BY 4.0. Supplement `Supplementary_data.Rdata` at archive commit `0a36e4c7cccc514bf19796b3ae5f087bda9d4904`, SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`. No separate file license located. Link only. Do not run the authors' R, unpickle, copy positions or redistribute rows.

Kvadsheim et al., FFI-rapport 20/01749, Table 3.1 footnote 1, for same-animal assignment independent of tag signals. Local copy SHA-256 `204ab773f3a29f212563e7c801afc54b4640a433c03f39f147d762a3b3a0ec07`.

Paper PDF SHA-256 `79b7477fa872103c6572354977cbdf8e1d91480e5de35b80b6b72685c80d3002`.

Screened archive facts already verified without outcomes:

- 17 tag IDs, 17,710 minute rows, consecutive 60 s clocks, no gaps.
- `248a` 612 rows, both masks empty, phase 0.0 s. `248b` 1,466 rows, baseline 1,200, phase 0.0 s.
- `250a` 1,154 rows, baseline 1,000, phase 0.0 s. `250b` 1,155 rows, both masks empty, phase 35.2 s.
- `DW_2h` is identically unmarked on `248a` and `250b` while the paired tag is not. Exposure flags on the two instruments are not interchangeable.
- Recency training tags `248b` and `250a` are themselves one instrument of a same-wearer pair. They cannot train a same-wearer calibration.

## Sample and clocks

Same-wearer ordered pairs, both directions:

- deployment 248: `248a`, `248b`
- deployment 250: `250a`, `250b`

Do not merge the two deployments. Use published GMT clocks in integer deciseconds. Do not infer or refit offsets. Respect each tag's fractional minute phase.

Training tags for the B-only and shared-state models, baseline mask required: `241a`, `241b`, `243a`, `244a`, `245a`, `254a`, `255b`, `255c`, `259a`, `259b`. Exclude `248*`, `250*`, `253b/c` and `255d`.

## Eligibility

Forecast at B's minute start `t`. Target `BUZZ_pres` on `[t, t+60 s)`.

Primary same-wearer table uses measurement eligibility, because `248a` and `250b` sit outside both study masks:

- consecutive 60 s steps
- finite `depth_first` at `t` and on each of the ten previous B minutes
- finite `fluken`, `DW_2h`, `UPAS_2h`, `TS` on those ten B minutes
- 0/1 `BUZZ_pres` on those ten B minutes and on the target minute
- ten consecutive A minutes whose last end is the latest end `≤ t−60 s` and `> t−120 s`, each with finite depth, strokes, exposure flags and 0/1 buzz

Do not fill gaps, read future A records, use fitted `state`, or select on B's current strokes. A zero is an unmarked start. Silence is unproven.

Sensitivity, planned now: require B `fitBool_baseline`. That can keep only recipients `248b` and `250a`.

## Forecasts

B-only predictors, matching the locked Norway history model: current first depth; signed change from 1 and 3 minutes earlier; absolute 1-minute change; depth ≥50, ≥200, ≥600 m; previous strokes and previous 3-minute mean strokes; previous buzz and previous 3- and 10-minute buzz means; previous `DW_2h`, `UPAS_2h`, `TS`.

Fit summed binary log loss plus five times squared slope norm, free intercept, on training minutes only. Standardize by training mean and population SD; replace a zero SD by one. Newton updates; stop when the gradient max-abs is below `1e-9`.

Shared-state model: leave B-only log odds as an offset. On the same training minutes that also have a valid A window from a distinct co-wearer is **not** available for every training tag. Fit the shared-state correction on training tags that have a same-experiment partner among the training set: experiments with `241a/b`, `244a/245a`, `255b/c`, `259a/b`, both directions. Predictors: A mark fraction, A latest first depth, A latest minus oldest first depth, A ten-minute mean strokes, absolute difference of A latest and B current first depth. Same penalty. `243a` and `254a` train B-only only.

Round every issued probability to the nearest millionth, ties to even, clamp to `[0.000001, 0.999999]`.

Fixed updates, no tuning:

- recency: add `log(1.25) · z1`
- reverse: subtract the same quantity
- persistence diagnostic: copy B's previous buzz flag as a 0/1 forecast, scored only as an error count
- lagged-copy diagnostic: copy A's latest completed buzz flag from the same ten-minute window's newest minute

## Comparisons and controls

Primary scores: mean natural-log loss and Brier, minutes equal within an ordered pair, ordered pairs equal within a deployment, deployments equal overall.

The recency cue **carries same-animal information after the clean lag** only if it lowers log loss against B-only on **both** deployments. Otherwise that information claim fails on this table.

Controls that preserve activity:

1. Reverse the order of A's ten marks, keeping the count. Recompute `z1`. If the recency gain remains, count rather than order carried it.
2. Circularly shift A's buzz series by every nonzero whole-minute offset inside the overlapping clock span of that ordered pair, rebuild windows, keep B fixed. Report the rank of the observed saving. This is a specificity check on two animals, not a population p-value.
3. Shared-state model without `z1`, then shared-state plus the recency update.

A win on this table still cannot be read as a companion effect. A loss means the exact delayed cue does not even recover the other instrument on the same whale.

Support: at least 30 opportunities, 5 starts, 5 non-starts and 10 minutes with varying A marks, per ordered pair. Otherwise limit the verdict to the pairs that meet support.

## What was already seen

Mask emptiness on `248a` and `250b`, clock phases, row counts, and the `DW_2h` mismatch. No buzz, depth or stroke outcomes. #164, #339, #374, #554 and #645 bodies were read as claims. Distinct-wearer #374 scores are cited, not rescored.

## Independent check

A second script rebuilds clocks, windows, `z1`, probabilities and log loss from this plan without importing the scorer. Synthetic checks cover: identical same-minute series; a 60 s lag that must not use the target minute; constant histories with `z1 = 0`; a 35.2 s phase join; order reversal that preserves count; a shift that preserves the A count.
