# The public Bahamas display and track tables do not align point by point

The movie and tables describe the same broad geography, but adjusting the clock alone cannot reconcile the measured dots with the listed paths under the tested projection. **Only 9 of 110** supported changes fell within three pixels at their assigned time. Even allowing each change to choose **any time on any of the five continuous paths** raised that count to just **22**. The preset target required 88 of 110.

This is a check on how to use [two ONCET demonstrations](https://glotin.univ-tln.fr/oncet/), motivated by [the missing second source on #185](https://github.com/DenisSergeevitch/whales2human/pull/185). These measurements cannot determine which reconstruction is accurate, identify the origin of a pulse, establish that a whale heard it or demonstrate any reaction. They cannot establish that the soundtrack itself has an incorrect time origin. There is one encounter, no independent tag and no reason to count successive dots as independent trials. Do not substitute the video for a per-click timing table.

## What we measured

The [plan](bahamas-plan.md) was committed locally in two steps. We reserved the last 15 minutes before inspecting frames. From the first five minutes we learned a fixed horizontal projection and four tentative color assignments. Four trails were visible at 83 seconds, while only two B3 tracks had reported positions by then. The separate receiver list supplies H1, H2, H3 and H6. Only H1 appears on this viewport. The paper gives H4 and H5 as well. The relative timing or positioning of any remaining record is uncertain.

We sampled two frames per ten seconds from the B2 video. A newly colored area had to agree between the two frames. A time may contribute one observation for each color. We tracked previously dark pixels to avoid repeatedly counting an old trail. Compression, a marker becoming visible again, trail width, smoothing and our color rule can all change which points are observed. A new pixel is a **display change**. We never used the soundtrack to choose a match. The B3 text files consist of estimated positions, including straight interpolated stretches.

In the reserved portion we found 168 color-time groups. We excluded 23 spatially ambiguous groups and counted 13 unclassified pixels separately. Of 145 remaining groups, 35 lacked an assigned position within ten seconds. For each of the other 110 we used the smallest distance to an entry on the assigned trajectory within ±10 s, favoring a match.

| Display trail | Supported / measured | Within 3 px | Within 15 px | Median error, px |
| --- | ---: | ---: | ---: | ---: |
| Blue | 34 / 42 | 9 | 34 | 4.81 |
| Black | 31 / 40 | 0 | 25 | 13.47 |
| Green | 9 / 27 | 0 | 2 | 16.25 |
| Magenta | 36 / 36 | 0 | 7 | 36.25 |
| Combined | 110 / 145 | 9 | 68 | 13.42 |

The 90th percentile was 47.26 px. Three successive five-minute blocks provided 54, 41 and 15 usable changes, clearing the coverage rule. Omitting each block left respectively 3/56, 6/69 and 9/95 within 3 px. Requiring multiple pixels near the center left 2/36. The darker threshold gave 9/111.

## What the controls can distinguish

An alternative active path was farther away on 104/107 comparable points. The paired medians were 13.29 versus 106.25 px. The same path two minutes earlier was farther away on only 56/110, with medians 13.42 versus 15.49. Two minutes later it was farther away on 91/101, with medians 14.24 versus 18.24. Most marks belong to the expected part of the map. That does not justify a common second-by-second clock.

In the [follow-up](bahamas-challenge.md), we minimized distance over every line segment, even between consecutive position records. Dropping timing gave 20/110 within 3 px on the assigned paths. Dropping the color constraint too gave 22/110, including just 4/36 in the multi-pixel subset. Even within 5 px the latter unrestricted comparison gave only 30/110 overall. Changing the coordinate calibration to fitted axis ticks gave 24/110 within 3 px on any path. Counting pixels that appeared since just the preceding sample gave 10/101. None of the 35 changes without temporal support hit the 3 px tolerance on any line.

For example, the magenta change near 940 s was 56.99 px from its named track in its time window and 25.30 px from any path at any time. Corresponding distances at 330 s in black were 13.38 and 5.28 px. We inspected the map frames at these two times and at 420 and 820 s. Visually the trails persist and some are extremely faint. Exact pixel changes are vulnerable to compression. The tested tolerance of 3 px concerns matching two representations. It is not a confidence radius for a whale.

## Disagreements and verification

Codex wrote the primary and geometric tests. Grok independently rebuilt the locked checks. The second implementation first combined all colors at a time and discarded simultaneous changes. That stricter unit gave 14 supported times, below the 40 required. Rechecking with the stated color-time unit reproduced every one of the 145 accepted observations, every missing-support decision, and all 428 paired and primary distance values to the 0.0001 px CSV precision.

The first visual calibration used the centers of three hollow receiver symbols, which agreed within 0.40–0.90 px after rounding. The independent check measured distance to the nearest dark ink and found 2.55–2.70 px. Ink is on the ring. The independent whole-blob method can also include neighboring text. Alternative local darkness-weighted centers in 4.5 and 5.5 px circles gave errors up to 1.43 px. Thus the one-pixel calibration is sensitive to how a center is read. Changing the calibration and allowing five pixels both leave the conclusion intact.

## Reproduction and credit

AUTEC and NUWC recorded and distributed the Monaco benchmark. See the [methods and position footnote](https://glotin.univ-tln.fr/oncet/GLOTIN_etal_Whale_Cocktail_Party_Int_JOURN_CANADIAN_ACOUSTICS_spring2008.pdf) by Hervé Glotin, Frédéric Caudal and Pascale Giraudet (2008). The paper describes 20 minutes for D1 and 25 for D2. The D1 results have five estimated trajectories. The public B2 video and B3 text files are credited to the ONCET team. No standalone license identified. No coordinates, images, video or sound are included.

Use the [plan's input links](bahamas-plan.md) to put the B2 movie in D/data/B2.mp4, the five position tables and receiver table in D/data with their original names, and the methods paper in D/paper.pdf, outside the checkout. The [manifest](bahamas.sha256) pins all seven demonstration inputs. The geometric check pins the PDF. No demonstration software is needed. Python 3.12.3 was used.

```sh
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install av==15.1.0 numpy==2.4.6 scipy==1.15.3 pypdf==6.9.1
"$P" -I research-notes/bahamas.py
"$P" -I research-notes/bahamas.py "$D" --cases "$D/cases.csv"
"$P" -I research-notes/bahamas_challenge.py "$D"
```

The next useful input would be per-receiver arrivals or at least an explicit link between the two estimator versions, the displayed marker time, the soundtrack and the original recorder clock.
