# Source identity did not improve either prediction on one Norwegian morning

**Inconclusive.** Two tagged whales were deep and had no marked start of a rapid feeding click train (a buzz) in the past two minutes. When just one of two other whales had buzzed, we predicted a new start would be more likely if the source belonged to the same study group. The adjustment increased error for each recipient. One had just three starts, below the five required in advance. We have no basis to infer following, avoidance or hearing.

This is a private, exploratory comparison on 12 September 2019, part of a day also used by [#160](https://github.com/DenisSergeevitch/whales2human/pull/160) and [#163](https://github.com/DenisSergeevitch/whales2human/pull/163). Those studies excluded a tag that lost pressure measurements. The authors retained 235 baseline minutes with acoustic flags on that tag. We used only those flags, the mask and the clock. A fourth tag from a different study group was still recording. It supplied a comparison at exactly the same source time. We found no measurement of the distance between these animals. The fourth tag had a different history of exposure to sonar and may have shared prey with the others.

## What the whales' tags showed

We used [the fixed plan](norway-plan.md) from local commit `20979bc` and script `e452011`. At the first depth sample of each new minute, we compared the two sources' last common minute ending at least 60 seconds and less than 120 seconds earlier. The lead was 103.2 s for 255b and 60 s for 255c. We raised the predicted odds of a marked start by 25% if only 255d had a start, and divided the odds by 1.25 if only 254a did. The history forecast used the recipient's depth, prior movement, buzz history and environmental flags. Training used 3,499 minutes on three other animals, with 1,090 marked starts.

Out of 470 recipient-minute starts, 122 were too shallow, 210 had a recent start and 2 lacked the required source window. Both sources had starts on 16 and neither did on 24. The remaining **96 forecasts refer to 79 distinct source minutes**. Follow-up was present on every scored row. An unmarked minute cannot establish acoustic silence. The source clocks lack a published pairwise drift bound. The buffer cannot verify an arrival.

| Recipient | 255d alone, starts / cases | 254a alone, starts / cases | History | With source | Reverse rule | Recent rate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 255b | 6 / 36 | 0 / 25 | .182401 | .196766 | .169369 | .094107 |
| 255c | 1 / 23 | 2 / 12 | .064051 | .066350 | .062925 | .145597 |
| Equal recipient weight | 7 / 59 | 2 / 37 | .123226 | .131558 | .116147 | .119852 |

The counts in the last row are totals. Scores are mean squared errors of probabilities (Brier scores), with equal weight for the two source directions within each recipient. Lower is better. Pooling the cases instead gives .152957 → .164694. The adjustment improved 42, tied none and worsened 54. Reversal did better than the proposed direction on both recipients. The recent rate did better on average and for 255b only. This last qualification corrects an overstatement in the independent replay's prose. All numerical results agree.

## How it broke

- On 255b at 11:32:43.2 UTC, only 255d had a buzz start at 11:30–11:31. The update raised the estimate from .6421 to .6916. No recipient start was marked. This was the largest loss.
- From 11:00 to noon, 255b had **0 starts in 25** cases where 255d was the sole source. The average forecast rose from .622 to .663. The corresponding history probability in the ten cases with 254a alone averaged .078. The two source directions already differ in prior context. Observed totals alone would be misleading.
- The original improvement was −.00833. Omitting the successive hours beginning at 09:00, 10:00, 11:00 and 12:00 gave −.01017, −.00867, +.00245 and −.00963. The last block ended at 12:55. These are sensitivity checks on a single morning.
- Of 234 joint shifts, 232 kept both signs for both recipients. Of these, 183 tied or exceeded the real improvement. Including the observed alignment gives 184/233 = .790. With 60 s of extra delay there were 93 cases, saving −.01161.
- The [post-score checks](norway-challenge.md) preserved 71 common opportunities, with 2 changing direction, 25 lost and 22 gained. Original and delayed savings on the common cases were −.01006 and −.00966. Changing the starting forecast to the recipient's recent rate gave .119852 → .122316.
- On [#164's shared-mark logic](https://github.com/DenisSergeevitch/whales2human/pull/164), 255d has 116 positive minutes. During 89, 63 and 57 of them, respectively, every overlapping measured minute on 254a, 255b and 255c has a zero flag. This rules out identical recorded starts with perfect clocks and complete matching marks. It cannot distinguish missed annotations, timing errors and animal differences.

## Reproduction

See [the plan](norway-plan.md) for the original researchers, archive revision, terms, clocks, eligibility, support and controls. Python 3.12.3 was used. Download only the [data file](https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata) to an empty directory D outside the repository. Each script checks its hash. Do not run supplied R scripts. The optional case CSV stays outside the public tree.

```sh
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install rdata==1.1.0 numpy==2.5.5 pandas==3.1.2 scipy==1.18.1 xarray==2026.12.0
"$P" -I research-notes/norway.py
"$P" -I research-notes/norway.py "$D/Supplementary_data.Rdata" --cases "$D/discordances.csv"
"$P" -I research-notes/norway_challenge.py "$D/Supplementary_data.Rdata"
```

An independent Grok implementation from the plan reproduced every selected recipient, timestamp, source sign and outcome, and all four probabilities to within 5 × 10⁻¹³ after CSV formatting. All 235 clock arrangements matched with opposite shift numbering. One initial slow independent run ended without scores. The later completed replay provided the comparison. The final decision remains inconclusive.

A useful new sample would have several other encounters with independently identified whales, synchronized recordings, measured distances, verified acoustic coverage and enough new starts on every recipient. It should test the source contrast before looking at response marks. No new public submission was made for this one-morning diagnostic.
