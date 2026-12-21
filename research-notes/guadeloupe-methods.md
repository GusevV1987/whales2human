# One source can look like two, and two sequences can disappear in a mixture

[Explore the three synthetic cases and ten pulse times](echo-model.html).

A single simulated point source passed the two-history timing test **six times**. In the opposite direction, we could detect both histories in just **3 of 38** deliberately mixed pairs of real excerpts. This gives two reasons to treat the pulse assignments as uncertain. It does not estimate how many animals were in the recording.

The starting point is [the Guadeloupe source check](https://github.com/DenisSergeevitch/whales2human/pull/188). Its authors already warned that a single hydrophone cannot establish who made a sound. We asked what the same detector would do when we controlled which arrivals came from which source. This is an exploratory stress test. None of the controls uses a whale as an experimental subject. All simulated signals stay in memory.

## How one moving source passed

Imagine one pulse every 700 milliseconds. A receiver 40 m below the surface gets the direct sound and a later, inverted surface reflection. The same pulse can also arrive by way of the bottom. That bottom path can itself be followed by an inverted surface return. In our constructed case, both pairs pass a test for a regular series with a short, stable echo. As the source moves down, the direct path gets longer and the bottom path gets shorter. Their offset changes even when the emission period is fixed.

We calculated all six paths with at most one bottom reflection, including those reflecting from the surface before the bottom. We used a flat 310 m water column, a range of 500 m, midpoint source depth 180 m, downward speed 3 m/s and sound speed 1,500 m/s. The pressure factors were −0.9 at the surface and +0.55 at the bottom, with amplitude decreasing as inverse path length. The choices were made to challenge the test. They are not measurements of the recording site. Real paths can distort differently because of refraction, directionality, rough water, attenuation and recorder effects. See the [original construction and rationale](guadeloupe-path-plan.md) and [Wilmut & Chapman (2006)](https://acoustics.asn.au/conference_proceedings/AASNZ2006/papers/p43.pdf) for the image-source principle.

For the first four emissions the two simulated echo delays span just 144 and 71 samples (0.563 and 0.277 ms), yet the difference between the two apparent clocks changes by 956 samples (3.73 ms). This passes a guard that rejects nearly fixed offsets. The lag ranges are more than 4 ms apart. Eight different earlier peaks and eight different later peaks, **16 distinct arrivals**, are copies of four underlying events.

| Numerical challenge | Complete false pairs | Flagged by matching the two histories' waveforms |
| --- | ---: | ---: |
| One moving source, one bottom order | 6 | 6 |
| No bottom reflection | 0 | 0 |
| Stationary source | 0 | 0 |
| Reverse the motion | 6 | 6 |
| Two or four bottom orders | 6 each | 6 each |
| Weak bottom factor, 0.2 | 0 | 0 |
| Bottom factor 0.8 | 6 | 6 |
| Depth 285 or 335 m | 0 and 3 | 0 and 3 |
| Range 400 or 600 m | 6 and 2 | 6 and 2 |
| Replace noise with the first 12 s from 12:30 | 6 | 6 |

Every complete false pair used two different sets of received samples from the same four emissions and the correct subsequent arrival from the fifth. Each of ten alternative white-noise draws gave six. They are overlapping histories from a single construction. The original number of qualifying minutes for a timing benefit was not met. The adjustment moved the forecast in the wrong direction in the primary construction. This is a counterexample to independent source assignment, not a positive prediction.

### Limits of two additional checks

- Requiring the previous source mark to be **over 100 ms older** removed all six primary examples. In the initial 335 m sensitivity, one example still had a measured age of 100.25 ms but projected separation of 98.75 ms and no prior movement of B's gap in the proposed direction. In a separate [deliberate boundary construction](guadeloupe-age-plan.md), setting the fourth apparent offset analytically to 100.75 ms gave a 99.25 ms projected separation. This is a narrow counterexample. Reducing the constructed depth by 1 m removed it. It does not imply a high false positive rate.
- Direct waveforms are exact scaled copies in this simplified model. Comparing the two histories' four direct snippets and flagging at least three strong matches found every principal false pair. This does not certify independence when waveforms differ. In an earlier less realistic simulation with drifting duplicates over real noise, 72/72 paired forecasts were flagged for the one-source case and 0/72 for the deliberately different waveforms with the same times.

## Why two known sequences were often missed

We mixed seven-second excerpts from different minutes of the known recording sample. Each pair had a regular four-mark history in both original minutes, a separation of at least 4 ms in their echo delays, and a varying offset between the two series. We retained the first qualifying pair per combination of minutes, aligned predicted next arrivals 65 ms apart and matched median direct-pulse levels. The recorded backgrounds are also combined. These mixtures are **known separate excerpts**. Neither their acoustic species nor the number of whales in either excerpt is known.

Both histories were recovered separately in all 38 comparison pairs. The mixture outcomes involved only 18 unique histories drawn from 11 minutes on the same day. The table counts mixtures for which all eight expected marks survived the specified step.

| Requirement | Matched levels | A at half amplitude | A at double amplitude | Wider timing separation |
| --- | ---: | ---: | ---: | ---: |
| Earlier peaks found | 34 | 26 | 25 | 29 |
| Possible later peak for each | 14 | 9 | 10 | 13 |
| Inverted waveform matches | 4 | 3 | 4 | 2 |
| Unique matches | 3 | 2 | 3 | 1 |
| Both full histories recovered | 3 | 2 | 3 | 1 |

In the matched-level condition, 297/304 earlier peaks were detected but only 228/304 expected marks had a unique echo. A single lost mark can remove a complete pair. The detector recovered just one of the two original histories in 21 mixtures and neither in 14. Omitting each input minute in turn leaves 3.3–10.7% complete pairs. The wider-separation control used half B's period in place of 65 ms. It offers no evidence that near-collisions alone caused the loss.

These counts test selected natural excerpts at artificial offsets and amplitude ratios. A mixture's noise, reverberation and level differ from an actual multi-animal recording. The data cannot give a general miss rate. This diagnostic keeps the original thresholds even where the mixture is difficult.

## Reproduction

See [the frozen measurement definitions](guadeloupe-plan.md), [controls](guadeloupe-controls.md) and [loss diagnosis](guadeloupe-mixture-plan.md). Credit to Yves Le Gall, Marie Ponchart, Eric Menut and IFREMER for [SEANOE 107662 (2025)](https://doi.org/10.17882/107662), CC BY 4.0. The field measurements came from the noise trial on R/V L'Atalante. No original audio or sensitive locations are included.

Use Python 3.12.3, NumPy 2.4.6, SciPy 1.15.3 and soundfile 0.13.1. The first two commands need no archive. To include recorded backgrounds and the mixture test, set Z to the downloaded archive path outside the repository, D to an empty output directory there and P to the environment's Python interpreter. Commands run from the checkout root.

```sh
"$P" -I research-notes/guadeloupe_paths.py --test
"$P" -I research-notes/guadeloupe_paths.py
"$P" -I research-notes/guadeloupe_paths.py "$Z"
"$P" -I research-notes/guadeloupe_age.py "$Z"
"$P" -I research-notes/guadeloupe_synthetic.py "$Z"
"$P" -I research-notes/guadeloupe.py "$Z" --marks > "$D/known.jsonl"
"$P" -I research-notes/guadeloupe_report.py "$D/known.jsonl"
"$P" -I research-notes/guadeloupe_mix.py "$Z" "$D/known.jsonl"
"$P" -I research-notes/guadeloupe_loss.py "$Z" "$D/known.jsonl"
```

A separate image calculation reproduced all 60 idealized arrival samples. The first independent check compared the number of distinct samples with eight despite counting both the earlier and later pulses. We corrected that comparison to sixteen. An independently written detector using explicit integer PCM decoding reproduced all 1,159 retained calibration marks and their lags, 74 histories, 27 shared pairs and the six single-source counterexamples. A second reconstruction matched all 38 mixture selections and every stage of the matched-level analysis. Two earlier implementations differed on the time window for measuring background noise and whether shared echoes are counted before or after exclusions. We applied the published definitions and retained the discrepancies in the private verification record.
