# The other 216 minutes produced six candidate pairs and no close forecast

**No paired timing score is defined.** Of 107 recent, time-ordered pairs of regular pulse histories on one receiver, 93 reused earlier marks. Eight failed the path-delay separation. Six used different marks and separated delays, but their next projected arrivals differed by 236.5 to 797 ms. The frozen test requires 10 to 100 ms. We could not test whether a second source moved out of the way.

A different question had a clear receiver-level answer. A pulse with a similar echo delay often recurred near the preceding rhythm. A forecast based on the last three intervals had a hit in **203 of 469** forecast windows. Repeating the last interval alone caught **202**. There is little reason to prefer the more elaborate calculation. These are predictions about detected sounds. No caller, recipient, species or response has been established.

[Source and controls](guadeloupe-methods.md) · [Initial plan](guadeloupe-plan.md) · [Last decision before measuring](guadeloupe-final-lock.md) · [Interactive reflection example](echo-model.html)

## Why do this comparison?

[The earlier study](https://github.com/DenisSergeevitch/whales2human/pull/188) reported that all 27 recent pairs in its 25 sampled minutes shared a pulse. Four had only one mark in common. In the 13:50 recording one pulse appeared in five histories. The open question was whether *any* other minutes contain two histories that pass the same assignment and near-approach rules. We kept its complete detector and score conditions. Independently testing a different subset of one day does not supply an independent encounter.

Yves Le Gall, Marie Ponchart and Eric Menut at IFREMER released [SEANOE 107662](https://doi.org/10.17882/107662) under CC BY 4.0, recorded on 9 March 2025 off Guadeloupe. The [L’Atalante cruise](https://doi.org/10.17600/18004087) measured ship noise. One 256 kHz recorder was deployed on a drifting raft at 40 m. Visual reports of sperm whales in the area lack per-pulse corroboration. Other cetaceans, the vessel and possible equipment noise remain important alternatives.

The 241 one-minute files span starts from 12:30 to 16:30 UTC. We used the same 25 filenames spaced ten minutes apart for calibration only. The 216 interleaved files took no part in designing the comparison. No history crossed a file boundary. All member CRCs passed, and all 241 decoded minutes and 14,460 aligned one-second blocks were distinct. This does not separate neighboring observations of the same process. Removing future samples left the selected histories unchanged on one known minute and the first supported example of each of the three later hours. There was no history to check in the first hour.

## Two clocks

A mark is a peak with a possible echo. A history needs four such marks, three regular gaps and a stable delay between each peak and its later match. The screen looks for an inverted copy 12–54 ms later. The two comparisons use the same sign as the first peak or a negative return at 60–102 ms. A sign and delay criterion cannot identify an animal. At 40 m the direct and ideal surface paths can differ by no more than 80 m or 53.3 ms under a flat, constant-speed model, but other paths and other sources exist.

| Step in 216 unseen minutes | Inverted, 12–54 ms | Positive, 12–54 ms | Inverted, 60–102 ms |
| --- | ---: | ---: | ---: |
| Detected peaks | 183,198 | 183,198 | 183,198 |
| Peak comparisons | 160,347 | 160,347 | 127,338 |
| Waveform matches | 11,440 | 5,036 | 3,033 |
| Kept after exclusions | 10,262 | 3,995 | 2,552 |
| Tight histories of four | 7,135 | 604 | 38 |
| Regular histories | 475 | 1 | 0 |
| Forecastable close pairs | 0 | 0 | 0 |

In the primary column, 621 matches had more than one candidate return, 293 shared a later peak, and 264 began at a peak already proposed as a reflection. The remaining 475 regular histories occurred in 99 minutes. Removing the busiest minute leaves 456. Every recent pair that shared marks had three in common. A pair that passed the shared-mark test still needed at least 4 ms between its two lag ranges and a change of more than 3 ms in the aligned offsets. The most recent eligible partner was chosen before testing the projected times.

| UTC file | B anchor in samples | Absolute separation of projections | Later compatible mark within 2 s |
| --- | ---: | ---: | --- |
| 13:55 | 9,638,688 | 797.00 ms | Yes |
| 13:55 | 9,680,800 | 273.00 ms | Yes |
| 14:25 | 8,903,456 | 656.25 ms | No |
| 14:37 | 13,073,952 | 236.50 ms | Yes |
| 14:37 | 13,141,856 | 284.50 ms | No |
| 14:41 | 14,775,328 | 422.00 ms | No |

None entered the 10–100 ms test. Three had a compatible follow-up mark and three did not, which cannot establish silence. Timing error, rotation rank and a 10 ms update are undefined for the primary task. The zero is a count of opportunities. Retaining a far pair, counting a reused mark or changing the window would change the question.

## What can one continuing rhythm predict?

At the fourth mark, after a fixed processing allowance, project the median P of the last three gaps. Check for a new retained mark with nearly the same delay (within 1 ms). Count one hit in [0.9P, 1.1P] and compare with equally wide windows centered on 0.5P and 1.5P. We required full recording time through the last window and detector allowance. Six histories ended too near a file boundary. The other 469 reused 1,311 distinct earlier marks. A miss is absence of a qualifying detection in the window.

| Test | Histories | Early | Predicted | Late | Excess above mean flanks, equal weight per minute |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primary | 469 | 16 | 203 | 10 | +30.34 points |
| First later detection, including processing interval | 469 | 15 | 184 | 4 | +25.64 points |
| Greedy histories sharing no earlier marks | 290 | 14 | 123 | 7 | +36.97 points |
| Deliberately wrong delay, off by 4 ms | 469 | 3 | 2 | 0 | −0.34 points |
| Exclude strongly repeating waveforms | 69 | 4 | 31 | 4 | +22.27 points |

Giving each minute equal weight, 34.22% had a hit per history at the predicted phase versus 4.72% and 3.04% on the two flanks. The score exceeded its preset ten-point margin, with sufficient histories, minutes and support under block removal. The sign and long-delay controls had no middle hits, but together they supplied only one scorable history. The time-window and wrong-delay controls are more informative.

**Concentration matters.** Each successive hour supplied 54 of the reserved minutes. They contributed 0, 152, 233 and 84 scorable histories and 0, 57, 102 and 44 middle hits. Omitting an hour gave a range of +27.98 to +35.05 points. Of 203 hits, **202 were within ten minutes of a known positive calibration minute**. Elsewhere just one of 13 histories had a middle hit, an excess of 1.39 points under minute weighting. A different encounter is needed. There is no basis for treating 469 correlated observations as independent trials.

At 13:57, sample 3,236,640, the period was 834 ms and the next detected interval was 434.25 ms. The early comparison hit and the forecast missed. Strong similarity between consecutive direct waveforms was frequent. There were 400 histories where at least two of three adjacent comparisons had absolute normalized similarity ≥.65 within a ±0.5 ms shift. A machine or a moving, repeated source could do this. Removing those histories leaves only 69. No species classification was fitted.

### Was three-gap timing needed?

This [additional comparison](guadeloupe-tempo-plan.md) followed the primary scores. Keep every window width equal to P/5. With a fixed 491.5 ms interval from the calibration sample, 144 predictions hit. Last-gap repetition gave 202 versus 203 for the median. The methods disagreed on only seven cases (4 versus 3). Giving minutes equal weight, the median improved by just 0.21 percentage points over repetition, reversing when the third hour was removed. The earlier count of 184 includes immediate detections inside the 60 ms processing allowance. Counting the **first detection after the 60 ms allowance** put repetition ahead by one raw hit, 189 versus 188, with the minute-weighted rates nearly tied. Using 290 mutually mark-disjoint histories gave 123 versus 119. An always-miss binary decision would be right on 266 of 469 original windows but would not give a time forecast.

## Limits on the two-path explanation

[The controlled example](guadeloupe-methods.md) shows that disjoint arrivals do not suffice for independent sources. It does not follow that the six examples here are those same paths. We tested that explanation [after seeing the six histories](guadeloupe-speed-plan.md). Two paths carrying the same repeated emissions would have to change their effective path lengths quickly enough to explain both inter-arrival sequences. If sound speed is c and the observed gaps are A and B, each gap differs from the emission interval by at most the path-rate fraction V/c of that interval. With per-arrival error ε, a necessary lower bound on V is c max(0, |A−B|−4ε)/(A+B), taking the maximum across all intervals. These are effective rates of change of path length, **not whale speeds**.

Why is the denominator still A+B when timestamps can move? Suppose the larger measured gap is A, the other B, and A−B > 4ε. On positive intervals (a−b)/(a+b) increases with a and decreases with b. Its smallest possible value on the error rectangle is therefore at a=A−2ε and b=B+2ε. Those two changes cancel in the denominator. If the intervals overlap, the bound is zero. This justifies the per-pair lower bound even when shared timestamps make some combinations of extremes impossible.

At c = 1,500 m/s and ε = 0.5 ms, none of the six pairs fit the same four emissions at a hypothetical 10 m/s path-rate limit. Nor did treating all eight earlier arrivals as a single series on one fixed pair of paths. At 30 m/s the first 14:37 pairing could fit the first explanation. Both 14:37 pairings could fit the second. An independent calculation of 144 lower bounds and linear feasibility checks agreed. The limits are assumptions. A 5 ms error allowance removes the second explanation's lower bound in all six cases.

[Allowing skipped marks](guadeloupe-subsets-plan.md) weakens the result. Two different alignments of three of four events in the first 14:37 pairing could fit at 10 m/s and 0.5 ms. Matching only two events was possible for four of six pairs. There is no test here of a single source with no shared emissions, more complicated path changes or unobserved pulses. Rejecting a restricted explanation cannot verify two whales.

## Reproduction

Use the [methods note](guadeloupe-methods.md) for software versions and the calibration checks. The [archive](https://www.seanoe.org/data/00965/107662/data/121020.zip) is 7,865,129,049 bytes with SHA-256 `814736566a2bd0ac70a32ff7f8335e705d1aa2e241b604584e0257243e6a3bae`. It was retrieved in byte ranges and verified against the original central directory. Use a local copy Z and the environment and empty D described in the methods note. Keep all case output outside the checkout. With a single CPU, these commands can take several minutes.

```sh
"$P" -I research-notes/guadeloupe.py "$Z" --marks > "$D/known.jsonl"
"$P" -I research-notes/guadeloupe.py "$Z" --remaining --marks > "$D/remaining.jsonl"
"$P" -I research-notes/guadeloupe_report.py "$D/known.jsonl" "$D/remaining.jsonl"
"$P" -I research-notes/guadeloupe_checks.py --input "$Z" --known "$D/known.jsonl" --reserved "$D/remaining.jsonl" --content
"$P" -I research-notes/guadeloupe_repeat.py "$Z" "$D/remaining.jsonl" --remaining
"$P" -I research-notes/guadeloupe_tempo.py "$D/known.jsonl" "$D/remaining.jsonl"
"$P" -I research-notes/guadeloupe_speed.py "$D/remaining.jsonl"
"$P" -I research-notes/guadeloupe_subsets.py "$D/remaining.jsonl"
```

### What was independently checked

A second implementation decoded all 241 minutes. It reproduced the primary peak and matching counts, retained marks, fitted delays, histories, pair choices, follow-up and phase checks on all 25 calibration files and all 216 reserved files. A third calculation used just the 11,421 retained marks. It reproduced the 74 and 475 histories separately, all 107 ordered comparisons and the zero eligible forecasts. These checks verify the primary short, inverted-echo condition.

The last comparison initially included one additional history in the independent calculation. In the 14:48 UTC file, the fourth mark at sample 15,159,904 leaves room for all three central forecasts. The late comparison window plus processing would end **608 samples past the file**. Applying the original fifth-mark coverage rule removes this case. All three methods missed it. The comparison on the required 469, including all disagreements and the chronological subset, agrees.

A decisive next test needs a second synchronized receiver or tags with independent source evidence and full pulse coverage. Measure whether apparent sequences can be assigned before forecasting a change. Establish the false-pair and missed-pair rates on that instrument before interpreting a positive or negative result.
