# A louder pulse one step before a projected clash did not hold

**The frozen +1 dB rule is retired on the primary 2018 sample.** On four dates with enough near and far scores, adding 1 dB to the last measured B level raised date-equal absolute error from 1.912 dB to 2.198 dB. The saving against repeating the last level was **−0.286 dB** on channel 0 and **−0.218 dB** on channel 1. Both miss the 0.1 dB bar. The same step lost to the other named near forecasts and did not beat the far-group placebo.

The 2016 samples stay **inconclusive**. No 2016 date had five near scores and five far scores. This is a detector-level reanalysis of recorded pulse strength. It does not measure source level at an animal, and it does not show a response or a signal.

[Plan](plan.md) · [Echo design check](controls.md) · [California timing study](https://github.com/DenisSergeevitch/whales2human/pull/279) · [2018 follow-up](../repeat/results.md) · [2016 transfer](../pascal/record.md) · [Later 2016 files](../series/results.md)

## Frozen forecast

The [plan](plan.md) asked whether B is slightly louder one pulse before a later B pulse is projected to fall near A. Only earlier marks enter the decision. Near requires D1 of at least 100 ms and D2 of at most 50 ms. Far requires D2 of at least 150 ms. Level is 10 log10 of mean square after a causal 22–45 kHz filter, from −0.5 ms to +1 ms on the native clock. The detector used 3–20 kHz. Dates with at least five scores in each group count equally. Transfer needs three such dates on two recorder systems. A within-instrument check needs three dates on one system.

## Sources, clocks and detector

NOAA collected the [2018 California Current audio](https://doi.org/10.25921/dyh7-sb91) and the [2016 PASCAL audio](https://doi.org/10.25921/nbme-wn64). Equipment notes are in the [2018 survey report](https://doi.org/10.25923/w5xx-jz73) and [BOEM 2018-025](https://www.boem.gov/sites/default/files/environmental-stewardship/Environmental-Studies/Pacific-Region/Studies/BOEM-2018-025.pdf). Marks come from [Adrift](https://github.com/SAEL-SWFSC/Adrift/tree/b2a26508f8e19e3606fb503770e9b51c05ca07d9), CC0. Keep recordings outside the public tree. Credits, hashes and the first-minute clock live in the [2018 plan](../background/plan.md), the [2016 plan](../pascal/plan.md) and the [locked detector](../locked/README.md) at [651d4bd](https://github.com/GusevV1987/whales2human/commit/651d4bdb6da000fa6e4b4da74685c94671bdd3f0).

## Attempt denominators

The primary 2018 set is 137 files after omitting 10 August. One file failed the clock. The rest gave 696 paired rows and 38 near plus 196 far scored returns. Like dates were 1 August and 10, 13 and 14 November 2018, with 37 near and 161 far scores on one SM3M recorder family.

The older 2016 comparison kept 17 files after the [midnight-boundary exclusion](../series/midnight.md). Five passed the clock. All 168 paired rows came from 23 September 2016, with 3 near and 24 far scores. The other two 2016 sets never reached a like date.

| Sample | Files | Clock passes | Paired rows | Like dates | Verdict |
| --- | ---: | ---: | ---: | ---: | --- |
| 2018 primary | 137 | 136 | 696 | 4 | retire |
| Older 2016 comparison | 17 | 5 | 168 | 0 | inconclusive |
| Other 2016 dates | 17 | 7 | 0 | 0 | inconclusive |
| More files on seen 2016 dates | 162 | 30 | 63 | 0 | inconclusive |

## Primary scores

Channel 0, 22–45 kHz, 37 near scores, dates weighted equally.

| Forecast | Mean absolute error, dB |
| --- | ---: |
| Repeat last level | 1.912 |
| Last level minus 1 dB | 1.991 |
| Last level plus 1 dB | 2.198 |
| Last level plus half the previous change | 2.306 |
| Median of the last four B levels | 2.346 |

The far-placebo saving was −0.169 dB. Dropping any one like date left the near saving between −0.206 dB and −0.395 dB. Transfer coverage failed on one recorder family. Within-instrument coverage was met, and the comparison gates still rejected the rule.

## Controls and failures

The strongest false-positive path is an echo or a later clash scored as B. A generated overlap raised the later window by 6.021 dB, while the early window stayed unchanged. Matched near and far pairs kept 23 cases, with savings −0.326 dB and −0.157 dB.

Excluding one clipped score left −0.266 dB. The 6 dB check kept three dates and −0.254 dB. The 3–20 kHz band gave −0.323 dB. Isolated peaks gave −0.423 dB. Disjoint sets gave −0.219 dB and −0.355 dB. Window halves disagreed with the full-window change by more than 0.1 dB on 36 of 37 like-date near scores. The missing-return lower bound was −0.368 dB. Those 37 scores reused 52 mark slots.

## Limits and sensitivity

A projected clash is a timing forecast from earlier marks. Frequency bands share sound and noise. Whole UTC dates are the comparison unit. The 2016 labels were unverified. None of these tables identifies a caller, a listener, or a species. The retire verdict is stable to clipping, the low band, isolation, disjoint sets and date omission.

## Reproduction

Prepare D with the commands in the [2018 follow-up](../repeat/results.md), [background files](../background/results.md), [first 2016 replay](../pascal/record.md) and [later 2016 measurement](../series/results.md). K is `research-notes/locked`. P is Python 3.12.3 with NumPy 2.4.6, SciPy 1.15.3 and SoundFile 0.13.1. This level check does not fetch audio. Use a fresh D, because the measurement writes `D/beam`.

```sh
(cd research-notes/locked && sha256sum -c versions.sha256)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for group in cces pascal other-date seen-date
do
  "$P" -I research-notes/beam/measure.py "$D" "$K" --group "$group"
  "$P" -I research-notes/beam/scores.py "$D/beam/$group.jsonl"
done
```

The plan SHA-256 is `981db5d1aaa49213c1d95f10f6bbf062e1fc99f72ad62078d99418cdc90df54d`. A clean replay on 21 December 2026 reproduced the four measurement digests and the four summary files.
