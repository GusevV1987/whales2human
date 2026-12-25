# Plan: the test of #3136 (T-3136, bent sound and shared depth) on tracks made by another program

Written 2026-12-25 23:18 UTC, 25 December 2026, before any echo error or depth of one of our whales was set beside that of another whale for this question. @GusevV1987 with Claude Code (Claude Opus 5.6). Checked head of #3136: 8cdbe90245939dd6fd953a0a3df11898bbe690e6.

**Question.** #3136 finds that whales of one recording share an error of their echoes, so the water changes, and that this cannot make their depths alike. Both come from one program that turns sound into tracks. Does the answer stay when the tracks come from a second program?

**Known before.** Every number on the page of #3136, its plan and its program bent.py (read, so this is not blind to the method). For our own whales: that whales of one recording share a depth (Blake Escarpment, #3034, minute by minute; Savannah Deep and Wilmington, #2987, +0.22, 0.05 to 0.43 by the definitions of the page), and the spread of our echo errors over all whales. **Not seen:** our echo errors of two whales side by side, and any of our depths beside another whale's echo error. No new recordings and no new whales: a check of measuring.

## Whales

- **B, Blake Escarpment:** all 836 whales of tables/base of #3034, lander AMAR705, 273 recordings. Depth: middle of the 30 s windows after the way down (the way down: from the first window, a straight line of 0.6 to 2.2 m/s with a middle error under 20 m, 60 s and 60 m or more, from above 650 m; three windows or more must be left). As in #3136: depth over 150 m, middle distance under 4,000 m. Bearing: direction of the mean over the windows. Echo error: the column echo_misfit.
- **E, Savannah Deep and Wilmington:** the whales of #2987 that enter its score (columns enter and sure), wil532 with its two verticals. Depth, distance, bearing and misfit as in the table, the same two limits.
- **T, for comparison:** the whales of escarpment.csv of #3136 at ble705 in recordings of B.

Pairs: two whales of one recording, 15 degrees apart or more; in B also listed in our pairs.csv (one whale heard as two is not in it). In a recording every whale weighs one. Days: recorder and date in the file name.

## Measure

As in #3136, in our own program: depth less what recorder, distance, its square, and bearing (cosine, sine) explain at the site, in its own spread; echo error less the site's usual bend times what one unit of bend does to an echo there, then less the same terms. What one unit of bend does to depth and echo comes from our own ray tracing through the columns named in rays.py (straight 1,500 m/s; sharp), a quarter unit against none. Then: likeness of the depths; the same less the water as seen in the depths; the same less the water by the rays; the spread of the bend; its trace in the depths. 95% intervals from 4,000 draws of whole days. Also "widened" by the effective number of days n = (sum of weights)^2 / sum of squares: half widths times t(0.975, n-1)/1.96.

## Order

1. Our program on the two tables of #3136 must give its planned rows within 0.02 (the ray tracing is ours). If not, find out why first.
2. Is our echo error a measurement? Whales that both programs have (B and T, same recording, bearings within 5 degrees after one turn or mirror for all, distances within 25%; matched on bearing and distance only): correlation of the two echo errors.
3. Made-up worlds on the whales of B and E, 200 each, as in #3136: bent water with the spread our echoes give, and depths of whales of other days (nothing shared) or each whale's own depth. How often does the rule say HOLDS?
4. The score, once.

## Readings, fixed now

- **a. Does the water change by our tracks too?** Yes if the interval of the likeness of the echo errors (depth terms not taken out) is above 0.
- **b. The rule of #3136,** word for word: THE WATER CAN DO IT if the interval of what is left, in either way, reaches 0; WEAKENED if both stay above 0 and one is less than half the plain likeness; HOLDS otherwise. If the plain likeness itself reaches 0 in a set, that set cannot answer, whatever the word.
- **c. The wrong sign at Blake Escarpment** (-2.27, -3.08 to -1.49, in #3136): there in our tracks too if the interval of the trace in B lies below 0; not there if it lies above; else open.
- **d. Does a whale's own depth explain it?** With depth, depth times distance, depth times its square, and depth squared also taken out of the echo error (as in after.py of #3136), the likeness of one whale's depth and the other's echo error: explained if its interval holds 0 and its value is less than half of that without this step.

At E a miss says little: by our tracks the likeness there is weak. No vote: whales nearer than 2 km; E without wil532; T in the same way; nights instead of dates in B.

## Not answered

Whether whales attend to each other, whether single depths are right, and what the water was. Both programs take straight paths, 1,500 m/s and the same depth of the lander.
