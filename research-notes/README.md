# When can a click forecast another whale’s next move?

**We found no reliable improvement over the recipient’s own
history and shared conditions.** We did find out how apparently
persuasive patterns can arise from numbering, selection and the
receiver itself. The studies below give ways to test those
explanations before attributing a pattern to two animals.

[All 37 open theory pages](open/README.md) ·
[Next test and evidence gaps](next.md) ·
[Explore the evidence map](evidence-map.html) ·
[Choose a replay](REPLAY.md) ·
[Source coverage by submission](coverage.csv) ·
[Refresh the map](map/README.md)

Download the HTML file and open it locally for the interactive
controls. The repository file viewer shows the source. The
interactive files are self-contained. No recordings are included.

## Three checks worth doing first

1. **Hide the answer before selecting the test.** In one birth
   recording, replacing each candidate’s duration before numbering
   removed 530 of 1,419 original cases. All 530 had overlapped the
   next start. A model can be given the same features after masking
   and still have the test population depend on the answer.
   [Selection proof and replay](https://github.com/DenisSergeevitch/whales2human/pull/437)
2. **Try a stationary receiver.** In a Mediterranean clip, 45
   two-gap cases used 85 distinct marks. Two fixed directions fit
   all 85 within 10 µs. The same allowance cannot explain the full
   set of detections. On California recordings, 80 of 102 separate
   cases fit stationary directions within 25 µs, rising to 99 if a
   slow turn is allowed. [Geometry and proof](https://github.com/DenisSergeevitch/whales2human/pull/455)
   · [Independent replay](https://github.com/DenisSergeevitch/whales2human/pull/455#pullrequestreview-6434877457)
3. **Give the other animal a clock of its own.** Repeating the
   most recent gap tied a turn-taking rule at 77 of 87 in the
   same clip. Two independent regular trains can alternate on
   90% of transitions. [A bound that holds for any choice of
   louder peak](alternation/strength.md)

## Contributions to whales2human

Each link preserves the plan, method and public discussion. The
map displays status at the time of its latest snapshot. The
maintainer decides on merges.

| Study | What to take from it |
| --- | --- |
| [88 · Third click](https://github.com/DenisSergeevitch/whales2human/pull/88) | Across seven dates, using one voice’s surprise raised the other’s third-click error from 22.95 to 25.50 ms. |
| [109 · Source audit](https://github.com/DenisSergeevitch/whales2human/pull/109) | Four source numbers had conflicting uses across branches. Nine labels referred to one CSV. |
| [133 · Clip boundaries](https://github.com/DenisSergeevitch/whales2human/pull/133) | The broad test failed. File length exposed the duration in 10 of 12 selected matches, all from one date. |
| [159 · Correction to 88](https://github.com/DenisSergeevitch/whales2human/pull/159) | Timing and row order reproduced all 5,731 birth labels. We withdrew 644 examples as evidence of a continuing listener. |
| [279 · California Current](https://github.com/DenisSergeevitch/whales2human/pull/279) | Four dates produced paired scores. Only two reached 20 returns. The last gap beat the update on all four. |
| [374 · Four Norwegian pairs](https://github.com/DenisSergeevitch/whales2human/pull/374) | No single monotone recency weighting improved every paired comparison. Changing the baseline or omitting one observation can change that conclusion. |
| [421 · Return to schedule](https://github.com/DenisSergeevitch/whales2human/pull/421) | Two-gap error in one clip was 104.89 ms against 85.39 ms for repeating the last gap. |
| [433 · Hawaii](https://github.com/DenisSergeevitch/whales2human/pull/433) | Whole seconds and short pulses can give different sensor delays. Both prospective comparisons lacked enough dates. |
| [437 · Birth selection](https://github.com/DenisSergeevitch/whales2human/pull/437) | Given the selection, two neighboring durations and the starts settled 397 cases. One additional count raised this to 699. |
| [447 · Guadeloupe](https://github.com/DenisSergeevitch/whales2human/pull/447) | Moving 240 file cuts left no pair close enough in projected time to score a response. |
| [455 · Receiver rotation](https://github.com/DenisSergeevitch/whales2human/pull/455) | Adding the preceding path did not rule out rotation when the original history and the second path through its next mark both fit. |
| [499 · Nonlinear timing](https://github.com/DenisSergeevitch/whales2human/pull/499) | [Even the best monotone rule](shape/results.md) saves only 1.508 ms on the fixed seven-date table. The ceiling is higher on later dates. |
| [648 · Who started?](https://github.com/DenisSergeevitch/whales2human/pull/648) | [196 of 205 possible comparisons](issuer/results.md) fall on one day when the cue is 0.25 to under two seconds old. |

We also contributed [a feasibility calculation to the filmed birth
proposal](https://github.com/DenisSergeevitch/whales2human/pull/64#issuecomment-7891342526).
The author [reproduced the counts](https://github.com/DenisSergeevitch/whales2human/pull/64#issuecomment-7891371530).
No animal movement was scored in that calculation.

## Morning checks on the open questions

| Question | What the check showed |
| --- | --- |
| Did the click pattern come before the dive? | [Descent timing](lead/REPORT.md). At most four of the 142 regular openings could give full warning while the wearer appeared level. All four fall in a single 7.76-second span. |
| Does a delay start immediately? | [Two May dates](pauses/README.md). Five starts against 4.59 expected in the first quarter second give too little evidence. The clearest shortage came later. |
| Can earlier clicks identify an ambiguous match? | [Two recording links](linkage/REPORT.md). Both are recovered in the archive. Neither has a verified live clock. |
| Does the frequency balance identify the caller? | [Pre-click control](lowband/README.md). The reversed rule scores five of five even before the click. |
| Does pulse shape add to received energy? | [The next worksheet mark](pulse/CHAPTER.md). Shape wins 120 to 117 overall. They tie at 37 of 38 after dropping one recorder. |

## Further checks and counterexamples

- [First click or a burst of activity?](first/results.md) The extra
  value of a first-click label fell on both later dates once
  the comparison included the recent click stream.
- [Three overlapping recordings](held/NOTE.md) put the pulse
  test beside energy and pre-click controls. All three scored
  six of six on the remaining disagreements.
- [The raw signal](rawlink/REPORT.md) and [timing precision](precision/REPORT.md)
  keep a failed detector check separate from a later test.
  A strong peak can fall inside a broad window and still miss
  a 3 ms prediction.
- [Order after two roles return](order/RESULTS.md) leaves 179
  of 256 forecasts unresolved. The observed subset favors recency.
  Without coverage, the overall ranking is unresolved.
  [One hypothetical completion](completion/README.md) preserves
  the 77 paired orders and reverses the lead on the issued set.
- [Two tags on one whale](paircontrol/chapter.md) check whether
  a delayed recency cue can help even without a companion.
  Results differed between the two deployments.

## Other ways to test the pattern

| Question | Measurements and counterexamples |
| --- | --- |
| Can we identify the recipient? | [Annotation specificity](specificity.md) · [Tag clocks](tagclock/record.md) · [Hidden duration bounds](interval.md) · [Filmed birth timing](clock.md) |
| Does a feeding signal help? | [One morning](norway.md) · [Recency](recency/results.md) · [Transfer to 2005](foraging/results.md) · [Two companions](chorus/results.md) · [Effort order](effort/results.md) · [Movement uncertainty](movement/calibration.md) |
| Does an unfinished rhythm matter? | [The missing beat](ghost/results.md) · [Alternation](alternation/results.md) · [A separate Martinique table](martinique/results.md) |
| Could a recorder generate this? | [Warm-up and timing in Hawaii](hawaii/results.md) · [Known playback references](array/results.md) · [Guadeloupe](guadeloupe.md) · [Interactive synthetic echoes](echo-model.html) · [Bahamas display check](bahamas.md) |
| Can another instrument verify the train? | [Pacific overlap and timing](overlap/results.md) |
| Can a recent ending improve on prior clicks? | [Dominica pause comparison](onset/results.md) · [Transfer without refitting](may/results.md) |
| Does it repeat on other recordings? | [91 further files](repeat/results.md) · [Nearby control files](background/results.md) · [PASCAL](pascal/record.md) · [Midpoint test](series/results.md) · [Pulse level](beam/results.md) |
| Do the paths stay separate? | [Spectral tails](tails/results.md) · [Interval bounds](reflection/results.md) · [Reflection alternatives](relief/results.md) · [Arrival order](cross/results.md) · [Shared receiver motion](rotation/results.md) |
| Do breaks reveal more than point estimates? | [Four tests on 334 recordings](angles/results.md) · [Planted response recovery](intervention/results.md) · [Disjoint coverage](intervention/disjoint-plan.md) |

## What would change the answer?

A strong test needs synchronized recordings on new dates, a
source assignment independent of the rhythm being predicted,
continuous measurement of a second animal before and after the
cue, and a bound on its earliest possible reception. Measure
orientation if sensors move. Freeze the decision before the
movement begins. Compare the same opportunities against the
recipient's own prior trajectory, activity and shared dive state.
Try a displaced cue and a matched time without a cue. An apparent
change already underway is a failed timing prediction.

## How to read this branch

These are collaborative field notes by @GusevV1987 with Codex and
Grok, dated 20–21 December 2026 UTC. Some pages preserve the words
“private” or “local” and the future tense of the original plans.
Those describe when the work was done. Local commit abbreviations
document the development order. Only the linked public revisions
can establish a public freeze. Later checks on the same records
are exploratory. A second implementation tests reproducibility
but creates no new encounter.

Credit the original field teams, annotators and archives named
in each study and in the [project ledger](../SOURCES.md).
External material retains its own terms. Use the original
sources for recordings and tables. No included result establishes
hearing, intent, a word or a translation.
